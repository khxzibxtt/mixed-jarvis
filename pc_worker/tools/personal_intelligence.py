"""
Mixed Jarvis - Personal Intelligence & Autonomous Self-Training Engine
Lives strictly on the 1TB WD Drive: D:\\JarvisVault\\PersonalIntelligence\\
Reads user files, documents, scripts, and logs, extracts personalized knowledge,
maintains structured dossier profiles, and refines learned rules so Jarvis continuously improves itself.
"""

import os
import sys
import time
import json
import logging
import re
from typing import Dict, Any, List, Optional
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
        PERSONAL_INTEL_DIR,
        DEFAULT_OPENROUTER_KEY,
        FAST_ROUTER_MODEL
    )
except (ImportError, ModuleNotFoundError):
    try:
        from constants import (
            VAULT_DIR_PRIMARY,
            PERSONAL_INTEL_DIR,
            DEFAULT_OPENROUTER_KEY,
            FAST_ROUTER_MODEL
        )
    except (ImportError, ModuleNotFoundError):
        try:
            from mixed_jarvis.shared.constants import (
                VAULT_DIR_PRIMARY,
                PERSONAL_INTEL_DIR,
                DEFAULT_OPENROUTER_KEY,
                FAST_ROUTER_MODEL
            )
        except (ImportError, ModuleNotFoundError, ValueError):
            from ...shared.constants import (
                VAULT_DIR_PRIMARY,
                PERSONAL_INTEL_DIR,
                DEFAULT_OPENROUTER_KEY,
                FAST_ROUTER_MODEL
            )

logger = logging.getLogger("PersonalIntelligence")


