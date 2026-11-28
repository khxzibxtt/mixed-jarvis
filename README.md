# Mixed Jarvis: Unified Autonomous 3-Device AI System

> **Mixed Jarvis** is a production-grade, distributed autonomous AI assistant designed for seamless handover across three hardware nodes:
> 1. **Cloud Relay (Render.com):** 24/7 stateless FastAPI + WebSocket hub, AI ReAct router, and dynamic web page host (`/p/<slug>`).
> 2. **PC Worker & Storage Vault (Windows 11 Acer Aspire 3 + 1TB External WD Drive):** Persistent Windows background daemon, owning the local SQLite database (`D:\JarvisVault\jarvis_memory.db`), managing unified storage across `D:\`, `C:\`, and the connected Galaxy S26 Ultra via ADB.
> 3. **Android Client (Samsung Galaxy S26 Ultra):** Mobile client communicating over a clean JSON envelope protocol (REST + WebSocket) with live progress streaming, chunked bidirectional file transfers, and instant access to generated research pages.

---

## Architecture Overview

```
                      ┌──────────────────────────────────────────────┐
                      │          Render.com Cloud Relay              │
                      │  - FastAPI + WebSocket Router (24/7)        │
                      │  - OpenRouter Autonomous ReAct Loop          │
                      │  - Live Web Search & OMR Currency Converter  │
                      │  - Dynamic HTML Host (/p/<slug>)             │
                      │  - GitHub Pages REST API Publisher           │
                      └──────────────┬───────────────────────────────┘
                                     │
                 WebSocket (WSS)     │     WebSocket (WSS) / REST
            ┌────────────────────────┴────────────────────────┐
            ▼                                                 ▼
┌──────────────────────────────────────┐    ┌──────────────────────────────────┐
│   PC Worker & Unified Vault          │    │      Android Mobile Client       │
│   (Windows 11 Acer Aspire 3)         │    │   (Samsung Galaxy S26 Ultra)     │
│ - D:\JarvisVault\jarvis_memory.db    │    │ - Clean REST & WebSocket Client  │
│ - Backup: C:\JarvisBackup\           │    │ - Live Agent Progress Stepper    │
│ - 1TB WD Drive Storage Pool (D:\)    │    │ - Push / Pull files to/from D:\  │
│ - Local PC Storage (C:\)             │    │ - Opens published HTML reports   │
│ - ADB USB Host for Galaxy S26 Ultra  │    └──────────────────────────────────┘
│ - PowerShell & JADX Decompiler CLI   │
│ - 10-Minute Render Keepalive Ping    │
└──────────────────────────────────────┘
```

---

## Strict Architectural Rules Enforced

1. **Zero External Cloud Databases:** Supabase, Firebase, and Render Postgres are strictly prohibited. All persistent state, memory, conversation audit trails, task logs, and unified file catalogs live entirely within a local **SQLite database on the 1TB WD Drive (`D:\JarvisVault\jarvis_memory.db`)**, with zero-downtime hot backups to `C:\JarvisBackup\`.
2. **Autonomous ReAct / Tool-Calling Loop:** Operates an autonomous multi-step loop (`Plan -> Tool Execution -> Observation -> Synthesis`) via OpenRouter API with dynamic routing between fast models (`qwen/qwen-2.5-7b-instruct` / `meta-llama/llama-3.1-8b-instruct`) and frontier reasoning models (`anthropic/claude-3.5-sonnet` / `deepseek/deepseek-r1`).
3. **Render Free-Tier Resilience:** Render free instances automatically sleep after 15 minutes of inactivity. Mixed Jarvis includes a `/health` endpoint on Render and a background ping task inside `pc_worker/worker_daemon.py` that hits `/health` every 10 minutes, guaranteeing 24/7 uptime without sleep as long as the PC is online.
4. **Middle East / OMR Regional Pricing:** Product research strictly normalizes and displays all currency figures in **Omani Rials (OMR)** formatted to 3 decimal places (e.g. `289.500 OMR`).

---

## Directory Structure

```
mixed_jarvis/
├── cloud_render/                 # Cloud Relay deployed to Render.com
│   ├── main.py                   # FastAPI server, WebSocket hub, /health, /p/{slug}
│   ├── router.py                 # Multi-device ReAct agent loop (OpenRouter API)
│   └── tools/
│       ├── base.py               # Standardized tool definitions & JSON schema
│       └── research_publisher.py # Web search, OMR converter, HTML generator, GitHub publisher
├── pc_worker/                    # Windows 11 persistent background daemon
│   ├── database.py               # SQLite vault (D:\JarvisVault\jarvis_memory.db & C:\JarvisBackup\)
│   ├── worker_daemon.py          # WebSocket client, 10-min keepalive ping, tool executor
│   ├── start_worker.bat          # One-click Windows launch script with auto-restart
│   ├── install_autostart_task.ps1# Windows 11 Task Scheduler autostart installer
│   └── tools/
│       ├── storage_vault.py      # Unified Phone/C:/D: indexer, Fixit APK organizer, chunked streaming
│       └── pc_operator.py        # PowerShell execution, psutil hardware health, ADB, JADX
├── shared/                       # Shared contracts across Cloud, PC, and Android
│   ├── constants.py              # Enums, paths, models, OMR exchange rates
│   └── protocol.py               # Pydantic JSON envelopes (Auth, Command, Progress, Files)
├── test_client.py                # Python test client simulating Galaxy S26 Ultra
├── requirements.txt              # Production Python dependencies
├── .env.example                  # Environment variables template
└── README.md                     # Complete documentation & deployment guide
```

---

## Deployment & Setup Guide

### 1. Cloud Relay Setup (Render.com)

1. Create a new **Web Service** on [Render.com](https://render.com).
2. Connect your repository containing `mixed_jarvis/`.
3. Configure settings:
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python -m uvicorn mixed_jarvis.cloud_render.main:app --host 0.0.0.0 --port $PORT`
4. Set Environment Variables in Render Dashboard:
   ```env
   JARVIS_SECRET_KEY=your_secure_shared_secret_2026
   OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxx
   RENDER_EXTERNAL_URL=https://your-service-name.onrender.com
   # Optional:
   TAVILY_API_KEY=tvly-xxxxxxxxxxxx
   GITHUB_TOKEN=ghp_xxxxxxxxxxxx
   GITHUB_PAGES_REPO=username/jarvis-pages
   ```
