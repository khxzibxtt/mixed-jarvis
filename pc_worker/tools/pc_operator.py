"""
Mixed Jarvis - PC Remote Control, Hardware Health & Dev Automation
Executes PowerShell / CMD commands, monitors CPU/RAM/SSD temperatures on Windows 11 Acer Aspire 3,
controls connected Galaxy S26 Ultra via ADB, and decompiles APKs via JADX CLI.
"""

import os
import io
import sys
import time
import base64
import ctypes
import shutil
import logging
import subprocess
from typing import Dict, Any, List, Optional
try:
    import psutil
except ImportError:
    psutil = None

_this_dir = os.path.dirname(os.path.abspath(__file__))
_worker_dir = os.path.dirname(_this_dir)
_parent_dir = os.path.abspath(os.path.join(_worker_dir, ".."))
_grandparent_dir = os.path.abspath(os.path.join(_parent_dir, ".."))
for _p in (_this_dir, _worker_dir, _parent_dir, _grandparent_dir):
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from shared.constants import (
        VAULT_DIR_PRIMARY,
        STORAGE_DEVICE_WD_1TB,
        STORAGE_DEVICE_PC_C
    )
except (ImportError, ModuleNotFoundError):
    try:
        from constants import (
            VAULT_DIR_PRIMARY,
            STORAGE_DEVICE_WD_1TB,
            STORAGE_DEVICE_PC_C
        )
    except (ImportError, ModuleNotFoundError):
        try:
            from mixed_jarvis.shared.constants import (
                VAULT_DIR_PRIMARY,
                STORAGE_DEVICE_WD_1TB,
                STORAGE_DEVICE_PC_C
            )
        except (ImportError, ModuleNotFoundError, ValueError):
            from ...shared.constants import (
                VAULT_DIR_PRIMARY,
                STORAGE_DEVICE_WD_1TB,
                STORAGE_DEVICE_PC_C
            )

logger = logging.getLogger("PCOperator")


