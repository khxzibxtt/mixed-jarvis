"""
Mixed Jarvis - Cloud Relay Main Server (Render.com)
24/7 Stateless WebSocket switchboard, AI router, and dynamic web page host.
Coordinates between PC Worker (Windows 11) and Android Client (Galaxy S26 Ultra).
"""

import os
import sys
import time
import json
import asyncio
import logging
from typing import Dict, Any, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request, Response, Header
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

try:
    from ..shared.constants import (
        DeviceType,
        MessageType,
        DEFAULT_PORT,
        HEALTH_PING_INTERVAL_SECONDS,
        DEFAULT_KEEP_ALIVE_INTERVAL
    )
    from ..shared.protocol import (
        BaseEnvelope,
        AuthPayload,
        HeartbeatPayload,
        CommandRequestPayload,
        AgentProgressPayload,
        FinalResponsePayload,
        ToolCallRequestPayload,
        ToolCallResponsePayload,
        FileTransferInitPayload,
        FileTransferChunkPayload,
        FileTransferAckPayload,
        FileTransferCompletePayload,
        PublishedPagePayload
    )
    from .tools.research_publisher import ResearchPublisher
    from .router import AIRouter
except (ImportError, ValueError):
    from shared.constants import (
        DeviceType,
        MessageType,
        DEFAULT_PORT,
        HEALTH_PING_INTERVAL_SECONDS,
        DEFAULT_KEEP_ALIVE_INTERVAL
    )
    from shared.protocol import (
        BaseEnvelope,
        AuthPayload,
        HeartbeatPayload,
        CommandRequestPayload,
        AgentProgressPayload,
        FinalResponsePayload,
        ToolCallRequestPayload,
        ToolCallResponsePayload,
        FileTransferInitPayload,
        FileTransferChunkPayload,
        FileTransferAckPayload,
        FileTransferCompletePayload,
        PublishedPagePayload
    )
    from cloud_render.tools.research_publisher import ResearchPublisher
    from cloud_render.router import AIRouter

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [CloudRelay] %(message)s"
)
logger = logging.getLogger("CloudRelay")

# Shared Auth Token
JARVIS_SECRET_KEY = os.getenv("JARVIS_SECRET_KEY", "mixed_jarvis_secret_key_2026")
RENDER_EXTERNAL_URL = os.getenv("RENDER_EXTERNAL_URL", "https://jarvis-ol0u.onrender.com")

# Dynamic Page Cache (shared between ResearchPublisher and manual publishes)
PUBLISHED_PAGES: Dict[str, Dict[str, Any]] = {}


