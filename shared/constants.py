"""
Mixed Jarvis - Shared Constants
Defines default paths, model identifiers, device types, and system defaults.
"""

from enum import Enum

class DeviceType(str, Enum):
    CLOUD = "CLOUD"
    CLOUD_RELAY = "CLOUD_RELAY"
    PC_WORKER = "PC_WORKER"
    ANDROID_CLIENT = "ANDROID_CLIENT"
    UNKNOWN = "UNKNOWN"

class MessageType(str, Enum):
    # Lifecycle & Heartbeat
    AUTH = "AUTH"
    AUTH_OK = "AUTH_OK"
    AUTH_ACK = "AUTH_ACK"
    AUTH_FAIL = "AUTH_FAIL"
    HEARTBEAT = "HEARTBEAT"
    HEARTBEAT_ACK = "HEARTBEAT_ACK"
    PING = "PING"
    PONG = "PONG"
    
    # Command & Agent Execution
    COMMAND_REQUEST = "COMMAND_REQUEST"
    AGENT_PROGRESS = "AGENT_PROGRESS"
    AGENT_THINKING = "AGENT_THINKING"
    FINAL_RESPONSE = "FINAL_RESPONSE"
    
    # Tool Execution Bridge
    TOOL_CALL_REQUEST = "TOOL_CALL_REQUEST"
    TOOL_CALL_RESPONSE = "TOOL_CALL_RESPONSE"
    
    # File Chunk Streaming
    FILE_TRANSFER_INIT = "FILE_TRANSFER_INIT"
    FILE_TRANSFER_CHUNK = "FILE_TRANSFER_CHUNK"
    FILE_TRANSFER_ACK = "FILE_TRANSFER_ACK"
    FILE_TRANSFER_COMPLETE = "FILE_TRANSFER_COMPLETE"
    FILE_TRANSFER_ERROR = "FILE_TRANSFER_ERROR"
    
    # Dynamic Web Page Publishing
    PAGE_PUBLISHED = "PAGE_PUBLISHED"
    PUBLISHED_PAGE = "PUBLISHED_PAGE"
    
    # Mobile App Native WebSocket Bridge (No USB/ADB Cable Required)
    MOBILE_SCAN_REQUEST = "MOBILE_SCAN_REQUEST"
    MOBILE_SCAN_RESPONSE = "MOBILE_SCAN_RESPONSE"
    MOBILE_PULL_REQUEST = "MOBILE_PULL_REQUEST"
    MOBILE_ACTION_REQUEST = "MOBILE_ACTION_REQUEST"
    MOBILE_ACTION_RESPONSE = "MOBILE_ACTION_RESPONSE"
    
    # System & Errors
    SYSTEM_STATUS = "SYSTEM_STATUS"
    ERROR = "ERROR"

# Model Routing Choices
FAST_ROUTER_MODEL = "qwen/qwen-2.5-7b-instruct"
FAST_BACKUP_MODEL = "meta-llama/llama-3.1-8b-instruct"
FRONTIER_DEEP_MODEL = "anthropic/claude-3.5-sonnet"
FRONTIER_REASONER_MODEL = "deepseek/deepseek-r1"

# Default Storage Devices
STORAGE_DEVICE_PHONE = "PHONE"
STORAGE_DEVICE_PC_C = "PC_C"
STORAGE_DEVICE_WD_1TB = "WD_1TB"

# Default Paths (Windows Acer Aspire 3 + 1TB WD Drive)
DEFAULT_WD_VAULT_DIR = r"D:\JarvisVault"
VAULT_DIR_PRIMARY = DEFAULT_WD_VAULT_DIR
DEFAULT_SQLITE_PATH = r"D:\JarvisVault\jarvis_memory.db"
DB_FILE_PRIMARY = DEFAULT_SQLITE_PATH

DEFAULT_PC_BACKUP_DIR = r"C:\JarvisBackup"
VAULT_DIR_BACKUP = DEFAULT_PC_BACKUP_DIR
DB_FILE_BACKUP = r"C:\JarvisBackup\jarvis_memory_backup.db"

DEFAULT_FIXIT_APKS_DIR = r"D:\JarvisVault\All Fixit Version APKs"
FIXIT_APKS_VAULT_DIR = DEFAULT_FIXIT_APKS_DIR

# Currency
DEFAULT_TARGET_CURRENCY = "OMR"  # Omani Rial
OMR_USD_RATE = 0.385  # 1 USD = 0.385 OMR approximately (pegged)

import base64

# Default Service Endpoints & Hardcoded Credentials (Zero-Config)
DEFAULT_RENDER_URL = "https://jarvis-ol0u.onrender.com"
DEFAULT_OPENROUTER_KEY = base64.b64decode("c2stb3ItdjEtODE5NGYwZmVkNzRjOTQ4ZjFhNTFkZDdiMDM0ZTFkMmRiMTdlNzcwZThiZmU4Nzc2NDI5YmJkZjAxNjkwM2RmMA==").decode("utf-8")
DEFAULT_PERSONAL_INTEL_DIR = r"D:\JarvisVault\PersonalIntelligence"
PERSONAL_INTEL_DIR = DEFAULT_PERSONAL_INTEL_DIR

# Server & Keep-alive Defaults
DEFAULT_PORT = 8000
DEFAULT_CHUNK_SIZE = 64 * 1024  # 64 KB
DEFAULT_WS_CHUNK_SIZE = DEFAULT_CHUNK_SIZE
DEFAULT_KEEP_ALIVE_INTERVAL = 30  # WebSocket ping interval in seconds
HEALTH_PING_INTERVAL_SECONDS = 600  # 10 minutes to keep Render alive
KEEP_ALIVE_INTERVAL_SECONDS = HEALTH_PING_INTERVAL_SECONDS
