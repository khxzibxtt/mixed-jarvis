"""
Mixed Jarvis - PC Worker Package
"""

from .database import DatabaseManager

def get_worker_daemon():
    from .worker_daemon import PCWorkerDaemon
    return PCWorkerDaemon

__all__ = ["DatabaseManager", "get_worker_daemon"]
