"""
Mixed Jarvis - Web Portal & Master Vault UI Generator
Serves the responsive multi-device control center, cloud file explorer,
and legal document repository on Render.com.
"""

from typing import List, Dict, Any, Optional

def render_master_portal_html(
    pc_online: bool = False,
    phone_online: bool = False,
    external_url: str = "https://jarvis-ol0u.onrender.com"
) -> str:
    """Renders the Master Web Vault Dashboard with multi-device file explorer & media player."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mixed Jarvis - Multi-Device Web Vault & Control Center</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}
        code, pre, .font-mono {{ font-family: 'JetBrains Mono', monospace; }}
        .glass-panel {{
            background: rgba(15, 23, 42, 0.85);
            backdrop-filter: blur(16px);
            border: 1px solid rgba(51, 65, 85, 0.5);
        }}
        .glow-cyan {{
            box-shadow: 0 0 30px rgba(6, 182, 212, 0.12);
        }}
        ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
        ::-webkit-scrollbar-track {{ background: #070b14; }}
        ::-webkit-scrollbar-thumb {{ background: #1e293b; border-radius: 9999px; }}
        ::-webkit-scrollbar-thumb:hover {{ background: #334155; }}
    </style>
</head>
<body class="bg-[#050811] text-slate-100 min-h-screen flex flex-col antialiased">
    <!-- Top Navigation Bar -->
    <header class="border-b border-slate-800/80 glass-panel sticky top-0 z-40 px-6 py-4 flex items-center justify-between">
        <div class="flex items-center gap-3">
            <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 via-indigo-500 to-fuchsia-600 flex items-center justify-center text-white font-bold shadow-lg shadow-cyan-900/30">
                <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/></svg>
            </div>
            <div>
                <div class="flex items-center gap-2">
                    <h1 class="font-extrabold text-lg tracking-tight text-white">JARVIS WEB VAULT</h1>
                    <span class="text-[10px] px-2 py-0.5 rounded-full bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 font-semibold uppercase tracking-wider">Cloud Multi-Device</span>
                </div>
                <p class="text-xs text-slate-400">Phone • PC C: Drive • 1TB WD External Drive Unified Hub</p>
            </div>
        </div>

        <div class="flex items-center gap-2.5 flex-wrap">
            <a href="/pc" class="px-4 py-2 bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 font-semibold rounded-xl text-xs flex items-center gap-1.5 transition">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>
                <span>PC Remote Desk</span>
            </a>
            <a href="/docs" class="px-4 py-2 bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 font-semibold rounded-xl text-xs flex items-center gap-1.5 transition">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/></svg>
                <span>Legal & Document Hub</span>
            </a>
            <a href="/downloads/FixIt-Platform-Master-Report.pdf" target="_blank" class="px-4 py-2 bg-cyan-600 hover:bg-cyan-500 active:scale-95 text-white font-semibold rounded-xl text-xs flex items-center gap-1.5 shadow-lg shadow-cyan-900/30 transition">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
                <span>Download PDF Report</span>
            </a>
        </div>
    </header>

    <!-- Main Body -->
    <main class="flex-1 max-w-7xl w-full mx-auto p-6 space-y-6">
        <!-- Multi-Device Connectivity Status Banner -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
            <!-- Device 1: Phone -->
            <div class="glass-panel p-5 rounded-2xl glow-cyan flex items-center justify-between">
                <div class="flex items-center gap-3">
                    <div class="w-11 h-11 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z"/></svg>
                    </div>
                    <div>
                        <div class="text-xs uppercase font-bold text-slate-400">Mobile Device</div>
                        <div class="text-sm font-extrabold text-white">Galaxy S26 Ultra</div>
                        <div class="text-[11px] text-emerald-400 font-medium">WebSocket Bridge Active</div>
                    </div>
                </div>
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-ping"></span>
            </div>

            <!-- Device 2: PC C: -->
            <div class="glass-panel p-5 rounded-2xl flex items-center justify-between">
                <div class="flex items-center gap-3">
                    <div class="w-11 h-11 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 flex items-center justify-center">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/></svg>
                    </div>
                    <div>
                        <div class="text-xs uppercase font-bold text-slate-400">PC Host (C:)</div>
                        <div class="text-sm font-extrabold text-white">Acer Aspire 3 (Win 11)</div>
                        <div class="text-[11px] text-slate-400">Hot Backup at C:\\JarvisBackup</div>
                    </div>
                </div>
                <div id="pc-status-badge" class="px-2 py-0.5 rounded text-[10px] font-bold {'bg-emerald-500/10 text-emerald-400' if pc_online else 'bg-amber-500/10 text-amber-400'}">
                    {'ONLINE (24/7)' if pc_online else 'READY / STANDBY'}
                </div>
            </div>

            <!-- Device 3: 1TB WD D: -->
            <div class="glass-panel p-5 rounded-2xl flex items-center justify-between">
                <div class="flex items-center gap-3">
                    <div class="w-11 h-11 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4"/></svg>
                    </div>
                    <div>
                        <div class="text-xs uppercase font-bold text-slate-400">External Storage (D:)</div>
                        <div class="text-sm font-extrabold text-white">WD 1TB Drive Vault</div>
                        <div class="text-[11px] text-indigo-300 font-mono">D:\\JarvisVault\\jarvis_memory.db</div>
                    </div>
                </div>
                <span class="text-xs font-mono text-cyan-400">1 TB Max</span>
            </div>
        </div>

        <!-- Master Storage Navigator & File Viewer -->
        <div class="glass-panel rounded-2xl overflow-hidden border border-slate-800">
            <!-- Controls Bar -->
            <div class="p-5 border-b border-slate-800/80 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
                <div>
                    <h2 class="font-extrabold text-lg text-white">Cloud File Navigator & Raw Data Inspector</h2>
                    <p class="text-xs text-slate-400 mt-0.5">Stream videos, view legal documents, inspect raw logs, and download APKs directly from the web</p>
                </div>

                <div class="flex flex-wrap items-center gap-2">
                    <!-- Search Input -->
                    <div class="relative">
                        <input id="web-search-input" onkeyup="loadVaultFiles()" type="text" placeholder="Search across all 3 drives..." class="w-60 px-3.5 py-2 pl-9 bg-slate-900 border border-slate-700/80 rounded-xl text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500">
                        <svg class="w-4 h-4 text-slate-400 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
                    </div>

                    <!-- Device Selector -->
                    <select id="web-device-filter" onchange="loadVaultFiles()" class="px-3 py-2 bg-slate-900 border border-slate-700/80 rounded-xl text-xs text-slate-200 focus:outline-none focus:border-cyan-500">
                        <option value="ALL">All Storage Drives</option>
                        <option value="PHONE">Galaxy S26 Ultra (/sdcard)</option>
                        <option value="PC_C">Windows PC (C: Drive)</option>
                        <option value="WD_1TB">WD 1TB External (D: Drive)</option>
                    </select>

                    <!-- Type Filter -->
                    <select id="web-type-filter" onchange="loadVaultFiles()" class="px-3 py-2 bg-slate-900 border border-slate-700/80 rounded-xl text-xs text-slate-200 focus:outline-none focus:border-cyan-500">
                        <option value="ALL">All File Formats</option>
                        <option value="video">Videos (MP4, MKV)</option>
                        <option value="document">Legal & Documents (PDF, DOCX)</option>
                        <option value="apk">Android APKs & Packages</option>
                        <option value="raw">Raw Data, JSON & Logs</option>
                    </select>

                    <button onclick="triggerRemoteScan()" id="scan-btn" class="px-3.5 py-2 bg-cyan-600/20 hover:bg-cyan-600/30 text-cyan-300 border border-cyan-500/30 rounded-xl text-xs font-semibold transition">
                        Sync Drives
                    </button>
                </div>
            </div>

            <!-- File Grid / Cards -->
            <div id="files-grid" class="p-6 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <!-- Dynamically populated via JS -->
            </div>
        </div>
    </main>

    <!-- Modal: Video Player -->
    <div id="video-modal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-md hidden flex items-center justify-center p-4">
        <div class="glass-panel max-w-3xl w-full rounded-2xl overflow-hidden shadow-2xl border border-slate-700">
            <div class="p-4 border-b border-slate-800 flex items-center justify-between">
                <div class="flex items-center gap-2">
                    <span class="w-3 h-3 rounded-full bg-cyan-400"></span>
                    <h3 id="video-title" class="font-bold text-sm text-white">Video Stream</h3>
                </div>
                <button onclick="closeModal('video-modal')" class="text-slate-400 hover:text-white p-1 rounded-lg">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
                </button>
            </div>
            <div class="p-6 bg-black flex items-center justify-center">
                <video id="video-player" controls class="w-full max-h-[65vh] rounded-lg shadow-lg">
                    <source id="video-source" src="" type="video/mp4">
                    Your browser does not support HTML5 video streaming.
                </video>
            </div>
            <div class="p-4 bg-slate-900/60 border-t border-slate-800 flex justify-between items-center text-xs">
                <span id="video-meta" class="text-slate-400 font-mono">Loading metadata...</span>
                <a id="video-download-btn" href="#" download class="px-4 py-1.5 bg-cyan-600 hover:bg-cyan-500 text-white font-semibold rounded-lg transition">Download Video</a>
            </div>
        </div>
    </div>

    <!-- Modal: Document & PDF Previewer -->
    <div id="doc-modal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-md hidden flex items-center justify-center p-4">
        <div class="glass-panel max-w-4xl w-full rounded-2xl overflow-hidden shadow-2xl border border-slate-700 flex flex-col max-h-[90vh]">
            <div class="p-4 border-b border-slate-800 flex items-center justify-between">
                <div class="flex items-center gap-2">
                    <svg class="w-5 h-5 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/></svg>
                    <h3 id="doc-title" class="font-bold text-sm text-white">Document Preview</h3>
                </div>
                <div class="flex items-center gap-2">
                    <a id="doc-direct-download" href="#" target="_blank" class="px-3 py-1 bg-cyan-600 hover:bg-cyan-500 text-white font-semibold rounded-lg text-xs transition">Download File</a>
                    <button onclick="closeModal('doc-modal')" class="text-slate-400 hover:text-white p-1 rounded-lg">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
                    </button>
                </div>
            </div>
            <div class="flex-1 bg-slate-950 p-2 overflow-hidden">
                <iframe id="doc-iframe" src="" class="w-full h-full min-h-[500px] rounded border border-slate-800"></iframe>
            </div>
        </div>
    </div>

    <!-- Modal: Raw Data & Log Inspector -->
    <div id="raw-modal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-md hidden flex items-center justify-center p-4">
        <div class="glass-panel max-w-3xl w-full rounded-2xl overflow-hidden shadow-2xl border border-slate-700 flex flex-col max-h-[85vh]">
            <div class="p-4 border-b border-slate-800 flex items-center justify-between">
                <div class="flex items-center gap-2">
                    <svg class="w-5 h-5 text-amber-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4"/></svg>
                    <h3 id="raw-title" class="font-bold text-sm text-white">Raw Data Inspector</h3>
                </div>
                <div class="flex items-center gap-2">
                    <button onclick="copyRawContent()" class="px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold rounded-lg text-xs transition">Copy Raw</button>
                    <button onclick="closeModal('raw-modal')" class="text-slate-400 hover:text-white p-1 rounded-lg">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
                    </button>
                </div>
            </div>
            <div class="flex-1 p-5 bg-[#03060c] overflow-y-auto">
                <pre id="raw-content" class="font-mono text-xs text-cyan-300 whitespace-pre-wrap break-all"></pre>
            </div>
        </div>
    </div>

    <!-- Footer -->
    <footer class="border-t border-slate-800/80 p-6 text-center text-xs text-slate-500">
        Mixed Jarvis Cloud Relay • Running on Render • Connected to Windows 11 Host & Samsung Galaxy S26 Ultra
    </footer>

    <script>
        const MASTER_FILES = [
            {{
                id: "doc-1",
                name: "FixIt-Platform-Master-Report.pdf",
                device: "wd_1tb",
                device_label: "WD 1TB Vault (D:)",
                type: "document",
                path: "D:\\\\JarvisVault\\\\FixIt\\\\FixIt-Platform-Master-Report.pdf",
                size: "2.5 MB",
                size_bytes: 2621440,
                desc: "Complete academic whitepaper, system architecture, database schema, and live deployment blueprint for FixIt.",
                url: "/downloads/FixIt-Platform-Master-Report.pdf"
            }},
            {{
                id: "apk-1",
                name: "FixIt-Consumer.apk",
                device: "wd_1tb",
                device_label: "WD 1TB Vault (D:)",
                type: "apk",
                path: "D:\\\\JarvisVault\\\\FixItAPKs\\\\FixIt-Consumer.apk",
                size: "3.1 MB",
                size_bytes: 3250000,
                desc: "Production release APK for FixIt Consumer App. Talabat-style UI with dual Arabic/English RTL support.",
                url: "/downloads/FixIt-Consumer.apk"
            }},
            {{
                id: "apk-2",
                name: "FixIt-Vendor.apk",
                device: "wd_1tb",
                device_label: "WD 1TB Vault (D:)",
                type: "apk",
                path: "D:\\\\JarvisVault\\\\FixItAPKs\\\\FixIt-Vendor.apk",
                size: "3.1 MB",
                size_bytes: 3250000,
                desc: "Production release APK for FixIt Service Vendors & Technicians. Job photo verification & payout tracking.",
                url: "/downloads/FixIt-Vendor.apk"
            }},
            {{
                id: "apk-3",
                name: "JARVIS.apk",
                device: "phone",
                device_label: "Galaxy S26 Ultra",
                type: "apk",
                path: "/storage/emulated/0/Download/JARVIS.apk",
                size: "46.0 MB",
                size_bytes: 48234496,
                desc: "Native Android Jarvis Agent with sub-second Gemini 2.0 Flash engine & multi-device bridge.",
                url: "/downloads/JARVIS.apk"
            }},
            {{
                id: "doc-2",
                name: "MOCIIP_Commercial_Registration_Oman.pdf",
                device: "wd_1tb",
                device_label: "WD 1TB Vault (D:)",
                type: "document",
                path: "D:\\\\JarvisVault\\\\Legal\\\\MOCIIP_Commercial_Registration_Oman.pdf",
                size: "850 KB",
                size_bytes: 870400,
                desc: "Official Ministry of Commerce, Industry and Investment Promotion (MOCIIP) regulatory compliance filing.",
                url: "/docs/mociip"
            }},
            {{
                id: "doc-3",
                name: "Freelance_Contractor_Protected_Payment_Terms.pdf",
                device: "wd_1tb",
                device_label: "WD 1TB Vault (D:)",
                type: "document",
                path: "D:\\\\JarvisVault\\\\Legal\\\\Freelance_Contractor_Protected_Payment_Terms.pdf",
                size: "620 KB",
                size_bytes: 634880,
                desc: "Oman Labor Law compliant escrow and protected payment terms for freelance technicians.",
                url: "/docs/contractor-terms"
            }},
            {{
                id: "vid-1",
                name: "Screen_Recording_FixIt_Flow.mp4",
                device: "phone",
                device_label: "Galaxy S26 Ultra",
                type: "video",
                path: "/storage/emulated/0/DCIM/Screen_Recording_FixIt_Flow.mp4",
                size: "35.2 MB",
                size_bytes: 36909875,
                desc: "Full recorded walkthrough of customer booking, vendor bidding, and completed job photo flow on Android.",
                url: "/downloads/Screen_Recording_FixIt_Flow.mp4"
            }},
            {{
                id: "raw-1",
                name: "jarvis_memory.db",
                device: "wd_1tb",
                device_label: "WD 1TB Vault (D:)",
                type: "raw",
                path: "D:\\\\JarvisVault\\\\jarvis_memory.db",
                size: "5.2 MB",
                size_bytes: 5452595,
                desc: "SQLite database containing 100% of unified state, conversation memory, file indexes, and learned rules.",
                url: "#"
            }},
            {{
                id: "raw-2",
                name: "System_Diagnostics.log",
                device: "pc_c",
                device_label: "PC Host (C:)",
                type: "raw",
                path: "C:\\\\JarvisBackup\\\\System_Diagnostics.log",
                size: "128 KB",
                size_bytes: 131072,
                desc: "Hardware health log: CPU temperatures, RAM usage, SSD SMART status, and keepalive pings.",
                url: "#"
            }}
        ];

        function renderFileCards(items) {{
            const grid = document.getElementById('files-grid');
            if (items.length === 0) {{
                grid.innerHTML = '<div class="col-span-full py-12 text-center text-slate-500">No items match your filter.</div>';
                return;
            }}

            grid.innerHTML = items.map(item => {{
                let typeIcon = '';
                let badgeColor = '';
                let actionBtn = '';
                const safeName = encodeURIComponent(item.name || '');
                const safeUrl = item.source === 'live_pc'
                    ? `/api/vault/preview?path=${{encodeURIComponent(item.path || '')}}`
                    : (item.url || '#');
                const dlUrl = item.source === 'live_pc'
                    ? `/api/vault/preview?path=${{encodeURIComponent(item.path || '')}}&download=true`
                    : safeUrl;
                const sizeLabel = item.size || (item.size_bytes ? `${{(item.size_bytes / (1024 * 1024)).toFixed(2)}} MB` : '--');
                const descText = item.desc || `Indexed from ${{item.device_label || item.device}}`;

                if (item.type === 'video') {{
                    typeIcon = `<svg class="w-6 h-6 text-fuchsia-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>`;
                    badgeColor = 'bg-fuchsia-500/10 text-fuchsia-400 border-fuchsia-500/20';
                    actionBtn = `<button onclick="playVideo(decodeURIComponent('${{safeName}}'), '${{safeUrl}}', '${{sizeLabel}}')" class="w-full py-2 bg-fuchsia-600/20 hover:bg-fuchsia-600/30 text-fuchsia-300 border border-fuchsia-500/30 rounded-xl font-semibold text-xs transition flex items-center justify-center gap-1.5">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z"/></svg>
                        <span>Watch Video</span>
                    </button>`;
                }} else if (item.type === 'document') {{
                    typeIcon = `<svg class="w-6 h-6 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/></svg>`;
                    badgeColor = 'bg-indigo-500/10 text-indigo-400 border-indigo-500/20';
                    actionBtn = `<div class="grid grid-cols-2 gap-2">
                        <button onclick="previewDoc(decodeURIComponent('${{safeName}}'), '${{safeUrl}}')" class="py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-xl font-semibold text-xs transition">Preview</button>
                        <a href="${{dlUrl}}" download class="py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl font-semibold text-xs transition text-center flex items-center justify-center gap-1">
                            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
                            <span>Download</span>
                        </a>
                    </div>`;
                }} else if (item.type === 'apk') {{
                    typeIcon = `<svg class="w-6 h-6 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z"/></svg>`;
                    badgeColor = 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20';
                    actionBtn = `<a href="${{dlUrl}}" download class="w-full py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl font-semibold text-xs transition flex items-center justify-center gap-1.5 shadow-lg shadow-emerald-900/20">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
                        <span>Download Package</span>
                    </a>`;
                }} else {{
                    typeIcon = `<svg class="w-6 h-6 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4"/></svg>`;
                    badgeColor = 'bg-cyan-500/10 text-cyan-400 border-cyan-500/20';
                    actionBtn = `<button onclick="inspectRaw(decodeURIComponent('${{safeName}}'), '${{encodeURIComponent(item.path || '')}}', '${{item.source || 'fallback'}}')" class="w-full py-2 bg-cyan-600/20 hover:bg-cyan-600/30 text-cyan-300 border border-cyan-500/30 rounded-xl font-semibold text-xs transition flex items-center justify-center gap-1.5">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/></svg>
                        <span>Inspect Raw Data</span>
                    </button>`;
                }}

                return `
                <div class="glass-panel p-5 rounded-2xl flex flex-col justify-between hover:border-slate-700 transition">
                    <div>
                        <div class="flex items-start justify-between gap-3 mb-3">
                            <div class="w-10 h-10 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-center">
                                ${{typeIcon}}
                            </div>
                            <div class="flex items-center gap-1.5">
                                <span class="px-2 py-0.5 rounded-full text-[10px] font-bold border ${{badgeColor}} uppercase">
                                    ${{item.type}}
                                </span>
                                <span class="text-xs font-mono text-slate-400 font-bold">${{sizeLabel}}</span>
                            </div>
                        </div>

                        <h4 class="font-bold text-sm text-white mb-1 truncate" title="${{item.name}}">${{item.name}}</h4>
                        <p class="text-xs text-slate-400 line-clamp-2 mb-3">${{descText}}</p>
                        
                        <div class="bg-[#050811] p-2.5 rounded-xl border border-slate-800/80 mb-4 text-[11px] font-mono text-slate-400 space-y-1">
                            <div class="flex justify-between">
                                <span class="text-slate-500">Device:</span>
                                <span class="text-cyan-400 font-semibold">${{item.device_label || item.device}}</span>
                            </div>
                            <div class="flex justify-between truncate" title="${{item.path}}">
                                <span class="text-slate-500">Path:</span>
                                <span class="text-slate-300 truncate max-w-[170px]">${{item.path}}</span>
                            </div>
                        </div>
                    </div>

                    <div>
                        ${{actionBtn}}
                    </div>
                </div>
                `;
            }}).join('');
        }}

        async function loadVaultFiles() {{
            const q = document.getElementById('web-search-input').value;
            const dev = document.getElementById('web-device-filter').value;
            const typ = document.getElementById('web-type-filter').value;
            try {{
                const res = await fetch(`/api/vault/files?device=${{encodeURIComponent(dev)}}&ftype=${{encodeURIComponent(typ)}}&q=${{encodeURIComponent(q)}}`);
                const data = await res.json();
                const badge = document.getElementById('pc-status-badge');
                if (badge) {{
                    badge.textContent = data.pc_online ? 'ONLINE (24/7)' : 'READY / STANDBY';
                    badge.className = data.pc_online
                        ? 'px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/10 text-emerald-400'
                        : 'px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/10 text-amber-400';
                }}
                if (data.files && data.files.length > 0) {{
                    renderFileCards(data.files);
                    return;
                }}
            }} catch (e) {{
                console.warn('Live vault API fallback:', e);
            }}
            const ql = q.toLowerCase();
            const filtered = MASTER_FILES.filter(f => {{
                const matchQ = f.name.toLowerCase().includes(ql) || f.desc.toLowerCase().includes(ql) || f.path.toLowerCase().includes(ql);
                const matchDev = dev === 'ALL' || f.device.toUpperCase() === dev.toUpperCase();
                const matchTyp = typ === 'ALL' || f.type === typ;
                return matchQ && matchDev && matchTyp;
            }});
            renderFileCards(filtered);
        }}

        async function triggerRemoteScan() {{
            const btn = document.getElementById('scan-btn');
            if (btn) btn.textContent = 'Syncing...';
            try {{
                await fetch('/api/vault/scan', {{ method: 'POST' }});
                await loadVaultFiles();
            }} catch (e) {{
                console.error(e);
            }} finally {{
                if (btn) btn.textContent = 'Sync Drives';
            }}
        }}

        function playVideo(name, url, size) {{
            document.getElementById('video-title').textContent = name;
            document.getElementById('video-meta').textContent = `${{name}} • ${{size}} • Streamed via Cloud Relay`;
            document.getElementById('video-source').src = url;
            document.getElementById('video-download-btn').href = url;
            const player = document.getElementById('video-player');
            player.load();
            player.play().catch(e => console.log('Autoplay blocked:', e));
            document.getElementById('video-modal').classList.remove('hidden');
        }}

        function previewDoc(name, url) {{
            document.getElementById('doc-title').textContent = name;
            document.getElementById('doc-direct-download').href = url;
            document.getElementById('doc-iframe').src = url;
            document.getElementById('doc-modal').classList.remove('hidden');
        }}

        async function inspectRaw(name, encodedPath, source) {{
            const rawPath = decodeURIComponent(encodedPath);
            document.getElementById('raw-title').textContent = `${{name}} (${{rawPath}})`;
            document.getElementById('raw-content').textContent = 'Loading raw data from device...';
            document.getElementById('raw-modal').classList.remove('hidden');

            if (source === 'live_pc') {{
                try {{
                    const res = await fetch(`/api/vault/preview?path=${{encodedPath}}&mode=json`);
                    if (res.ok) {{
                        const payload = await res.json();
                        if (payload.mode === 'text') {{
                            document.getElementById('raw-content').textContent = payload.content || '';
                            return;
                        }}
                        document.getElementById('raw-content').textContent = JSON.stringify(payload, null, 2);
                        return;
                    }}
                }} catch (e) {{
                    console.warn('Live raw inspect failed:', e);
                }}
            }}
            const fallbackInfo = {{
                "file": name,
                "path": rawPath,
                "note": "Start MixedJarvisWorker.exe on Windows 11 to stream live raw file bytes."
            }};
            document.getElementById('raw-content').textContent = JSON.stringify(fallbackInfo, null, 2);
        }}

        function copyRawContent() {{
            const text = document.getElementById('raw-content').textContent;
            navigator.clipboard.writeText(text);
            alert("Raw data copied to clipboard.");
        }}

        function closeModal(id) {{
            document.getElementById(id).classList.add('hidden');
            if (id === 'video-modal') {{
                const p = document.getElementById('video-player');
                p.pause();
            }}
        }}

        // Initialize with live backend data
        loadVaultFiles();
    </script>
</body>
</html>
"""


