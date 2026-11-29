"""
Mixed Jarvis - PC Unified Database & Memory Vault
Strict Rule: NO external cloud databases. All state, conversations,
unified file indexes, tasks, and memory live in SQLite on the 1TB WD Drive:
D:\\JarvisVault\\jarvis_memory.db
with automated live backups to C:\\JarvisBackup\\.
"""

import os
import sys
import time
import shutil
import sqlite3
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

_this_dir = os.path.dirname(os.path.abspath(__file__))
_parent_dir = os.path.abspath(os.path.join(_this_dir, ".."))
_grandparent_dir = os.path.abspath(os.path.join(_parent_dir, ".."))
for _p in (_this_dir, _parent_dir, _grandparent_dir):
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from shared.constants import (
        VAULT_DIR_PRIMARY,
        VAULT_DIR_BACKUP,
        DB_FILE_PRIMARY,
        DB_FILE_BACKUP
    )
except (ImportError, ModuleNotFoundError):
    try:
        from constants import (
            VAULT_DIR_PRIMARY,
            VAULT_DIR_BACKUP,
            DB_FILE_PRIMARY,
            DB_FILE_BACKUP
        )
    except (ImportError, ModuleNotFoundError):
        try:
            from mixed_jarvis.shared.constants import (
                VAULT_DIR_PRIMARY,
                VAULT_DIR_BACKUP,
                DB_FILE_PRIMARY,
                DB_FILE_BACKUP
            )
        except (ImportError, ModuleNotFoundError, ValueError):
            from ..shared.constants import (
                VAULT_DIR_PRIMARY,
                VAULT_DIR_BACKUP,
                DB_FILE_PRIMARY,
                DB_FILE_BACKUP
            )

logger = logging.getLogger("JarvisDatabase")


