"""
Mixed Jarvis - Cloud Relay Main Server (Render.com)
24/7 Stateless WebSocket switchboard, AI router, and dynamic web page host.
Coordinates between PC Worker (Windows 11) and Android Client (Galaxy S26 Ultra).
"""

import os
import sys
import time
import json
import uuid
import base64
import mimetypes
import asyncio
import logging
from typing import Dict, Any, Optional, List
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request, Response, Header, Body
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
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
    from .whatsapp_bridge import whatsapp_bridge
    from .web_portal import render_master_portal_html, render_legal_docs_portal_html, render_pc_dashboard_html, render_stream_deck_html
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
    from cloud_render.whatsapp_bridge import whatsapp_bridge
    from cloud_render.web_portal import render_master_portal_html, render_legal_docs_portal_html, render_pc_dashboard_html, render_stream_deck_html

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

        self.y9a_worker_ws: Optional[WebSocket] = None
        self.y9a_worker_info: Dict[str, Any] = {}
        self.y9a_last_seen: float = 0.0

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

    def is_y9a_online(self) -> bool:
        if self.y9a_worker_ws is None:
            return False
        return (time.time() - self.y9a_last_seen) < 1800

    async def register_pc_worker(self, websocket: WebSocket, metadata: Dict[str, Any]):
        self.pc_worker_ws = websocket
        self.pc_worker_info = metadata
        self.pc_last_seen = time.time()
        logger.info(f"[PC Worker Connected] Metadata: {metadata}")

    def unregister_pc_worker(self):
        self.pc_worker_ws = None
        self.pc_worker_info = {}
        logger.warning("[PC Worker Disconnected]")

    async def register_y9a_worker(self, websocket: WebSocket, metadata: Dict[str, Any]):
        self.y9a_worker_ws = websocket
        self.y9a_worker_info = metadata
        self.y9a_last_seen = time.time()
        logger.info(f"[Y9a Worker Connected] Metadata: {metadata}")

    def unregister_y9a_worker(self):
        self.y9a_worker_ws = None
        self.y9a_worker_info = {}
        logger.warning("[Y9a Worker Disconnected]")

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

    async def send_to_y9a(self, envelope: BaseEnvelope) -> bool:
        if not self.y9a_worker_ws:
            return False
        try:
            await self.y9a_worker_ws.send_text(envelope.model_dump_json())
            return True
        except Exception as e:
            logger.error(f"Failed to send to Y9a Worker: {e}")
            self.unregister_y9a_worker()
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

    async def _dispatch_tool_to_worker(
        self,
        request: ToolCallRequestPayload,
        target_device: DeviceType,
        online: bool,
        send_fn,
        label: str
    ) -> ToolCallResponsePayload:
        """Shared dispatcher sending a tool call to a worker node and awaiting its response."""
        if not online:
            return ToolCallResponsePayload(
                call_id=request.call_id,
                session_id=request.session_id,
                tool_name=request.tool_name,
                success=False,
                error=f"{label} is offline."
            )

        loop = asyncio.get_running_loop()
        future: asyncio.Future = loop.create_future()
        self.pending_tool_calls[request.call_id] = future

        envelope = BaseEnvelope(
            message_type=MessageType.TOOL_CALL_REQUEST,
            source_device=DeviceType.CLOUD_RELAY,
            target_device=target_device,
            session_id=request.session_id,
            payload=request.model_dump()
        )

        sent = await send_fn(envelope)
        if not sent:
            self.pending_tool_calls.pop(request.call_id, None)
            return ToolCallResponsePayload(
                call_id=request.call_id,
                session_id=request.session_id,
                tool_name=request.tool_name,
                success=False,
                error=f"Failed to send tool request to {label} over WebSocket."
            )

        try:
            timeout = request.timeout_seconds or 120
            return await asyncio.wait_for(future, timeout=float(timeout))
        except asyncio.TimeoutError:
            return ToolCallResponsePayload(
                call_id=request.call_id,
                session_id=request.session_id,
                tool_name=request.tool_name,
                success=False,
                error=f"Tool execution on {label} timed out after {request.timeout_seconds} seconds."
            )
        finally:
            self.pending_tool_calls.pop(request.call_id, None)

    async def dispatch_tool_to_pc(self, request: ToolCallRequestPayload) -> ToolCallResponsePayload:
        """Sends tool call to PC Worker and awaits the correlated response."""
        return await self._dispatch_tool_to_worker(
            request=request,
            target_device=DeviceType.PC_WORKER,
            online=self.is_pc_online() and self.pc_worker_ws is not None,
            send_fn=self.send_to_pc,
            label="PC Worker"
        )

    async def dispatch_tool_to_y9a(self, request: ToolCallRequestPayload) -> ToolCallResponsePayload:
        """Sends tool call to Huawei Y9a Worker and awaits the correlated response."""
        return await self._dispatch_tool_to_worker(
            request=request,
            target_device=DeviceType.Y9A_WORKER,
            online=self.is_y9a_online() and self.y9a_worker_ws is not None,
            send_fn=self.send_to_y9a,
            label="Huawei Y9a Worker"
        )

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
    try:
        await whatsapp_bridge.start()
    except Exception as e:
        logger.error(f"Failed to start WhatsApp bridge on Render: {e}")
    yield
    try:
        await whatsapp_bridge.stop()
    except Exception:
        pass
    logger.info("=== Mixed Jarvis Cloud Relay Shutting Down ===")


