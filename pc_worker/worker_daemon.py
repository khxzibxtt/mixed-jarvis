"""
Mixed Jarvis - PC Worker Daemon (Windows 11 Acer Aspire 3)
Persistent background worker connecting to Render.com Cloud Relay via WebSocket.
Owns local SQLite database (D:\\JarvisVault\\jarvis_memory.db), performs automated backups to C:\\JarvisBackup,
executes PC tools (Unified Storage, PowerShell, Hardware Health, ADB, JADX),
and runs the 10-minute Render keepalive ping loop so Render free tier never sleeps.
"""

import os
import sys
import time
import json
import base64
import logging
import asyncio
import traceback
from typing import Dict, Any, Optional
import httpx
import websockets
try:
    import psutil
except ImportError:
    psutil = None

# Ensure execution directory and its parent directories are in sys.path
_this_dir = os.path.dirname(os.path.abspath(__file__))
_tools_dir = os.path.join(_this_dir, "tools")
_parent_dir = os.path.abspath(os.path.join(_this_dir, ".."))
_grandparent_dir = os.path.abspath(os.path.join(_parent_dir, ".."))
for _p in (_this_dir, _tools_dir, _parent_dir, _grandparent_dir):
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from shared.constants import (
        DeviceType,
        MessageType,
        DEFAULT_PORT,
        DEFAULT_KEEP_ALIVE_INTERVAL,
        HEALTH_PING_INTERVAL_SECONDS,
        VAULT_DIR_PRIMARY,
        VAULT_DIR_BACKUP,
        DB_FILE_PRIMARY,
        DEFAULT_RENDER_URL,
        DEFAULT_OPENROUTER_KEY,
        PERSONAL_INTEL_DIR
    )
    from shared.protocol import (
        BaseEnvelope,
        AuthPayload,
        HeartbeatPayload,
        ToolCallRequestPayload,
        ToolCallResponsePayload,
        FileTransferInitPayload,
        FileTransferChunkPayload,
        FileTransferAckPayload,
        FileTransferCompletePayload,
        PublishedPagePayload
    )
except (ImportError, ModuleNotFoundError):
    try:
        from constants import (
            DeviceType,
            MessageType,
            DEFAULT_PORT,
            DEFAULT_KEEP_ALIVE_INTERVAL,
            HEALTH_PING_INTERVAL_SECONDS,
            VAULT_DIR_PRIMARY,
            VAULT_DIR_BACKUP,
            DB_FILE_PRIMARY,
            DEFAULT_RENDER_URL,
            DEFAULT_OPENROUTER_KEY,
            PERSONAL_INTEL_DIR
        )
        from protocol import (
            BaseEnvelope,
            AuthPayload,
            HeartbeatPayload,
            ToolCallRequestPayload,
            ToolCallResponsePayload,
            FileTransferInitPayload,
            FileTransferChunkPayload,
            FileTransferAckPayload,
            FileTransferCompletePayload,
            PublishedPagePayload
        )
    except (ImportError, ModuleNotFoundError):
        try:
            from mixed_jarvis.shared.constants import (
                DeviceType,
                MessageType,
                DEFAULT_PORT,
                DEFAULT_KEEP_ALIVE_INTERVAL,
                HEALTH_PING_INTERVAL_SECONDS,
                VAULT_DIR_PRIMARY,
                VAULT_DIR_BACKUP,
                DB_FILE_PRIMARY,
                DEFAULT_RENDER_URL,
                DEFAULT_OPENROUTER_KEY,
                PERSONAL_INTEL_DIR
            )
            from mixed_jarvis.shared.protocol import (
                BaseEnvelope,
                AuthPayload,
                HeartbeatPayload,
                ToolCallRequestPayload,
                ToolCallResponsePayload,
                FileTransferInitPayload,
                FileTransferChunkPayload,
                FileTransferAckPayload,
                FileTransferCompletePayload,
                PublishedPagePayload
            )
        except (ImportError, ModuleNotFoundError, ValueError):
            from ..shared.constants import (
                DeviceType,
                MessageType,
                DEFAULT_PORT,
                DEFAULT_KEEP_ALIVE_INTERVAL,
                HEALTH_PING_INTERVAL_SECONDS,
                VAULT_DIR_PRIMARY,
                VAULT_DIR_BACKUP,
                DB_FILE_PRIMARY,
                DEFAULT_RENDER_URL,
                DEFAULT_OPENROUTER_KEY,
                PERSONAL_INTEL_DIR
            )
            from ..shared.protocol import (
                BaseEnvelope,
                AuthPayload,
                HeartbeatPayload,
                ToolCallRequestPayload,
                ToolCallResponsePayload,
                FileTransferInitPayload,
                FileTransferChunkPayload,
                FileTransferAckPayload,
                FileTransferCompletePayload,
                PublishedPagePayload
            )

