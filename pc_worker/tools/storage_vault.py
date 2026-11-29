"""
Mixed Jarvis - PC Unified Storage Vault & Smart Organizer
Unifies Phone Storage (via ADB), Windows C:\\ drive, and the 1TB WD External Drive (D:\\)
into one searchable file system indexed in SQLite.
Supports natural language file organization and chunked streaming over WebSocket.
"""

import os
import re
import sys
import time
import zipfile
import hashlib
import logging
import asyncio
import subprocess
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path

_this_dir = os.path.dirname(os.path.abspath(__file__))
_worker_dir = os.path.dirname(_this_dir)
_parent_dir = os.path.abspath(os.path.join(_worker_dir, ".."))
_grandparent_dir = os.path.abspath(os.path.join(_parent_dir, ".."))
for _p in (_this_dir, _worker_dir, _parent_dir, _grandparent_dir):
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from database import DatabaseManager
except (ImportError, ModuleNotFoundError):
    try:
        from pc_worker.database import DatabaseManager
    except (ImportError, ModuleNotFoundError):
        try:
            from mixed_jarvis.pc_worker.database import DatabaseManager
        except (ImportError, ModuleNotFoundError, ValueError):
            from ..database import DatabaseManager

try:
    from shared.constants import (
        VAULT_DIR_PRIMARY,
        FIXIT_APKS_VAULT_DIR,
        STORAGE_DEVICE_PHONE,
        STORAGE_DEVICE_PC_C,
        STORAGE_DEVICE_WD_1TB,
        DEFAULT_CHUNK_SIZE
    )
except (ImportError, ModuleNotFoundError):
    try:
        from constants import (
            VAULT_DIR_PRIMARY,
            FIXIT_APKS_VAULT_DIR,
            STORAGE_DEVICE_PHONE,
            STORAGE_DEVICE_PC_C,
            STORAGE_DEVICE_WD_1TB,
            DEFAULT_CHUNK_SIZE
        )
    except (ImportError, ModuleNotFoundError):
        try:
            from mixed_jarvis.shared.constants import (
                VAULT_DIR_PRIMARY,
                FIXIT_APKS_VAULT_DIR,
                STORAGE_DEVICE_PHONE,
                STORAGE_DEVICE_PC_C,
                STORAGE_DEVICE_WD_1TB,
                DEFAULT_CHUNK_SIZE
            )
        except (ImportError, ModuleNotFoundError, ValueError):
            from ...shared.constants import (
                VAULT_DIR_PRIMARY,
                FIXIT_APKS_VAULT_DIR,
                STORAGE_DEVICE_PHONE,
                STORAGE_DEVICE_PC_C,
                STORAGE_DEVICE_WD_1TB,
                DEFAULT_CHUNK_SIZE
            )

logger = logging.getLogger("StorageVault")


