"""
Mixed Jarvis - Shared Protocol Contract
Standardized JSON message envelopes and payloads across
Cloud Relay (Render), PC Worker, and Android Client.
Supports Pydantic v2 if installed, with seamless dataclass/dict fallback for minimal runtimes.
"""

import json
import uuid
import time
from typing import Dict, Any, List, Optional
from .constants import DeviceType, MessageType

try:
    from pydantic import BaseModel, Field
except ImportError:
    # Minimal pure-Python fallback for environments without Pydantic installed
    def Field(default=None, default_factory=None, **kwargs):
        if default_factory is not None:
            return default_factory()
        return default

    class BaseModel:
        def __init__(self, **kwargs):
            # Assign class defaults first
            for k in dir(self.__class__):
                if not k.startswith("_") and not callable(getattr(self.__class__, k)):
                    v = getattr(self.__class__, k)
                    setattr(self, k, v() if callable(v) else v)
            for k, v in kwargs.items():
                setattr(self, k, v)

        def model_dump(self) -> Dict[str, Any]:
            res = {}
            for k, v in self.__dict__.items():
                if k.startswith("_"):
                    continue
                if hasattr(v, "model_dump"):
                    res[k] = v.model_dump()
                elif hasattr(v, "value"):
                    res[k] = v.value
                else:
                    res[k] = v
            return res

        def model_dump_json(self) -> str:
            def default_serializer(obj):
                if hasattr(obj, "model_dump"):
                    return obj.model_dump()
                if hasattr(obj, "value"):
                    return obj.value
                return str(obj)
            return json.dumps(self.model_dump(), default=default_serializer)


class BaseEnvelope(BaseModel):
    message_type: MessageType
    source_device: DeviceType
    target_device: Optional[DeviceType] = None
    session_id: Optional[str] = None
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None


# ----------------- Specific Payloads -----------------

class AuthPayload(BaseModel):
    token: str
    client_id: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class HeartbeatPayload(BaseModel):
    device_type: DeviceType
    timestamp: float = Field(default_factory=time.time)
    system_health: Dict[str, Any] = Field(default_factory=dict)


class CommandRequestPayload(BaseModel):
    session_id: str
    prompt: str
    prefer_frontier: bool = False
    context_files: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AgentProgressPayload(BaseModel):
    session_id: str
    step: str
    detail: str = ""
    tool_name: Optional[str] = None
    progress_percent: Optional[int] = None
    timestamp: float = Field(default_factory=time.time)


class FinalResponsePayload(BaseModel):
    session_id: str
    prompt: str
    content: str = ""
    text_response: Optional[str] = None
    success: bool = True
    error: Optional[str] = None
    tools_executed: List[str] = Field(default_factory=list)
    published_urls: List[str] = Field(default_factory=list)
    files_created_or_modified: List[str] = Field(default_factory=list)
    execution_time_seconds: float = 0.0
    model_used: Optional[str] = None


class ToolCallRequestPayload(BaseModel):
    call_id: str
    session_id: str
    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    timeout_seconds: int = 120


class ToolCallResponsePayload(BaseModel):
    call_id: str
    session_id: str
    tool_name: str
    success: bool
    result: Any = None
    error: Optional[str] = None
    execution_time_seconds: float = 0.0


# Chunked File Streaming over WebSocket
class FileTransferInitPayload(BaseModel):
    transfer_id: str
    filename: str
    total_size_bytes: int
    total_chunks: int
    chunk_size_bytes: int = 65536  # 64 KB
    sha256: str = ""
    source_path: str = ""
    target_device: DeviceType = DeviceType.UNKNOWN
    target_path: Optional[str] = None


class FileTransferChunkPayload(BaseModel):
    transfer_id: str
    chunk_index: int
    total_chunks: int
    data_base64: str
    bytes_in_chunk: int
    checksum: str = ""


class FileTransferAckPayload(BaseModel):
    transfer_id: str
    chunk_index: int
    status: str = "received"
    error: Optional[str] = None


class FileTransferCompletePayload(BaseModel):
    transfer_id: str
    filename: str
    target_path: str
    file_size: int
    verified_sha256: bool
    status: str = "completed"


class PublishedPagePayload(BaseModel):
    slug: str
    title: str
    render_url: str = ""
    github_url: Optional[str] = None
    html_content: str = ""
    created_at: float = Field(default_factory=time.time)


# Mobile App Native Bridge Payloads (Direct over WebSocket - No ADB required)
class MobileScanRequestPayload(BaseModel):
    query: Optional[str] = None
    extension: Optional[str] = None  # e.g. "apk"
    directories: List[str] = Field(default_factory=lambda: ["Download", "Documents", "DCIM"])


class MobileScanResponsePayload(BaseModel):
    files: List[Dict[str, Any]] = Field(default_factory=list)
    total_found: int = 0
    device_name: str = "Samsung Galaxy S26 Ultra"


class MobilePullRequestPayload(BaseModel):
    phone_file_path: str
    target_vault_dir: Optional[str] = None  # e.g. "All Fixit Version APKs"


class MobileActionRequestPayload(BaseModel):
    action: str  # "get_battery", "open_app", "show_notification"
    parameters: Dict[str, Any] = Field(default_factory=dict)


class MobileActionResponsePayload(BaseModel):
    action: str
    success: bool
    result: Any = None
    error: Optional[str] = None