# Load DatabaseManager
try:
    from database import DatabaseManager
except (ImportError, ModuleNotFoundError):
    try:
        from pc_worker.database import DatabaseManager
    except (ImportError, ModuleNotFoundError):
        try:
            from mixed_jarvis.pc_worker.database import DatabaseManager
        except (ImportError, ModuleNotFoundError, ValueError):
            import importlib.util
            _db_path = os.path.join(_this_dir, "database.py")
            if os.path.exists(_db_path):
                _spec = importlib.util.spec_from_file_location("database", _db_path)
                _mod = importlib.util.module_from_spec(_spec)
                _spec.loader.exec_module(_mod)
                DatabaseManager = _mod.DatabaseManager
            else:
                raise

# Load Tools (StorageVaultTool, PCOperatorTool, PersonalIntelligenceEngine)
try:
    from storage_vault import StorageVaultTool
    from pc_operator import PCOperatorTool
    from personal_intelligence import PersonalIntelligenceEngine
except (ImportError, ModuleNotFoundError):
    try:
        from tools.storage_vault import StorageVaultTool
        from tools.pc_operator import PCOperatorTool
        from tools.personal_intelligence import PersonalIntelligenceEngine
    except (ImportError, ModuleNotFoundError):
        try:
            from pc_worker.tools.storage_vault import StorageVaultTool
            from pc_worker.tools.pc_operator import PCOperatorTool
            from pc_worker.tools.personal_intelligence import PersonalIntelligenceEngine
        except (ImportError, ModuleNotFoundError):
            try:
                from mixed_jarvis.pc_worker.tools.storage_vault import StorageVaultTool
                from mixed_jarvis.pc_worker.tools.pc_operator import PCOperatorTool
                from mixed_jarvis.pc_worker.tools.personal_intelligence import PersonalIntelligenceEngine
            except (ImportError, ModuleNotFoundError):
                # Direct dynamic import as fallback
                import importlib.util
                def _dyn_load(mod_name, file_name):
                    p = os.path.join(_tools_dir, file_name)
                    spec = importlib.util.spec_from_file_location(mod_name, p)
                    mod = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(mod)
                    return mod
                _sv_mod = _dyn_load("storage_vault", "storage_vault.py")
                _po_mod = _dyn_load("pc_operator", "pc_operator.py")
                _pi_mod = _dyn_load("personal_intelligence", "personal_intelligence.py")
                StorageVaultTool = _sv_mod.StorageVaultTool
                PCOperatorTool = _po_mod.PCOperatorTool
                PersonalIntelligenceEngine = _pi_mod.PersonalIntelligenceEngine

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [PCWorker] %(message)s"
)
logger = logging.getLogger("PCWorker")

JARVIS_SECRET_KEY = os.getenv("JARVIS_SECRET_KEY", "mixed_jarvis_secret_key_2026")
RENDER_URL = os.getenv("RENDER_URL", DEFAULT_RENDER_URL).rstrip("/")
# Convert HTTP URL to WebSocket URL
WS_URL = os.getenv("WS_RELAY_URL")
if not WS_URL:
    if RENDER_URL.startswith("https://"):
        WS_URL = RENDER_URL.replace("https://", "wss://") + "/ws"
    elif RENDER_URL.startswith("http://"):
        WS_URL = RENDER_URL.replace("http://", "ws://") + "/ws"
    else:
        WS_URL = f"wss://{RENDER_URL}/ws"