5. Deploy the service. Verify deployment by visiting `https://your-service-name.onrender.com/health`.

---

### 2. PC Worker Setup (Windows 11 Acer Aspire 3)

1. **Connect Hardware:**
   - Plug the **1TB WD External Drive** into the Acer Aspire 3 and ensure it mounts as `D:\`.
   - Connect the **Samsung Galaxy S26 Ultra** via USB with USB Debugging enabled (`adb devices`).
2. **Setup Python Environment:**
   ```powershell
   cd mixed_jarvis
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Configure Environment:**
   Create a `.env` file in the project root:
   ```env
   JARVIS_SECRET_KEY=your_secure_shared_secret_2026
   RENDER_URL=https://your-service-name.onrender.com
   WS_RELAY_URL=wss://your-service-name.onrender.com/ws
   ```
4. **Launch the Worker:**
   - **Option A (Interactive):** Double-click `pc_worker\start_worker.bat`.
   - **Option B (Silent Autostart on Boot):** Right-click PowerShell and Run as Administrator:
     ```powershell
     powershell -ExecutionPolicy Bypass -File .\pc_worker\install_autostart_task.ps1
     ```
5. **Verify Operation:**
   The daemon will:
   - Create `D:\JarvisVault\jarvis_memory.db` and initialize all tables.
   - Connect to Render via WebSocket and authenticate.
   - Start pinging `https://<render-url>/health` every 10 minutes.
   - Perform automated hourly SQLite backups to `C:\JarvisBackup\`.

---

### 3. Android Client Integration Contract (Galaxy S26 Ultra)

The Android mobile client communicates with the Cloud Relay using the standard protocol defined in [`shared/protocol.py`](file:///data/user/0/com.agy/files/mixed_jarvis/shared/protocol.py).

#### A. WebSocket Handshake
Connect to `wss://<render-url>/ws` and immediately send an `AUTH` envelope:
```json
{
  "message_type": "AUTH",
  "source_device": "ANDROID_CLIENT",
  "target_device": "CLOUD_RELAY",
  "payload": {
    "token": "your_secure_shared_secret_2026",
    "client_id": "galaxy_s26_ultra_primary",
    "metadata": {
      "device_model": "Samsung Galaxy S26 Ultra",
      "os": "Android 16"
    }
  }
}
```