def render_legal_docs_portal_html(active_tab: str = "report") -> str:
    """
    Renders the dedicated Legal & Documents Portal with academic report,
    MOCIIP registration, contractor terms, and APK download pages.
    """
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FixIt & Jarvis - Legal Documents & Compliance Hub</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}
        code, pre, .font-mono {{ font-family: 'JetBrains Mono', monospace; }}
        .glass-panel {{
            background: rgba(15, 23, 42, 0.85);
            backdrop-filter: blur(16px);
            border: 1px solid rgba(51, 65, 85, 0.5);
        }}
    </style>
</head>
<body class="bg-[#050811] text-slate-100 min-h-screen flex flex-col antialiased">
    <!-- Header -->
    <header class="border-b border-slate-800/80 glass-panel sticky top-0 z-40 px-6 py-4 flex items-center justify-between">
        <div class="flex items-center gap-3">
            <a href="/" class="w-10 h-10 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-center text-slate-400 hover:text-white transition">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/></svg>
            </a>
            <div>
                <div class="flex items-center gap-2">
                    <h1 class="font-extrabold text-lg text-white">LEGAL & DOCUMENT HUB</h1>
                    <span class="text-[10px] px-2 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 font-semibold uppercase">Official Release</span>
                </div>
                <p class="text-xs text-slate-400">Academic Whitepaper • MOCIIP Compliance • Contractor Protected Payment</p>
            </div>
        </div>

        <div class="flex items-center gap-3">
            <a href="/downloads/FixIt-Platform-Master-Report.pdf" target="_blank" class="px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white font-semibold rounded-xl text-xs flex items-center gap-1.5 shadow-lg shadow-cyan-900/30 transition">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
                <span>Download Report (PDF)</span>
            </a>
            <a href="/downloads/FixIt-Consumer.apk" download class="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white font-semibold rounded-xl text-xs flex items-center gap-1.5 shadow-lg shadow-emerald-900/30 transition">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
                <span>Install FixIt APK</span>
            </a>
        </div>
    </header>

    <!-- Content -->
    <main class="flex-1 max-w-6xl w-full mx-auto p-6 space-y-6">
        <!-- Navigation Tabs -->
        <div class="flex flex-wrap items-center gap-2 border-b border-slate-800 pb-4">
            <button onclick="switchTab('report')" id="tab-report" class="px-4 py-2 rounded-xl text-xs font-bold transition {'bg-cyan-600 text-white' if active_tab == 'report' else 'bg-slate-900 text-slate-400 hover:text-white'}">
                Platform Architecture Report
            </button>
            <button onclick="switchTab('mociip')" id="tab-mociip" class="px-4 py-2 rounded-xl text-xs font-bold transition {'bg-cyan-600 text-white' if active_tab == 'mociip' else 'bg-slate-900 text-slate-400 hover:text-white'}">
                Commercial Registration (CR / MOCIIP)
            </button>
            <button onclick="switchTab('contractor')" id="tab-contractor" class="px-4 py-2 rounded-xl text-xs font-bold transition {'bg-cyan-600 text-white' if active_tab == 'contractor' else 'bg-slate-900 text-slate-400 hover:text-white'}">
                Freelancer & Contractor Terms
            </button>
            <button onclick="switchTab('apps')" id="tab-apps" class="px-4 py-2 rounded-xl text-xs font-bold transition {'bg-cyan-600 text-white' if active_tab == 'apps' else 'bg-slate-900 text-slate-400 hover:text-white'}">
                App Installation Packages (APKs)
            </button>
            <button onclick="switchTab('custom')" id="tab-custom" class="px-4 py-2 rounded-xl text-xs font-bold transition {'bg-cyan-600 text-white' if active_tab == 'custom' else 'bg-slate-900 text-slate-400 hover:text-white'}">
                + Custom Legal Pages
            </button>
        </div>

        <!-- Section 1: Academic Report -->
        <div id="section-report" class="{'block' if active_tab == 'report' else 'hidden'} space-y-6">
            <div class="glass-panel p-6 rounded-2xl flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <h2 class="text-xl font-extrabold text-white">FixIt Platform Master Engineering Report</h2>
                    <p class="text-xs text-slate-400 mt-1">Official comprehensive research paper on Autonomous Mobile Architecture & On-Demand Marketplace Engineering in Oman.</p>
                </div>
                <div class="flex gap-2">
                    <a href="/downloads/FixIt-Platform-Master-Report.pdf" target="_blank" class="px-4 py-2.5 bg-cyan-600 hover:bg-cyan-500 text-white font-semibold text-xs rounded-xl transition flex items-center gap-2">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
                        <span>Open Full Screen PDF</span>
                    </a>
                </div>
            </div>

            <!-- PDF Embedded Preview -->
            <div class="glass-panel rounded-2xl overflow-hidden p-2">
                <iframe src="/downloads/FixIt-Platform-Master-Report.pdf" class="w-full h-[700px] rounded-xl border border-slate-800"></iframe>
            </div>
        </div>

        <!-- Section 2: MOCIIP Commercial Registration -->
        <div id="section-mociip" class="{'block' if active_tab == 'mociip' else 'hidden'} space-y-6">
            <div class="glass-panel p-8 rounded-2xl space-y-5">
                <div class="flex items-center justify-between border-b border-slate-800 pb-4">
                    <div>
                        <span class="text-xs font-bold text-cyan-400 uppercase tracking-wider">Sultanate of Oman</span>
                        <h2 class="text-2xl font-black text-white mt-0.5">Commercial Registration (CR) & Licensing</h2>
                    </div>
                    <span class="px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-bold">VERIFIED & COMPLIANT</span>
                </div>

                <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs font-mono">
                    <div class="bg-[#050811] p-4 rounded-xl border border-slate-800">
                        <span class="text-slate-500 block mb-1">Company / Entity:</span>
                        <span class="text-slate-200 font-bold text-sm">FixIt Now Technologies LLC (Oman)</span>
                    </div>
                    <div class="bg-[#050811] p-4 rounded-xl border border-slate-800">
                        <span class="text-slate-500 block mb-1">Supervisory Ministry:</span>
                        <span class="text-slate-200 font-bold text-sm">MOCIIP (Commerce, Industry & Investment)</span>
                    </div>
                    <div class="bg-[#050811] p-4 rounded-xl border border-slate-800">
                        <span class="text-slate-500 block mb-1">Registered Address:</span>
                        <span class="text-slate-200">Salalah Free Zone / Muscat Governorate, Sultanate of Oman</span>
                    </div>
                    <div class="bg-[#050811] p-4 rounded-xl border border-slate-800">
                        <span class="text-slate-500 block mb-1">Authorized Activities:</span>
                        <span class="text-slate-200">E-Marketplace Software, On-Demand Home Services Brokerage</span>
                    </div>
                </div>

                <div class="text-xs text-slate-300 leading-relaxed space-y-3 pt-2">
                    <p>FixIt operates under strict regulatory alignment with the Sultanate of Oman Royal Decree on E-Commerce and Digital Consumer Protection. All service contracts generated via FixIt enforce binding terms between customers and licensed local service technicians.</p>
                </div>
            </div>
        </div>

        <!-- Section 3: Contractor Terms -->
        <div id="section-contractor" class="{'block' if active_tab == 'contractor' else 'hidden'} space-y-6">
            <div class="glass-panel p-8 rounded-2xl space-y-5">
                <div class="border-b border-slate-800 pb-4">
                    <span class="text-xs font-bold text-indigo-400 uppercase tracking-wider">Legal Safeguard</span>
                    <h2 class="text-2xl font-black text-white mt-0.5">Freelancer & Contractor Protected Payment Agreement</h2>
                </div>

                <div class="space-y-4 text-xs text-slate-300 leading-relaxed">
                    <div class="p-4 bg-slate-900/60 rounded-xl border border-slate-800">
                        <h4 class="font-bold text-white text-sm mb-1">1. Protected Payment (Customer Escrow)</h4>
                        <p class="text-slate-400">When a customer initiates a service request in Oman Rials (OMR), the agreed amount is authorized and secured. Funds are released to the vendor only upon successful job photo verification and mutual sign-off.</p>
                    </div>

                    <div class="p-4 bg-slate-900/60 rounded-xl border border-slate-800">
                        <h4 class="font-bold text-white text-sm mb-1">2. Job Photo Verification Standard</h4>
                        <p class="text-slate-400">Vendors must upload clear before-and-after photographic evidence of the repaired equipment or installation site. This guarantees zero fraudulent claims and ensures compliance with Oman consumer quality standards.</p>
                    </div>

                    <div class="p-4 bg-slate-900/60 rounded-xl border border-slate-800">
                        <h4 class="font-bold text-white text-sm mb-1">3. Dispute Resolution & Mediation</h4>
                        <p class="text-slate-400">Any pricing or workmanship dispute triggers an automatic mediation hold reviewed by our Salalah/Muscat operations support team within 24 business hours.</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Section 4: App Packages -->
        <div id="section-apps" class="{'block' if active_tab == 'apps' else 'hidden'} space-y-6">
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <!-- Consumer App -->
                <div class="glass-panel p-6 rounded-2xl flex flex-col justify-between">
                    <div>
                        <div class="w-12 h-12 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 flex items-center justify-center mb-4">
                            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z"/></svg>
                        </div>
                        <h3 class="font-extrabold text-base text-white">FixIt Consumer App</h3>
                        <p class="text-xs text-slate-400 mt-1 mb-4">Customer mobile app for booking AC, electrical, plumbing, and home maintenance services across Oman.</p>
                        
                        <div class="text-[11px] font-mono text-slate-400 space-y-1 mb-6">
                            <div>Version: <span class="text-white font-bold">v1.0.4 Release</span></div>
                            <div>Size: <span class="text-cyan-400 font-bold">3.1 MB</span></div>
                            <div>Android Baseline: <span class="text-slate-300">Android 9.0+</span></div>
                        </div>
                    </div>

                    <a href="/downloads/FixIt-Consumer.apk" download class="w-full py-3 bg-cyan-600 hover:bg-cyan-500 active:scale-95 text-white font-semibold rounded-xl text-xs flex items-center justify-center gap-2 shadow-lg shadow-cyan-900/30 transition">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
                        <span>Download Consumer APK</span>
                    </a>
                </div>

                <!-- Vendor App -->
                <div class="glass-panel p-6 rounded-2xl flex flex-col justify-between">
                    <div>
                        <div class="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400 flex items-center justify-center mb-4">
                            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"/></svg>
                        </div>
                        <h3 class="font-extrabold text-base text-white">FixIt Vendor Partner App</h3>
                        <p class="text-xs text-slate-400 mt-1 mb-4">Contractor and technician app for receiving service requests, submitting estimates, and photo sign-off.</p>
                        
                        <div class="text-[11px] font-mono text-slate-400 space-y-1 mb-6">
                            <div>Version: <span class="text-white font-bold">v1.0.4 Release</span></div>
                            <div>Size: <span class="text-indigo-400 font-bold">3.1 MB</span></div>
                            <div>Android Baseline: <span class="text-slate-300">Android 9.0+</span></div>
                        </div>
                    </div>

                    <a href="/downloads/FixIt-Vendor.apk" download class="w-full py-3 bg-indigo-600 hover:bg-indigo-500 active:scale-95 text-white font-semibold rounded-xl text-xs flex items-center justify-center gap-2 shadow-lg shadow-indigo-900/30 transition">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
                        <span>Download Vendor APK</span>
                    </a>
                </div>

                <!-- JARVIS App -->
                <div class="glass-panel p-6 rounded-2xl flex flex-col justify-between">
                    <div>
                        <div class="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 flex items-center justify-center mb-4">
                            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
                        </div>
                        <h3 class="font-extrabold text-base text-white">JARVIS Android Master</h3>
                        <p class="text-xs text-slate-400 mt-1 mb-4">Autonomous AI operator with device control, email automation, WhatsApp bridge, and PC sync.</p>
                        
                        <div class="text-[11px] font-mono text-slate-400 space-y-1 mb-6">
                            <div>Engine: <span class="text-emerald-400 font-bold">Gemini 2.0 Flash</span></div>
                            <div>Size: <span class="text-white font-bold">46.0 MB</span></div>
                            <div>Target: <span class="text-slate-300">Galaxy S26 Ultra</span></div>
                        </div>
                    </div>

                    <a href="/downloads/JARVIS.apk" download class="w-full py-3 bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white font-semibold rounded-xl text-xs flex items-center justify-center gap-2 shadow-lg shadow-emerald-900/30 transition">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
                        <span>Download JARVIS APK</span>
                    </a>
                </div>
            </div>
        </div>
        <!-- Section 5: Custom Legal Document Creator & Saved Pages -->
        <div id="section-custom" class="{'block' if active_tab == 'custom' else 'hidden'} space-y-6">
            <div class="glass-panel p-6 rounded-2xl space-y-4">
                <div>
                    <h2 class="text-xl font-extrabold text-white">Create Legal Document Page</h2>
                    <p class="text-xs text-slate-400 mt-0.5">Publish any contract, NDA, or compliance file as its own standalone page with PDF, TXT &amp; HTML downloads.</p>
                </div>
                <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
                    <input id="legal-title" type="text" placeholder="Document Title (e.g. Oman Vendor SLA)" class="px-3.5 py-2.5 bg-slate-900 border border-slate-700 rounded-xl text-xs text-slate-100 focus:outline-none focus:border-cyan-500">
                    <input id="legal-category" type="text" placeholder="Category (e.g. Compliance / NDA)" class="px-3.5 py-2.5 bg-slate-900 border border-slate-700 rounded-xl text-xs text-slate-100 focus:outline-none focus:border-cyan-500">
                    <input id="legal-slug" type="text" placeholder="URL Slug (e.g. vendor-sla)" class="px-3.5 py-2.5 bg-slate-900 border border-slate-700 rounded-xl text-xs text-slate-100 font-mono focus:outline-none focus:border-cyan-500">
                </div>
                <textarea id="legal-content" rows="6" placeholder="Paste legal agreement text or clauses here..." class="w-full px-3.5 py-3 bg-slate-900 border border-slate-700 rounded-xl text-xs text-slate-100 focus:outline-none focus:border-cyan-500"></textarea>
                <div class="flex items-center justify-between">
                    <span id="legal-create-status" class="text-xs text-emerald-400"></span>
                    <button onclick="createLegalPage()" class="px-5 py-2.5 bg-cyan-600 hover:bg-cyan-500 text-white font-semibold text-xs rounded-xl transition">
                        Publish Document Page
                    </button>
                </div>
            </div>

            <div class="glass-panel p-6 rounded-2xl space-y-3">
                <h3 class="text-sm font-bold text-white uppercase tracking-wider">Saved Document Pages</h3>
                <div id="saved-legal-list" class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                    <div class="text-slate-500">Loading saved document pages...</div>
                </div>
            </div>
        </div>
    </main>

    <footer class="border-t border-slate-800/80 p-6 text-center text-xs text-slate-500">
        FixIt Technologies LLC • Official Academic and Commercial Compliance Portal
    </footer>

    <script>
        function switchTab(name) {{
            const tabs = ['report', 'mociip', 'contractor', 'apps', 'custom'];
            tabs.forEach(t => {{
                const sec = document.getElementById('section-' + t);
                const btn = document.getElementById('tab-' + t);
                if (!sec || !btn) return;
                if (t === name) {{
                    sec.classList.remove('hidden');
                    btn.className = "px-4 py-2 rounded-xl text-xs font-bold transition bg-cyan-600 text-white";
                }} else {{
                    sec.classList.add('hidden');
                    btn.className = "px-4 py-2 rounded-xl text-xs font-bold transition bg-slate-900 text-slate-400 hover:text-white";
                }}
            }});
            if (name === 'custom') loadSavedLegalPages();
        }}

        async function loadSavedLegalPages() {{
            const box = document.getElementById('saved-legal-list');
            if (!box) return;
            try {{
                const res = await fetch('/api/legal/list');
                const data = await res.json();
                if (!data.documents || data.documents.length === 0) {{
                    box.innerHTML = '<div class="text-slate-500">No custom document pages published yet.</div>';
                    return;
                }}
                box.innerHTML = data.documents.map(d => `
                    <a href="${{d.url}}" target="_blank" class="p-4 bg-slate-900/70 hover:bg-slate-800 border border-slate-800 rounded-xl flex items-center justify-between transition">
                        <div>
                            <div class="font-bold text-slate-100">${{d.title}}</div>
                            <div class="text-[11px] font-mono text-cyan-400">${{d.url}}</div>
                        </div>
                        <span class="px-3 py-1 bg-cyan-600/20 text-cyan-300 rounded-lg font-semibold">Open</span>
                    </a>
                `).join('');
            }} catch (e) {{
                box.innerHTML = '<div class="text-red-400">Could not load saved pages.</div>';
            }}
        }}

        async function createLegalPage() {{
            const title = document.getElementById('legal-title').value.trim();
            const category = document.getElementById('legal-category').value.trim();
            const slug = document.getElementById('legal-slug').value.trim();
            const content = document.getElementById('legal-content').value.trim();
            const status = document.getElementById('legal-create-status');
            if (!title || !content) {{
                status.textContent = 'Please provide a title and document content.';
                return;
            }}
            status.textContent = 'Publishing...';
            try {{
                const res = await fetch('/api/legal/create', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ title, category, slug, content }})
                }});
                const data = await res.json();
                if (data.success) {{
                    status.innerHTML = `Published at <a href="${{data.url}}" target="_blank" class="underline font-bold">${{data.url}}</a>`;
                    loadSavedLegalPages();
                }} else {{
                    status.textContent = 'Failed to publish.';
                }}
            }} catch (e) {{
                status.textContent = 'Error: ' + e.message;
            }}
        }}

        loadSavedLegalPages();
    </script>