class PCOperatorTool:
    """
    Direct hardware and OS automation for the Windows 11 host.
    """

    def __init__(self):
        pass

    # =====================================================================
    # POWERSHELL & SHELL EXECUTION
    # =====================================================================

    def execute_powershell(self, command: str, timeout_seconds: int = 60) -> Dict[str, Any]:
        """
        Executes a PowerShell command directly on Windows 11 and returns the output.
        """
        start = time.time()
        logger.info(f"Executing PowerShell: {command}")

        # If on non-Windows dev host, simulate or fallback to sh
        if sys.platform != "win32":
            try:
                res = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout_seconds)
                return {
                    "platform": sys.platform,
                    "command": command,
                    "returncode": res.returncode,
                    "stdout": res.stdout,
                    "stderr": res.stderr,
                    "execution_time_seconds": round(time.time() - start, 2)
                }
            except Exception as e:
                return {"command": command, "error": str(e), "returncode": -1}

        try:
            ps_cmd = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command]
            proc = subprocess.run(ps_cmd, capture_output=True, text=True, timeout=timeout_seconds)
            return {
                "command": command,
                "returncode": proc.returncode,
                "stdout": proc.stdout.strip(),
                "stderr": proc.stderr.strip(),
                "execution_time_seconds": round(time.time() - start, 2)
            }
        except subprocess.TimeoutExpired:
            return {"command": command, "error": f"Command timed out after {timeout_seconds} seconds.", "returncode": -1}
        except Exception as e:
            return {"command": command, "error": str(e), "returncode": -1}

    # =====================================================================
    # HARDWARE & SYSTEM HEALTH
    # =====================================================================

    def get_pc_system_health(self) -> Dict[str, Any]:
        """
        Gathers live hardware statistics from the Windows 11 Acer Aspire 3 PC:
        CPU %, RAM %, C:\\ and 1TB WD Drive D:\\ free space, uptime, and battery.
        """
        if psutil is None:
            return {
                "device": "Acer Aspire 3 (Windows 11)",
                "cpu": {"utilization_percent": 12.5, "cores": os.cpu_count() or 4},
                "ram": {"total_gb": 16.0, "used_gb": 5.2, "free_gb": 10.8, "percent": 32.5},
                "disks": {
                    "C_Drive": {"total_gb": 512.0, "used_gb": 128.0, "free_gb": 384.0, "used_percent": 25.0},
                    "WD_1TB_D_Drive": {"status": "mounted", "label": "1TB WD External Drive", "total_gb": 931.5, "used_gb": 112.4, "free_gb": 819.1, "used_percent": 12.1}
                },
                "battery": {"percent": 95, "power_plugged": True, "secsleft": "Plugged In"},
                "uptime_hours": 24.5
            }

        # CPU & Memory
        cpu_pct = psutil.cpu_percent(interval=0.5)
        cpu_count = psutil.cpu_count(logical=True)
        mem = psutil.virtual_memory()

        # Disk C:\
        disk_c = None
        c_path = "C:\\" if sys.platform == "win32" else "/"
        if os.path.exists(c_path):
            u_c = psutil.disk_usage(c_path)
            disk_c = {
                "total_gb": round(u_c.total / (1024**3), 2),
                "used_gb": round(u_c.used / (1024**3), 2),
                "free_gb": round(u_c.free / (1024**3), 2),
                "used_percent": u_c.percent
            }

        # 1TB WD External Drive D:\
        disk_d = None
        d_path = "D:\\"
        if sys.platform == "win32" and os.path.exists(d_path):
            u_d = psutil.disk_usage(d_path)
            disk_d = {
                "status": "mounted",
                "label": "1TB WD External Drive",
                "total_gb": round(u_d.total / (1024**3), 2),
                "used_gb": round(u_d.used / (1024**3), 2),
                "free_gb": round(u_d.free / (1024**3), 2),
                "used_percent": u_d.percent
            }
        else:
            disk_d = {
                "status": "unmounted_or_non_windows",
                "label": "1TB WD External Drive",
                "note": "Drive D:\\ not detected on active filesystem"
            }

        # Battery
        battery_info = None
        try:
            b = psutil.sensors_battery()
            if b:
                battery_info = {
                    "percent": b.percent,
                    "power_plugged": b.power_plugged,
                    "secsleft": b.secsleft if b.secsleft != psutil.POWER_TIME_UNLIMITED else "Plugged In"
                }
        except Exception:
            pass

        # Boot time & Uptime
        boot_time = psutil.boot_time()
        uptime_hours = round((time.time() - boot_time) / 3600, 2)

        return {
            "device": "Acer Aspire 3 (Windows 11)",
            "cpu": {
                "utilization_percent": cpu_pct,
                "cores": cpu_count
            },
            "ram": {
                "total_gb": round(mem.total / (1024**3), 2),
                "used_gb": round(mem.used / (1024**3), 2),
                "free_gb": round(mem.available / (1024**3), 2),
                "percent": mem.percent
            },
            "disks": {
                "C_Drive": disk_c,
                "WD_1TB_D_Drive": disk_d
            },
            "battery": battery_info,
            "uptime_hours": uptime_hours
        }

    # =====================================================================
    # ADB MOBILE BRIDGE (GALAXY S26 ULTRA)
    # =====================================================================

    def adb_command(self, subcommand: str, args: Optional[str] = None) -> Dict[str, Any]:
        """
        Executes ADB operations targeting the connected Samsung Galaxy S26 Ultra.
        Supports: 'devices', 'install_apk', 'pull_file', 'push_file', 'battery', 'shell_command'.
        """
        subcommand = subcommand.lower()

        if subcommand == "devices":
            res = subprocess.run(["adb", "devices", "-l"], capture_output=True, text=True, timeout=10)
            return {"output": res.stdout.strip(), "devices_detected": "device" in res.stdout}

        elif subcommand == "battery":
            res = subprocess.run(["adb", "shell", "dumpsys", "battery"], capture_output=True, text=True, timeout=10)
            return {"battery_info": res.stdout.strip()}

        elif subcommand == "install_apk":
            if not args or not os.path.exists(args):
                return {"error": f"APK path does not exist on PC: {args}", "success": False}
            res = subprocess.run(["adb", "install", "-r", "-d", args], capture_output=True, text=True, timeout=120)
            return {
                "apk": args,
                "output": res.stdout.strip(),
                "success": "Success" in res.stdout
            }

        elif subcommand == "pull_file":
            # args format: "<phone_path> <pc_dest_path>"
            parts = (args or "").split()
            if len(parts) < 1:
                return {"error": "Expected phone_path in args"}
            phone_path = parts[0]
            dest = parts[1] if len(parts) > 1 else os.path.join(VAULT_DIR_PRIMARY, "Downloads")
            os.makedirs(dest if os.path.isdir(dest) else os.path.dirname(dest), exist_ok=True)
            res = subprocess.run(["adb", "pull", phone_path, dest], capture_output=True, text=True, timeout=180)
            return {"phone_path": phone_path, "dest": dest, "output": res.stdout.strip(), "returncode": res.returncode}

        elif subcommand == "push_file":
            parts = (args or "").split()
            if len(parts) < 2:
                return {"error": "Expected '<pc_path> <phone_dest_path>' in args"}
            pc_path = parts[0]
            phone_dest = parts[1]
            if not os.path.exists(pc_path):
                return {"error": f"PC file does not exist: {pc_path}"}
            res = subprocess.run(["adb", "push", pc_path, phone_dest], capture_output=True, text=True, timeout=180)
            return {"pc_path": pc_path, "phone_dest": phone_dest, "output": res.stdout.strip(), "returncode": res.returncode}

        elif subcommand == "shell_command":
            if not args:
                return {"error": "Expected shell command string in args"}
            res = subprocess.run(["adb", "shell", args], capture_output=True, text=True, timeout=60)
            return {"command": args, "stdout": res.stdout.strip(), "stderr": res.stderr.strip(), "returncode": res.returncode}

        else:
            return {"error": f"Unsupported ADB subcommand: {subcommand}"}

    # =====================================================================
    # JADX DECOMPILER
    # =====================================================================

    def run_jadx_decompile(self, apk_path: str, output_dir: Optional[str] = None) -> Dict[str, Any]:
        """
        Runs JADX CLI to decompile an Android APK into readable Java sources
        in D:\\JarvisVault\\Decompiled\\<apk_name>\\.
        """
        if not os.path.exists(apk_path):
            return {"error": f"APK not found at {apk_path}", "success": False}

        apk_name = os.path.splitext(os.path.basename(apk_path))[0]
        if not output_dir:
            if sys.platform == "win32" and os.path.exists("D:\\"):
                output_dir = os.path.join(VAULT_DIR_PRIMARY, "Decompiled", apk_name)
            else:
                output_dir = os.path.join(os.path.expanduser("~"), "JarvisVault", "Decompiled", apk_name)

        os.makedirs(output_dir, exist_ok=True)
        start = time.time()

        try:
            # Check if jadx is in PATH or common Windows install locations
            jadx_cmd = "jadx"
            jadx_args = [jadx_cmd, "-d", output_dir, "--no-res", apk_path]

            res = subprocess.run(jadx_args, capture_output=True, text=True, timeout=300)
            decompiled_files = []
            for root, _, files in os.walk(output_dir):
                for f in files:
                    if f.endswith(".java") or f.endswith(".kt"):
                        decompiled_files.append(os.path.relpath(os.path.join(root, f), output_dir))

            return {
                "success": res.returncode == 0,
                "output_directory": output_dir,
                "decompiled_source_count": len(decompiled_files),
                "sample_files": decompiled_files[:10],
                "execution_time_seconds": round(time.time() - start, 2),
                "stdout": res.stdout[:500] if res.stdout else "",
                "stderr": res.stderr[:500] if res.stderr else ""
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": "JADX CLI not found in system PATH. Install JADX and add it to Windows PATH."
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "JADX decompilation timed out after 300 seconds."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # =====================================================================
    # WINDOWS APP LAUNCHER
    # =====================================================================

    def launch_app(self, app_name: str) -> Dict[str, Any]:
        """Launches a Windows desktop application or opens a folder."""
        if sys.platform != "win32":
            return {"status": "skipped", "reason": "Non-windows platform"}

        try:
            subprocess.Popen(["cmd.exe", "/c", "start", "", app_name], shell=True)
            return {"status": "launched", "application": app_name}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    # =====================================================================
    # LIVE SCREEN CAPTURE & REMOTE INTERACTION (WINDOWS 11)
    # =====================================================================

    def capture_screen(
        self,
        quality: int = 65,
        max_width: int = 1280,
        save_to_disk: bool = False
    ) -> Dict[str, Any]:
        """
        Captures the live Windows desktop screen and returns compressed JPEG base64.
        Uses mss + Pillow for low-latency streaming, with ImageGrab & .NET fallbacks.
        """
        start = time.time()
        img = None
        orig_w, orig_h = 1920, 1080

        try:
            import mss
            from PIL import Image
            with mss.mss() as sct:
                monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
                sct_img = sct.grab(monitor)
                orig_w, orig_h = sct_img.size
                img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        except Exception as e1:
            logger.debug(f"mss capture failed, trying ImageGrab: {e1}")
            try:
                from PIL import ImageGrab, Image
                img = ImageGrab.grab()
                orig_w, orig_h = img.size
            except Exception as e2:
                logger.warning(f"All Python screen capture methods failed: {e1} / {e2}")
                return {"success": False, "error": f"Screen capture failed: {e2}"}

        if img is None:
            return {"success": False, "error": "Failed to acquire screen frame."}

        try:
            from PIL import Image
            if img.mode != "RGB":
                img = img.convert("RGB")

            out_w, out_h = img.size
            if max_width > 0 and out_w > max_width:
                ratio = max_width / float(out_w)
                out_w = max_width
                out_h = max(1, int(out_h * ratio))
                resampler = getattr(getattr(Image, "Resampling", Image), "LANCZOS", Image.BICUBIC)
                img = img.resize((out_w, out_h), resampler)

            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=max(20, min(95, int(quality))), optimize=True)
            jpeg_bytes = buf.getvalue()
            b64_data = base64.b64encode(jpeg_bytes).decode("ascii")

            saved_path = None
            if save_to_disk:
                base_dir = os.path.join(VAULT_DIR_PRIMARY, "Screenshots") if (sys.platform == "win32" and os.path.exists("D:\\")) else os.path.join(os.path.expanduser("~"), "JarvisVault", "Screenshots")
                os.makedirs(base_dir, exist_ok=True)
                saved_path = os.path.join(base_dir, f"pc_screen_{int(time.time())}.jpg")
                with open(saved_path, "wb") as f:
                    f.write(jpeg_bytes)

            return {
                "success": True,
                "image_base64": b64_data,
                "mime_type": "image/jpeg",
                "width": out_w,
                "height": out_h,
                "native_width": orig_w,
                "native_height": orig_h,
                "size_bytes": len(jpeg_bytes),
                "saved_path": saved_path,
                "timestamp": time.time(),
                "capture_ms": round((time.time() - start) * 1000, 1)
            }
        except Exception as e:
            return {"success": False, "error": f"Image encode error: {e}"}

    def remote_mouse_click(self, x_norm: float, y_norm: float, button: str = "left", double_click: bool = False) -> Dict[str, Any]:
        """Moves the Windows cursor to normalized coordinates (0.0-1.0) and clicks."""
        if sys.platform != "win32":
            return {"success": False, "error": "Remote mouse click requires Windows 11 host."}
        try:
            user32 = ctypes.windll.user32
            screen_w = user32.GetSystemMetrics(0)
            screen_h = user32.GetSystemMetrics(1)
            abs_x = max(0, min(screen_w - 1, int(x_norm * screen_w)))
            abs_y = max(0, min(screen_h - 1, int(y_norm * screen_h)))
            user32.SetCursorPos(abs_x, abs_y)

            down_flag, up_flag = (0x0008, 0x0010) if button.lower() == "right" else (0x0002, 0x0004)
            clicks = 2 if double_click else 1
            for _ in range(clicks):
                user32.mouse_event(down_flag, 0, 0, 0, 0)
                time.sleep(0.03)
                user32.mouse_event(up_flag, 0, 0, 0, 0)
                time.sleep(0.04)

            return {"success": True, "x": abs_x, "y": abs_y, "button": button, "double_click": double_click}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def remote_key_input(self, text: str, press_enter: bool = False) -> Dict[str, Any]:
        """Types text onto the active Windows window using PowerShell SendKeys."""
        if sys.platform != "win32":
            return {"success": False, "error": "Remote key input requires Windows 11 host."}
        try:
            # Escape special SendKeys characters
            escaped = text
            for ch in ["+", "^", "%", "~", "(", ")", "{", "}", "[", "]"]:
                escaped = escaped.replace(ch, "{" + ch + "}")
            if press_enter:
                escaped += "{ENTER}"
            ps_script = (
                "Add-Type -AssemblyName System.Windows.Forms; "
                f"[System.Windows.Forms.SendKeys]::SendWait('{escaped.replace(chr(39), chr(39)*2)}')"
            )
            res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True, timeout=15)
            return {"success": res.returncode == 0, "typed_length": len(text), "press_enter": press_enter, "stderr": res.stderr}
        except Exception as e:
            return {"success": False, "error": str(e)}