class PersonalIntelligenceEngine:
    """
    Autonomous knowledge extractor, dossier builder, and self-improvement engine.
    """

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or DatabaseManager()
        self.intel_dir = self._resolve_intel_dir()
        self._ensure_directories()

    def _resolve_intel_dir(self) -> str:
        if sys.platform == "win32" and os.path.exists("D:\\"):
            return PERSONAL_INTEL_DIR
        home = os.path.expanduser("~")
        return os.path.join(home, "JarvisVault", "PersonalIntelligence")

    def _ensure_directories(self):
        """Creates dedicated folders on the 1TB WD drive for personal intelligence."""
        try:
            os.makedirs(self.intel_dir, exist_ok=True)
            os.makedirs(os.path.join(self.intel_dir, "UserDossier"), exist_ok=True)
            os.makedirs(os.path.join(self.intel_dir, "ExtractedKnowledge"), exist_ok=True)
            os.makedirs(os.path.join(self.intel_dir, "SelfImprovement"), exist_ok=True)
            
            # Initialize learned rules file if missing
            rules_path = os.path.join(self.intel_dir, "SelfImprovement", "learned_rules.json")
            if not os.path.exists(rules_path):
                default_rules = {
                    "system_name": "Mixed Jarvis Personal Intelligence",
                    "created_at": time.time(),
                    "total_learned_rules": 0,
                    "rules": [
                        {
                            "name": "OMR_Currency_Rule",
                            "trigger": "prices, budget, pc parts, purchases",
                            "learned_behavior": "Always calculate, convert, and format prices in Omani Rials (OMR) strictly to 3 decimal places.",
                            "category": "pricing"
                        },
                        {
                            "name": "Unified_Storage_Rule",
                            "trigger": "files, apks, backups, downloads",
                            "learned_behavior": "Prioritize saving backups and versioned APKs to the 1TB WD Drive in D:\\JarvisVault\\.",
                            "category": "storage"
                        }
                    ]
                }
                with open(rules_path, "w", encoding="utf-8") as f:
                    json.dump(default_rules, f, indent=2)
        except Exception as e:
            logger.warning(f"Could not initialize personal intelligence directories: {e}")

    # =====================================================================
    # CONTINUOUS LEARNING & FILE INGESTION
    # =====================================================================

    def scan_and_learn_from_file(self, file_path: str) -> Dict[str, Any]:
        """
        Reads a user file (text, markdown, code, config), extracts meaningful knowledge,
        and saves a structured intelligence summary into D:\\JarvisVault\\PersonalIntelligence\\.
        """
        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}", "success": False}

        fname = os.path.basename(file_path)
        ext = os.path.splitext(fname)[1].lower()

        # Skip binaries or massive files for deep text analysis
        text_extensions = {".txt", ".md", ".json", ".kt", ".py", ".js", ".ts", ".html", ".css", ".xml", ".gradle", ".properties"}
        if ext not in text_extensions:
            return {"skipped": True, "reason": f"Non-text file extension {ext}"}

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read(100000)  # Read up to 100KB of content

            if len(content.strip()) < 20:
                return {"skipped": True, "reason": "Empty or trivial file"}

            # Extract basic entities and patterns
            found_emails = re.findall(r"[\w.-]+@[\w.-]+\.\w+", content)
            found_urls = re.findall(r"https?://[^\s\"'>]+", content)
            found_versions = re.findall(r"[vV]?[0-9]+\.[0-9]+(?:\.[0-9]+)?", content)

            # Build structured knowledge dossier entry
            slug = re.sub(r"[^a-zA-Z0-9_-]", "_", fname)
            dossier_path = os.path.join(self.intel_dir, "ExtractedKnowledge", f"{slug}_intel.json")

            intel_entry = {
                "source_file": file_path,
                "file_name": fname,
                "learned_at": time.time(),
                "file_size": os.path.getsize(file_path),
                "summary": f"User file {fname} containing {len(content.splitlines())} lines of {ext.lstrip('.')} code/text.",
                "extracted_entities": {
                    "versions": list(set(found_versions))[:10],
                    "emails": list(set(found_emails))[:5],
                    "urls": list(set(found_urls))[:10]
                }
            }

            with open(dossier_path, "w", encoding="utf-8") as f:
                json.dump(intel_entry, f, indent=2)

            # Store in SQLite memory table
            self.db.set_memory(
                key=f"file_intel_{fname}",
                content=json.dumps(intel_entry["extracted_entities"]),
                category="file_knowledge"
            )

            logger.info(f"Learned and saved intelligence dossier for {fname} -> {dossier_path}")
            return {"success": True, "dossier_path": dossier_path, "intel": intel_entry}
        except Exception as e:
            logger.error(f"Error learning from {file_path}: {e}")
            return {"error": str(e), "success": False}

    def train_on_directory(self, root_dir: str, max_files: int = 50) -> Dict[str, Any]:
        """
        Batch-scans a directory and trains Jarvis on user files, projects, and documents.
        """
        if not os.path.exists(root_dir):
            return {"error": f"Directory not found: {root_dir}", "learned_count": 0}

        count = 0
        learned_files = []

        for root, dirs, files in os.walk(root_dir):
            # Skip build/cache dirs
            dirs[:] = [d for d in dirs if d.lower() not in {"node_modules", ".git", ".gradle", "build", "dist", "cache"}]
            for f in files:
                if count >= max_files:
                    break
                fpath = os.path.join(root, f)
                res = self.scan_and_learn_from_file(fpath)
                if res.get("success"):
                    count += 1
                    learned_files.append(f)
            if count >= max_files:
                break

        return {
            "status": "completed",
            "learned_files_count": count,
            "intelligence_dir": self.intel_dir,
            "sample_files": learned_files[:10]
        }

    # =====================================================================
    # SELF-IMPROVEMENT & LEARNED RULES
    # =====================================================================

    def record_learned_rule(self, name: str, trigger: str, behavior: str, category: str = "general") -> Dict[str, Any]:
        """
        Records a new learned rule to make Jarvis permanently smarter.
        """
        rules_path = os.path.join(self.intel_dir, "SelfImprovement", "learned_rules.json")
        try:
            if os.path.exists(rules_path):
                with open(rules_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            else:
                data = {"rules": []}

            new_rule = {
                "name": name,
                "trigger": trigger,
                "learned_behavior": behavior,
                "category": category,
                "updated_at": time.time()
            }

            # Update or append
            existing_idx = next((i for i, r in enumerate(data.get("rules", [])) if r["name"] == name), None)
            if existing_idx is not None:
                data["rules"][existing_idx] = new_rule
            else:
                data.setdefault("rules", []).append(new_rule)

            data["total_learned_rules"] = len(data["rules"])

            with open(rules_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

            # Sync to SQLite
            self.db.set_memory(f"rule_{name}", behavior, category=f"rule_{category}")

            logger.info(f"Learned rule recorded: {name}")
            return {"success": True, "rule": new_rule}
        except Exception as e:
            logger.error(f"Failed to record learned rule: {e}")
            return {"success": False, "error": str(e)}

    def get_personal_intelligence_summary(self) -> Dict[str, Any]:
        """Returns overview of all stored intelligence on the 1TB WD drive."""
        knowledge_dir = os.path.join(self.intel_dir, "ExtractedKnowledge")
        dossier_dir = os.path.join(self.intel_dir, "UserDossier")
        rules_path = os.path.join(self.intel_dir, "SelfImprovement", "learned_rules.json")

        knowledge_count = len(os.listdir(knowledge_dir)) if os.path.exists(knowledge_dir) else 0
        dossier_count = len(os.listdir(dossier_dir)) if os.path.exists(dossier_dir) else 0

        rules = []
        if os.path.exists(rules_path):
            try:
                with open(rules_path, "r", encoding="utf-8") as f:
                    rules = json.load(f).get("rules", [])
            except Exception:
                pass

        return {
            "intelligence_root": self.intel_dir,
            "extracted_knowledge_count": knowledge_count,
            "dossier_profiles_count": dossier_count,
            "total_learned_rules": len(rules),
            "learned_rules": rules
        }