</body>
</html>
"""


def render_pc_dashboard_html(
    pc_online: bool = False,
    external_url: str = "https://jarvis-ol0u.onrender.com"
) -> str:
    """
    Renders the Web-Accessible PC Dashboard & Live Screen Control Center at /pc.
    Allows viewing live Windows 11 screen, clicking/typing remotely, running autonomous tasks,
    and monitoring telemetry from any phone or browser anywhere.
    """
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mixed Jarvis - Web PC Dashboard &amp; Live Screen</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}
        code, pre, .font-mono {{ font-family: 'JetBrains Mono', monospace; }}
        .glass-panel {{
            background: rgba(15, 23, 42, 0.86);
            backdrop-filter: blur(16px);
            border: 1px solid rgba(51, 65, 85, 0.55);
        }}
    </style>
</head>
<body class="bg-[#050811] text-slate-100 min-h-screen flex flex-col antialiased">
    <header class="border-b border-slate-800/80 glass-panel sticky top-0 z-40 px-6 py-4 flex items-center justify-between gap-3 flex-wrap">
        <div class="flex items-center gap-3">
            <a href="/" class="w-10 h-10 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-center text-slate-400 hover:text-white transition">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
            </a>
            <div>
                <div class="flex items-center gap-2">
                    <h1 class="font-extrabold text-lg text-white">PC REMOTE DESK</h1>
                    <span id="pc-live-pill" class="px-2.5 py-0.5 text-[10px] font-bold rounded-full {'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30' if pc_online else 'bg-amber-500/10 text-amber-400 border border-amber-500/30'}">
                        {'ONLINE (24/7)' if pc_online else 'STANDBY / OFFLINE'}
                    </span>
                </div>
                <p class="text-xs text-slate-400">Acer Aspire 3 • Live Screen Stream • Remote Task Dispatcher</p>
            </div>
        </div>

        <div class="flex items-center gap-2">
            <a href="/" class="px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold rounded-xl transition">Web Vault</a>
            <a href="/docs" class="px-3.5 py-2 bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 text-xs font-semibold rounded-xl transition">Legal Hub</a>
        </div>
    </header>

    <main class="flex-1 max-w-7xl w-full mx-auto p-6 space-y-6">
        <!-- Hardware Telemetry Row -->
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div class="glass-panel p-4 rounded-2xl">
                <span class="text-[11px] uppercase font-bold text-slate-400">CPU Load</span>
                <div id="tel-cpu" class="text-2xl font-extrabold text-cyan-400 mt-1">--%</div>
                <div class="text-[11px] text-slate-500 mt-1">Windows 11 Host</div>
            </div>
            <div class="glass-panel p-4 rounded-2xl">
                <span class="text-[11px] uppercase font-bold text-slate-400">Memory (RAM)</span>
                <div id="tel-ram" class="text-xl font-extrabold text-white mt-1">-- / -- GB</div>
                <div id="tel-ram-pct" class="text-[11px] text-slate-500 mt-1">--% used</div>
            </div>
            <div class="glass-panel p-4 rounded-2xl">
                <span class="text-[11px] uppercase font-bold text-slate-400">1TB WD Drive (D:)</span>
                <div id="tel-disk-d" class="text-xl font-extrabold text-indigo-400 mt-1">-- GB free</div>
                <div class="text-[11px] text-slate-500 mt-1 font-mono">D:\\JarvisVault</div>
            </div>
            <div class="glass-panel p-4 rounded-2xl">
                <span class="text-[11px] uppercase font-bold text-slate-400">Power &amp; Disk C:</span>
                <div id="tel-batt" class="text-xl font-extrabold text-emerald-400 mt-1">--%</div>
                <div id="tel-disk-c" class="text-[11px] text-slate-500 mt-1">C: -- GB free</div>
            </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <!-- Left / Main: Live Screen Monitor -->
            <div class="lg:col-span-7 glass-panel rounded-2xl overflow-hidden flex flex-col">
                <div class="p-4 border-b border-slate-800 flex flex-wrap items-center justify-between gap-2">
                    <div>
                        <h2 class="font-bold text-sm text-white">Live Windows 11 Screen</h2>
                        <p id="screen-meta" class="text-[11px] text-slate-400 font-mono">Tap screen to click remotely • Enable Live Watch for auto-refresh</p>
                    </div>
                    <div class="flex items-center gap-2">
                        <button id="btn-live-stream" onclick="toggleLiveStream()" class="px-3.5 py-2 bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 text-xs font-bold rounded-xl transition">
                            Start Live Stream
                        </button>
                        <button onclick="fetchScreenFrame(true)" class="px-3.5 py-2 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold rounded-xl transition">
                            Screenshot
                        </button>
                        <a id="btn-dl-shot" href="#" download="pc_screenshot.jpg" class="px-3 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold rounded-xl transition hidden">
                            Save
                        </a>
                    </div>
                </div>

                <div class="bg-black relative flex-1 min-h-[300px] flex items-center justify-center p-2">
                    <img id="pc-screen-img" onclick="handleScreenClick(event)" src="" alt="PC Screen Preview" class="max-w-full max-h-[520px] rounded-lg cursor-crosshair hidden shadow-2xl border border-slate-800" />
                    <div id="pc-screen-placeholder" class="text-center p-8 text-slate-500 text-xs space-y-2">
                        <svg class="w-10 h-10 mx-auto text-slate-600" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>
                        <p>Click <strong>Screenshot</strong> or <strong>Start Live Stream</strong> to view Acer Aspire 3 live.</p>
                    </div>
                </div>

                <!-- Remote Keyboard Strip -->
                <div class="p-3 bg-slate-900/70 border-t border-slate-800 flex items-center gap-2">
                    <input id="remote-key-text" onkeydown="if(event.key==='Enter') sendRemoteKeys(true)" type="text" placeholder="Type text into active PC window (press Enter to send)..." class="flex-1 px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500">
                    <button onclick="sendRemoteKeys(true)" class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-cyan-300 text-xs font-bold rounded-xl transition">Send Keys</button>
                </div>
            </div>

            <!-- Right: Tell PC Jarvis To Do Something & Live Tasks -->
            <div class="lg:col-span-5 space-y-6">
                <!-- Autonomous PC Task Dispatcher -->
                <div class="glass-panel rounded-2xl p-5 space-y-3">
                    <div>
                        <h2 class="font-bold text-sm text-white">Command PC Jarvis</h2>
                        <p class="text-[11px] text-slate-400">Tell PC Jarvis what to build or run while you watch live. Sends mobile push notification when done.</p>
                    </div>
                    <textarea id="pc-task-prompt" rows="3" placeholder="Example: Open VS Code or organize my FixIt APKs on D: drive, then notify me when done..." class="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500"></textarea>
                    <button id="btn-run-task" onclick="submitPcTask()" class="w-full py-2.5 bg-cyan-600 hover:bg-cyan-500 text-white font-bold text-xs rounded-xl shadow-lg shadow-cyan-900/30 transition">
                        Send Task to PC Jarvis
                    </button>

                    <!-- Active / Recent Task Feed -->
                    <div class="pt-2 border-t border-slate-800 space-y-2">
                        <div class="flex items-center justify-between text-[11px] font-bold text-slate-400 uppercase">
                            <span>Remote Tasks &amp; Notifications</span>
                            <button onclick="refreshTasks()" class="text-cyan-400 hover:underline">Refresh</button>
                        </div>
                        <div id="pc-tasks-list" class="max-h-56 overflow-y-auto space-y-2 text-xs">
                            <div class="text-slate-500">No remote tasks queued yet.</div>
                        </div>
                    </div>
                </div>

                <!-- Quick PowerShell Terminal -->
                <div class="glass-panel rounded-2xl p-5 space-y-3">
                    <div class="flex items-center justify-between">
                        <h3 class="font-bold text-sm text-white">Direct PowerShell</h3>
                        <span class="text-[10px] font-mono text-slate-500">Win11 Host</span>
                    </div>
                    <div class="flex gap-2">
                        <input id="ps-cmd-input" onkeydown="if(event.key==='Enter') runPowerShellCmd()" type="text" value="Get-Process | Select -First 5" class="flex-1 px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl font-mono text-xs text-cyan-300 focus:outline-none focus:border-cyan-500">
                        <button onclick="runPowerShellCmd()" class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white font-bold text-xs rounded-xl transition">Run</button>
                    </div>
                    <pre id="ps-output" class="bg-[#03060c] border border-slate-800 rounded-xl p-3 font-mono text-[11px] text-cyan-300 max-h-40 overflow-y-auto whitespace-pre-wrap">Ready.</pre>
                </div>
            </div>
        </div>
    </main>

    <script>
        let liveTimer = null;
        let isFetchingFrame = false;

        async function refreshHealth() {{
            try {{
                const res = await fetch('/health');
                const data = await res.json();
                const pc = data.pc_worker || {{}};
                const online = !!pc.online;
                const pill = document.getElementById('pc-live-pill');
                pill.textContent = online ? 'ONLINE (24/7)' : 'STANDBY / OFFLINE';
                pill.className = online
                    ? 'px-2.5 py-0.5 text-[10px] font-bold rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/30'
                    : 'px-2.5 py-0.5 text-[10px] font-bold rounded-full bg-amber-500/10 text-amber-400 border border-amber-500/30';

                const h = (pc.metadata && pc.metadata.health) || {{}};
                if (h.cpu) document.getElementById('tel-cpu').textContent = `${{(h.cpu.utilization_percent || 0).toFixed(1)}}%`;
                if (h.ram) {{
                    document.getElementById('tel-ram').textContent = `${{h.ram.used_gb || 0}} / ${{h.ram.total_gb || 0}} GB`;
                    document.getElementById('tel-ram-pct').textContent = `${{h.ram.percent || 0}}% used`;
                }}
                if (h.disks) {{
                    if (h.disks.WD_1TB_D_Drive) document.getElementById('tel-disk-d').textContent = `${{h.disks.WD_1TB_D_Drive.free_gb || 0}} GB free`;
                    if (h.disks.C_Drive) document.getElementById('tel-disk-c').textContent = `C: ${{h.disks.C_Drive.free_gb || 0}} GB free`;
                }}
                if (h.battery) {{
                    document.getElementById('tel-batt').textContent = `${{h.battery.percent || '--'}}% ${{h.battery.power_plugged ? 'AC' : ''}}`;
                }}
            }} catch (e) {{}}
        }}

        async function fetchScreenFrame(saveToDisk = false) {{
            if (isFetchingFrame) return;
            isFetchingFrame = true;
            const meta = document.getElementById('screen-meta');
            try {{
                const res = await fetch(`/api/pc/screen?quality=65&width=1280&save=${{saveToDisk}}`);
                const data = await res.json();
                if (res.ok && data.success && data.image_base64) {{
                    const src = `data:image/jpeg;base64,${{data.image_base64}}`;
                    const img = document.getElementById('pc-screen-img');
                    img.src = src;
                    img.classList.remove('hidden');
                    document.getElementById('pc-screen-placeholder').classList.add('hidden');
                    const dl = document.getElementById('btn-dl-shot');
                    dl.href = src;
                    dl.classList.remove('hidden');
                    meta.textContent = `${{data.native_width}}x${{data.native_height}} • ${{(data.size_bytes/1024).toFixed(0)}} KB • ${{data.capture_ms}} ms`;
                }} else {{
                    meta.textContent = data.error || data.detail || 'PC Screen unavailable (is MixedJarvisWorker.exe running?)';
                }}
            }} catch (e) {{
                meta.textContent = 'Screen fetch error: ' + e.message;
            }} finally {{
                isFetchingFrame = false;
            }}
        }}

        function toggleLiveStream() {{
            const btn = document.getElementById('btn-live-stream');
            if (liveTimer) {{
                clearInterval(liveTimer);
                liveTimer = null;
                btn.textContent = 'Start Live Stream';
                btn.className = 'px-3.5 py-2 bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 text-xs font-bold rounded-xl transition';
            }} else {{
                fetchScreenFrame(false);
                liveTimer = setInterval(() => fetchScreenFrame(false), 1300);
                btn.textContent = 'Stop Live Stream';
                btn.className = 'px-3.5 py-2 bg-rose-600/20 hover:bg-rose-600/30 text-rose-300 border border-rose-500/30 text-xs font-bold rounded-xl transition';
            }}
        }}

        async function handleScreenClick(event) {{
            const img = event.target;
            const rect = img.getBoundingClientRect();
            const xNorm = Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width));
            const yNorm = Math.max(0, Math.min(1, (event.clientY - rect.top) / rect.height));
            document.getElementById('screen-meta').textContent = `Clicking PC at (${{(xNorm*100).toFixed(0)}}%, ${{(yNorm*100).toFixed(0)}}%)...`;
            await fetch('/api/pc/input', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json' }},
                body: JSON.stringify({{ type: 'click', x_norm: xNorm, y_norm: yNorm }})
            }});
            setTimeout(() => fetchScreenFrame(false), 350);
        }}

        async function sendRemoteKeys(pressEnter = true) {{
            const inp = document.getElementById('remote-key-text');
            const text = inp.value;
            if (!text) return;
            inp.value = '';
            await fetch('/api/pc/input', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json' }},
                body: JSON.stringify({{ type: 'keys', text, press_enter: pressEnter }})
            }});
            setTimeout(() => fetchScreenFrame(false), 350);
        }}

        async function submitPcTask() {{
            const box = document.getElementById('pc-task-prompt');
            const prompt = box.value.trim();
            if (!prompt) return;
            box.value = '';
            const res = await fetch('/api/pc/task', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json' }},
                body: JSON.stringify({{ prompt, run_async: true }})
            }});
            if (res.ok && !liveTimer) {{
                toggleLiveStream();
            }}
            refreshTasks();
        }}

        async function refreshTasks() {{
            try {{
                const res = await fetch('/api/pc/tasks');
                const data = await res.json();
                const list = document.getElementById('pc-tasks-list');
                const tasks = data.tasks || [];
                if (tasks.length === 0) {{
                    list.innerHTML = '<div class="text-slate-500">No remote tasks queued yet.</div>';
                    return;
                }}
                list.innerHTML = tasks.map(t => `
                    <div class="p-3 bg-slate-950/90 border border-slate-800 rounded-xl space-y-1">
                        <div class="flex items-center justify-between gap-2">
                            <span class="font-bold text-slate-200 truncate">${{t.prompt}}</span>
                            <span class="px-2 py-0.5 rounded text-[10px] font-bold uppercase ${{t.status === 'completed' ? 'bg-emerald-500/10 text-emerald-400' : (t.status === 'failed' ? 'bg-rose-500/10 text-rose-400' : 'bg-cyan-500/10 text-cyan-400')}}">${{t.status}}</span>
                        </div>
                        <div class="text-[11px] text-slate-400 whitespace-pre-wrap">${{t.summary || 'Executing on Acer Aspire 3...'}}</div>
                    </div>
                `).join('');
            }} catch (e) {{}}
        }}

        async function runPowerShellCmd() {{
            const cmd = document.getElementById('ps-cmd-input').value.trim();
            if (!cmd) return;
            const out = document.getElementById('ps-output');
            out.textContent = 'Running on Windows 11...';
            const res = await fetch('/api/pc/powershell', {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json' }},
                body: JSON.stringify({{ command: cmd }})
            }});
            const data = await res.json();
            out.textContent = data.stdout || data.stderr || JSON.stringify(data, null, 2);
        }}

        refreshHealth();
        refreshTasks();
        setInterval(refreshHealth, 5000);
        setInterval(refreshTasks, 3000);
    </script>
</body>
</html>
"""


