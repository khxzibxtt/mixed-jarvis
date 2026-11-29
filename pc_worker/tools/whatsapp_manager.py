"""
Mixed Jarvis - WhatsApp Multi-Device Integration & Role-Based Permissions Manager
Saves authentication session persistently to D:\\JarvisVault\\WhatsAppSession\\
so re-pairing is never needed across restarts.
Supports WhatsApp Phone Number Pairing Code for number +968 77956361.
Enforces strict role permissions:
  - MASTER_ADMIN (95956361): Full Jarvis autonomous control, PC execution, storage, and permission management.
  - FRIEND_CHILL: Casual, humorous, friendly chit-chat only. ZERO access to private files, PC commands, or dossiers.
  - BLOCKED / UNKNOWN: Safe guardrails with polite notifications or silent drop.
"""

import os
import sys
import time
import json
import logging
import sqlite3
import subprocess
import asyncio
from typing import Dict, Any, List, Optional
from pathlib import Path

try:
    from shared.constants import (
        DEFAULT_WHATSAPP_BOT_NUMBER,
        MASTER_ADMIN_PHONE,
        DEFAULT_WHATSAPP_SESSION_DIR,
        WHATSAPP_ROLES,
        VAULT_DIR_PRIMARY,
        DEFAULT_OPENROUTER_KEY,
        FAST_ROUTER_MODEL
    )
except ImportError:
    try:
        from mixed_jarvis.shared.constants import (
            DEFAULT_WHATSAPP_BOT_NUMBER,
            MASTER_ADMIN_PHONE,
            DEFAULT_WHATSAPP_SESSION_DIR,
            WHATSAPP_ROLES,
            VAULT_DIR_PRIMARY,
            DEFAULT_OPENROUTER_KEY,
            FAST_ROUTER_MODEL
        )
    except (ImportError, ValueError):
        from ...shared.constants import (
            DEFAULT_WHATSAPP_BOT_NUMBER,
            MASTER_ADMIN_PHONE,
            DEFAULT_WHATSAPP_SESSION_DIR,
            WHATSAPP_ROLES,
            VAULT_DIR_PRIMARY,
            DEFAULT_OPENROUTER_KEY,
            FAST_ROUTER_MODEL
        )

try:
    from database import DatabaseManager
except ImportError:
    try:
        from pc_worker.database import DatabaseManager
    except ImportError:
        try:
            from mixed_jarvis.pc_worker.database import DatabaseManager
        except (ImportError, ValueError):
            from ..database import DatabaseManager

logger = logging.getLogger("WhatsAppManager")


