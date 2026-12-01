"""
Mixed Jarvis - Cloud AI Router & Autonomous ReAct Engine
Orchestrates autonomous tool-calling loops via OpenRouter API,
routing between fast models and frontier models (Claude 3.5 Sonnet / DeepSeek R1),
executing cloud tools natively and dispatching PC tools to the Windows daemon over WebSocket.
"""

import os
import json
import time
import asyncio
import logging
from typing import Dict, Any, List, Optional, Callable, Awaitable
import httpx

try:
    from ..shared.constants import (
        DeviceType,
        MessageType,
        FAST_ROUTER_MODEL,
        FAST_BACKUP_MODEL,
        FRONTIER_DEEP_MODEL,
        FRONTIER_REASONER_MODEL,
        DEFAULT_OPENROUTER_KEY
    )
    from ..shared.protocol import (
        BaseEnvelope,
        CommandRequestPayload,
        AgentProgressPayload,
        FinalResponsePayload,
        ToolCallRequestPayload,
        ToolCallResponsePayload
    )
    from .tools.research_publisher import ResearchPublisher
    from .tools.base import ToolDefinition
except (ImportError, ValueError):
    from shared.constants import (
        DeviceType,
        MessageType,
        FAST_ROUTER_MODEL,
        FAST_BACKUP_MODEL,
        FRONTIER_DEEP_MODEL,
        FRONTIER_REASONER_MODEL,
        DEFAULT_OPENROUTER_KEY
    )
    from shared.protocol import (
        BaseEnvelope,
        CommandRequestPayload,
        AgentProgressPayload,
        FinalResponsePayload,
        ToolCallRequestPayload,
        ToolCallResponsePayload
    )
    from cloud_render.tools.research_publisher import ResearchPublisher
    from cloud_render.tools.base import ToolDefinition

logger = logging.getLogger("AIRouter")

# System Prompt detailing the three-device architecture
SYSTEM_PROMPT = """You are "Mixed Jarvis", a unified, production-grade autonomous AI assistant engineered across three connected nodes:
1. Cloud Relay (Render.com): 24/7 stateless switchboard, web search, OMR currency converter, and HTML publisher.
2. PC Worker (Windows 11 Acer Aspire 3): Persistent Windows daemon, owning the local SQLite database (D:\\JarvisVault\\jarvis_memory.db) with automated backups to C:\\JarvisBackup, managing unified storage across D:\\ (1TB WD Drive), C:\\, and the connected Galaxy S26 Ultra via ADB.
3. Android Client (Samsung Galaxy S26 Ultra): Mobile control interface.

ARCHITECTURAL RULES:
- Local SQLite database on D:\\ is the ONLY persistent memory. There are NO external cloud databases.
- When researching products or computer builds, ALWAYS convert and report all final prices in Omani Rials (OMR) using the `convert_to_omr` tool.
- When generating research reports or build guides, use `publish_research_page` to generate a responsive dark-mode HTML page and publish it live to Render and GitHub Pages.
- When asked to organize or scan files (e.g. find all Fixit APKs across phone and PC, move to D:\\JarvisVault\\All Fixit Version APKs\\), call the PC storage tools.
- Maintain an autonomous ReAct loop: Plan your steps, execute tools, observe the results, self-correct if needed, and deliver a concise, human-grade final response.
"""