class DatabaseManager:
    """
    Manages the local SQLite database residing on the 1TB WD Drive (D:\\JarvisVault\\jarvis_memory.db).
    Includes automatic fallback for testing environments and periodic SQLite backup to C:\\JarvisBackup\\.
    """

    def __init__(self, primary_db_path: Optional[str] = None, backup_dir: Optional[str] = None):
        # Determine paths with safe cross-platform fallback
        if primary_db_path:
            self.db_path = primary_db_path
            self.backup_dir = backup_dir or os.path.dirname(primary_db_path)
        else:
            # Check if D:\ is accessible (Windows with WD 1TB attached)
            if sys.platform == "win32" and os.path.exists("D:\\"):
                self.db_path = DB_FILE_PRIMARY
                self.backup_dir = VAULT_DIR_BACKUP
            else:
                # Local fallback when D:\ is not mounted or during development/testing
                home_dir = os.path.expanduser("~")
                local_vault = os.path.join(home_dir, "JarvisVault")
                os.makedirs(local_vault, exist_ok=True)
                self.db_path = os.path.join(local_vault, "jarvis_memory.db")
                self.backup_dir = os.path.join(home_dir, "JarvisBackup")

        self._ensure_directories()
        self._init_schema()
        logger.info(f"DatabaseManager initialized. Active DB: {self.db_path}, Backup Dir: {self.backup_dir}")

    def _ensure_directories(self):
        """Ensures storage directories on D:\\ and C:\\ exist."""
        try:
            db_dir = os.path.dirname(self.db_path)
            if db_dir and not os.path.exists(db_dir):
                os.makedirs(db_dir, exist_ok=True)
            if not os.path.exists(self.backup_dir):
                os.makedirs(self.backup_dir, exist_ok=True)
        except Exception as e:
            logger.warning(f"Failed to create directories on primary target: {e}. Falling back to cwd.")
            self.db_path = os.path.abspath("jarvis_memory.db")
            self.backup_dir = os.path.abspath("backup")
            os.makedirs(self.backup_dir, exist_ok=True)

    def get_connection(self) -> sqlite3.Connection:
        """Returns a connection configured with WAL mode and foreign keys enabled."""
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_schema(self):
        """Initializes tables for unified memory, conversations, tasks, and unified file indexes."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 1. Long-term Memories & Learned Rules
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                content TEXT NOT NULL,
                category TEXT DEFAULT 'general',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """)

            # 2. Conversation & Audit Logs
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                device TEXT NOT NULL,
                model TEXT,
                timestamp REAL NOT NULL
            );
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_session ON conversations(session_id);")

            # 3. Tasks & Tool Execution History
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id TEXT UNIQUE NOT NULL,
                session_id TEXT,
                prompt TEXT NOT NULL,
                status TEXT NOT NULL,
                result TEXT,
                error TEXT,
                created_at REAL NOT NULL,
                completed_at REAL
            );
            """)

            # 4. Unified File Index (Phone ADB + PC C:\ + WD 1TB D:\)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS file_index (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_name TEXT NOT NULL,
                file_extension TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                modified_time REAL,
                indexed_at REAL NOT NULL,
                UNIQUE(device, file_path)
            );
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_file_name ON file_index(file_name);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_file_ext ON file_index(file_extension);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_device ON file_index(device);")

            # 5. Published Research Pages
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS published_pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                render_url TEXT NOT NULL,
                github_url TEXT,
                html_path TEXT,
                created_at REAL NOT NULL
            );
            """)

            conn.commit()

    # =====================================================================
    # MEMORY & CONVERSATIONS
    # =====================================================================

    def set_memory(self, key: str, content: str, category: str = "general") -> bool:
        """Stores or updates persistent knowledge in SQLite."""
        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO memories (key, content, category, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(key) DO UPDATE SET
                    content = excluded.content,
                    category = excluded.category,
                    updated_at = CURRENT_TIMESTAMP;
            """, (key, content, category))
            conn.commit()
            return True

    def get_memory(self, key: str) -> Optional[str]:
        """Retrieves a memory item by key."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT content FROM memories WHERE key = ?;", (key,))
            row = cursor.fetchone()
            return row["content"] if row else None

    def list_memories(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Lists memories optionally filtered by category."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if category:
                cursor.execute("SELECT key, content, category, updated_at FROM memories WHERE category = ? ORDER BY key ASC;", (category,))
            else:
                cursor.execute("SELECT key, content, category, updated_at FROM memories ORDER BY category ASC, key ASC;")
            return [dict(row) for row in cursor.fetchall()]

    def log_message(self, session_id: str, role: str, content: str, device: str, model: Optional[str] = None):
        """Appends a message to the conversation audit trail in SQLite."""
        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO conversations (session_id, role, content, device, model, timestamp)
                VALUES (?, ?, ?, ?, ?, ?);
            """, (session_id, role, content, device, model, time.time()))
            conn.commit()

    def get_session_history(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieves recent conversation messages for a session."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT role, content, device, model, timestamp
                FROM conversations
                WHERE session_id = ?
                ORDER BY timestamp ASC
                LIMIT ?;
            """, (session_id, limit))
            return [dict(row) for row in cursor.fetchall()]

    # =====================================================================
    # UNIFIED FILE INDEX OPERATIONS
    # =====================================================================

    def upsert_indexed_file(
        self,
        device: str,
        file_path: str,
        file_name: str,
        file_extension: str,
        size_bytes: int,
        modified_time: Optional[float] = None
    ) -> bool:
        """Indexes or updates a single file in the unified file catalog."""
        ext_clean = file_extension.lstrip(".").lower()
        now = time.time()
        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO file_index (device, file_path, file_name, file_extension, size_bytes, modified_time, indexed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(device, file_path) DO UPDATE SET
                    file_name = excluded.file_name,
                    file_extension = excluded.file_extension,
                    size_bytes = excluded.size_bytes,
                    modified_time = excluded.modified_time,
                    indexed_at = excluded.indexed_at;
            """, (device, file_path, file_name, ext_clean, size_bytes, modified_time or now, now))
            conn.commit()
            return True

    def batch_upsert_files(self, file_records: List[Dict[str, Any]]):
        """Batch inserts or updates file records for fast bulk indexing."""
        now = time.time()
        params = [
            (
                r["device"],
                r["file_path"],
                r["file_name"],
                r["file_extension"].lstrip(".").lower(),
                r["size_bytes"],
                r.get("modified_time") or now,
                now
            )
            for r in file_records
        ]
        with self.get_connection() as conn:
            conn.executemany("""
                INSERT INTO file_index (device, file_path, file_name, file_extension, size_bytes, modified_time, indexed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(device, file_path) DO UPDATE SET
                    file_name = excluded.file_name,
                    file_extension = excluded.file_extension,
                    size_bytes = excluded.size_bytes,
                    modified_time = excluded.modified_time,
                    indexed_at = excluded.indexed_at;
            """, params)
            conn.commit()

    def search_files(
        self,
        query: Optional[str] = None,
        extension: Optional[str] = None,
        device_filter: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Searches the unified file index across Phone, C:\\, and 1TB WD Drive D:\\.
        """
        conditions = []
        params = []

        if query:
            conditions.append("(file_name LIKE ? OR file_path LIKE ?)")
            params.extend([f"%{query}%", f"%{query}%"])

        if extension:
            conditions.append("file_extension = ?")
            params.append(extension.lstrip(".").lower())

        if device_filter and device_filter.upper() != "ALL":
            conditions.append("device = ?")
            params.append(device_filter.upper())

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        sql = f"""
            SELECT device, file_path, file_name, file_extension, size_bytes, modified_time, indexed_at
            FROM file_index
            {where_clause}
            ORDER BY modified_time DESC
            LIMIT ?;
        """
        params.append(limit)

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            return [dict(row) for row in cursor.fetchall()]

    def count_files_by_device(self) -> Dict[str, int]:
        """Returns counts of indexed files per storage location."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT device, COUNT(*) as count FROM file_index GROUP BY device;")
            return {row["device"]: row["count"] for row in cursor.fetchall()}

    # =====================================================================
    # PUBLISHED PAGES RECORD
    # =====================================================================

    def record_published_page(self, slug: str, title: str, render_url: str, github_url: Optional[str] = None, html_path: Optional[str] = None):
        """Records a published HTML page into SQLite."""
        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO published_pages (slug, title, render_url, github_url, html_path, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(slug) DO UPDATE SET
                    title = excluded.title,
                    render_url = excluded.render_url,
                    github_url = excluded.github_url,
                    html_path = excluded.html_path,
                    created_at = excluded.created_at;
            """, (slug, title, render_url, github_url, html_path, time.time()))
            conn.commit()

    # =====================================================================
    # AUTOMATIC SQLITE BACKUP TO C:\JarvisBackup\
    # =====================================================================

    def perform_backup(self) -> str:
        """
        Performs an online, zero-downtime backup of the active SQLite database
        to C:\\JarvisBackup\\jarvis_memory_backup_<timestamp>.db using SQLite's backup API.
        Also cleans up old backups, keeping the most recent 10.
        """
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"jarvis_memory_backup_{timestamp_str}.db"
        dest_path = os.path.join(self.backup_dir, backup_filename)

        # Standard latest backup pointer
        latest_path = os.path.join(self.backup_dir, "jarvis_memory_latest.db")

        try:
            # 1. Use SQLite's safe online backup API
            src_conn = self.get_connection()
            dst_conn = sqlite3.connect(dest_path)
            with dst_conn:
                src_conn.backup(dst_conn, pages=100)
            dst_conn.close()
            src_conn.close()

            # 2. Copy to latest pointer
            shutil.copy2(dest_path, latest_path)

            # 3. Rotate old backups (keep top 10)
            backups = sorted([
                os.path.join(self.backup_dir, f)
                for f in os.listdir(self.backup_dir)
                if f.startswith("jarvis_memory_backup_") and f.endswith(".db")
            ])
            if len(backups) > 10:
                for old in backups[:-10]:
                    try:
                        os.remove(old)
                    except Exception:
                        pass

            logger.info(f"SQLite backup successfully created at {dest_path}")
            return dest_path
        except Exception as e:
            logger.error(f"SQLite live backup failed: {e}", exc_info=True)
            raise e
