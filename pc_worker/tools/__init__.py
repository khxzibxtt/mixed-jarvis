"""
Mixed Jarvis - PC Worker Tools
"""
import os
import sys

_tools_dir = os.path.dirname(os.path.abspath(__file__))
_pc_worker_dir = os.path.dirname(_tools_dir)
_project_root = os.path.dirname(_pc_worker_dir)
for _p in (_tools_dir, _pc_worker_dir, _project_root):
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from storage_vault import StorageVaultTool
    from pc_operator import PCOperatorTool
    from personal_intelligence import PersonalIntelligenceEngine
except (ImportError, ModuleNotFoundError):
    try:
        from .storage_vault import StorageVaultTool
        from .pc_operator import PCOperatorTool
        from .personal_intelligence import PersonalIntelligenceEngine
    except (ImportError, ModuleNotFoundError, ValueError):
        try:
            from pc_worker.tools.storage_vault import StorageVaultTool
            from pc_worker.tools.pc_operator import PCOperatorTool
            from pc_worker.tools.personal_intelligence import PersonalIntelligenceEngine
        except (ImportError, ModuleNotFoundError):
            from mixed_jarvis.pc_worker.tools.storage_vault import StorageVaultTool
            from mixed_jarvis.pc_worker.tools.pc_operator import PCOperatorTool
            from mixed_jarvis.pc_worker.tools.personal_intelligence import PersonalIntelligenceEngine

__all__ = ["StorageVaultTool", "PCOperatorTool", "PersonalIntelligenceEngine"]