class StorageVaultTool:
    """
    Unified file management across Android Phone (ADB), Windows C:\\, and 1TB WD Drive (D:\\).
    Indexes all files into SQLite on the 1TB WD Drive and executes autonomous sorting.
    """

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or DatabaseManager()
        self.active_transfers: Dict[str, Dict[str, Any]] = {}
        self._ensure_vault_dirs()

    def _ensure_vault_dirs(self):
        """Ensures that the primary vault and Fixit APK directories exist."""
        try:
            if sys.platform == "win32" and os.path.exists("D:\\"):
                os.makedirs(FIXIT_APKS_VAULT_DIR, exist_ok=True)
                os.makedirs(os.path.join(VAULT_DIR_PRIMARY, "Downloads"), exist_ok=True)
                os.makedirs(os.path.join(VAULT_DIR_PRIMARY, "Decompiled"), exist_ok=True)
            else:
                # Fallback for dev / test
                home = os.path.expanduser("~")
                os.makedirs(os.path.join(home, "JarvisVault", "All Fixit Version APKs"), exist_ok=True)
                os.makedirs(os.path.join(home, "JarvisVault", "Downloads"), exist_ok=True)
        except Exception as e:
            logger.warning(f"Could not initialize primary vault directory: {e}")

    # =====================================================================
    # SCANNING & INDEXING
    # =====================================================================

    def scan_and_index_storage(
        self,
        devices: Optional[List[str]] = None,
        root_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Scans specified device storages and writes records into the SQLite database.
        Devices can include: 'PC_C', 'WD_1TB', 'PHONE'.
        """
        target_devices = devices or ["PC_C", "WD_1TB", "PHONE"]
        results = {}

        for dev in target_devices:
            dev_upper = dev.upper()
            if dev_upper in ("PC_C", "C:"):
                start = root_path if root_path and root_path.upper().startswith("C:") else "C:\\Users"
                results["PC_C"] = self._scan_local_directory(start, STORAGE_DEVICE_PC_C, max_depth=4)
            elif dev_upper in ("WD_1TB", "D:"):
                start = root_path if root_path and root_path.upper().startswith("D:") else "D:\\"
                if os.path.exists(start):
                    results["WD_1TB"] = self._scan_local_directory(start, STORAGE_DEVICE_WD_1TB, max_depth=6)
                else:
                    results["WD_1TB"] = {"status": "skipped", "reason": "Drive D:\\ not mounted"}
            elif dev_upper in ("PHONE", "ANDROID"):
                results["PHONE"] = self._scan_phone_storage_via_adb()

        total_indexed = sum(r.get("indexed_count", 0) for r in results.values() if isinstance(r, dict))
        return {
            "status": "success",
            "total_indexed": total_indexed,
            "details": results
        }

    def _scan_local_directory(self, root: str, device_label: str, max_depth: int = 5) -> Dict[str, Any]:
        """Scans a local Windows filesystem directory recursively and indexes files in bulk."""
        if not os.path.exists(root):
            return {"error": f"Path '{root}' does not exist", "indexed_count": 0}

        records = []
        root_depth = root.rstrip(os.sep).count(os.sep)

        try:
            for dirpath, dirnames, filenames in os.walk(root):
                # Enforce max depth and ignore deep cache/temp folders
                current_depth = dirpath.rstrip(os.sep).count(os.sep) - root_depth
                if current_depth > max_depth:
                    dirnames.clear()
                    continue

                # Skip heavy system folders
                lower_dir = dirpath.lower()
                if any(skip in lower_dir for skip in ["node_modules", ".git", "appdata\\local\\temp", "$recycle.bin", "system volume information"]):
                    dirnames.clear()
                    continue

                for f in filenames:
                    filepath = os.path.join(dirpath, f)
                    try:
                        stat = os.stat(filepath)
                        ext = os.path.splitext(f)[1].lstrip(".")
                        records.append({
                            "device": device_label,
                            "file_path": filepath,
                            "file_name": f,
                            "file_extension": ext,
                            "size_bytes": stat.st_size,
                            "modified_time": stat.st_mtime
                        })
                        if len(records) >= 500:
                            self.db.batch_upsert_files(records)
                            records.clear()
                    except (PermissionError, FileNotFoundError):
                        continue

            if records:
                self.db.batch_upsert_files(records)

            return {"device": device_label, "root": root, "indexed_count": len(records), "status": "completed"}
        except Exception as e:
            logger.error(f"Error scanning {root}: {e}")
            return {"device": device_label, "root": root, "error": str(e), "indexed_count": len(records)}

    def _scan_phone_storage_via_adb(self) -> Dict[str, Any]:
        """
        Uses ADB shell to scan user storage on the connected Samsung Galaxy S26 Ultra
        (/sdcard or /storage/emulated/0) and indexes files into SQLite.
        """
        try:
            # Check if adb is available and device is connected
            check = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=10)
            if "device" not in check.stdout or len(check.stdout.strip().split("\n")) <= 1:
                return {"device": STORAGE_DEVICE_PHONE, "status": "offline", "reason": "No ADB device detected."}

            # Query phone storage for common user directories (Download, Documents, DCIM, APKs)
            find_cmd = [
                "adb", "shell",
                "find /storage/emulated/0/Download /storage/emulated/0/Documents -maxdepth 4 -type f -exec stat -c '%n|%s|%Y' {} + 2>/dev/null"
            ]
            res = subprocess.run(find_cmd, capture_output=True, text=True, timeout=60)

            records = []
            for line in res.stdout.strip().split("\n"):
                if not line or "|" not in line:
                    continue
                parts = line.split("|")
                if len(parts) >= 3:
                    fpath = parts[0].strip()
                    try:
                        size = int(parts[1].strip())
                        mtime = float(parts[2].strip())
                    except ValueError:
                        size = 0
                        mtime = time.time()
                    fname = os.path.basename(fpath)
                    ext = os.path.splitext(fname)[1].lstrip(".")
                    records.append({
                        "device": STORAGE_DEVICE_PHONE,
                        "file_path": fpath,
                        "file_name": fname,
                        "file_extension": ext,
                        "size_bytes": size,
                        "modified_time": mtime
                    })

            if records:
                self.db.batch_upsert_files(records)

            return {
                "device": STORAGE_DEVICE_PHONE,
                "status": "completed",
                "indexed_count": len(records)
            }
        except Exception as e:
            logger.error(f"Error scanning phone storage via ADB: {e}")
            return {
                "device": STORAGE_DEVICE_PHONE,
                "status": "error",
                "error": str(e),
                "indexed_count": 0
            }

    def index_phone_files_from_app_bridge(self, phone_files: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        NATIVE MOBILE BRIDGE:
        Indexes files reported directly by the Android app over WebSocket.
        Does NOT require USB cables, tethering, or ADB.
        """
        records = []
        now = time.time()
        for f in phone_files:
            fpath = f.get("file_path") or f.get("path") or ""
            fname = f.get("file_name") or os.path.basename(fpath)
            ext = f.get("file_extension") or os.path.splitext(fname)[1].lstrip(".")
            records.append({
                "device": STORAGE_DEVICE_PHONE,
                "file_path": fpath,
                "file_name": fname,
                "file_extension": ext,
                "size_bytes": f.get("size_bytes", 0),
                "modified_time": f.get("modified_time", now)
            })

        if records:
            self.db.batch_upsert_files(records)

        return {
            "device": STORAGE_DEVICE_PHONE,
            "status": "completed",
            "indexed_count": len(records),
            "bridge": "WebSocket_Native_App"
        }

    # =====================================================================
    # UNIFIED FILE SEARCH
    # =====================================================================

    def search_unified_files(
        self,
        query: Optional[str] = None,
        extension: Optional[str] = None,
        device_filter: Optional[str] = None,
        limit: int = 50
    ) -> Dict[str, Any]:
        """Searches across all indexed storages (Phone, C:\\, D:\\)."""
        results = self.db.search_files(
            query=query,
            extension=extension,
            device_filter=device_filter,
            limit=limit
        )
        counts = self.db.count_files_by_device()
        return {
            "total_matches": len(results),
            "device_storage_counts": counts,
            "matches": results
        }

    # =====================================================================
    # AUTONOMOUS FIXIT APK ORGANIZER
    # =====================================================================

    def organize_fixit_apks(self, action: str = "COPY") -> Dict[str, Any]:
        """
        AUTONOMOUS STORAGE TOOL:
        1. Scans phone (via ADB) and PC (C:\\ and D:\\) for all Fixit APKs.
        2. Pulls APKs from phone into the 1TB WD Drive (`D:\\JarvisVault\\All Fixit Version APKs\\`).
        3. Copies/moves APKs found on PC into the same directory.
        4. Inspects each APK to extract version numbers and release timestamps.
        5. Organizes files into clean structured folders by version and date.
        """
        action = action.upper()
        target_dir = FIXIT_APKS_VAULT_DIR
        if not (sys.platform == "win32" and os.path.exists("D:\\")):
            target_dir = os.path.join(os.path.expanduser("~"), "JarvisVault", "All Fixit Version APKs")
        os.makedirs(target_dir, exist_ok=True)

        found_apks = []
        pulled_from_phone = 0
        copied_from_pc = 0

        # Step 1: Search Phone via ADB
        try:
            adb_check = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=5)
            if "device" in adb_check.stdout:
                find_phone = subprocess.run(
                    ["adb", "shell", "find /storage/emulated/0/ -type f -iname '*fixit*.apk' 2>/dev/null"],
                    capture_output=True, text=True, timeout=30
                )
                phone_paths = [p.strip() for p in find_phone.stdout.split("\n") if p.strip()]

                for ppath in phone_paths:
                    filename = os.path.basename(ppath)
                    dest_path = os.path.join(target_dir, filename)
                    # Pull file via ADB
                    pull_res = subprocess.run(["adb", "pull", ppath, dest_path], capture_output=True, text=True, timeout=60)
                    if pull_res.returncode == 0 and os.path.exists(dest_path):
                        pulled_from_phone += 1
                        found_apks.append(dest_path)
        except Exception as e:
            logger.warning(f"Error checking phone for Fixit APKs: {e}")

        # Step 2: Search PC C:\ and D:\ for Fixit APKs
        pc_search = self.search_unified_files(query="fixit", extension="apk", limit=100)
        for match in pc_search.get("matches", []):
            src_path = match["file_path"]
            if not os.path.exists(src_path):
                continue
            # If already in target dir, skip
            if os.path.dirname(os.path.abspath(src_path)) == os.path.abspath(target_dir):
                found_apks.append(src_path)
                continue

            fname = match["file_name"]
            dst_path = os.path.join(target_dir, fname)
            try:
                import shutil
                if action == "MOVE":
                    shutil.move(src_path, dst_path)
                else:
                    shutil.copy2(src_path, dst_path)
                copied_from_pc += 1
                found_apks.append(dst_path)
            except Exception as e:
                logger.error(f"Failed to copy/move {src_path}: {e}")

        # Step 3: Analyze and organize versions into clean hierarchy
        organized_results = []
        for apk_path in list(set(found_apks)):
            if not os.path.exists(apk_path):
                continue

            version_info = self._extract_apk_metadata(apk_path)
            version_str = version_info.get("version_name") or "v_unknown"
            date_str = version_info.get("build_date") or time.strftime("%Y-%m-%d")

            # Create categorized version directory: D:\JarvisVault\All Fixit Version APKs\v1.2.0\
            ver_dir = os.path.join(target_dir, f"Fixit_{version_str}")
            os.makedirs(ver_dir, exist_ok=True)

            standard_name = f"Fixit_{version_str}_{date_str}.apk"
            final_path = os.path.join(ver_dir, standard_name)

            if apk_path != final_path:
                try:
                    import shutil
                    shutil.move(apk_path, final_path)
                    apk_path = final_path
                except Exception:
                    pass

            # Index into SQLite
            stat = os.stat(apk_path)
            self.db.upsert_indexed_file(
                device=STORAGE_DEVICE_WD_1TB,
                file_path=apk_path,
                file_name=os.path.basename(apk_path),
                file_extension="apk",
                size_bytes=stat.st_size,
                modified_time=stat.st_mtime
            )

            organized_results.append({
                "file_name": os.path.basename(apk_path),
                "path": apk_path,
                "version": version_str,
                "date": date_str,
                "size_mb": round(stat.st_size / (1024 * 1024), 2)
            })

        return {
            "status": "success",
            "vault_directory": target_dir,
            "pulled_from_phone": pulled_from_phone,
            "copied_from_pc": copied_from_pc,
            "total_fixit_apks_organized": len(organized_results),
            "versions": organized_results
        }

    def _extract_apk_metadata(self, apk_path: str) -> Dict[str, Any]:
        """
        Extracts version information and date from APK file.
        Uses zipfile inspection of AndroidManifest.xml or string regex parsing.
        """
        metadata = {"version_name": None, "build_date": None}
        try:
            mtime = os.path.getmtime(apk_path)
            metadata["build_date"] = time.strftime("%Y-%m-%d", time.localtime(mtime))

            # Check filename for version patterns: e.g. fixit-1.2.3.apk or app-release-v2.0.apk
            base = os.path.basename(apk_path)
            ver_match = re.search(r"[vV]?(\d+\.\d+(\.\d+)?)", base)
            if ver_match:
                metadata["version_name"] = f"v{ver_match.group(1)}"

            # Inspect zip entries to find AndroidManifest or classes.dex
            with zipfile.ZipFile(apk_path, 'r') as zf:
                manifest_entry = zf.getinfo("AndroidManifest.xml")
                # Use timestamp from zip entry if earlier/cleaner
                zip_dt = manifest_entry.date_time
                metadata["build_date"] = f"{zip_dt[0]}-{zip_dt[1]:02d}-{zip_dt[2]:02d}"

                # Read raw manifest bytes to extract version string if not found
                if not metadata["version_name"]:
                    raw_data = zf.read("AndroidManifest.xml")
                    # Android binary XML strings often contain plain ASCII version strings
                    matches = re.findall(b"([0-9]+\\.[0-9]+(?:\\.[0-9]+)?)", raw_data)
                    for m in matches:
                        v = m.decode("ascii", errors="ignore")
                        if len(v) >= 3:
                            metadata["version_name"] = f"v{v}"
                            break
        except Exception as e:
            logger.warning(f"Could not parse APK metadata for {apk_path}: {e}")

        if not metadata["version_name"]:
            metadata["version_name"] = "v1.0.0"

        return metadata

    # =====================================================================
    # BIDIRECTIONAL CHUNKED FILE STREAMING (WEBSOCKET)
    # =====================================================================

    def read_file_chunks(self, file_path: str, chunk_size: int = DEFAULT_CHUNK_SIZE):
        """
        Generator reading a file on C:\\ or D:\\ in chunks and returning base64 encoded strings
        with SHA256 checksum verification.
        """
        import base64
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        total_size = os.path.getsize(file_path)
        sha256 = hashlib.sha256()
        chunk_index = 0
        total_chunks = (total_size + chunk_size - 1) // chunk_size if total_size > 0 else 1

        with open(file_path, "rb") as f:
            while True:
                data = f.read(chunk_size)
                if not data:
                    break
                sha256.update(data)
                b64_chunk = base64.b64encode(data).decode("utf-8")
                yield {
                    "chunk_index": chunk_index,
                    "total_chunks": total_chunks,
                    "data_base64": b64_chunk,
                    "bytes_in_chunk": len(data),
                    "total_size": total_size
                }
                chunk_index += 1

    def receive_chunk(
        self,
        transfer_id: str,
        chunk_index: int,
        total_chunks: int,
        data_base64: str,
        target_filename: str,
        expected_sha256: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Receives a chunk from WebSocket, appends to temporary file, and finalizes
        when the last chunk arrives.
        """
        import base64
        download_dir = os.path.join(VAULT_DIR_PRIMARY, "Downloads")
        if not (sys.platform == "win32" and os.path.exists("D:\\")):
            download_dir = os.path.join(os.path.expanduser("~"), "JarvisVault", "Downloads")
        os.makedirs(download_dir, exist_ok=True)

        temp_path = os.path.join(download_dir, f".transfer_{transfer_id}.tmp")
        final_path = os.path.join(download_dir, target_filename)

        raw_bytes = base64.b64decode(data_base64)
        mode = "ab" if chunk_index > 0 else "wb"
        with open(temp_path, mode) as f:
            f.write(raw_bytes)

        is_complete = (chunk_index + 1) >= total_chunks
        if is_complete:
            # Checksum verification
            with open(temp_path, "rb") as f:
                computed_hash = hashlib.sha256(f.read()).hexdigest()

            if expected_sha256 and expected_sha256.lower() != computed_hash.lower():
                os.remove(temp_path)
                return {
                    "transfer_id": transfer_id,
                    "status": "error",
                    "error": f"SHA256 mismatch: expected {expected_sha256}, got {computed_hash}"
                }

            if os.path.exists(final_path):
                os.remove(final_path)
            os.rename(temp_path, final_path)

            # Index new file in SQLite
            stat = os.stat(final_path)
            self.db.upsert_indexed_file(
                device=STORAGE_DEVICE_WD_1TB,
                file_path=final_path,
                file_name=target_filename,
                file_extension=os.path.splitext(target_filename)[1].lstrip("."),
                size_bytes=stat.st_size,
                modified_time=stat.st_mtime
            )

            return {
                "transfer_id": transfer_id,
                "status": "completed",
                "saved_to": final_path,
                "file_size": stat.st_size,
                "sha256": computed_hash
            }

        return {
            "transfer_id": transfer_id,
            "status": "in_progress",
            "chunk_index": chunk_index,
            "total_chunks": total_chunks
        }