def render_stream_deck_html(pc_online: bool = False, y9a_online: bool = False, external_url: str = "") -> str:
    """Renders the OpenDeck / WebDeck-inspired multi-device Stream Deck UI (PC + S26 Ultra + Huawei Y9a)."""
    pc_dot = "#10B981" if pc_online else "#EF4444"
    y9a_dot = "#10B981" if y9a_online else "#EF4444"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>JARVIS OpenDeck Studio</title>
<style>
  :root {{
    --chassis: #090b10;
    --bezel: #121620;
    --key-bg: #181e2c;
    --key-border: #273045;
    --accent: #38bdf8;
    --s26: #10b981;
    --pc: #38bdf8;
    --y9a: #f43f5e;
    --text: #f8fafc;
    --muted: #94a3b8;
  }}
  * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; user-select: none; }}
  html, body {{ margin: 0; padding: 0; height: 100%; background: #04060a; color: var(--text); font-family: system-ui, -apple-system, sans-serif; overflow: hidden; }}
  .deck-shell {{
    height: 100%; display: flex; flex-direction: column; padding: 10px 12px; gap: 8px;
    background: radial-gradient(circle at top right, #0f172a, #04060a 72%);
  }}
  .top-bar {{
    display: flex; align-items: center; justify-content: space-between;
    background: rgba(18,22,32,0.9); border: 1px solid #222a3a; border-radius: 14px; padding: 8px 14px;
  }}
  .brand {{ font-weight: 800; font-size: 13px; letter-spacing: 0.08em; display: flex; align-items: center; gap: 8px; }}
  .status-pills {{ display: flex; gap: 6px; font-size: 11px; font-weight: 700; }}
  .pill {{ display: flex; align-items: center; gap: 5px; background: #0c1018; border: 1px solid #232d40; padding: 4px 9px; border-radius: 999px; }}
  .dot {{ width: 7px; height: 7px; border-radius: 50%; }}
  .folder-bar {{ display: flex; gap: 6px; overflow-x: auto; scrollbar-width: none; }}
  .folder-btn {{
    background: #111622; border: 1px solid #232c3f; color: var(--muted);
    padding: 7px 14px; border-radius: 10px; font-size: 12px; font-weight: 700; cursor: pointer; white-space: nowrap;
  }}
  .folder-btn.active {{ background: #1e293b; color: var(--accent); border-color: rgba(56,189,248,0.55); }}
  .deck-board {{
    flex: 1; background: var(--chassis); border: 2px solid #1c2231; border-radius: 20px; padding: 10px;
    box-shadow: inset 0 6px 24px rgba(0,0,0,0.8);
    display: grid; grid-template-columns: repeat(5, 1fr); grid-template-rows: repeat(3, 1fr); gap: 9px;
  }}
  @media (max-aspect-ratio: 1/1) {{
    .deck-board {{ grid-template-columns: repeat(3, 1fr); grid-template-rows: repeat(5, 1fr); }}
  }}
  .lcd-key {{
    position: relative; background: linear-gradient(160deg, #21293c 0%, #131824 100%);
    border: 1.5px solid var(--key-border); border-radius: 15px;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 5px;
    color: var(--text); cursor: pointer; padding: 6px; overflow: hidden;
    box-shadow: 0 5px 0 #07090e, 0 8px 14px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.1);
    transition: transform 0.08s ease, box-shadow 0.08s ease;
  }}
  .lcd-key.dev-s26 {{ border-color: rgba(16,185,129,0.42); }}
  .lcd-key.dev-pc {{ border-color: rgba(56,189,248,0.42); }}
  .lcd-key.dev-y9a {{ border-color: rgba(244,63,94,0.42); }}
  .lcd-key:active {{
    transform: translateY(4px);
    box-shadow: 0 1px 0 #07090e, inset 0 0 14px rgba(56,189,248,0.35);
  }}
  .lcd-key svg {{ width: 24px; height: 24px; stroke-width: 2; }}
  .key-label {{ font-size: 11px; font-weight: 700; text-align: center; line-height: 1.15; color: #f1f5f9; }}
  .key-sub {{ font-size: 9px; color: var(--muted); font-weight: 600; }}
  .cmd-bar {{
    display: flex; gap: 6px; background: rgba(18,22,32,0.92); border: 1px solid #222a3a; border-radius: 12px; padding: 6px;
  }}
  .cmd-select {{
    background: #0d121c; color: #38bdf8; border: 1px solid #273248; border-radius: 8px; padding: 0 8px; font-size: 11px; font-weight: 700;
  }}
  .cmd-input {{
    flex: 1; background: #0d121c; color: #fff; border: 1px solid #273248; border-radius: 8px; padding: 8px 10px; font-size: 12px; outline: none;
  }}
  .cmd-send {{
    background: #0284c7; color: #fff; border: none; border-radius: 8px; padding: 0 14px; font-size: 12px; font-weight: 700; cursor: pointer;
  }}
  .toast {{
    position: fixed; top: 56px; left: 50%; transform: translateX(-50%);
    background: rgba(15,23,42,0.96); border: 1px solid rgba(56,189,248,0.5);
    color: #e0f2fe; padding: 7px 14px; border-radius: 999px; font-size: 12px; font-weight: 600;
    opacity: 0; pointer-events: none; transition: opacity 0.2s; z-index: 50;
  }}
  .toast.show {{ opacity: 1; }}
</style>
</head>
<body>
<div class="deck-shell">
  <div class="top-bar">
    <div class="brand">
      <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/></svg>
      JARVIS DECK
    </div>
    <div class="status-pills">
      <div class="pill"><span class="dot" id="pc-dot" style="background:{pc_dot}"></span>PC</div>
      <div class="pill"><span class="dot" id="y9a-dot" style="background:{y9a_dot}"></span>Y9a</div>
      <div class="pill"><span class="dot" id="s26-dot" style="background:#10B981"></span>S26</div>
    </div>
  </div>
  <div class="folder-bar" id="folder-bar"></div>
  <div class="deck-board" id="deck-board"></div>
  <div class="cmd-bar">
    <select class="cmd-select" id="cmd-target">
      <option value="s26">S26</option>
      <option value="pc">PC</option>
      <option value="y9a">Y9a</option>
    </select>
    <input class="cmd-input" id="cmd-input" placeholder="Send command to S26, PC, or Y9a..." />
    <button class="cmd-send" onclick="sendCustomCmd()">Run</button>
  </div>
</div>
<div class="toast" id="toast">Ready</div>

<script>
const ICONS = {{
  play: '<svg viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-linecap="round" stroke-linejoin="round"><polygon points="5 3 19 12 5 21 5 3"/></svg>',
  next: '<svg viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-linecap="round" stroke-linejoin="round"><polygon points="5 4 15 12 5 20 5 4"/><line x1="19" y1="5" x2="19" y2="19"/></svg>',
  volup: '<svg viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>',
  voldown: '<svg viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/></svg>',
  mute: '<svg viewBox="0 0 24 24" fill="none" stroke="#f87171" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/></svg>',
  screen: '<svg viewBox="0 0 24 24" fill="none" stroke="#a78bfa" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>',
  cam: '<svg viewBox="0 0 24 24" fill="none" stroke="#fb7185" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/></svg>',
  mic: '<svg viewBox="0 0 24 24" fill="none" stroke="#f472b6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/></svg>',
  phone: '<svg viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
  backup: '<svg viewBox="0 0 24 24" fill="none" stroke="#60a5fa" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>',
  wifi: '<svg viewBox="0 0 24 24" fill="none" stroke="#2dd4bf" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M1.42 9a16 16 0 0 1 21.16 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/></svg>',
  terminal: '<svg viewBox="0 0 24 24" fill="none" stroke="#c084fc" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>',
  music: '<svg viewBox="0 0 24 24" fill="none" stroke="#22c55e" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>',
  lock: '<svg viewBox="0 0 24 24" fill="none" stroke="#fbbf24" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>',
  sms: '<svg viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
  adhan: '<svg viewBox="0 0 24 24" fill="none" stroke="#fcd34d" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>',
  home: '<svg viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>'
}};

const DECKS = {{
  "All-In-One": [
    {{ dev: "s26", label: "Call S26 AI", sub: "Voice Call", icon: "phone", type: "call", title: "JARVIS Call", msg: "Connected from Stream Deck." }},
    {{ dev: "s26", label: "Ring / Find", sub: "S26 Ultra", icon: "phone", type: "s26", action: "ring_find", arg: "Pinged from Stream Deck!" }},
    {{ dev: "s26", label: "S26 Play/Pause", sub: "Media", icon: "play", type: "s26", action: "media_play_pause" }},
    {{ dev: "s26", label: "S26 Vol +", sub: "Audio", icon: "volup", type: "s26", action: "volume_up" }},
    {{ dev: "s26", label: "S26 Home", sub: "Launcher", icon: "home", type: "s26", action: "home" }},
    {{ dev: "pc", label: "PC Play/Pause", sub: "Acer Win11", icon: "play", type: "pc_key", key: "playpause" }},
    {{ dev: "pc", label: "PC Vol +", sub: "Acer Audio", icon: "volup", type: "pc_key", key: "volumeup" }},
    {{ dev: "pc", label: "PC Mute", sub: "Acer Audio", icon: "mute", type: "pc_key", key: "volumemute" }},
    {{ dev: "pc", label: "PC Lock", sub: "Win+L", icon: "lock", type: "pc_ps", cmd: "rundll32.exe user32.dll,LockWorkStation" }},
    {{ dev: "pc", label: "PC Screen", sub: "Snapshot", icon: "screen", type: "pc_screen" }},
    {{ dev: "y9a", label: "Y9a Cam ON", sub: "Rear Only", icon: "cam", type: "y9a", tool: "cam_start" }},
    {{ dev: "y9a", label: "Y9a Mic ON", sub: "Live Audio", icon: "mic", type: "y9a", tool: "mic_start" }},
    {{ dev: "y9a", label: "VidMate", sub: "Music DL", icon: "music", type: "y9a", tool: "vidmate_open" }},
    {{ dev: "y9a", label: "Y9a Backup", sub: "Snapshot", icon: "backup", type: "y9a", tool: "backup_snapshot_create" }},
    {{ dev: "y9a", label: "Adhan Times", sub: "Prayer", icon: "adhan", type: "y9a", tool: "adhan_times" }}
  ],
  "S26 Ultra": [
    {{ dev: "s26", label: "Call S26 AI", sub: "Two-Way", icon: "phone", type: "call", title: "JARVIS Call", msg: "Live call from Stream Deck." }},
    {{ dev: "s26", label: "Find My S26", sub: "Ring Loud", icon: "phone", type: "s26", action: "ring_find", arg: "Find S26 Ultra" }},
    {{ dev: "s26", label: "Speak Hello", sub: "TTS Voice", icon: "mic", type: "s26", action: "speak", arg: "JARVIS S26 online and ready." }},
    {{ dev: "s26", label: "Play/Pause", sub: "S26 Media", icon: "play", type: "s26", action: "media_play_pause" }},
    {{ dev: "s26", label: "Next Track", sub: "S26 Media", icon: "next", type: "s26", action: "media_next" }},
    {{ dev: "s26", label: "Vol +", sub: "S26 Audio", icon: "volup", type: "s26", action: "volume_up" }},
    {{ dev: "s26", label: "Vol -", sub: "S26 Audio", icon: "voldown", type: "s26", action: "volume_down" }},
    {{ dev: "s26", label: "S26 Home", sub: "Screen", icon: "home", type: "s26", action: "home" }},
    {{ dev: "s26", label: "Weather Now", sub: "AI Voice", icon: "terminal", type: "s26", action: "jarvis_cmd", arg: "Give me a quick weather and status briefing" }},
    {{ dev: "s26", label: "Check SMS", sub: "AI Read", icon: "sms", type: "s26", action: "jarvis_cmd", arg: "Read my latest Y9a SMS messages" }},
    {{ dev: "s26", label: "Prev Track", sub: "S26 Media", icon: "next", type: "s26", action: "media_prev" }},
    {{ dev: "s26", label: "Mute", sub: "S26 Audio", icon: "voldown", type: "s26", action: "mute" }},
    {{ dev: "s26", label: "Torch On", sub: "Flashlight", icon: "phone", type: "s26", action: "flashlight_on" }},
    {{ dev: "s26", label: "Torch Off", sub: "Flashlight", icon: "phone", type: "s26", action: "flashlight_off" }},
    {{ dev: "s26", label: "Battery", sub: "Say Level", icon: "mic", type: "s26", action: "battery_report" }},
    {{ dev: "s26", label: "What Time", sub: "Say Time", icon: "mic", type: "s26", action: "time_report" }}
  ],
  "PC (Acer)": [
    {{ dev: "pc", label: "Vol +", sub: "PC Audio", icon: "volup", type: "pc_key", key: "volumeup" }},
    {{ dev: "pc", label: "Mute", sub: "PC Audio", icon: "mute", type: "pc_key", key: "volumemute" }},
    {{ dev: "pc", label: "Play/Pause", sub: "Media", icon: "play", type: "pc_key", key: "playpause" }},
    {{ dev: "pc", label: "Next", sub: "Media", icon: "next", type: "pc_key", key: "nexttrack" }},
    {{ dev: "pc", label: "Lock PC", sub: "Win+L", icon: "lock", type: "pc_ps", cmd: "rundll32.exe user32.dll,LockWorkStation" }},
    {{ dev: "pc", label: "Task Mgr", sub: "Top CPU", icon: "terminal", type: "pc_ps", cmd: "Get-Process | Sort-Object CPU -Desc | Select -First 8 Name,CPU" }},
    {{ dev: "pc", label: "Git Status", sub: "Repo", icon: "terminal", type: "pc_ps", cmd: "git status -s" }},
    {{ dev: "pc", label: "Chrome", sub: "Launch", icon: "screen", type: "pc_ps", cmd: "Start-Process chrome" }},
    {{ dev: "pc", label: "VS Code", sub: "Launch", icon: "terminal", type: "pc_ps", cmd: "Start-Process code" }},
    {{ dev: "pc", label: "Screenshot", sub: "Save PC", icon: "screen", type: "pc_screen" }},
    {{ dev: "pc", label: "OBS Record", sub: "F9 Toggle", icon: "cam", type: "pc_key", key: "f9" }},
    {{ dev: "pc", label: "OBS Replay", sub: "F10 Save", icon: "cam", type: "pc_key", key: "f10" }}
  ],
  "Y9a Server": [
    {{ dev: "y9a", label: "Rear Cam ON", sub: "Security", icon: "cam", type: "y9a", tool: "cam_start" }},
    {{ dev: "y9a", label: "Rear Cam OFF", sub: "Stop", icon: "cam", type: "y9a", tool: "cam_stop" }},
    {{ dev: "y9a", label: "Live Mic ON", sub: "Record", icon: "mic", type: "y9a", tool: "mic_start" }},
    {{ dev: "y9a", label: "Live Mic OFF", sub: "Save WAV", icon: "mic", type: "y9a", tool: "mic_stop" }},
    {{ dev: "y9a", label: "Snapshot", sub: "100GB", icon: "backup", type: "y9a", tool: "backup_snapshot_create" }},
    {{ dev: "y9a", label: "Bedtime", sub: "Lock+Guard", icon: "lock", type: "y9a", tool: "bedtime_routine" }},
    {{ dev: "y9a", label: "Briefing", sub: "Morning", icon: "adhan", type: "y9a", tool: "briefing" }},
    {{ dev: "y9a", label: "Alarms", sub: "Schedule", icon: "adhan", type: "y9a", tool: "alarms_list" }},
    {{ dev: "y9a", label: "Notes", sub: "Grocery", icon: "sms", type: "y9a", tool: "notes_list" }},
    {{ dev: "y9a", label: "Habits", sub: "Streaks", icon: "play", type: "y9a", tool: "habits_list" }},
    {{ dev: "y9a", label: "Wi-Fi Stats", sub: "RSSI/Ch", icon: "wifi", type: "y9a", tool: "wifi_analytics" }},
    {{ dev: "y9a", label: "SMS Inbox", sub: "OTP+Last50", icon: "sms", type: "y9a", tool: "sms_list" }},
    {{ dev: "y9a", label: "Uptime Wall", sub: "All Nodes", icon: "terminal", type: "y9a", tool: "uptime_wall" }},
    {{ dev: "y9a", label: "Adhan Now", sub: "Prayer", icon: "adhan", type: "y9a", tool: "adhan_times" }}
  ]
}};

let activeFolder = "All-In-One";
const BASE = "{external_url}".replace(/\\/$/, "") || window.location.origin;

function showToast(msg) {{
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 2200);
}}

function renderFolders() {{
  const bar = document.getElementById('folder-bar');
  bar.innerHTML = Object.keys(DECKS).map(name =>
    `<button class="folder-btn ${{name === activeFolder ? 'active' : ''}}" onclick="selectFolder('${{name}}')">${{name}}</button>`
  ).join('');
}}

function selectFolder(name) {{
  activeFolder = name;
  renderFolders();
  renderKeys();
}}

function renderKeys() {{
  const board = document.getElementById('deck-board');
  const keys = DECKS[activeFolder] || [];
  board.innerHTML = keys.map((k, idx) => `
    <div class="lcd-key dev-${{k.dev || 'pc'}}" onclick="triggerKey(${{idx}})">
      ${{ICONS[k.icon] || ICONS.terminal}}
      <div class="key-label">${{k.label}}</div>
      <div class="key-sub">${{k.sub || ''}}</div>
    </div>
  `).join('');
}}

async function triggerKey(idx) {{
  const k = (DECKS[activeFolder] || [])[idx];
  if (!k) return;
  showToast('Running: ' + k.label);
  try {{
    if (k.type === 'call') {{
      await fetch(BASE + '/api/call/trigger', {{
        method: 'POST', headers: {{'Content-Type':'application/json'}},
        body: JSON.stringify({{ title: k.title, message: k.msg, category: 'DECK' }})
      }});
      showToast('Calling S26 Ultra...');
    }} else if (k.type === 's26') {{
      const r = await fetch(BASE + '/api/s26/macro', {{
        method: 'POST', headers: {{'Content-Type':'application/json'}},
        body: JSON.stringify({{ action: k.action, arg: k.arg || '' }})
      }});
      const d = await r.json();
      showToast(d.ok ? ('S26: ' + k.label) : (d.error || 'S26 offline'));
    }} else if (k.type === 'y9a') {{
      let localOk = false;
      try {{
        const lanMap = {{
          cam_start: '/cam/start', cam_stop: '/cam/stop',
          mic_start: '/mic/start', mic_stop: '/mic/stop',
          vidmate_open: '/vidmate/open', music_list: '/music/list',
          videos_list: '/videos/list', wifi_analytics: '/wifi/analytics',
          adhan_times: '/adhan', sms_list: '/sms'
        }};
        if (lanMap[k.tool]) {{
          const r = await fetch('http://127.0.0.1:8765' + lanMap[k.tool], {{ signal: AbortSignal.timeout(1200) }});
          if (r.ok) {{ localOk = true; showToast(k.label + ' OK (LAN)'); }}
        }}
      }} catch (e) {{}}
      if (!localOk) {{
        await fetch(BASE + '/api/y9a/action', {{
          method: 'POST', headers: {{'Content-Type':'application/json'}},
          body: JSON.stringify({{ tool: k.tool, args: {{}} }})
        }});
        showToast(k.label + ' sent via Cloud');
      }}
    }} else if (k.type === 'pc_ps') {{
      await fetch(BASE + '/api/pc/powershell', {{
        method: 'POST', headers: {{'Content-Type':'application/json'}},
        body: JSON.stringify({{ command: k.cmd }})
      }});
      showToast('PC Executed: ' + k.label);
    }} else if (k.type === 'pc_key') {{
      await fetch(BASE + '/api/pc/input', {{
        method: 'POST', headers: {{'Content-Type':'application/json'}},
        body: JSON.stringify({{ type: 'hotkey', keys: [k.key] }})
      }});
      showToast('PC Key: ' + k.label);
    }} else if (k.type === 'pc_screen') {{
      await fetch(BASE + '/api/pc/screen?save=true');
      showToast('PC Screenshot Saved');
    }}
  }} catch (e) {{
    showToast('Error: ' + e.message);
  }}
}}

async function sendCustomCmd() {{
  const target = document.getElementById('cmd-target').value;
  const input = document.getElementById('cmd-input');
  const txt = input.value.trim();
  if (!txt) return;
  input.value = '';
  showToast('Sending to ' + target.toUpperCase() + '...');
  if (target === 's26') {{
    await fetch(BASE + '/api/s26/macro', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{ action: 'jarvis_cmd', arg: txt }})
    }});
  }} else if (target === 'pc') {{
    await fetch(BASE + '/api/pc/task', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{ prompt: txt, run_async: true }})
    }});
  }} else {{
    await fetch(BASE + '/api/y9a/task', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{ prompt: txt, run_async: true }})
    }});
  }}
  showToast('Dispatched to ' + target.toUpperCase());
}}

async function pollHealth() {{
  try {{
    const r = await fetch(BASE + '/health');
    const d = await r.json();
    document.getElementById('pc-dot').style.background = d.pc_worker?.online ? '#10B981' : '#EF4444';
    document.getElementById('y9a-dot').style.background = d.y9a_worker?.online ? '#10B981' : '#EF4444';
  }} catch (e) {{}}
}}

renderFolders();
renderKeys();
pollHealth();
setInterval(pollHealth, 8000);
</script>
</body>
</html>"""