#### B. Sending Commands
Send an autonomous user instruction:
```json
{
  "message_type": "COMMAND_REQUEST",
  "source_device": "ANDROID_CLIENT",
  "target_device": "CLOUD_RELAY",
  "session_id": "sess_1732800000",
  "payload": {
    "session_id": "sess_1732800000",
    "prompt": "Suggest the best PC build under 300 OMR with prices, links, parts used, images, and cheapest solutions.",
    "prefer_frontier": true
  }
}
```

#### C. Receiving Live Progress & Results
As the agent executes tools, it streams `AGENT_PROGRESS` events:
```json
{
  "message_type": "AGENT_PROGRESS",
  "payload": {
    "session_id": "sess_1732800000",
    "step": "TOOL_EXECUTION",
    "tool_name": "web_search",
    "detail": "Executing tool 'web_search'..."
  }
}
```
Upon completion, the agent delivers the `FINAL_RESPONSE`:
```json
{
  "message_type": "FINAL_RESPONSE",
  "payload": {
    "session_id": "sess_1732800000",
    "prompt": "Suggest the best PC build under 300 OMR...",
    "content": "Here is the optimal gaming and productivity PC build under 300 OMR...",
    "success": true,
    "published_urls": [
      "https://mixed-jarvis-relay.onrender.com/p/pc-build-under-300-omr-best-budget-parts-guide",
      "https://username.github.io/jarvis-pages/pc-build-under-300-omr-best-budget-parts-guide.html"
    ]
  }
}
```

---

## Autonomous Capabilities & Tools

### 1. Deep Research & Responsive HTML Publishing
- **Web Search & Currency Conversion:** Jarvis autonomously searches live tech catalogs and benchmarks, converting all prices into **OMR** at accurate current market exchange rates.
- **Dynamic Tailwind HTML Generation:** Jarvis generates a standalone, dark-mode single-file web application with product cards, interactive specs, OMR budget tables, and image thumbnails.
- **Dual Cloud Publishing:**
  - Served live immediately from Render at `https://<render-url>/p/<page-slug>`.
  - Automatically committed and pushed to GitHub via REST API for permanent hosting on GitHub Pages.

### 2. Unified Storage & Fixit APK Organizer
- **Unified 3-Tier Storage Index:** Catalogs Phone storage (`/sdcard`), Windows `C:\`, and the 1TB WD Drive `D:\` into SQLite.
- **Fixit APK Automation (`organize_fixit_apks`):**
  - Pulls APKs from phone via ADB.
  - Copies/moves APKs from PC `C:\` and `D:\`.
  - Extracts version metadata and release timestamps from APK manifests.
  - Automatically sorts them into `D:\JarvisVault\All Fixit Version APKs\Fixit_vX.Y.Z\`.

### 3. PC Remote Control & Development Automation
- **PowerShell Remote CLI:** Executes PowerShell / CMD commands with full stdout/stderr capture.
- **Hardware Telemetry:** Monitors CPU %, RAM utilization, drive space for `C:\` and `D:\`, and battery status.
- **JADX APK Decompiler:** Runs JADX CLI to automatically decompile any APK on the PC or phone into readable Java/Kotlin code in `D:\JarvisVault\Decompiled\`.
- **Bidirectional Chunked Streaming:** Allows pushing or pulling files of any size between the Galaxy S26 Ultra and `D:\` or `C:\` over WebSocket.

---

## Testing the System

Run the included integration test client to test the full loop:
```bash
python test_client.py "Suggest the best PC build under 300 OMR with prices, links, parts used, images, and cheapest solutions." ws://127.0.0.1:8000/ws
```