class AIRouter:

    def __init__(
        self,
        openrouter_api_key: Optional[str] = None,
        dispatch_to_pc_fn: Optional[Callable[[ToolCallRequestPayload], Awaitable[ToolCallResponsePayload]]] = None,
        emit_progress_fn: Optional[Callable[[AgentProgressPayload], Awaitable[None]]] = None,
        pc_online_check_fn: Optional[Callable[[], bool]] = None
    ):
        self.openrouter_api_key = openrouter_api_key or os.getenv("OPENROUTER_API_KEY", "") or DEFAULT_OPENROUTER_KEY
        self.dispatch_to_pc_fn = dispatch_to_pc_fn
        self.emit_progress_fn = emit_progress_fn
        self.pc_online_check_fn = pc_online_check_fn
        self.research_publisher = ResearchPublisher()
        self.http_client = httpx.AsyncClient(timeout=120.0)

    def is_pc_online(self) -> bool:
        if self.pc_online_check_fn:
            return self.pc_online_check_fn()
        return False

    def get_all_tool_definitions(self) -> List[ToolDefinition]:
        """Combines Cloud tools and PC Worker tools into a single schema registry."""
        # 1. Cloud-native tools
        tools = self.research_publisher.get_tool_definitions()

        # 2. PC Worker delegated tools
        pc_tools = [
            ToolDefinition(
                name="scan_and_index_storage",
                description="Scans and indexes files across PC C:\\, 1TB WD Drive D:\\, and connected Android phone (via ADB) into the PC SQLite database.",
                parameters=[
                    {"name": "devices", "type": "array", "description": "List of targets: ['PC_C', 'WD_1TB', 'PHONE']", "required": False},
                    {"name": "root_path", "type": "string", "description": "Optional specific starting directory path.", "required": False}
                ]
            ),
            ToolDefinition(
                name="search_unified_files",
                description="Searches the unified file index (C:\\, D:\\, and Phone) in the PC SQLite database by filename, extension, or size.",
                parameters=[
                    {"name": "query", "type": "string", "description": "Search term or file pattern (e.g. 'Fixit', 'Invoice')."},
                    {"name": "extension", "type": "string", "description": "File extension filter (e.g. 'apk', 'pdf', 'mp4').", "required": False},
                    {"name": "device_filter", "type": "string", "description": "Filter by device: 'ALL', 'PHONE', 'PC_C', or 'WD_1TB'.", "required": False}
                ]
            ),
            ToolDefinition(
                name="organize_fixit_apks",
                description="Specialized autonomous storage tool: scans phone (via ADB) and PC (C:\\ and D:\\) for all Fixit APKs, extracts version/date metadata, copies/moves them into 'D:\\JarvisVault\\All Fixit Version APKs\\', and organizes them by version.",
                parameters=[
                    {"name": "action", "type": "string", "description": "Action to take: 'SCAN', 'COPY', or 'MOVE'.", "required": False}
                ]
            ),
            ToolDefinition(
                name="execute_powershell",
                description="Executes a PowerShell command directly on the Windows 11 Acer Aspire 3 PC and returns stdout/stderr.",
                parameters=[
                    {"name": "command", "type": "string", "description": "The exact PowerShell command line to execute."}
                ]
            ),
            ToolDefinition(
                name="get_pc_system_health",
                description="Retrieves live hardware statistics from the Windows PC: CPU %, RAM %, C:\\ free space, 1TB WD Drive D:\\ free space, and temperatures.",
                parameters=[]
            ),
            ToolDefinition(
                name="adb_command",
                description="Executes an ADB command targeting the connected Galaxy S26 Ultra (e.g. list devices, pull file, install APK, check battery).",
                parameters=[
                    {"name": "subcommand", "type": "string", "description": "ADB command: 'devices', 'install_apk', 'pull_file', 'push_file', 'shell_command'."},
                    {"name": "args", "type": "string", "description": "Arguments for the ADB subcommand.", "required": False}
                ]
            ),
            ToolDefinition(
                name="run_jadx_decompile",
                description="Runs JADX CLI on the PC to decompile an APK file into readable Java source code in D:\\JarvisVault\\Decompiled\\.",
                parameters=[
                    {"name": "apk_path", "type": "string", "description": "Absolute path to the APK file on C:\\ or D:\\."}
                ]
            ),
            ToolDefinition(
                name="launch_app",
                description="Opens a Windows 11 desktop application, website URL, or file/folder directly on screen.",
                parameters=[
                    {"name": "app_name", "type": "string", "description": "Application executable name, file path, or URL to launch."}
                ]
            ),
            ToolDefinition(
                name="capture_screen",
                description="Takes a live screenshot of the Windows 11 PC screen and optionally saves it to D:\\JarvisVault\\Screenshots\\.",
                parameters=[
                    {"name": "quality", "type": "integer", "description": "JPEG quality (20-95, default 70).", "required": False},
                    {"name": "save_to_disk", "type": "boolean", "description": "Whether to save the screenshot to D:\\JarvisVault\\Screenshots\\.", "required": False}
                ]
            ),
            ToolDefinition(
                name="remote_mouse_click",
                description="Clicks on the Windows PC screen at normalized coordinates (0.0 to 1.0).",
                parameters=[
                    {"name": "x_norm", "type": "number", "description": "Horizontal normalized coordinate 0.0 (left) to 1.0 (right)."},
                    {"name": "y_norm", "type": "number", "description": "Vertical normalized coordinate 0.0 (top) to 1.0 (bottom)."}
                ]
            ),
            ToolDefinition(
                name="remote_key_input",
                description="Types text into the currently focused window on Windows 11.",
                parameters=[
                    {"name": "text", "type": "string", "description": "Text to type on the PC."},
                    {"name": "press_enter", "type": "boolean", "description": "Press Enter after typing.", "required": False}
                ]
            ),
            ToolDefinition(
                name="train_on_directory",
                description="Autonomous self-training tool: batch-scans a PC/Vault directory, extracts personal knowledge and code dossiers, and writes structured intelligence into D:\\JarvisVault\\PersonalIntelligence\\.",
                parameters=[
                    {"name": "directory_path", "type": "string", "description": "Folder path to scan (defaults to 'D:\\JarvisVault').", "required": False},
                    {"name": "max_files", "type": "integer", "description": "Maximum number of files to inspect.", "required": False}
                ]
            ),
            ToolDefinition(
                name="scan_and_learn_from_file",
                description="Learns from a specific user document, script, or config and stores extracted intelligence dossier on the 1TB WD drive.",
                parameters=[
                    {"name": "file_path", "type": "string", "description": "Absolute path of the file to ingest and learn from."}
                ]
            ),
            ToolDefinition(
                name="record_learned_rule",
                description="Records a new learned rule or user preference into D:\\JarvisVault\\PersonalIntelligence\\SelfImprovement\\learned_rules.json so Jarvis permanently self-improves.",
                parameters=[
                    {"name": "name", "type": "string", "description": "Identifier name for the rule."},
                    {"name": "trigger", "type": "string", "description": "Trigger keywords or intent."},
                    {"name": "behavior", "type": "string", "description": "The exact improved behavior or rule to enforce."},
                    {"name": "category", "type": "string", "description": "Category (pricing, storage, code, general).", "required": False}
                ]
            ),
            ToolDefinition(
                name="get_personal_intelligence_summary",
                description="Retrieves a summary of all personal intelligence, dossiers, and learned rules stored on the 1TB WD drive.",
                parameters=[]
            )
        ]
        tools.extend(pc_tools)
        return tools

    def select_model(self, prompt: str, prefer_frontier: bool = False) -> str:
        """Determines whether to use fast routing or a deep frontier model."""
        if prefer_frontier:
            return FRONTIER_DEEP_MODEL

        lower = prompt.lower()
        deep_triggers = [
            "research", "build a pc", "suggest pc", "compare", "decompile",
            "write code", "html", "deepseek", "claude", "analyze", "budget", "omr"
        ]
        if any(trig in lower for trig in deep_triggers):
            return FRONTIER_DEEP_MODEL

        return FAST_ROUTER_MODEL

    async def execute_tool_call(self, session_id: str, tool_name: str, args: Dict[str, Any]) -> ToolCallResponsePayload:
        """Executes a tool call either locally in Cloud or delegates to PC Worker over WebSocket."""
        start_time = time.time()
        call_id = f"call_{int(start_time * 1000)}"

        # 1. Cloud-native tools
        cloud_tool_names = {"web_search", "scrape_page_details", "convert_to_omr", "publish_research_page"}
        if tool_name in cloud_tool_names:
            try:
                res = await self.research_publisher.execute_tool(tool_name, args)
                return ToolCallResponsePayload(
                    call_id=call_id,
                    session_id=session_id,
                    tool_name=tool_name,
                    success=True,
                    result=res,
                    execution_time_seconds=round(time.time() - start_time, 2)
                )
            except Exception as e:
                logger.error(f"Cloud tool {tool_name} failed: {e}", exc_info=True)
                return ToolCallResponsePayload(
                    call_id=call_id,
                    session_id=session_id,
                    tool_name=tool_name,
                    success=False,
                    result=None,
                    error=str(e),
                    execution_time_seconds=round(time.time() - start_time, 2)
                )

        # 2. PC Worker tools
        if not self.is_pc_online():
            return ToolCallResponsePayload(
                call_id=call_id,
                session_id=session_id,
                tool_name=tool_name,
                success=False,
                result=None,
                error="PC Worker (Windows 11 Acer Aspire 3) is currently OFFLINE. The 1TB WD Drive and local PC tools are unreachable. Please start the pc_worker daemon.",
                execution_time_seconds=round(time.time() - start_time, 2)
            )

        if not self.dispatch_to_pc_fn:
            return ToolCallResponsePayload(
                call_id=call_id,
                session_id=session_id,
                tool_name=tool_name,
                success=False,
                result=None,
                error="No PC dispatch handler configured on Cloud Relay.",
                execution_time_seconds=round(time.time() - start_time, 2)
            )

        # Dispatch over WebSocket to PC worker
        req = ToolCallRequestPayload(
            call_id=call_id,
            session_id=session_id,
            tool_name=tool_name,
            arguments=args,
            timeout_seconds=120
        )
        return await self.dispatch_to_pc_fn(req)

    async def run_autonomous_loop(self, command: CommandRequestPayload) -> FinalResponsePayload:
        """
        Executes the autonomous ReAct tool-calling loop:
        Plan -> Tool Execution -> Observation -> Synthesis.
        """
        start_time = time.time()
        session_id = command.session_id
        model = self.select_model(command.prompt, command.prefer_frontier)

        tools_schema = [t.to_openrouter_schema() for t in self.get_all_tool_definitions()]
        executed_tool_names: List[str] = []
        published_urls: List[str] = []

        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": command.prompt}
        ]

        if not self.openrouter_api_key:
            error_msg = "OpenRouter API Key is missing. Set OPENROUTER_API_KEY in environment."
            return FinalResponsePayload(
                session_id=session_id,
                prompt=command.prompt,
                content=error_msg,
                text_response=error_msg,
                execution_time_seconds=round(time.time() - start_time, 2),
                model_used="none"
            )

        max_steps = 8
        step = 0
        final_text = ""

        while step < max_steps:
            step += 1

            if self.emit_progress_fn:
                await self.emit_progress_fn(AgentProgressPayload(
                    session_id=session_id,
                    step_index=step,
                    stage="PLANNING",
                    thought=f"Planning next step with {model}...",
                    progress_percent=int((step / max_steps) * 80)
                ))

            # Call OpenRouter API
            headers = {
                "Authorization": f"Bearer {self.openrouter_api_key}",
                "HTTP-Referer": "https://mixed-jarvis.onrender.com",
                "X-Title": "Mixed Jarvis",
                "Content-Type": "application/json"
            }

            payload = {
                "model": model,
                "messages": messages,
                "tools": tools_schema,
                "tool_choice": "auto",
                "temperature": 0.2
            }

            try:
                resp = await self.http_client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers=headers,
                    json=payload
                )

                if resp.status_code != 200:
                    logger.error(f"OpenRouter error {resp.status_code}: {resp.text}")
                    # Fallback to backup model if frontier errored
                    if model == FRONTIER_DEEP_MODEL:
                        model = FAST_ROUTER_MODEL
                        continue
                    final_text = f"AI Generation Error (HTTP {resp.status_code}): {resp.text[:300]}"
                    break

                resp_data = resp.json()
                choice = resp_data["choices"][0]
                assistant_message = choice["message"]
                messages.append(assistant_message)

                # Check if model wants to call tools
                tool_calls = assistant_message.get("tool_calls", [])

                if not tool_calls:
                    # Model provided final synthesis
                    final_text = assistant_message.get("content", "")
                    break

                # Process each tool call
                for tc in tool_calls:
                    func_name = tc["function"]["name"]
                    func_args_str = tc["function"]["arguments"]
                    try:
                        func_args = json.loads(func_args_str) if isinstance(func_args_str, str) else func_args_str
                    except Exception:
                        func_args = {}

                    executed_tool_names.append(func_name)

                    if self.emit_progress_fn:
                        await self.emit_progress_fn(AgentProgressPayload(
                            session_id=session_id,
                            step_index=step,
                            stage="TOOL_EXECUTION",
                            thought=f"Executing {func_name}...",
                            active_tool=func_name,
                            progress_percent=int((step / max_steps) * 90)
                        ))

                    # Execute tool
                    tool_resp = await self.execute_tool_call(session_id, func_name, func_args)

                    # Track published URLs
                    if func_name == "publish_research_page" and tool_resp.success:
                        if isinstance(tool_resp.result, dict):
                            r_url = tool_resp.result.get("render_url")
                            g_url = tool_resp.result.get("github_url")
                            if r_url: published_urls.append(r_url)
                            if g_url: published_urls.append(g_url)

                    # Append tool observation
                    obs_content = json.dumps(tool_resp.result if tool_resp.success else {"error": tool_resp.error})
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "name": func_name,
                        "content": obs_content
                    })

            except Exception as e:
                logger.error(f"Error in autonomous loop step {step}: {e}", exc_info=True)
                final_text = f"Execution interrupted by error: {str(e)}"
                break

        if not final_text:
            final_text = "Task completed successfully."

        return FinalResponsePayload(
            session_id=session_id,
            prompt=command.prompt,
            content=final_text,
            text_response=final_text,
            tools_executed=executed_tool_names,
            published_urls=published_urls,
            files_created_or_modified=[],
            execution_time_seconds=round(time.time() - start_time, 2),
            model_used=model
        )