app = FastAPI(
    title="Mixed Jarvis Cloud Relay",
    description="Stateless 24/7 AI Router, Communication Switchboard & Dynamic Web Page Host",
    version="2.0.0",
    docs_url="/swagger",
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

DOWNLOADS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")
os.makedirs(DOWNLOADS_DIR, exist_ok=True)


@app.get("/", response_class=HTMLResponse)
@app.get("/vault", response_class=HTMLResponse)
@app.get("/dashboard", response_class=HTMLResponse)
async def serve_master_portal():
    """
    Renders the Master Web Vault Dashboard.
    Provides complete web access to Phone, PC C: Drive, and 1TB WD Drive.
    """
    return HTMLResponse(content=render_master_portal_html(
        pc_online=hub.is_pc_online(),
        phone_online=len(hub.android_clients) > 0,
        external_url=RENDER_EXTERNAL_URL
    ))


@app.get("/docs", response_class=HTMLResponse)
@app.get("/legal", response_class=HTMLResponse)
@app.get("/documents", response_class=HTMLResponse)
async def serve_legal_portal(tab: str = "report"):
    """
    Renders the dedicated Legal Documents, Academic Report, and Compliance Hub.
    """
    return HTMLResponse(content=render_legal_docs_portal_html(active_tab=tab))


@app.get("/docs/{slug}", response_class=HTMLResponse)
async def serve_legal_doc_page(slug: str):
    """Direct route for individual legal documents."""
    tab_map = {
        "report": "report",
        "whitepaper": "report",
        "mociip": "mociip",
        "cr": "mociip",
        "commercial-registration": "mociip",
        "contractor": "contractor",
        "contractor-terms": "contractor",
        "terms": "contractor",
        "install": "apps",
        "apps": "apps",
        "apks": "apps"
    }
    tab = tab_map.get(slug.lower(), "report")
    return HTMLResponse(content=render_legal_docs_portal_html(active_tab=tab))


@app.get("/downloads/{filename}")
async def serve_download_file(filename: str):
    """Serves downloadable PDFs, APKs, videos, and raw data files."""
    file_path = os.path.join(DOWNLOADS_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    media_type = "application/octet-stream"
    if filename.endswith(".pdf"):
        media_type = "application/pdf"
    elif filename.endswith(".apk"):
        media_type = "application/vnd.android.package-archive"
    elif filename.endswith(".mp4"):
        media_type = "video/mp4"
    elif filename.endswith(".html"):
        media_type = "text/html"
    elif filename.endswith(".json"):
        media_type = "application/json"

    return FileResponse(file_path, media_type=media_type, filename=filename)


def _classify_ext(ext: str) -> str:
    ext = (ext or "").lower().lstrip(".")
    if ext in {"mp4", "mkv", "avi", "mov", "webm"}:
        return "video"
    if ext in {"pdf", "docx", "doc", "txt", "md", "pptx", "xlsx"}:
        return "document"
    if ext in {"apk", "aab", "exe", "msi"}:
        return "apk"
    return "raw"


@app.get("/api/vault/files")
async def api_vault_files(device: str = "ALL", ftype: str = "ALL", q: str = "", limit: int = 80):
    """
    Live Multi-Device Storage API.
    If PC Worker is online, queries D:\\JarvisVault\\jarvis_memory.db across PHONE, PC_C, and WD_1TB.
    Always includes hosted artifacts in cloud_render/downloads/ as well.
    """
    live_items: List[Dict[str, Any]] = []
    pc_online = hub.is_pc_online()

    if pc_online:
        try:
            res = await hub.dispatch_tool_to_pc(
                ToolCallRequestPayload(
                    call_id=f"web_files_{uuid.uuid4().hex[:8]}",
                    session_id="web_vault",
                    tool_name="search_unified_files",
                    arguments={
                        "query": q or None,
                        "device_filter": None if device == "ALL" else device.upper(),
                        "limit": limit
                    },
                    timeout_seconds=15
                )
            )
            if res.success and isinstance(res.result, list):
                for row in res.result:
                    ext = row.get("file_extension") or os.path.splitext(row.get("file_name", ""))[1].lstrip(".")
                    item_type = _classify_ext(ext)
                    if ftype != "ALL" and item_type != ftype:
                        continue
                    fpath = row.get("file_path", "")
                    dev = (row.get("device") or "WD_1TB").upper()
                    live_items.append({
                        "name": row.get("file_name") or os.path.basename(fpath),
                        "device": dev,
                        "device_label": "Galaxy S26 Ultra" if dev == "PHONE" else ("WD 1TB (D:)" if dev == "WD_1TB" else "Windows PC (C:)"),
                        "type": item_type,
                        "extension": ext,
                        "path": fpath,
                        "size_bytes": row.get("size_bytes", 0),
                        "url": f"/api/vault/preview?path={fpath}",
                        "source": "live_pc"
                    })
        except Exception as e:
            logger.warning(f"Live vault query failed: {e}")

    # Include hosted downloads in cloud_render/downloads
    hosted_items: List[Dict[str, Any]] = []
    if os.path.exists(DOWNLOADS_DIR):
        for fname in os.listdir(DOWNLOADS_DIR):
            fp = os.path.join(DOWNLOADS_DIR, fname)
            if not os.path.isfile(fp):
                continue
            ext = os.path.splitext(fname)[1].lstrip(".")
            item_type = _classify_ext(ext)
            if q and q.lower() not in fname.lower():
                continue
            if ftype != "ALL" and item_type != ftype:
                continue
            dev = "PHONE" if fname == "JARVIS.apk" else "WD_1TB"
            if device != "ALL" and dev != device.upper():
                continue
            hosted_items.append({
                "name": fname,
                "device": dev,
                "device_label": "Cloud Hosted • Galaxy S26" if dev == "PHONE" else "Cloud Hosted • WD 1TB",
                "type": item_type,
                "extension": ext,
                "path": f"/downloads/{fname}",
                "size_bytes": os.path.getsize(fp),
                "url": f"/downloads/{fname}",
                "source": "cloud_hosted"
            })

    return {
        "pc_online": pc_online,
        "phone_online": len(hub.android_clients) > 0,
        "count": len(live_items) + len(hosted_items),
        "files": hosted_items + live_items
    }


@app.get("/api/vault/dir")
async def api_vault_list_dir(path: str = ""):
    """Browses any directory live on Windows PC C: or 1TB WD Drive D: via PC Worker."""
    if not hub.is_pc_online():
        return JSONResponse(status_code=503, content={"error": "PC Worker is offline. Start MixedJarvisWorker.exe on PC."})
    res = await hub.dispatch_tool_to_pc(
        ToolCallRequestPayload(
            call_id=f"web_dir_{uuid.uuid4().hex[:8]}",
            session_id="web_vault",
            tool_name="list_directory_live",
            arguments={"path": path},
            timeout_seconds=15
        )
    )
    if not res.success:
        raise HTTPException(status_code=500, detail=res.error or "Directory listing failed")
    return res.result


@app.get("/api/vault/preview")
async def api_vault_preview_file(path: str, mode: str = "auto", download: bool = False):
    """
    Streams/previews ANY file (video, PDF, raw text/JSON/code, image) directly from PC or 1TB WD Drive over WebSocket.
    """
    if not hub.is_pc_online():
        raise HTTPException(status_code=503, detail="PC Worker is offline. Connect MixedJarvisWorker.exe to view live PC/1TB files.")

    res = await hub.dispatch_tool_to_pc(
        ToolCallRequestPayload(
            call_id=f"web_prev_{uuid.uuid4().hex[:8]}",
            session_id="web_vault",
            tool_name="read_file_preview",
            arguments={"file_path": path, "max_bytes": 10 * 1024 * 1024},
            timeout_seconds=30
        )
    )
    if not res.success or not isinstance(res.result, dict):
        raise HTTPException(status_code=500, detail=res.error or "Failed to read file")

    data = res.result
    if "error" in data:
        raise HTTPException(status_code=404, detail=data["error"])

    if mode == "json":
        return data

    fname = data.get("file_name", os.path.basename(path))
    guessed_mime, _ = mimetypes.guess_type(fname)
    mime = guessed_mime or "application/octet-stream"

    if data.get("mode") == "text":
        raw_bytes = data.get("content", "").encode("utf-8")
        headers = {"Content-Disposition": f'attachment; filename="{fname}"'} if download else {}
        return Response(content=raw_bytes, media_type=mime if not download else "application/octet-stream", headers=headers)

    raw_bytes = base64.b64decode(data.get("data_base64", ""))
    headers = {"Content-Disposition": f'attachment; filename="{fname}"'} if download else {"Content-Disposition": f'inline; filename="{fname}"'}
    return Response(content=raw_bytes, media_type=mime, headers=headers)


@app.post("/api/vault/scan")
async def api_vault_scan():
    """Triggers a live rescan of PC C:, 1TB WD Drive D:, and connected Android phone."""
    # Trigger native Android bridge scan if phone is connected
    if hub.android_clients:
        await hub.send_to_android(
            BaseEnvelope(
                message_type=MessageType.MOBILE_SCAN_REQUEST,
                source_device=DeviceType.CLOUD_RELAY,
                target_device=DeviceType.ANDROID_CLIENT,
                payload={"requested_by": "web_portal"}
            )
        )
    if not hub.is_pc_online():
        return {"success": False, "phone_scan_triggered": bool(hub.android_clients), "error": "PC Worker is offline"}

    res = await hub.dispatch_tool_to_pc(
        ToolCallRequestPayload(
            call_id=f"web_scan_{uuid.uuid4().hex[:8]}",
            session_id="web_vault",
            tool_name="scan_and_index_storage",
            arguments={},
            timeout_seconds=60
        )
    )
    return {"success": res.success, "result": res.result, "error": res.error, "phone_scan_triggered": bool(hub.android_clients)}


@app.post("/api/legal/create")
async def api_create_legal_document_page(data: Dict[str, Any] = Body(...)):
    """
    Creates and persists a standalone Legal / Document page with printable PDF export
    and multi-format downloads, served at /p/{slug} and listed on /legal.
    """
    title = (data.get("title") or "Untitled Legal Document").strip()
    category = (data.get("category") or "Legal Agreement").strip()
    body_text = (data.get("content") or "").strip()
    slug = (data.get("slug") or f"doc-{uuid.uuid4().hex[:6]}").strip().lower().replace(" ", "-")
    raw_html_body = body_text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} — Official Legal Document</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @media print {{
            .no-print {{ display: none !important; }}
            body {{ background: #fff !important; color: #000 !important; }}
        }}
    </style>
</head>
<body class="bg-[#050811] text-slate-100 min-h-screen p-6">
    <div class="max-w-4xl mx-auto space-y-6">
        <div class="no-print flex flex-wrap items-center justify-between gap-3 bg-slate-900/90 border border-slate-800 p-4 rounded-2xl">
            <a href="/legal" class="text-xs font-semibold text-cyan-400 hover:underline">&larr; Back to Legal Hub</a>
            <div class="flex items-center gap-2">
                <button onclick="window.print()" class="px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold rounded-xl">Download / Print PDF</button>
                <a href="data:text/plain;charset=utf-8,{body_text.replace('%', '%25').replace('#', '%23').replace(chr(10), '%0A')}" download="{slug}.txt" class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-bold rounded-xl">Download TXT</a>
                <a href="data:text/html;charset=utf-8," onclick="this.href='data:text/html;charset=utf-8,'+encodeURIComponent(document.documentElement.outerHTML)" download="{slug}.html" class="px-4 py-2 bg-indigo-600/30 hover:bg-indigo-600/50 text-indigo-300 text-xs font-bold rounded-xl">Download HTML</a>
            </div>
        </div>
        <article class="bg-slate-900/80 border border-slate-800 rounded-2xl p-8 space-y-4 shadow-2xl">
            <div class="border-b border-slate-800 pb-4">
                <span class="text-[11px] uppercase tracking-wider font-bold text-emerald-400">{category}</span>
                <h1 class="text-2xl font-black text-white mt-1">{title}</h1>
            </div>
            <div class="text-sm text-slate-300 leading-relaxed">{raw_html_body}</div>
        </article>
    </div>
</body>
</html>"""

    PUBLISHED_PAGES[slug] = {
        "slug": slug,
        "title": title,
        "category": category,
        "html_content": html,
        "created_at": time.time()
    }
    try:
        with open(os.path.join(PUBLISHED_PAGES_DIR, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(html)
    except Exception as e:
        logger.error(f"Failed saving legal doc page: {e}")

    return {"success": True, "slug": slug, "url": f"/p/{slug}", "title": title}


@app.get("/api/legal/list")
async def api_list_legal_documents():
    """Lists all persisted custom document pages on disk and in memory."""
    docs = []
    seen = set()
    for slug, meta in PUBLISHED_PAGES.items():
        docs.append({"slug": slug, "title": meta.get("title", slug), "url": f"/p/{slug}"})
        seen.add(slug)
    if os.path.exists(PUBLISHED_PAGES_DIR):
        for fn in sorted(os.listdir(PUBLISHED_PAGES_DIR)):
            if fn.endswith(".html"):
                s = fn[:-5]
                if s not in seen:
                    docs.append({"slug": s, "title": s.replace("-", " ").title(), "url": f"/p/{s}"})
    return {"documents": docs}


# =====================================================================
# WEB PC DASHBOARD, LIVE SCREEN & REMOTE TASK PUSH NOTIFICATIONS
# =====================================================================

PC_REMOTE_TASKS: Dict[str, Dict[str, Any]] = {}
PC_NOTIFICATIONS: List[Dict[str, Any]] = []


async def _push_pc_notification_to_mobile(title: str, message: str, task_id: str, status: str = "completed"):
    """Records notification for mobile polling AND pushes instant WebSocket event to connected Android apps."""
    notif = {
        "id": f"notif_{uuid.uuid4().hex[:10]}",
        "task_id": task_id,
        "title": title,
        "message": message,
        "status": status,
        "timestamp": time.time(),
    }
    PC_NOTIFICATIONS.insert(0, notif)
    if len(PC_NOTIFICATIONS) > 50:
        del PC_NOTIFICATIONS[50:]

    if hub.android_clients:
        envelope = BaseEnvelope(
            message_type=MessageType.SYSTEM_STATUS,
            source_device=DeviceType.CLOUD_RELAY,
            target_device=DeviceType.ANDROID_CLIENT,
            session_id=task_id,
            payload={
                "event": "PC_TASK_COMPLETE",
                **notif,
            }
        )
        await hub.send_to_android(envelope)


@app.get("/pc", response_class=HTMLResponse)
async def serve_web_pc_dashboard():
    """Renders the Web PC Control Center & Live Screen Monitor."""
    return HTMLResponse(content=render_pc_dashboard_html(
        pc_online=hub.is_pc_online(),
        external_url=RENDER_EXTERNAL_URL
    ))


@app.get("/api/pc/screen")
async def api_pc_live_screen(quality: int = 65, width: int = 1280, save: bool = False, raw: bool = False):
    """Captures a live frame from Windows 11 Acer Aspire 3 via PC Worker WebSocket."""
    if not hub.is_pc_online():
        return JSONResponse(status_code=503, content={"success": False, "error": "PC Worker is offline. Run MixedJarvisWorker.exe on PC."})

    res = await hub.dispatch_tool_to_pc(
        ToolCallRequestPayload(
            call_id=f"scr_{uuid.uuid4().hex[:8]}",
            session_id="web_pc_screen",
            tool_name="capture_screen",
            arguments={"quality": quality, "max_width": width, "save_to_disk": save},
            timeout_seconds=15
        )
    )
    if not res.success or not isinstance(res.result, dict):
        return JSONResponse(status_code=500, content={"success": False, "error": res.error or "Screen capture failed"})

    data = res.result
    if raw and data.get("success") and data.get("image_base64"):
        jpeg = base64.b64decode(data["image_base64"])
        return Response(content=jpeg, media_type="image/jpeg")
    return data


@app.post("/api/pc/input")
async def api_pc_remote_input(data: Dict[str, Any] = Body(...)):
    """Forwards click or keystrokes from Web or Android screen preview to Windows 11."""
    if not hub.is_pc_online():
        raise HTTPException(status_code=503, detail="PC Worker is offline")

    input_type = (data.get("type") or "click").lower()
    if input_type == "keys":
        res = await hub.dispatch_tool_to_pc(
            ToolCallRequestPayload(
                call_id=f"key_{uuid.uuid4().hex[:8]}",
                session_id="web_pc_input",
                tool_name="remote_key_input",
                arguments={"text": data.get("text", ""), "press_enter": bool(data.get("press_enter", False))},
                timeout_seconds=15
            )
        )
    else:
        res = await hub.dispatch_tool_to_pc(
            ToolCallRequestPayload(
                call_id=f"clk_{uuid.uuid4().hex[:8]}",
                session_id="web_pc_input",
                tool_name="remote_mouse_click",
                arguments={
                    "x_norm": float(data.get("x_norm", 0.5)),
                    "y_norm": float(data.get("y_norm", 0.5)),
                    "button": data.get("button", "left"),
                    "double_click": bool(data.get("double_click", False)),
                },
                timeout_seconds=15
            )
        )
    return {"success": res.success, "result": res.result, "error": res.error}


@app.post("/api/pc/powershell")
async def api_pc_powershell(data: Dict[str, Any] = Body(...)):
    """Executes a direct PowerShell command on Windows 11 without LLM overhead."""
    if not hub.is_pc_online():
        return JSONResponse(status_code=503, content={"error": "PC Worker is offline"})
    cmd = (data.get("command") or "").strip()
    if not cmd:
        raise HTTPException(status_code=400, detail="Missing PowerShell command")
    res = await hub.dispatch_tool_to_pc(
        ToolCallRequestPayload(
            call_id=f"ps_{uuid.uuid4().hex[:8]}",
            session_id="web_pc_ps",
            tool_name="execute_powershell",
            arguments={"command": cmd},
            timeout_seconds=60
        )
    )
    if res.success and isinstance(res.result, dict):
        return res.result
    return {"stdout": "", "stderr": res.error or "Execution failed"}


async def _execute_remote_pc_task_bg(task_id: str, prompt: str, session_id: str):
    """Runs autonomous PC Jarvis task via AIRouter and sends mobile push alert when finished."""
    PC_REMOTE_TASKS[task_id]["status"] = "running"
    try:
        cmd = CommandRequestPayload(
            session_id=session_id,
            prompt=f"[REMOTE PC TASK FROM USER PHONE/WEB] Execute this directly on the Windows 11 PC using PC tools: {prompt}",
            prefer_frontier=True
        )
        final_res = await router.run_autonomous_loop(cmd)
        summary = final_res.content or final_res.text_response or "Task finished on PC."
        status = "completed" if final_res.success else "failed"
        PC_REMOTE_TASKS[task_id].update({
            "status": status,
            "summary": summary[:1200],
            "tools_executed": final_res.tools_executed,
            "completed_at": time.time(),
        })
        await _push_pc_notification_to_mobile(
            title="PC Jarvis Task Complete" if status == "completed" else "PC Jarvis Task Issue",
            message=summary[:240],
            task_id=task_id,
            status=status,
        )
    except Exception as e:
        PC_REMOTE_TASKS[task_id].update({
            "status": "failed",
            "summary": f"Error: {e}",
            "completed_at": time.time(),
        })
        await _push_pc_notification_to_mobile(
            title="PC Jarvis Task Failed",
            message=str(e)[:200],
            task_id=task_id,
            status="failed",
        )


@app.post("/api/pc/task")
async def api_submit_pc_task(data: Dict[str, Any] = Body(...)):
    """Submits a remote task to PC Jarvis from Android App or Web PC Desk, with push alert on completion."""
    prompt = (data.get("prompt") or "").strip()
    if not prompt:
        raise HTTPException(status_code=400, detail="Prompt is required")
    task_id = f"pctask_{uuid.uuid4().hex[:8]}"
    session_id = data.get("session_id") or task_id
    run_async = bool(data.get("run_async", True))

    PC_REMOTE_TASKS[task_id] = {
        "task_id": task_id,
        "session_id": session_id,
        "prompt": prompt,
        "status": "queued",
        "summary": "Dispatching to Acer Aspire 3...",
        "created_at": time.time(),
        "completed_at": None,
    }

    if run_async:
        asyncio.create_task(_execute_remote_pc_task_bg(task_id, prompt, session_id))
        return {"accepted": True, "task_id": task_id, "status": "running"}

    await _execute_remote_pc_task_bg(task_id, prompt, session_id)
    return PC_REMOTE_TASKS[task_id]


@app.get("/api/pc/tasks")
async def api_list_pc_tasks():
    """Returns recent remote PC tasks ordered newest first."""
    items = sorted(PC_REMOTE_TASKS.values(), key=lambda x: x.get("created_at", 0), reverse=True)
    return {"tasks": items[:25]}


@app.get("/api/pc/notifications")
async def api_get_pc_notifications(since: float = 0.0):
    """Returns PC completion push notifications newer than `since` timestamp."""
    fresh = [n for n in PC_NOTIFICATIONS if n.get("timestamp", 0) > since]
    return {"notifications": fresh, "server_time": time.time()}


# =====================================================================
# HUAWEI Y9A HEADLESS WORKER NODE APIS (CLOUD RELAY BRIDGE)
# =====================================================================

Y9A_REMOTE_TASKS: Dict[str, Dict[str, Any]] = {}


@app.get("/api/y9a/health")
async def api_y9a_health():
    """Returns live telemetry and status for the connected Huawei Y9a headless node."""
    return {
        "online": hub.is_y9a_online(),
        "last_seen_seconds_ago": round(time.time() - hub.y9a_last_seen, 1) if hub.y9a_last_seen > 0 else None,
        "metadata": hub.y9a_worker_info,
    }


@app.get("/api/y9a/screen")
async def api_y9a_screen(quality: int = 60, width: int = 720, save: bool = False):
    """Captures a live frame from Huawei Y9a MediaProjection virtual display."""
    if not hub.is_y9a_online():
        return JSONResponse(status_code=503, content={"success": False, "error": "Huawei Y9a Worker is offline."})

    res = await hub.dispatch_tool_to_y9a(
        ToolCallRequestPayload(
            call_id=f"y9a_scr_{uuid.uuid4().hex[:8]}",
            session_id="y9a_screen",
            tool_name="capture_screen",
            arguments={"quality": quality, "max_width": width, "save": save},
            timeout_seconds=12
        )
    )
    if not res.success or not isinstance(res.result, dict):
        return JSONResponse(status_code=500, content={"success": False, "error": res.error or "Y9a screen capture failed"})
    return res.result


@app.post("/api/y9a/input")
async def api_y9a_input(data: Dict[str, Any] = Body(...)):
    """Forwards touch tap, swipe, text injection, or hardware button trigger to Huawei Y9a."""
    if not hub.is_y9a_online():
        raise HTTPException(status_code=503, detail="Huawei Y9a Worker is offline")

    input_type = (data.get("type") or "tap").lower()
    tool_map = {
        "tap": ("remote_tap", {"x_norm": float(data.get("x_norm", 0.5)), "y_norm": float(data.get("y_norm", 0.5))}),
        "swipe": ("remote_swipe", {
            "x1_norm": float(data.get("x1_norm", 0.5)),
            "y1_norm": float(data.get("y1_norm", 0.7)),
            "x2_norm": float(data.get("x2_norm", 0.5)),
            "y2_norm": float(data.get("y2_norm", 0.3)),
            "duration_ms": int(data.get("duration_ms", 280)),
        }),
        "keys": ("remote_keys", {"text": data.get("text", ""), "press_enter": bool(data.get("press_enter", True))}),
        "hardware_key": ("hardware_key", {"key": str(data.get("key", "HOME")).upper()}),
    }
    tool_name, args = tool_map.get(input_type, tool_map["tap"])
    res = await hub.dispatch_tool_to_y9a(
        ToolCallRequestPayload(
            call_id=f"y9a_in_{uuid.uuid4().hex[:8]}",
            session_id="y9a_input",
            tool_name=tool_name,
            arguments=args,
            timeout_seconds=12
        )
    )
    return {"success": res.success, "result": res.result, "error": res.error}


@app.get("/api/y9a/files")
async def api_y9a_files(path: str = "~/server/apks"):
    """Lists files/APKs inside Termux ~/server/apks or shared storage on Huawei Y9a."""
    if not hub.is_y9a_online():
        return JSONResponse(status_code=503, content={"success": False, "error": "Huawei Y9a Worker is offline"})
    res = await hub.dispatch_tool_to_y9a(
        ToolCallRequestPayload(
            call_id=f"y9a_fs_{uuid.uuid4().hex[:8]}",
            session_id="y9a_files",
            tool_name="list_files",
            arguments={"path": path},
            timeout_seconds=15
        )
    )
    if res.success and isinstance(res.result, dict):
        return res.result
    return {"success": False, "error": res.error or "Failed listing Y9a files"}


async def _run_y9a_task_bg(task_id: str, prompt: str):
    """Translates natural language or direct bash commands into Y9a Termux execution and sends push alert."""
    Y9A_REMOTE_TASKS[task_id]["status"] = "running"
    try:
        shell_cmd = prompt.strip()
        if shell_cmd.startswith("bash:"):
            shell_cmd = shell_cmd[5:].strip()
        elif shell_cmd.startswith("$"):
            shell_cmd = shell_cmd[1:].strip()
        else:
            # Ask OpenRouter fast model to convert the user's request into a single Termux bash command
            llm_body = {
                "model": "qwen/qwen-2.5-7b-instruct",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Convert the user request for an Android 10 Termux server node (Huawei Y9a, user u0_a134, "
                            "home ~/server, apks ~/server/apks, shared ~/storage/shared, tmux session jarvis) into a single "
                            "safe bash command. Return ONLY the bash command, no markdown fences, no explanation."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.1
            }
            headers = {"Authorization": f"Bearer {router.openrouter_api_key}", "Content-Type": "application/json"}
            resp = await router.http_client.post("https://openrouter.ai/api/v1/chat/completions", json=llm_body, headers=headers)
            if resp.status_code == 200:
                raw_cmd = resp.json()["choices"][0]["message"]["content"].strip()
                shell_cmd = raw_cmd.strip("`").replace("bash\n", "").strip()

        res = await hub.dispatch_tool_to_y9a(
            ToolCallRequestPayload(
                call_id=f"y9a_cmd_{uuid.uuid4().hex[:8]}",
                session_id=task_id,
                tool_name="exec_termux",
                arguments={"command": shell_cmd},
                timeout_seconds=60
            )
        )
        stdout = ""
        if res.success and isinstance(res.result, dict):
            stdout = (res.result.get("stdout") or "") + (res.result.get("stderr") or "")
        summary = f"$ {shell_cmd}\n{stdout.strip() or res.error or 'Done.'}"
        status = "completed" if res.success else "failed"
        Y9A_REMOTE_TASKS[task_id].update({
            "status": status,
            "summary": summary[:1600],
            "completed_at": time.time(),
        })
        await _push_pc_notification_to_mobile(
            title="Huawei Y9a Task Complete" if status == "completed" else "Huawei Y9a Task Failed",
            message=summary[:240],
            task_id=task_id,
            status=status,
        )
    except Exception as e:
        Y9A_REMOTE_TASKS[task_id].update({"status": "failed", "summary": str(e), "completed_at": time.time()})
        await _push_pc_notification_to_mobile("Huawei Y9a Task Error", str(e)[:200], task_id, "failed")


@app.post("/api/y9a/task")
async def api_submit_y9a_task(data: Dict[str, Any] = Body(...)):
    """Submits a remote task or bash command to the Huawei Y9a headless node."""
    prompt = (data.get("prompt") or "").strip()
    if not prompt:
        raise HTTPException(status_code=400, detail="Prompt is required")
    task_id = f"y9atask_{uuid.uuid4().hex[:8]}"
    run_async = bool(data.get("run_async", True))
    Y9A_REMOTE_TASKS[task_id] = {
        "task_id": task_id,
        "prompt": prompt,
        "status": "queued",
        "summary": "Dispatching to Huawei Y9a...",
        "created_at": time.time(),
        "completed_at": None,
    }
    if run_async:
        asyncio.create_task(_run_y9a_task_bg(task_id, prompt))
        return {"accepted": True, "task_id": task_id, "status": "running"}
    await _run_y9a_task_bg(task_id, prompt)
    return Y9A_REMOTE_TASKS[task_id]


@app.get("/api/y9a/tasks")
async def api_list_y9a_tasks():
    """Returns recent Huawei Y9a tasks newest first."""
    items = sorted(Y9A_REMOTE_TASKS.values(), key=lambda x: x.get("created_at", 0), reverse=True)
    return {"tasks": items[:25]}


@app.get("/deck", response_class=HTMLResponse)
async def serve_stream_deck_ui():
    """Renders the WebDeck-style online Stream Deck UI for Huawei Y9a / browser."""
    return HTMLResponse(content=render_stream_deck_html(
        pc_online=hub.is_pc_online(),
        y9a_online=hub.is_y9a_online(),
        external_url=RENDER_EXTERNAL_URL
    ))


@app.post("/api/call/trigger")
async def api_trigger_jarvis_call(data: Dict[str, Any] = Body(...)):
    """Triggers a live JARVIS incoming voice call alert on Samsung S26 Ultra."""
    call_id = f"call_{uuid.uuid4().hex[:8]}"
    title = data.get("title") or "JARVIS Alert Call"
    message = data.get("message") or "Update from your JARVIS network."
    category = data.get("category") or "ALERT"
    source = data.get("source") or "CLOUD_RELAY"
    notif = {
        "id": call_id,
        "event": "JARVIS_CALL",
        "title": title,
        "message": message,
        "category": category,
        "source": source,
        "status": "ringing",
        "timestamp": time.time(),
    }
    PC_NOTIFICATIONS.insert(0, notif)
    if len(PC_NOTIFICATIONS) > 50:
        del PC_NOTIFICATIONS[50:]

    if hub.android_clients:
        envelope = BaseEnvelope(
            message_type=MessageType.SYSTEM_STATUS,
            source_device=DeviceType.CLOUD_RELAY,
            target_device=DeviceType.ANDROID_CLIENT,
            session_id=call_id,
            payload=notif,
        )
        await hub.send_to_android(envelope)
    return {"ok": True, "call_id": call_id, "android_connected": bool(hub.android_clients)}


@app.post("/api/y9a/action")
async def api_y9a_action(data: Dict[str, Any] = Body(...)):
    """Proxies any Y9aFeatureHub action over Cloud Relay to Huawei Y9a."""
    if not hub.is_y9a_online():
        return JSONResponse(status_code=503, content={"ok": False, "error": "Huawei Y9a Worker is offline."})
    tool = (data.get("tool") or "").strip()
    args = data.get("args") or {}
    if not tool:
        raise HTTPException(status_code=400, detail="tool is required")
    res = await hub.dispatch_tool_to_y9a(
        ToolCallRequestPayload(
            call_id=f"y9a_act_{uuid.uuid4().hex[:8]}",
            session_id="y9a_action",
            tool_name=tool,
            arguments=args if isinstance(args, dict) else {},
            timeout_seconds=30,
        )
    )
    if res.success and isinstance(res.result, dict):
        return res.result
    return {"ok": False, "error": res.error or "Y9a action failed"}


@app.post("/api/s26/macro")
async def api_s26_macro(data: Dict[str, Any] = Body(...)):
    """Dispatches a macro or JARVIS command from Stream Deck / PC to Samsung S26 Ultra."""
    action = (data.get("action") or "").strip()
    arg = (data.get("arg") or "").strip()
    if not action:
        raise HTTPException(status_code=400, detail="action is required")
    if not hub.android_clients:
        return JSONResponse(status_code=503, content={"ok": False, "error": "Samsung S26 Ultra is offline from Cloud Relay."})
    envelope = BaseEnvelope(
        message_type=MessageType.SYSTEM_STATUS,
        source_device=DeviceType.CLOUD_RELAY,
        target_device=DeviceType.ANDROID_CLIENT,
        session_id=f"s26_{uuid.uuid4().hex[:8]}",
        payload={"action": action, "arg": arg},
    )
    # Also send as explicit S26_MACRO message_type
    macro_env = BaseEnvelope(
        message_type="S26_MACRO",
        source_device=DeviceType.CLOUD_RELAY,
        target_device=DeviceType.ANDROID_CLIENT,
        session_id=envelope.session_id,
        payload={"action": action, "arg": arg},
    )
    await hub.send_to_android(macro_env)
    return {"ok": True, "action": action, "delivered": True}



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
        "y9a_worker": {
            "online": hub.is_y9a_online(),
            "last_seen_seconds_ago": round(time.time() - hub.y9a_last_seen, 1) if hub.y9a_last_seen > 0 else None,
            "metadata": hub.y9a_worker_info
        },
        "android_clients": {
            "count": len(hub.android_clients),
            "clients": list(hub.android_client_info.values())
        },
        "published_pages_count": len(PUBLISHED_PAGES)
    }


PUBLISHED_PAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "published_pages")
os.makedirs(PUBLISHED_PAGES_DIR, exist_ok=True)


@app.get("/p/{slug}", response_class=HTMLResponse)
async def serve_published_page(slug: str):
    """
    Dynamically serves generated responsive HTML/Tailwind pages
    (e.g., PC build guides, deep research reports) created by Jarvis.
    Checks memory cache first, then persistent disk storage.
    """
    # 1. Check in-memory dictionary
    if slug in PUBLISHED_PAGES:
        html = PUBLISHED_PAGES[slug].get("html_content", "") or PUBLISHED_PAGES[slug].get("html", "")
        if html:
            return HTMLResponse(content=html, status_code=200)

    # 2. Check persistent disk storage
    disk_path = os.path.join(PUBLISHED_PAGES_DIR, f"{slug}.html")
    if os.path.exists(disk_path):
        try:
            with open(disk_path, "r", encoding="utf-8") as f:
                return HTMLResponse(content=f.read(), status_code=200)
        except Exception as e:
            logger.error(f"Error reading published page from disk: {e}")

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
        <p class="text-slate-400 text-sm mb-6">The research page with slug <span class="font-mono text-cyan-400">"{slug}"</span> could not be found.</p>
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

    # Save to persistent disk
    try:
        disk_path = os.path.join(PUBLISHED_PAGES_DIR, f"{payload.slug}.html")
        with open(disk_path, "w", encoding="utf-8") as f:
            f.write(payload.html_content)
    except Exception as e:
        logger.error(f"Failed to persist page to disk: {e}")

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

# Hardcoded Master Admin: Khxzi (+968 95956361)
WHATSAPP_MASTER_ADMIN = {
    "phone_number": "96895956361",
    "contact_name": "Khxzi (Owner & Master Admin)",
    "role": "MASTER_ADMIN",
    "notes": "Full autonomous Jarvis handover, PC operator tools, and 1TB storage vault"
}


@app.get("/api/whatsapp/status")
async def get_whatsapp_status():
    """Returns real WhatsApp Web multi-device bot status from Baileys engine."""
    return await whatsapp_bridge.get_status()


@app.post("/api/whatsapp/pair")
async def request_whatsapp_pairing_code(data: Dict[str, Any] = Body(...)):
    """Requests official 8-character WhatsApp Phone Number Pairing Code for number 77956361."""
    phone = data.get("phone_number", "96877956361")
    return await whatsapp_bridge.request_pairing_code(phone)


@app.get("/api/whatsapp/permissions")
async def list_whatsapp_permissions():
    """Returns Master Admin (Khxzi) and allowed friend contacts."""
    return await whatsapp_bridge.get_permissions()


@app.post("/api/whatsapp/permissions")
async def add_whatsapp_permission(data: Dict[str, Any] = Body(...)):
    """Grants or updates access permission for a phone number."""
    phone = data.get("phone_number", "")
    name = data.get("contact_name", "Friend")
    role = data.get("role", "FRIEND_CHILL")
    return await whatsapp_bridge.add_permission(phone, name, role)


@app.get("/whatsapp", response_class=HTMLResponse)
async def whatsapp_dashboard_page():
    """
    Live WhatsApp Web Multi-Device Dashboard on Render.
    Allows Khxzi to view bot status, generate real official pairing codes, and link devices.
    """
    html = """<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mixed Jarvis — WhatsApp Web Hub</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Plus Jakarta Sans', sans-serif; }
        .font-mono { font-family: 'JetBrains Mono', monospace; }
        .glow { box-shadow: 0 0 40px -10px rgba(16, 185, 129, 0.3); }
        .glow-code { text-shadow: 0 0 20px rgba(52, 211, 153, 0.6); }
    </style>
</head>
<body class="bg-[#0b0f17] text-slate-100 min-h-screen flex flex-col items-center justify-center p-4">
    <div class="max-w-xl w-full bg-[#131b2b] border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-2xl glow">
        <!-- Header -->
        <div class="flex items-center justify-between pb-6 border-b border-slate-800">
            <div class="flex items-center space-x-3">
                <div class="w-12 h-12 rounded-xl bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400">
                    <svg class="w-6 h-6" fill="currentColor" viewBox="0 0 24 24"><path d="M12.031 6.172c-3.181 0-5.767 2.586-5.768 5.766-.001 1.298.38 2.27 1.019 3.287l-.711 2.598 2.664-.698c.969.586 1.848.883 2.796.883 3.182 0 5.768-2.587 5.768-5.766.001-3.181-2.585-5.77-5.768-5.77zm0-2.172c4.379 0 7.938 3.559 7.938 7.938 0 4.38-3.559 7.939-7.938 7.939-1.348 0-2.619-.344-3.738-.951l-4.293 1.124 1.146-4.186c-.699-1.18-1.077-2.541-1.077-3.926 0-4.379 3.56-7.938 7.962-7.938z"/></svg>
                </div>
                <div>
                    <h1 class="text-xl font-bold tracking-tight text-white flex items-center gap-2">
                        WhatsApp Web Bridge
                        <span id="status-badge" class="px-2.5 py-0.5 text-xs font-semibold rounded-full bg-amber-500/10 text-amber-400 border border-amber-500/20">Checking...</span>
                    </h1>
                    <p class="text-xs text-slate-400">Render 24/7 Multi-Device Daemon</p>
                </div>
            </div>
            <a href="/" class="text-xs text-slate-400 hover:text-white transition">Back to Hub →</a>
        </div>

        <!-- Master Admin Callout -->
        <div class="mt-6 bg-[#0e1626] border border-cyan-500/20 rounded-xl p-4 flex items-center justify-between">
            <div>
                <p class="text-xs text-cyan-400 font-semibold uppercase tracking-wider">Hardcoded Master Admin</p>
                <p class="text-base font-bold text-white">Khxzi <span class="text-slate-400 text-sm font-normal">(+968 95956361)</span></p>
            </div>
            <span class="px-2.5 py-1 text-xs rounded-md bg-cyan-500/10 text-cyan-300 border border-cyan-500/30 font-medium">Owner</span>
        </div>

        <!-- Bot Phone & Session Info -->
        <div class="grid grid-cols-2 gap-3 mt-4 text-xs">
            <div class="bg-[#0e1626] border border-slate-800 p-3 rounded-xl">
                <span class="text-slate-400 block">Bot Number</span>
                <span class="font-bold text-sm text-slate-200">+968 77956361</span>
            </div>
            <div class="bg-[#0e1626] border border-slate-800 p-3 rounded-xl">
                <span class="text-slate-400 block">Persistent Session</span>
                <span id="session-status" class="font-bold text-sm text-slate-200">Checking...</span>
            </div>
        </div>

        <!-- Pairing Code Display -->
        <div class="mt-6 bg-[#090d16] border border-slate-800 rounded-2xl p-6 text-center">
            <p class="text-xs uppercase tracking-wider text-slate-400 font-medium mb-2">WhatsApp Official Pairing Code</p>
            <div id="code-container" class="py-4">
                <span id="pairing-code" class="font-mono text-3xl sm:text-4xl font-bold tracking-widest text-emerald-400 glow-code select-all">--------</span>
            </div>
            <p id="timer" class="text-xs text-slate-400 mt-1">Tap button below to generate official code from WhatsApp</p>
            
            <button id="btn-pair" onclick="requestNewCode()" class="mt-5 w-full py-3.5 px-4 bg-emerald-600 hover:bg-emerald-500 active:scale-[0.98] text-white font-semibold rounded-xl transition flex items-center justify-center gap-2 shadow-lg shadow-emerald-900/30">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg>
                <span>Request Real Pairing Code</span>
            </button>
        </div>

        <!-- Instructions -->
        <div class="mt-6 border-t border-slate-800 pt-5 text-xs text-slate-400 space-y-2">
            <p class="font-semibold text-slate-300">How to link your WhatsApp in 10 seconds:</p>
            <ol class="list-decimal list-inside space-y-1 pl-1">
                <li>Open WhatsApp on phone <strong class="text-white">77956361</strong></li>
                <li>Tap <strong class="text-white">Linked Devices</strong> ➔ <strong class="text-white">Link a Device</strong></li>
                <li>Tap <strong class="text-emerald-400">"Link with phone number instead"</strong></li>
                <li>Enter the 8-character code displayed above</li>
            </ol>
            <p class="pt-2 text-[11px] text-slate-500">Session auth keys are saved to disk on Render and re-pair automatically across restarts.</p>
        </div>
    </div>

    <script>
        async function fetchStatus() {
            try {
                const res = await fetch('/api/whatsapp/status');
                const data = await res.json();
                const badge = document.getElementById('status-badge');
                const sessionSpan = document.getElementById('session-status');
                
                if (data.connected) {
                    badge.textContent = "CONNECTED (24/7)";
                    badge.className = "px-2.5 py-0.5 text-xs font-semibold rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20";
                    document.getElementById('pairing-code').textContent = "PAIRED";
                    document.getElementById('pairing-code').className = "font-mono text-3xl font-bold tracking-widest text-emerald-400";
                    document.getElementById('timer').textContent = "WhatsApp Web is active and receiving messages.";
                    document.getElementById('btn-pair').disabled = true;
                    document.getElementById('btn-pair').classList.add('opacity-50', 'cursor-not-allowed');
                } else {
                    badge.textContent = data.status === 'starting' ? "STARTING..." : "WAITING FOR LINK";
                    badge.className = "px-2.5 py-0.5 text-xs font-semibold rounded-full bg-amber-500/10 text-amber-400 border border-amber-500/20";
                    if (data.active_pairing_code && data.expires_in_seconds > 0) {
                        document.getElementById('pairing-code').textContent = data.active_pairing_code;
                        document.getElementById('timer').textContent = "Expires in " + data.expires_in_seconds + "s — Enter in WhatsApp now";
                    }
                }
                sessionSpan.textContent = data.has_saved_session ? "Saved (Auth Cached)" : "Not Created Yet";
            } catch (e) {
                console.error("Status error:", e);
            }
        }

        async function requestNewCode() {
            const btn = document.getElementById('btn-pair');
            const codeEl = document.getElementById('pairing-code');
            const timerEl = document.getElementById('timer');
            btn.disabled = true;
            btn.innerHTML = '<span>Requesting from WhatsApp servers...</span>';
            codeEl.textContent = "CONNECTING...";
            
            try {
                const res = await fetch('/api/whatsapp/pair', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ phone_number: '96877956361' })
                });
                const data = await res.json();
                if (data.success && data.code) {
                    codeEl.textContent = data.code;
                    timerEl.innerHTML = '<span class="text-emerald-400 font-semibold">Official Code: ' + data.code + '</span> (Expires in 180s)';
                } else {
                    codeEl.textContent = "FAILED";
                    timerEl.textContent = data.error || "Could not generate code. Check if already linked.";
                }
            } catch (err) {
                codeEl.textContent = "ERROR";
                timerEl.textContent = "Network error. Try again in 5 seconds.";
            } finally {
                btn.disabled = false;
                btn.innerHTML = '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg><span>Request Real Pairing Code</span>';
            }
        }

        fetchStatus();
        setInterval(fetchStatus, 4000);
    </script>