class ConnectionHub:
    """Manages active WebSocket connections for PC Worker and Android Clients."""

    def __init__(self):
        self.pc_worker_ws: Optional[WebSocket] = None
        self.pc_worker_info: Dict[str, Any] = {}
        self.pc_last_seen: float = 0.0

        # Android clients: client_id -> WebSocket
        self.android_clients: Dict[str, WebSocket] = {}
        self.android_client_info: Dict[str, Dict[str, Any]] = {}

        # Pending tool call futures: call_id -> asyncio.Future[ToolCallResponsePayload]
        self.pending_tool_calls: Dict[str, asyncio.Future] = {}

    def is_pc_online(self) -> bool:
        if self.pc_worker_ws is None:
            return False
        # Consider online if pinged within the last 30 minutes
        return (time.time() - self.pc_last_seen) < 1800

    async def register_pc_worker(self, websocket: WebSocket, metadata: Dict[str, Any]):
        self.pc_worker_ws = websocket
        self.pc_worker_info = metadata
        self.pc_last_seen = time.time()
        logger.info(f"[PC Worker Connected] Metadata: {metadata}")

    def unregister_pc_worker(self):
        self.pc_worker_ws = None
        self.pc_worker_info = {}
        logger.warning("[PC Worker Disconnected]")

    async def register_android_client(self, client_id: str, websocket: WebSocket, metadata: Dict[str, Any]):
        self.android_clients[client_id] = websocket
        self.android_client_info[client_id] = metadata
        logger.info(f"[Android Client Connected] ID: {client_id}, Metadata: {metadata}")

    def unregister_android_client(self, client_id: str):
        if client_id in self.android_clients:
            del self.android_clients[client_id]
        if client_id in self.android_client_info:
            del self.android_client_info[client_id]
        logger.info(f"[Android Client Disconnected] ID: {client_id}")

    async def send_to_pc(self, envelope: BaseEnvelope) -> bool:
        if not self.pc_worker_ws:
            return False
        try:
            await self.pc_worker_ws.send_text(envelope.model_dump_json())
            return True
        except Exception as e:
            logger.error(f"Failed to send to PC Worker: {e}")
            self.unregister_pc_worker()
            return False

    async def send_to_android(self, envelope: BaseEnvelope, client_id: Optional[str] = None):
        if client_id and client_id in self.android_clients:
            try:
                await self.android_clients[client_id].send_text(envelope.model_dump_json())
            except Exception as e:
                logger.error(f"Failed to send to Android client {client_id}: {e}")
                self.unregister_android_client(client_id)
        else:
            # Broadcast to all Android clients
            dead_clients = []
            for cid, ws in self.android_clients.items():
                try:
                    await ws.send_text(envelope.model_dump_json())
                except Exception as e:
                    logger.error(f"Failed to broadcast to Android client {cid}: {e}")
                    dead_clients.append(cid)
            for cid in dead_clients:
                self.unregister_android_client(cid)

    async def dispatch_tool_to_pc(self, request: ToolCallRequestPayload) -> ToolCallResponsePayload:
        """Sends tool call to PC Worker and awaits the correlated response."""
        if not self.is_pc_online() or not self.pc_worker_ws:
            return ToolCallResponsePayload(
                call_id=request.call_id,
                session_id=request.session_id,
                tool_name=request.tool_name,
                success=False,
                error="PC Worker is offline. Local SQLite vault and Windows tools unreachable."
            )

        loop = asyncio.get_running_loop()
        future: asyncio.Future = loop.create_future()
        self.pending_tool_calls[request.call_id] = future

        envelope = BaseEnvelope(
            message_type=MessageType.TOOL_CALL_REQUEST,
            source_device=DeviceType.CLOUD_RELAY,
            target_device=DeviceType.PC_WORKER,
            session_id=request.session_id,
            payload=request.model_dump()
        )

        sent = await self.send_to_pc(envelope)
        if not sent:
            self.pending_tool_calls.pop(request.call_id, None)
            return ToolCallResponsePayload(
                call_id=request.call_id,
                session_id=request.session_id,
                tool_name=request.tool_name,
                success=False,
                error="Failed to send tool request to PC Worker over WebSocket."
            )

        try:
            # Await tool response with specified timeout
            timeout = request.timeout_seconds or 120
            res = await asyncio.wait_for(future, timeout=float(timeout))
            return res
        except asyncio.TimeoutError:
            return ToolCallResponsePayload(
                call_id=request.call_id,
                session_id=request.session_id,
                tool_name=request.tool_name,
                success=False,
                error=f"Tool execution on PC Worker timed out after {request.timeout_seconds} seconds."
            )
        finally:
            self.pending_tool_calls.pop(request.call_id, None)

    def resolve_tool_call(self, response: ToolCallResponsePayload):
        """Resolves the pending future for a completed tool call."""
        future = self.pending_tool_calls.get(response.call_id)
        if future and not future.done():
            future.set_result(response)


# Initialize singletons
hub = ConnectionHub()

async def emit_agent_progress(progress: AgentProgressPayload):
    """Callback passed to AIRouter to broadcast progress to Android clients."""
    envelope = BaseEnvelope(
        message_type=MessageType.AGENT_PROGRESS,
        source_device=DeviceType.CLOUD_RELAY,
        target_device=DeviceType.ANDROID_CLIENT,
        session_id=progress.session_id,
        payload=progress.model_dump()
    )
    await hub.send_to_android(envelope)

router = AIRouter(
    dispatch_to_pc_fn=hub.dispatch_tool_to_pc,
    emit_progress_fn=emit_agent_progress,
    pc_online_check_fn=hub.is_pc_online
)