class PCWorkerDaemon:
    """
    Main daemon running on Windows 11 Acer Aspire 3.
    """

    def __init__(self, smoke_test: bool = False):
        self.db = DatabaseManager()
        self.storage_vault = StorageVaultTool(self.db)
        self.pc_operator = PCOperatorTool()
        self.personal_intel = PersonalIntelligenceEngine(self.db)
        self.ws: Optional[websockets.WebSocketClientProtocol] = None
        self.is_running = True
        self.http_client = httpx.AsyncClient(timeout=30.0) if not smoke_test else None

        # Verify dashboard module loads cleanly
        try:
            from dashboard import start_pc_dashboard_server
        except (ImportError, ModuleNotFoundError):
            from pc_worker.dashboard import start_pc_dashboard_server

        if smoke_test:
            self.dashboard_server = None
            return

        self.perform_zero_config_setup()

        # Start Local PC Web Dashboard GUI on port 7890 (auto-opens in browser)
        try:
            self.dashboard_server = start_pc_dashboard_server(self, port=7890, auto_open=True)
        except Exception as e:
            logger.warning(f"Could not start local PC dashboard: {e}")
            self.dashboard_server = None

    def perform_zero_config_setup(self):
        r"""
        Zero-config first-run auto-setup:
        1. Creates all required folders on D:\ (1TB WD Drive) and C:\ (Local Backup).
        2. Configures Windows Task Scheduler silently so the user never has to manually start Jarvis.
        """
        logger.info("Verifying Zero-Config Auto-Setup on host...")
        
        directories = [
            r"D:\JarvisVault",
            r"D:\JarvisVault\PersonalIntelligence",
            r"D:\JarvisVault\PersonalIntelligence\UserDossier",
            r"D:\JarvisVault\PersonalIntelligence\ExtractedKnowledge",
            r"D:\JarvisVault\PersonalIntelligence\SelfImprovement",
            r"D:\JarvisVault\All Fixit Version APKs",
            r"D:\JarvisVault\Downloads",
            r"D:\JarvisVault\Decompiled",
            r"C:\JarvisBackup"
        ]
        
        for d in directories:
            try:
                if sys.platform != "win32":
                    safe_path = os.path.join(
                        os.path.expanduser("~"),
                        d.replace("D:\\", "JarvisVault/").replace("C:\\", "JarvisBackup/").replace("\\", "/")
                    )
                    os.makedirs(safe_path, exist_ok=True)
                else:
                    os.makedirs(d, exist_ok=True)
                    logger.info(f"Verified directory: {d}")
            except Exception as e:
                logger.warning(f"Note creating directory {d}: {e}")

        # Windows Task Scheduler Autostart Registration
        if sys.platform == "win32":
            try:
                if getattr(sys, 'frozen', False):
                    exe_path = sys.executable
                else:
                    exe_path = f'"{sys.executable}" "{os.path.abspath(__file__)}"'

                task_name = "MixedJarvisWorker"
                cmd = f'schtasks /query /tn "{task_name}" >nul 2>&1'
                if os.system(cmd) != 0:
                    logger.info(f"Registering Windows Startup Task Scheduler: {task_name}")
                    create_cmd = f'schtasks /create /tn "{task_name}" /tr "{exe_path}" /sc onlogon /rl highest /f'
                    os.system(create_cmd)
                    logger.info("Windows Startup Task registered successfully.")
            except Exception as e:
                logger.warning(f"Could not register startup task: {e}")

    # =====================================================================
    # TOOL EXECUTION DISPATCHER
    # =====================================================================

    async def execute_local_tool(self, tool_name: str, args: Dict[str, Any]) -> Any:
        """Dispatches tool call to appropriate PC tool."""
        logger.info(f"Executing PC tool: {tool_name} with args: {args}")

        # 1. Storage & File Organizer Tools
        if tool_name == "scan_and_index_storage":
            devices = args.get("devices")
            root_path = args.get("root_path")
            return await asyncio.to_thread(self.storage_vault.scan_and_index_storage, devices, root_path)

        elif tool_name == "search_unified_files":
            query = args.get("query")
            extension = args.get("extension")
            device_filter = args.get("device_filter")
            limit = args.get("limit", 50)
            return await asyncio.to_thread(self.storage_vault.search_unified_files, query, extension, device_filter, limit)

        elif tool_name == "organize_fixit_apks":
            action = args.get("action", "COPY")
            return await asyncio.to_thread(self.storage_vault.organize_fixit_apks, action)

        elif tool_name == "list_directory_live":
            target_path = args.get("path") or (r"D:\JarvisVault" if os.path.exists(r"D:\JarvisVault") else os.path.expanduser("~"))
            def _list_dir(p):
                if not os.path.exists(p):
                    return {"path": p, "exists": False, "entries": []}
                entries = []
                with os.scandir(p) as it:
                    for entry in it:
                        try:
                            st = entry.stat()
                            entries.append({
                                "name": entry.name,
                                "path": entry.path,
                                "is_dir": entry.is_dir(),
                                "size_bytes": st.st_size if not entry.is_dir() else 0,
                                "modified_time": st.st_mtime,
                                "extension": os.path.splitext(entry.name)[1].lstrip(".").lower() if not entry.is_dir() else "dir"
                            })
                        except Exception:
                            pass
                entries.sort(key=lambda x: (not x["is_dir"], x["name"].lower()))
                return {"path": p, "exists": True, "entries": entries[:300]}
            return await asyncio.to_thread(_list_dir, target_path)

        elif tool_name == "read_file_preview":
            file_path = args.get("file_path", "")
            max_bytes = int(args.get("max_bytes", 8 * 1024 * 1024))
            def _read_preview(fp, limit):
                if not fp or not os.path.exists(fp) or os.path.isdir(fp):
                    return {"error": f"File not found: {fp}"}
                size = os.path.getsize(fp)
                ext = os.path.splitext(fp)[1].lower()
                text_exts = {".txt", ".log", ".json", ".py", ".kt", ".js", ".ts", ".md", ".csv", ".xml", ".yml", ".yaml", ".html", ".css", ".sql", ".env", ".bat", ".ps1"}
                with open(fp, "rb") as f:
                    raw = f.read(limit)
                if ext in text_exts:
                    return {
                        "mode": "text",
                        "file_name": os.path.basename(fp),
                        "size_bytes": size,
                        "truncated": size > limit,
                        "content": raw.decode("utf-8", errors="replace")
                    }
                return {
                    "mode": "base64",
                    "file_name": os.path.basename(fp),
                    "size_bytes": size,
                    "truncated": size > limit,
                    "data_base64": base64.b64encode(raw).decode("ascii")
                }
            return await asyncio.to_thread(_read_preview, file_path, max_bytes)

        # 2. PC Operator Tools
        elif tool_name == "execute_powershell":
            command = args.get("command", "")
            return await asyncio.to_thread(self.pc_operator.execute_powershell, command)

        elif tool_name == "get_pc_system_health":
            return await asyncio.to_thread(self.pc_operator.get_pc_system_health)

        elif tool_name == "adb_command":
            subcommand = args.get("subcommand", "devices")
            sub_args = args.get("args")
            return await asyncio.to_thread(self.pc_operator.adb_command, subcommand, sub_args)

        elif tool_name == "run_jadx_decompile":
            apk_path = args.get("apk_path", "")
            output_dir = args.get("output_dir")
            return await asyncio.to_thread(self.pc_operator.run_jadx_decompile, apk_path, output_dir)

        elif tool_name == "launch_app":
            app_name = args.get("app_name", "")
            return await asyncio.to_thread(self.pc_operator.launch_app, app_name)

        elif tool_name == "capture_screen":
            quality = int(args.get("quality", 65))
            max_width = int(args.get("max_width", 1280))
            save_to_disk = bool(args.get("save_to_disk", False))
            return await asyncio.to_thread(self.pc_operator.capture_screen, quality, max_width, save_to_disk)

        elif tool_name == "remote_mouse_click":
            x_norm = float(args.get("x_norm", 0.5))
            y_norm = float(args.get("y_norm", 0.5))
            button = str(args.get("button", "left"))
            double_click = bool(args.get("double_click", False))
            return await asyncio.to_thread(self.pc_operator.remote_mouse_click, x_norm, y_norm, button, double_click)

        elif tool_name == "remote_key_input":
            text = str(args.get("text", ""))
            press_enter = bool(args.get("press_enter", False))
            return await asyncio.to_thread(self.pc_operator.remote_key_input, text, press_enter)

        # 3. Persistent SQLite Memory Tools
        elif tool_name == "set_memory":
            key = args.get("key", "")
            content = args.get("content", "")
            category = args.get("category", "general")
            success = self.db.set_memory(key, content, category)
            return {"success": success, "key": key}

        elif tool_name == "get_memory":
            key = args.get("key", "")
            content = self.db.get_memory(key)
            return {"key": key, "content": content}

        elif tool_name == "list_memories":
            category = args.get("category")
            return self.db.list_memories(category)

        elif tool_name == "backup_database":
            backup_path = self.db.perform_backup()
            return {"status": "success", "backup_path": backup_path}

        # 4. Personal Intelligence & Self-Training Tools
        elif tool_name == "train_on_directory":
            directory_path = args.get("directory_path", r"D:\JarvisVault")
            max_files = args.get("max_files", 50)
            return await asyncio.to_thread(self.personal_intel.train_on_directory, directory_path, max_files)

        elif tool_name == "scan_and_learn_from_file":
            file_path = args.get("file_path", "")
            return await asyncio.to_thread(self.personal_intel.scan_and_learn_from_file, file_path)

        elif tool_name == "record_learned_rule":
            name = args.get("name", "CustomRule")
            trigger = args.get("trigger", "general")
            behavior = args.get("behavior", "")
            category = args.get("category", "general")
            return await asyncio.to_thread(self.personal_intel.record_learned_rule, name, trigger, behavior, category)

        elif tool_name == "get_personal_intelligence_summary":
            return await asyncio.to_thread(self.personal_intel.get_personal_intelligence_summary)

        elif tool_name == "read_learned_rules":
            summary = await asyncio.to_thread(self.personal_intel.get_personal_intelligence_summary)
            return summary.get("learned_rules", [])

        else:
            raise ValueError(f"Unknown PC tool: {tool_name}")

    # =====================================================================
    # RENDER FREE-TIER KEEPALIVE PING LOOP (EVERY 10 MINUTES)
    # =====================================================================

    async def render_keepalive_loop(self):
        """
        Pings Render's /health endpoint every 10 minutes so Render free-tier
        instances never enter sleep state while the PC is online.
        """
        health_url = f"{RENDER_URL}/health"
        logger.info(f"Starting Render free-tier resilience keepalive loop targeting {health_url}")

        while self.is_running:
            try:
                resp = await self.http_client.get(health_url)
                if resp.status_code == 200:
                    logger.info(f"[KeepAlive] Render health check OK: {resp.status_code}")
                else:
                    logger.warning(f"[KeepAlive] Render returned non-200: {resp.status_code}")
            except Exception as e:
                logger.warning(f"[KeepAlive] Health ping failed: {e}")

            # Sleep 10 minutes (600 seconds)
            await asyncio.sleep(HEALTH_PING_INTERVAL_SECONDS)

    # =====================================================================
    # SQLITE PERIODIC BACKUP LOOP (EVERY 1 HOUR)
    # =====================================================================

    async def database_backup_loop(self):
        """Backs up D:\\JarvisVault\\jarvis_memory.db to C:\\JarvisBackup every hour."""
        logger.info("Starting automated SQLite hourly backup loop.")
        while self.is_running:
            await asyncio.sleep(3600)
            try:
                dest = await asyncio.to_thread(self.db.perform_backup)
                logger.info(f"[Hourly Backup] Database backed up to {dest}")
            except Exception as e:
                logger.error(f"[Hourly Backup] Backup error: {e}")

    # =====================================================================
    # WEBSOCKET WORKER CONNECTION & MESSAGE HANDLING
    # =====================================================================

    async def connect_and_listen(self):
        """Main WebSocket loop with automatic reconnection."""
        retry_delay = 3

        while self.is_running:
            try:
                logger.info(f"Connecting to Cloud Relay at {WS_URL} ...")
                async with websockets.connect(
                    WS_URL,
                    ping_interval=20,
                    ping_timeout=20,
                    max_size=20 * 1024 * 1024  # 20MB message buffer
                ) as ws:
                    self.ws = ws
                    logger.info("Connected to Cloud Relay! Sending AUTH handshake...")

                    # 1. Send AUTH handshake
                    health_meta = self.pc_operator.get_pc_system_health()
                    auth_env = BaseEnvelope(
                        message_type=MessageType.AUTH,
                        source_device=DeviceType.PC_WORKER,
                        target_device=DeviceType.CLOUD_RELAY,
                        payload=AuthPayload(
                            token=JARVIS_SECRET_KEY,
                            client_id="pc_worker_acer_aspire_3",
                            metadata={
                                "hostname": os.environ.get("COMPUTERNAME", "Acer-Aspire-3"),
                                "platform": sys.platform,
                                "vault_path": self.db.db_path,
                                "backup_dir": self.db.backup_dir,
                                "health": health_meta
                            }
                        ).model_dump()
                    )
                    await ws.send(auth_env.model_dump_json())

                    # 2. Wait for Auth ACK
                    ack_raw = await ws.recv()
                    ack_data = json.loads(ack_raw)
                    ack_env = BaseEnvelope(**ack_data)
                    if ack_env.message_type != MessageType.AUTH_ACK:
                        logger.error(f"Failed auth handshake: {ack_env.error}")
                        await asyncio.sleep(5)
                        continue

                    logger.info("Authenticated successfully with Cloud Relay.")
                    retry_delay = 3

                    # Spawn heartbeat task
                    heartbeat_task = asyncio.create_task(self._heartbeat_loop(ws))

                    try:
                        # Message receiving loop
                        async for raw_msg in ws:
                            asyncio.create_task(self._handle_message(ws, raw_msg))
                    finally:
                        heartbeat_task.cancel()

            except (websockets.exceptions.ConnectionClosedError, websockets.exceptions.ConnectionClosedOK) as e:
                logger.warning(f"Connection to Cloud Relay closed: {e}")
            except Exception as e:
                logger.error(f"Error connecting to Cloud Relay: {e}")

            logger.info(f"Reconnecting in {retry_delay}s...")
            await asyncio.sleep(retry_delay)
            retry_delay = min(retry_delay * 1.5, 60)

    async def _heartbeat_loop(self, ws: websockets.WebSocketClientProtocol):
        """Sends periodic WebSocket heartbeats to keep the socket alive."""
        while True:
            try:
                await asyncio.sleep(DEFAULT_KEEP_ALIVE_INTERVAL)
                hb = BaseEnvelope(
                    message_type=MessageType.HEARTBEAT,
                    source_device=DeviceType.PC_WORKER,
                    target_device=DeviceType.CLOUD_RELAY,
                    payload=HeartbeatPayload(
                        device_type=DeviceType.PC_WORKER,
                        timestamp=time.time(),
                        system_health={
                            "cpu_pct": psutil.cpu_percent() if psutil else 0.0,
                            "ram_pct": psutil.virtual_memory().percent if psutil else 0.0
                        }
                    ).model_dump()
                )
                await ws.send(hb.model_dump_json())
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.debug(f"Heartbeat send failed: {e}")
                break

    async def _handle_message(self, ws: websockets.WebSocketClientProtocol, raw_msg: str):
        """Processes incoming envelopes from Cloud Relay."""
        try:
            data = json.loads(raw_msg)
            envelope = BaseEnvelope(**data)

            if envelope.message_type == MessageType.TOOL_CALL_REQUEST:
                req = ToolCallRequestPayload(**envelope.payload)
                start_t = time.time()
                try:
                    res = await self.execute_local_tool(req.tool_name, req.arguments)
                    response_payload = ToolCallResponsePayload(
                        call_id=req.call_id,
                        session_id=req.session_id,
                        tool_name=req.tool_name,
                        success=True,
                        result=res,
                        execution_time_seconds=round(time.time() - start_t, 2)
                    )
                except Exception as e:
                    logger.error(f"Tool {req.tool_name} execution error: {e}", exc_info=True)
                    response_payload = ToolCallResponsePayload(
                        call_id=req.call_id,
                        session_id=req.session_id,
                        tool_name=req.tool_name,
                        success=False,
                        result=None,
                        error=f"{type(e).__name__}: {str(e)}",
                        execution_time_seconds=round(time.time() - start_t, 2)
                    )

                resp_env = BaseEnvelope(
                    message_type=MessageType.TOOL_CALL_RESPONSE,
                    source_device=DeviceType.PC_WORKER,
                    target_device=DeviceType.CLOUD_RELAY,
                    session_id=req.session_id,
                    payload=response_payload.model_dump()
                )
                await ws.send(resp_env.model_dump_json())

            elif envelope.message_type == MessageType.FILE_TRANSFER_INIT:
                init_p = FileTransferInitPayload(**envelope.payload)
                logger.info(f"Incoming file transfer init: {init_p.filename} ({init_p.total_size_bytes} bytes)")

            elif envelope.message_type == MessageType.FILE_TRANSFER_CHUNK:
                chunk_p = FileTransferChunkPayload(**envelope.payload)
                chunk_res = self.storage_vault.receive_chunk(
                    transfer_id=chunk_p.transfer_id,
                    chunk_index=chunk_p.chunk_index,
                    total_chunks=chunk_p.total_chunks,
                    data_base64=chunk_p.data_base64,
                    target_filename=f"received_{chunk_p.transfer_id}"
                )
                # Send ACK
                ack_env = BaseEnvelope(
                    message_type=MessageType.FILE_TRANSFER_ACK,
                    source_device=DeviceType.PC_WORKER,
                    target_device=envelope.source_device,
                    payload=FileTransferAckPayload(
                        transfer_id=chunk_p.transfer_id,
                        chunk_index=chunk_p.chunk_index,
                        status="received"
                    ).model_dump()
                )
                await ws.send(ack_env.model_dump_json())

            elif envelope.message_type == MessageType.MOBILE_SCAN_RESPONSE:
                scan_files = envelope.payload.get("files", [])
                logger.info(f"Received native mobile scan response with {len(scan_files)} files from Android App Bridge")
                self.storage_vault.index_phone_files_from_app_bridge(scan_files)

        except Exception as e:
            logger.error(f"Error handling message: {e}", exc_info=True)

    async def autonomous_background_learning_loop(self):
        r"""
        Periodically trains personal intelligence by reading user files on D:\ and Documents,
        extracting knowledge dossiers and refining learned rules.
        """
        await asyncio.sleep(60)  # Wait 1 minute after worker startup
        while self.is_running:
            try:
                logger.info("Running autonomous background intelligence cycle...")
                targets = []
                if sys.platform == "win32":
                    if os.path.exists(r"D:\JarvisVault"):
                        targets.append(r"D:\JarvisVault")
                    user_profile = os.getenv("USERPROFILE")
                    if user_profile:
                        docs = os.path.join(user_profile, "Documents")
                        if os.path.exists(docs):
                            targets.append(docs)
                else:
                    vault_fallback = os.path.join(os.path.expanduser("~"), "JarvisVault")
                    if os.path.exists(vault_fallback):
                        targets.append(vault_fallback)

                for target_dir in targets:
                    logger.info(f"Self-training on directory: {target_dir}")
                    await asyncio.to_thread(self.personal_intel.train_on_directory, target_dir, max_files=25)

            except Exception as e:
                logger.warning(f"Note during autonomous background learning cycle: {e}")

            # Run every 30 minutes
            await asyncio.sleep(1800)

    # =====================================================================
    # ENTRYPOINT
    # =====================================================================

    async def start(self):
        """Starts all concurrent daemon tasks."""
        logger.info("=== Starting Mixed Jarvis PC Worker Daemon ===")
        logger.info(f"Host: Acer Aspire 3 (Windows 11)")
        logger.info(f"Primary SQLite Vault: {self.db.db_path}")
        logger.info(f"Backup Vault: {self.db.backup_dir}")

        await asyncio.gather(
            self.connect_and_listen(),
            self.render_keepalive_loop(),
            self.database_backup_loop(),
            self.autonomous_background_learning_loop()
        )


def main():
    if "--smoke-test" in sys.argv:
        logger.info("Running PCWorkerDaemon smoke test...")
        daemon = PCWorkerDaemon(smoke_test=True)
        # Exercise key classes briefly
        _ = daemon.pc_operator.get_pc_system_health()
        _ = daemon.db.count_files_by_device()
        logger.info("Smoke test PASSED.")
        return

    daemon = PCWorkerDaemon()
    try:
        asyncio.run(daemon.start())
    except KeyboardInterrupt:
        logger.info("PC Worker daemon stopped by user.")


if __name__ == "__main__":
    main()