</body>
</html>
"""
    return HTMLResponse(content=html)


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
        elif device_type == DeviceType.Y9A_WORKER:
            await hub.register_y9a_worker(websocket, auth_payload.metadata)
            await hub.send_to_android(
                BaseEnvelope(
                    message_type=MessageType.AGENT_PROGRESS,
                    source_device=DeviceType.CLOUD_RELAY,
                    target_device=DeviceType.ANDROID_CLIENT,
                    payload={"step": "SYSTEM_UPDATE", "detail": "Huawei Y9a Worker Node is now ONLINE."}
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
                    "pc_worker_online": hub.is_pc_online(),
                    "y9a_worker_online": hub.is_y9a_online()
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
            elif device_type == DeviceType.Y9A_WORKER:
                hub.y9a_last_seen = time.time()

            # Handle Heartbeat
            if msg.message_type == MessageType.HEARTBEAT:
                if device_type == DeviceType.PC_WORKER and isinstance(msg.payload, dict):
                    sh = msg.payload.get("system_health") or {}
                    if isinstance(sh, dict):
                        health = hub.pc_worker_info.setdefault("health", {})
                        if "cpu_pct" in sh:
                            health.setdefault("cpu", {})["utilization_percent"] = sh["cpu_pct"]
                        if "ram_pct" in sh:
                            health.setdefault("ram", {})["percent"] = sh["ram_pct"]
                elif device_type == DeviceType.Y9A_WORKER and isinstance(msg.payload, dict):
                    sh = msg.payload.get("system_health") or {}
                    if isinstance(sh, dict):
                        hub.y9a_worker_info["health"] = sh
                await websocket.send_text(
                    BaseEnvelope(
                        message_type=MessageType.HEARTBEAT_ACK,
                        source_device=DeviceType.CLOUD_RELAY,
                        target_device=device_type,
                        payload={
                            "timestamp": time.time(),
                            "pc_online": hub.is_pc_online(),
                            "y9a_online": hub.is_y9a_online()
                        }
                    ).model_dump_json()
                )
                continue

            # Handle Tool Response from PC or Y9a Worker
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
        elif device_type == DeviceType.Y9A_WORKER:
            hub.unregister_y9a_worker()
            await hub.send_to_android(
                BaseEnvelope(
                    message_type=MessageType.AGENT_PROGRESS,
                    source_device=DeviceType.CLOUD_RELAY,
                    target_device=DeviceType.ANDROID_CLIENT,
                    payload={"step": "SYSTEM_UPDATE", "detail": "Huawei Y9a Worker Node is now OFFLINE."}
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