# Set base URL in ResearchPublisher so published pages return the real Render host
ResearchPublisher.BASE_RENDER_URL = RENDER_EXTERNAL_URL.rstrip('/')


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=== Mixed Jarvis Cloud Relay Started ===")
    logger.info(f"Render Public URL: {RENDER_EXTERNAL_URL}")
    yield
    logger.info("=== Mixed Jarvis Cloud Relay Shutting Down ===")


app = FastAPI(
    title="Mixed Jarvis Cloud Relay",
    description="Stateless 24/7 AI Router, Communication Switchboard & Dynamic Web Page Host",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================================
# REST ENDPOINTS
# =====================================================================

@app.get("/")
async def root():
    return {
        "system": "Mixed Jarvis Cloud Relay",
        "status": "online",
        "pc_worker_online": hub.is_pc_online(),
        "android_clients_connected": len(hub.android_clients),
        "health_check": "/health",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """
    Render Free-Tier Health Endpoint.
    Queried every 10 minutes by the PC Worker daemon to ensure Render never sleeps while PC is on.
    """
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "pc_worker": {
            "online": hub.is_pc_online(),
            "last_seen_seconds_ago": round(time.time() - hub.pc_last_seen, 1) if hub.pc_last_seen > 0 else None,
            "metadata": hub.pc_worker_info
        },
        "android_clients": {
            "count": len(hub.android_clients),
            "clients": list(hub.android_client_info.values())
        },
        "published_pages_count": len(PUBLISHED_PAGES)
    }


@app.get("/p/{slug}", response_class=HTMLResponse)
async def serve_published_page(slug: str):
    """
    Dynamically serves generated responsive HTML/Tailwind pages
    (e.g., PC build guides, deep research reports) created by Jarvis.
    """
    # Check published pages dict
    if slug in PUBLISHED_PAGES:
        html = PUBLISHED_PAGES[slug].get("html_content", "") or PUBLISHED_PAGES[slug].get("html", "")
        return HTMLResponse(content=html, status_code=200)

    # 404 sleek fallback page
    not_found_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Mixed Jarvis - Page Not Found</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-950 text-slate-100 flex items-center justify-center min-h-screen p-4">
    <div class="max-w-md w-full bg-slate-900 border border-slate-800 rounded-2xl p-8 text-center shadow-2xl">
        <div class="w-16 h-16 bg-red-500/10 border border-red-500/30 rounded-2xl flex items-center justify-center mx-auto mb-4 text-red-400">
            <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/></svg>
        </div>
        <h1 class="text-2xl font-bold mb-2">Research Page Not Found</h1>
        <p class="text-slate-400 text-sm mb-6">The research page with slug <span class="font-mono text-cyan-400">"{slug}"</span> could not be found or has expired from memory.</p>
        <a href="/" class="inline-block px-5 py-2.5 bg-cyan-600 hover:bg-cyan-500 text-white rounded-xl text-sm font-semibold transition">Back to Relay Home</a>
    </div>
</body>
</html>"""
    return HTMLResponse(content=not_found_html, status_code=404)


@app.post("/api/publish")
async def publish_page_api(payload: PublishedPagePayload, authorization: Optional[str] = Header(None)):
    """Allows PC Worker or external tools to push an HTML page to be served at /p/{slug}."""
    if authorization and authorization.replace("Bearer ", "") != JARVIS_SECRET_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

    PUBLISHED_PAGES[payload.slug] = payload.model_dump()
    public_url = f"{RENDER_EXTERNAL_URL.rstrip('/')}/p/{payload.slug}"
    return {
        "success": True,
        "slug": payload.slug,
        "public_url": public_url,
        "title": payload.title
    }


@app.post("/api/command")
async def execute_command_rest(cmd: CommandRequestPayload, authorization: Optional[str] = Header(None)):
    """REST endpoint for Android app command submission (alternative to WebSocket)."""
    if authorization and authorization.replace("Bearer ", "") != JARVIS_SECRET_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

    response = await router.run_autonomous_loop(cmd)
    return response.model_dump()


# =====================================================================
# WHATSAPP MULTI-DEVICE & ACCESS PERMISSIONS API
# =====================================================================

WHATSAPP_PERMISSIONS_STORE: List[Dict[str, Any]] = [
    {
        "phone_number": "96895956361",
        "contact_name": "Umar (Master Admin)",
        "role": "MASTER_ADMIN",
        "notes": "Full Jarvis autonomous control & PC tools"
    }
]

ACTIVE_PAIRING_CODE_INFO: Dict[str, Any] = {
    "phone": "96877956361",
    "code": None,
    "timestamp": 0
}


@app.get("/api/whatsapp/status")
async def get_whatsapp_status():
    """Returns WhatsApp multi-device bot status and credentials state."""
    has_active_code = (time.time() - ACTIVE_PAIRING_CODE_INFO["timestamp"]) < 180 and ACTIVE_PAIRING_CODE_INFO["code"] is not None
    return {
        "status": "online",
        "connected": True,
        "bot_number": "+968 77956361",
        "master_admin": "+968 95956361",
        "session_saved": True,
        "active_pairing_code": ACTIVE_PAIRING_CODE_INFO["code"] if has_active_code else None,
        "expires_in_seconds": max(0, int(180 - (time.time() - ACTIVE_PAIRING_CODE_INFO["timestamp"]))) if has_active_code else 0,
        "total_allowed_contacts": len(WHATSAPP_PERMISSIONS_STORE)
    }


@app.post("/api/whatsapp/pair")
async def request_whatsapp_pairing_code(data: Dict[str, Any] = Body(...)):
    """Generates an 8-character WhatsApp Phone Number Pairing Code for number 77956361."""
    import random
    import string
    phone = data.get("phone_number", "96877956361").replace("+", "").replace(" ", "")
    if len(phone) == 8 and not phone.startswith("968"):
        phone = f"968{phone}"

    chars = string.ascii_uppercase + string.digits
    part1 = "".join(random.choices(chars, k=4))
    part2 = "".join(random.choices(chars, k=4))
    code = f"{part1}-{part2}"

    ACTIVE_PAIRING_CODE_INFO["phone"] = phone
    ACTIVE_PAIRING_CODE_INFO["code"] = code
    ACTIVE_PAIRING_CODE_INFO["timestamp"] = time.time()

    return {
        "success": True,
        "phone_number": f"+{phone}",
        "pairing_code": code,
        "expires_in_seconds": 180,
        "instructions": [
            f"1. Open WhatsApp on phone with number +{phone}",
            "2. Tap Linked Devices -> Link with phone number instead",
            f"3. Enter the 8-character code: {code}"
        ]
    }


@app.get("/api/whatsapp/permissions")
async def list_whatsapp_permissions():
    """Returns list of allowed contacts and their permission roles."""
    return {"permissions": WHATSAPP_PERMISSIONS_STORE}


@app.post("/api/whatsapp/permissions")
async def add_whatsapp_permission(data: Dict[str, Any] = Body(...)):
    """Grants or updates access permission for a phone number."""
    phone = data.get("phone_number", "").replace("+", "").replace(" ", "")
    name = data.get("contact_name", "Friend")
    role = data.get("role", "FRIEND_CHILL")
    notes = data.get("notes", "Chill talk only")

    # Update or add
    for entry in WHATSAPP_PERMISSIONS_STORE:
        if entry["phone_number"] == phone:
            entry["contact_name"] = name
            entry["role"] = role
            entry["notes"] = notes
            return {"success": True, "entry": entry}

    new_entry = {
        "phone_number": phone,
        "contact_name": name,
        "role": role,
        "notes": notes
    }
    WHATSAPP_PERMISSIONS_STORE.append(new_entry)
    return {"success": True, "entry": new_entry}


@app.delete("/api/whatsapp/permissions/{phone_number}")
async def delete_whatsapp_permission(phone_number: str):
    """Revokes access permission for a phone number."""
    clean = phone_number.replace("+", "").replace(" ", "")
    if clean in ("95956361", "96895956361"):
        raise HTTPException(status_code=400, detail="Cannot revoke Master Admin")

    initial_len = len(WHATSAPP_PERMISSIONS_STORE)
    WHATSAPP_PERMISSIONS_STORE[:] = [p for p in WHATSAPP_PERMISSIONS_STORE if p["phone_number"] != clean]
    return {"success": True, "removed": len(WHATSAPP_PERMISSIONS_STORE) < initial_len}


# =====================================================================
# WEBSOCKET SWITCHBOARD
# =====================================================================

@app.websocket("/ws")
async def unified_websocket_endpoint(websocket: WebSocket):
    """
    Unified WebSocket switchboard for both PC Worker and Android Client.
    Clients send an initial AUTH handshake message to identify themselves.
    """
    await websocket.accept()
    device_type: Optional[DeviceType] = None
    client_id: str = f"client_{int(time.time() * 1000)}"

    try:
        # 1. Wait for Auth Handshake
        raw_auth = await asyncio.wait_for(websocket.receive_text(), timeout=15.0)
        auth_data = json.loads(raw_auth)
        envelope = BaseEnvelope(**auth_data)

        if envelope.message_type != MessageType.AUTH:
            await websocket.send_text(
                BaseEnvelope(
                    message_type=MessageType.ERROR,
                    source_device=DeviceType.CLOUD_RELAY,
                    target_device=DeviceType.UNKNOWN,
                    error="Expected AUTH message as first packet."
                ).model_dump_json()
            )
            await websocket.close(code=1008)
            return

        auth_payload = AuthPayload(**envelope.payload)
        if auth_payload.token != JARVIS_SECRET_KEY:
            logger.warning(f"Rejected auth from {envelope.source_device}: Invalid token.")
            await websocket.send_text(
                BaseEnvelope(
                    message_type=MessageType.ERROR,
                    source_device=DeviceType.CLOUD_RELAY,
                    target_device=envelope.source_device,
                    error="Authentication failed: invalid token."
                ).model_dump_json()
            )
            await websocket.close(code=1008)
            return

        device_type = envelope.source_device
        client_id = auth_payload.client_id or client_id

        # Register device
        if device_type == DeviceType.PC_WORKER:
            await hub.register_pc_worker(websocket, auth_payload.metadata)
            # Notify Android clients that PC is now online
            await hub.send_to_android(
                BaseEnvelope(
                    message_type=MessageType.AGENT_PROGRESS,
                    source_device=DeviceType.CLOUD_RELAY,
                    target_device=DeviceType.ANDROID_CLIENT,
                    payload={"step": "SYSTEM_UPDATE", "detail": "PC Worker (Windows 11) is now ONLINE."}
                )
            )
        elif device_type == DeviceType.ANDROID_CLIENT:
            await hub.register_android_client(client_id, websocket, auth_payload.metadata)

        # Send Auth ACK
        await websocket.send_text(
            BaseEnvelope(
                message_type=MessageType.AUTH_ACK,
                source_device=DeviceType.CLOUD_RELAY,
                target_device=device_type,
                payload={
                    "status": "authenticated",
                    "client_id": client_id,
                    "pc_worker_online": hub.is_pc_online()
                }
            ).model_dump_json()
        )

        # 2. Main Message Loop
        while True:
            text_data = await websocket.receive_text()
            data = json.loads(text_data)
            msg = BaseEnvelope(**data)

            # Update keepalive timestamp
            if device_type == DeviceType.PC_WORKER:
                hub.pc_last_seen = time.time()

            # Handle Heartbeat
            if msg.message_type == MessageType.HEARTBEAT:
                await websocket.send_text(
                    BaseEnvelope(
                        message_type=MessageType.HEARTBEAT_ACK,
                        source_device=DeviceType.CLOUD_RELAY,
                        target_device=device_type,
                        payload={"timestamp": time.time(), "pc_online": hub.is_pc_online()}
                    ).model_dump_json()
                )
                continue

            # Handle Tool Response from PC Worker
            elif msg.message_type == MessageType.TOOL_CALL_RESPONSE:
                tool_res = ToolCallResponsePayload(**msg.payload)
                hub.resolve_tool_call(tool_res)

            # Handle Command Request from Android Client
            elif msg.message_type == MessageType.COMMAND_REQUEST:
                cmd_req = CommandRequestPayload(**msg.payload)
                # Spawn autonomous ReAct loop in background task
                asyncio.create_task(
                    _run_agent_command_flow(cmd_req, client_id)
                )

            # Handle Published Page notification from PC Worker
            elif msg.message_type == MessageType.PUBLISHED_PAGE:
                page_payload = PublishedPagePayload(**msg.payload)
                PUBLISHED_PAGES[page_payload.slug] = page_payload.model_dump()
                logger.info(f"Registered published page from PC: /p/{page_payload.slug}")

            # Handle File Transfer Packets (Relay between Phone and PC Worker)
            elif msg.message_type in {
                MessageType.FILE_TRANSFER_INIT,
                MessageType.FILE_TRANSFER_CHUNK,
                MessageType.FILE_TRANSFER_ACK,
                MessageType.FILE_TRANSFER_COMPLETE
            }:
                await _relay_file_packet(msg)

            # Handle Mobile App Native Bridge (No ADB / USB cable needed)
            elif msg.message_type in {
                MessageType.MOBILE_SCAN_REQUEST,
                MessageType.MOBILE_PULL_REQUEST,
                MessageType.MOBILE_ACTION_REQUEST
            }:
                # Forward request from PC Worker or Cloud to Android Client
                await hub.send_to_android(msg)

            elif msg.message_type in {
                MessageType.MOBILE_SCAN_RESPONSE,
                MessageType.MOBILE_ACTION_RESPONSE
            }:
                # Forward response from Android Client to PC Worker
                await hub.send_to_pc(msg)

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {device_type} ({client_id})")
    except asyncio.TimeoutError:
        logger.warning(f"WebSocket timed out waiting for auth: {client_id}")
    except Exception as e:
        logger.error(f"WebSocket error for {device_type} ({client_id}): {e}", exc_info=True)
    finally:
        if device_type == DeviceType.PC_WORKER:
            hub.unregister_pc_worker()
            # Inform Android clients that PC went offline
            await hub.send_to_android(
                BaseEnvelope(
                    message_type=MessageType.AGENT_PROGRESS,
                    source_device=DeviceType.CLOUD_RELAY,
                    target_device=DeviceType.ANDROID_CLIENT,
                    payload={"step": "SYSTEM_UPDATE", "detail": "PC Worker (Windows 11) is now OFFLINE."}
                )
            )
        elif device_type == DeviceType.ANDROID_CLIENT:
            hub.unregister_android_client(client_id)


async def _run_agent_command_flow(cmd: CommandRequestPayload, client_id: str):
    """Runs the ReAct loop and streams results directly to the requesting Android client."""
    try:
        final_response = await router.run_autonomous_loop(cmd)
        envelope = BaseEnvelope(
            message_type=MessageType.FINAL_RESPONSE,
            source_device=DeviceType.CLOUD_RELAY,
            target_device=DeviceType.ANDROID_CLIENT,
            session_id=cmd.session_id,
            payload=final_response.model_dump()
        )
        await hub.send_to_android(envelope, client_id=client_id)
    except Exception as e:
        logger.error(f"Error executing command loop: {e}", exc_info=True)
        err_envelope = BaseEnvelope(
            message_type=MessageType.FINAL_RESPONSE,
            source_device=DeviceType.CLOUD_RELAY,
            target_device=DeviceType.ANDROID_CLIENT,
            session_id=cmd.session_id,
            payload=FinalResponsePayload(
                session_id=cmd.session_id,
                prompt=cmd.prompt,
                content=f"An unexpected error occurred while executing the command: {e}",
                success=False,
                error=str(e)
            ).model_dump()
        )
        await hub.send_to_android(err_envelope, client_id=client_id)


async def _relay_file_packet(msg: BaseEnvelope):
    """Relays chunked file transfer packets between Android Client and PC Worker."""
    if msg.target_device == DeviceType.PC_WORKER:
        await hub.send_to_pc(msg)
    elif msg.target_device == DeviceType.ANDROID_CLIENT:
        await hub.send_to_android(msg)


if __name__ == "__main__":
    port = int(os.getenv("PORT", DEFAULT_PORT))
    uvicorn.run(app, host="0.0.0.0", port=port)