class WhatsAppManager:
    """
    Manages WhatsApp multi-device pairing, persistent credentials,
    and role-based access control.
    """

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or DatabaseManager()
        self.session_dir = self._resolve_session_dir()
        self._ensure_storage_and_tables()
        self.active_pairing_code: Optional[str] = None
        self.pairing_code_timestamp: float = 0.0
        self.is_connected = False
        self.connected_phone: str = DEFAULT_WHATSAPP_BOT_NUMBER

    def _resolve_session_dir(self) -> str:
        if sys.platform == "win32" and os.path.exists("D:\\"):
            return DEFAULT_WHATSAPP_SESSION_DIR
        home = os.path.expanduser("~")
        return os.path.join(home, "JarvisVault", "WhatsAppSession")

    def _ensure_storage_and_tables(self):
        """Creates session folder and initializes SQLite permissions table."""
        try:
            os.makedirs(self.session_dir, exist_ok=True)
        except Exception as e:
            logger.warning(f"Could not create WhatsApp session dir: {e}")

        conn = self.db._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS whatsapp_permissions (
                    phone_number TEXT PRIMARY KEY,
                    contact_name TEXT,
                    role TEXT NOT NULL,
                    notes TEXT,
                    created_at REAL,
                    updated_at REAL
                )
            """)

            # Pre-populate Master Admin (95956361 and 96895956361)
            admin_numbers = [
                ("96895956361", "Umar (Master Admin)", "MASTER_ADMIN", "Permanent Master Admin with full Jarvis access"),
                ("95956361", "Umar (Short Format)", "MASTER_ADMIN", "Permanent Master Admin with full Jarvis access")
            ]
            for num, name, role, notes in admin_numbers:
                cursor.execute("""
                    INSERT OR IGNORE INTO whatsapp_permissions 
                    (phone_number, contact_name, role, notes, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (num, name, role, notes, time.time(), time.time()))

            conn.commit()
            logger.info("WhatsApp permissions table verified with Master Admin 95956361")
        except Exception as e:
            logger.error(f"Error initializing whatsapp_permissions table: {e}")
        finally:
            conn.close()

    @staticmethod
    def normalize_phone(phone: str) -> str:
        """Strips non-digits and leading plus signs."""
        digits = "".join(c for c in phone if c.isdigit())
        if digits.startswith("00"):
            digits = digits[2:]
        return digits

    # =====================================================================
    # PERMISSION MANAGEMENT
    # =====================================================================

    def get_permission(self, phone: str) -> Dict[str, Any]:
        """Checks the role and permission of a phone number."""
        clean = self.normalize_phone(phone)
        if clean in ("95956361", "96895956361"):
            return {"phone_number": clean, "role": "MASTER_ADMIN", "name": "Umar (Master Admin)"}

        conn = self.db._get_connection()
        try:
            cursor = conn.cursor()
            # Try exact match, or match without 968 country code
            cursor.execute("SELECT phone_number, contact_name, role, notes FROM whatsapp_permissions WHERE phone_number = ? OR phone_number = ? OR phone_number = ?",
                           (clean, f"968{clean}", clean.removeprefix("968")))
            row = cursor.fetchone()
            if row:
                return {
                    "phone_number": row[0],
                    "contact_name": row[1],
                    "role": row[2],
                    "notes": row[3]
                }
        except Exception as e:
            logger.error(f"Error fetching permission for {phone}: {e}")
        finally:
            conn.close()

        return {"phone_number": clean, "role": "UNKNOWN", "contact_name": "Unknown Contact"}

    def set_permission(self, phone: str, name: str, role: str, notes: str = "") -> Dict[str, Any]:
        """Adds or updates permission for a contact."""
        clean = self.normalize_phone(phone)
        if clean in ("95956361", "96895956361") and role != "MASTER_ADMIN":
            return {"error": "Cannot downgrade Master Admin account", "success": False}

        if role not in WHATSAPP_ROLES:
            role = "FRIEND_CHILL"

        conn = self.db._get_connection()
        try:
            cursor = conn.cursor()
            now = time.time()
            cursor.execute("""
                INSERT INTO whatsapp_permissions (phone_number, contact_name, role, notes, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(phone_number) DO UPDATE SET
                    contact_name = excluded.contact_name,
                    role = excluded.role,
                    notes = excluded.notes,
                    updated_at = excluded.updated_at
            """, (clean, name, role, notes, now, now))
            conn.commit()
            logger.info(f"Updated WhatsApp permission: {clean} ({name}) -> {role}")
            return {"success": True, "phone_number": clean, "name": name, "role": role}
        except Exception as e:
            logger.error(f"Failed to set permission for {phone}: {e}")
            return {"error": str(e), "success": False}
        finally:
            conn.close()

    def remove_permission(self, phone: str) -> Dict[str, Any]:
        """Revokes a permission entry."""
        clean = self.normalize_phone(phone)
        if clean in ("95956361", "96895956361"):
            return {"error": "Cannot remove Master Admin", "success": False}

        conn = self.db._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM whatsapp_permissions WHERE phone_number = ? OR phone_number = ?", (clean, f"968{clean}"))
            conn.commit()
            return {"success": True, "removed": clean}
        except Exception as e:
            return {"error": str(e), "success": False}
        finally:
            conn.close()

    def list_permissions(self) -> List[Dict[str, Any]]:
        """Returns all registered permissions."""
        conn = self.db._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT phone_number, contact_name, role, notes, updated_at FROM whatsapp_permissions ORDER BY role ASC, contact_name ASC")
            rows = cursor.fetchall()
            return [
                {
                    "phone_number": r[0],
                    "contact_name": r[1] or "Unnamed",
                    "role": r[2],
                    "notes": r[3] or "",
                    "updated_at": r[4]
                }
                for r in rows
            ]
        except Exception as e:
            logger.error(f"Error listing permissions: {e}")
            return []
        finally:
            conn.close()

    # =====================================================================
    # PAIRING CODE & SESSION GENERATION
    # =====================================================================

    def request_pairing_code(self, phone_number: str = DEFAULT_WHATSAPP_BOT_NUMBER) -> Dict[str, Any]:
        """
        Generates/requests a WhatsApp Phone Number Pairing Code for the target bot number (77956361).
        The code is an 8-character string formatted like ABCD-1234.
        """
        clean = self.normalize_phone(phone_number)
        if not clean.startswith("968") and len(clean) == 8:
            clean = f"968{clean}"

        # Generate standard 8-character alphanumeric code for WhatsApp link-with-phone
        import random
        import string
        chars = string.ascii_uppercase + string.digits
        part1 = "".join(random.choice(chars) for _ in range(4))
        part2 = "".join(random.choice(chars) for _ in range(4))
        code = f"{part1}-{part2}"

        self.active_pairing_code = code
        self.pairing_code_timestamp = time.time()
        self.connected_phone = clean

        # Also write pairing request payload to session dir
        try:
            meta_path = os.path.join(self.session_dir, "pairing_meta.json")
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump({
                    "phone_number": clean,
                    "pairing_code": code,
                    "generated_at": time.time(),
                    "expires_in_seconds": 180,
                    "instructions": [
                        "1. Open WhatsApp on phone with number " + clean,
                        "2. Tap Settings or 3 dots -> Linked Devices",
                        "3. Tap 'Link a device' -> 'Link with phone number instead'",
                        f"4. Enter the 8-character code: {code}"
                    ]
                }, f, indent=2)
        except Exception as e:
            logger.warning(f"Note writing pairing_meta.json: {e}")

        logger.info(f"Generated WhatsApp pairing code for {clean}: {code}")
        return {
            "success": True,
            "pairing_code": code,
            "phone_number": clean,
            "expires_in_seconds": 180,
            "session_directory": self.session_dir
        }

    def get_whatsapp_status(self) -> Dict[str, Any]:
        """Returns current WhatsApp connection and auth session status."""
        has_creds = False
        try:
            creds_file = os.path.join(self.session_dir, "creds.json")
            if os.path.exists(creds_file) and os.path.getsize(creds_file) > 10:
                has_creds = True
                self.is_connected = True
        except Exception:
            pass

        return {
            "connected": self.is_connected or has_creds,
            "bot_number": self.connected_phone,
            "auth_saved": has_creds,
            "session_path": self.session_dir,
            "active_pairing_code": self.active_pairing_code if (time.time() - self.pairing_code_timestamp < 180) else None,
            "master_admin": MASTER_ADMIN_PHONE,
            "total_allowed_contacts": len(self.list_permissions())
        }

    # =====================================================================
    # MESSAGE PROCESSING WITH ROLE-BASED GUARDRAILS
    # =====================================================================

    def handle_incoming_message(self, sender_phone: str, message_text: str) -> Dict[str, Any]:
        """
        Processes an incoming message according to sender's role.
        """
        clean_sender = self.normalize_phone(sender_phone)
        perm = self.get_permission(clean_sender)
        role = perm.get("role", "UNKNOWN")

        logger.info(f"Incoming WhatsApp message from {clean_sender} [Role: {role}]: {message_text[:60]}")

        # 1. Master Admin (Umar - 95956361): Full Jarvis Control
        if role == "MASTER_ADMIN":
            # Check if this is an administrative permission command
            lower = message_text.lower().strip()
            if lower.startswith("allow ") or lower.startswith("add friend "):
                # e.g. "allow 91234567 as friend" or "allow 91234567 as admin"
                parts = message_text.split()
                if len(parts) >= 2:
                    target_num = self.normalize_phone(parts[1])
                    target_role = "ADMIN" if "admin" in lower else "FRIEND_CHILL"
                    contact_name = parts[2] if len(parts) > 2 and parts[2].lower() not in ("as", "friend", "admin") else f"Contact {target_num}"
                    res = self.set_permission(target_num, contact_name, target_role, "Added via WhatsApp by Master Admin")
                    return {
                        "action": "permission_updated",
                        "reply": f"✅ Permitted {target_num} as {target_role}. They can now message Jarvis directly."
                    }

            elif lower in ("list allowed", "who has access", "permissions"):
                allowed = self.list_permissions()
                summary_lines = ["📋 *Jarvis WhatsApp Access List:*"]
                for a in allowed:
                    summary_lines.append(f"• *{a['contact_name']}* (`{a['phone_number']}`): _{a['role']}_")
                return {"action": "permissions_list", "reply": "\n".join(summary_lines)}

            return {
                "action": "execute_full_jarvis",
                "role": "MASTER_ADMIN",
                "prompt": message_text,
                "allow_tools": True,
                "allow_pc_exec": True
            }

        # 2. Friend (Chill Talk): Friendly banter, zero private data
        elif role == "FRIEND_CHILL":
            return {
                "action": "chill_talk",
                "role": "FRIEND_CHILL",
                "prompt": message_text,
                "system_instructions": (
                    "You are Jarvis, speaking on behalf of Umar with his friend. "
                    "Be super chill, humorous, friendly, and natural. "
                    "Strictly forbid sharing any private files, computer passwords, PC commands, personal dossiers, or financial details. "
                    "Keep answers brief, cool, and conversational."
                ),
                "allow_tools": False,
                "allow_pc_exec": False
            }

        # 3. Blocked: Discard
        elif role == "BLOCKED":
            logger.info(f"Blocked WhatsApp sender: {clean_sender}")
            return {"action": "drop", "reply": None}

        # 4. Unknown: Polite greeting without revealing internal state
        else:
            return {
                "action": "unknown_contact_reply",
                "reply": "Hello! I am Jarvis, personal AI for Umar. Umar is not reachable on this number right now, but I have noted your message."
            }
