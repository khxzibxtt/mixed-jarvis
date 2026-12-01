"""
Mixed Jarvis - PC Local Web Dashboard & Control Center
Runs directly on the Windows 11 host at http://127.0.0.1:7890
Provides full interactive GUI for:
- Live Cloud Relay Connection & Heartbeat
- 1TB WD External Drive Vault (D:\\JarvisVault) Status & File Explorer
- PC C:\\ Health, Hardware Telemetry (CPU, RAM, SSD)
- Phone Storage (Galaxy S26 Ultra) Sync & Bridge
- Legal Documents & FixIt Project Artifacts
- PowerShell Execution Console
"""

import os
import sys
import json
import time
import socket
import logging
import threading
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from typing import Dict, Any, Optional

logger = logging.getLogger("PCDashboard")

# Safe imports for internal components
_this_dir = os.path.dirname(os.path.abspath(__file__))
_tools_dir = os.path.join(_this_dir, "tools")
_parent_dir = os.path.abspath(os.path.join(_this_dir, ".."))
for _p in (_this_dir, _tools_dir, _parent_dir):
    if _p not in sys.path:
        sys.path.insert(0, _p)


HTML_DASHBOARD = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mixed Jarvis - PC Control Center</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Plus Jakarta Sans', sans-serif; }
        code, pre, .font-mono { font-family: 'JetBrains Mono', monospace; }
        .glass-panel {
            background: rgba(15, 23, 42, 0.75);
            backdrop-filter: blur(16px);
            border: 1px solid rgba(51, 65, 85, 0.5);
        }
        .glow-accent {
            box-shadow: 0 0 25px rgba(6, 182, 212, 0.15);
        }
        ::-webkit-scrollbar { width: 6px; height: 6px; }
        ::-webkit-scrollbar-track { background: #0b0f19; }
        ::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 9999px; }
        ::-webkit-scrollbar-thumb:hover { background: #334155; }
    </style>
</head>
<body class="bg-[#070b14] text-slate-100 min-h-screen flex flex-col antialiased">
    <!-- Top Header -->
    <header class="border-b border-slate-800/80 glass-panel sticky top-0 z-50 px-6 py-4 flex items-center justify-between">
        <div class="flex items-center gap-3">
            <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-600 to-indigo-600 flex items-center justify-center text-white font-bold shadow-lg shadow-cyan-900/30">
                <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
            </div>
            <div>
                <div class="flex items-center gap-2">
                    <h1 class="font-extrabold text-lg tracking-tight text-white">MIXED JARVIS</h1>
                    <span class="text-[10px] px-2 py-0.5 rounded-full bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 font-semibold uppercase tracking-wider">Windows 11 Master</span>
                </div>
                <p class="text-xs text-slate-400">Acer Aspire 3 • WD 1TB Vault • S26 Ultra Bridge</p>
            </div>
        </div>

        <div class="flex items-center gap-4">
            <div id="relay-pill" class="flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-xs font-semibold text-emerald-400">
                <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                <span id="relay-text">Cloud Relay Online</span>
            </div>
            <a href="https://jarvis-ol0u.onrender.com" target="_blank" class="px-4 py-2 bg-slate-800 hover:bg-slate-700 active:scale-95 text-xs font-semibold text-slate-200 rounded-xl border border-slate-700 transition flex items-center gap-1.5">
                <span>Open Web Portal</span>
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
            </a>
        </div>
    </header>

    <!-- Main Container -->
    <main class="flex-1 max-w-7xl w-full mx-auto p-6 space-y-6">
        <!-- Telemetry Cards -->
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <!-- 1TB WD Drive Card -->
            <div class="glass-panel p-5 rounded-2xl glow-accent">
                <div class="flex items-center justify-between mb-3">
                    <span class="text-xs uppercase font-bold text-slate-400 tracking-wider">WD 1TB Drive (D:)</span>
                    <div class="w-7 h-7 rounded-lg bg-indigo-500/10 text-indigo-400 flex items-center justify-center">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4"/></svg>
                    </div>
                </div>
                <div id="wd-status" class="text-xl font-extrabold text-white">Active</div>
                <div class="mt-2 text-xs text-slate-400 flex justify-between">
                    <span>Vault DB:</span>
                    <span id="wd-db-size" class="text-cyan-400 font-mono">D:\\JarvisVault</span>
                </div>
                <div class="mt-1 text-xs text-slate-400 flex justify-between">
                    <span>Indexed Files:</span>
                    <span id="wd-indexed-count" class="font-bold text-slate-200">Loading...</span>
                </div>
            </div>

            <!-- Windows PC Host Card -->
            <div class="glass-panel p-5 rounded-2xl">
                <div class="flex items-center justify-between mb-3">
                    <span class="text-xs uppercase font-bold text-slate-400 tracking-wider">PC Hardware</span>
                    <div class="w-7 h-7 rounded-lg bg-cyan-500/10 text-cyan-400 flex items-center justify-center">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/></svg>
                    </div>
                </div>
                <div id="pc-cpu" class="text-xl font-extrabold text-white">CPU: --%</div>
                <div class="mt-2 text-xs text-slate-400 flex justify-between">
                    <span>RAM Used:</span>
                    <span id="pc-ram" class="text-slate-200 font-mono">-- GB / -- GB</span>
                </div>
                <div class="mt-1 text-xs text-slate-400 flex justify-between">
                    <span>Disk C: Free:</span>
                    <span id="pc-disk-c" class="text-slate-200 font-mono">-- GB</span>
                </div>
            </div>

            <!-- Phone Bridge Card -->
            <div class="glass-panel p-5 rounded-2xl">
                <div class="flex items-center justify-between mb-3">
                    <span class="text-xs uppercase font-bold text-slate-400 tracking-wider">Galaxy S26 Ultra</span>
                    <div class="w-7 h-7 rounded-lg bg-emerald-500/10 text-emerald-400 flex items-center justify-center">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z"/></svg>
                    </div>
                </div>
                <div id="phone-status" class="text-xl font-extrabold text-emerald-400">Connected</div>
                <div class="mt-2 text-xs text-slate-400 flex justify-between">
                    <span>Storage Path:</span>
                    <span class="text-slate-200 font-mono">/sdcard</span>
                </div>
                <div class="mt-1 text-xs text-slate-400 flex justify-between">
                    <span>Sync Mode:</span>
                    <span class="text-cyan-400 font-medium">Real-time Bridge</span>
                </div>
            </div>

            <!-- Memory & Backup Card -->
            <div class="glass-panel p-5 rounded-2xl">
                <div class="flex items-center justify-between mb-3">
                    <span class="text-xs uppercase font-bold text-slate-400 tracking-wider">SQLite Memory Vault</span>
                    <div class="w-7 h-7 rounded-lg bg-amber-500/10 text-amber-400 flex items-center justify-center">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/></svg>
                    </div>
                </div>
                <div id="backup-status" class="text-xl font-extrabold text-white">Hot Synced</div>
                <div class="mt-2 text-xs text-slate-400 flex justify-between">
                    <span>Backup Path:</span>
                    <span class="text-slate-200 font-mono text-[11px]">C:\\JarvisBackup</span>
                </div>
                <div class="mt-1 text-xs text-slate-400 flex justify-between">
                    <span>Cloud Ping:</span>
                    <span class="text-emerald-400 font-bold">10m Anti-Sleep Active</span>
                </div>
            </div>
        </div>

        <!-- Quick Action Bar -->
        <div class="flex flex-wrap items-center gap-3">
            <button onclick="triggerScan()" class="px-4 py-2.5 bg-cyan-600 hover:bg-cyan-500 active:scale-95 text-white font-semibold rounded-xl text-xs flex items-center gap-2 shadow-lg shadow-cyan-900/20 transition">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg>
                <span>Rescan All Drives</span>
            </button>
            <button onclick="triggerBackup()" class="px-4 py-2.5 bg-slate-800 hover:bg-slate-700 active:scale-95 text-slate-200 font-semibold rounded-xl text-xs border border-slate-700 flex items-center gap-2 transition">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-3m-1 4l-3 3m0 0l-3-3m3 3V4"/></svg>
                <span>Backup Memory DB</span>
            </button>
            <button onclick="openLocalVault()" class="px-4 py-2.5 bg-slate-800 hover:bg-slate-700 active:scale-95 text-slate-200 font-semibold rounded-xl text-xs border border-slate-700 flex items-center gap-2 transition">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"/></svg>
                <span>Open D:\\JarvisVault</span>
            </button>
            <a href="/legal" target="_blank" class="px-4 py-2.5 bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 font-semibold rounded-xl text-xs flex items-center gap-2 transition">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/></svg>
                <span>Legal & Document Hub</span>
            </a>
        </div>

        <!-- Unified Storage Explorer (Phone + PC C: + 1TB WD D:) -->
        <div class="glass-panel rounded-2xl overflow-hidden border border-slate-800">
            <div class="p-5 border-b border-slate-800/80 flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <h2 class="font-bold text-base text-white">Unified Drive & File Explorer</h2>
                    <p class="text-xs text-slate-400 mt-0.5">Direct search across Phone (/sdcard), PC (C:\\), and 1TB WD Drive (D:\\)</p>
                </div>

                <div class="flex items-center gap-2">
                    <div class="relative">
                        <input id="search-input" onkeyup="handleSearch(event)" type="text" placeholder="Search videos, docs, apks..." class="w-64 px-3.5 py-2 pl-9 bg-slate-900 border border-slate-700/80 rounded-xl text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500">
                        <svg class="w-4 h-4 text-slate-400 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
                    </div>

                    <!-- Device Filter Tabs -->
                    <select id="device-filter" onchange="fetchFiles()" class="px-3 py-2 bg-slate-900 border border-slate-700/80 rounded-xl text-xs text-slate-200 focus:outline-none focus:border-cyan-500">
                        <option value="ALL">All Storage Drives</option>
                        <option value="PHONE">Galaxy S26 Ultra</option>
                        <option value="PC_C">Windows C:\\ Drive</option>
                        <option value="WD_1TB">WD 1TB External (D:)</option>
                    </select>

                    <select id="type-filter" onchange="fetchFiles()" class="px-3 py-2 bg-slate-900 border border-slate-700/80 rounded-xl text-xs text-slate-200 focus:outline-none focus:border-cyan-500">
                        <option value="ALL">All File Types</option>
                        <option value="video">Videos (MP4, MKV)</option>
                        <option value="document">Documents (PDF, DOCX)</option>
                        <option value="apk">APKs & Packages</option>
                        <option value="raw">Raw Data & Logs</option>
                    </select>
                </div>
            </div>

            <!-- File Table -->
            <div class="overflow-x-auto">
                <table class="w-full text-left text-xs">
                    <thead class="bg-slate-900/60 text-slate-400 uppercase tracking-wider font-semibold border-b border-slate-800">
                        <tr>
                            <th class="py-3 px-4">File Name</th>
                            <th class="py-3 px-4">Storage Device</th>
                            <th class="py-3 px-4">Path</th>
                            <th class="py-3 px-4">Size</th>
                            <th class="py-3 px-4">Actions</th>
                        </tr>
                    </thead>
                    <tbody id="files-tbody" class="divide-y divide-slate-800/60 text-slate-300">
                        <tr>
                            <td colspan="5" class="py-8 text-center text-slate-500">Loading files from SQLite memory vault...</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>

        <!-- PowerShell Interactive Terminal Console -->
        <div class="glass-panel rounded-2xl overflow-hidden border border-slate-800 p-5">
            <div class="flex items-center justify-between mb-3">
                <div class="flex items-center gap-2">
                    <div class="w-3 h-3 rounded-full bg-red-500"></div>
                    <div class="w-3 h-3 rounded-full bg-yellow-500"></div>
                    <div class="w-3 h-3 rounded-full bg-emerald-500"></div>
                    <span class="ml-2 font-mono text-xs font-semibold text-slate-300">PowerShell Automation Console</span>
                </div>
                <span class="text-[11px] text-slate-500">Runs directly on Windows 11 host</span>
            </div>
            
            <div id="terminal-output" class="w-full h-44 bg-[#05070d] rounded-xl p-3.5 font-mono text-xs text-cyan-400 overflow-y-auto space-y-1 border border-slate-800/80">
                <div class="text-slate-500">Microsoft Windows [Version 11.0.22631]</div>
                <div class="text-slate-500">Mixed Jarvis Host Operator Online. Type a command or run automated diagnostics.</div>
            </div>

            <div class="mt-3 flex gap-2">
                <input id="cmd-input" onkeydown="if(event.key==='Enter') executeCommand()" type="text" placeholder="Get-Process | Select-Object -First 5 or adb devices" class="flex-1 px-4 py-2 bg-slate-900 border border-slate-700 rounded-xl font-mono text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500">
                <button onclick="executeCommand()" class="px-5 py-2 bg-cyan-600 hover:bg-cyan-500 text-white font-semibold text-xs rounded-xl active:scale-95 transition">
                    Run
                </button>
            </div>
        </div>
    </main>

    <!-- Footer -->
    <footer class="border-t border-slate-800/80 p-6 text-center text-xs text-slate-500">
        Mixed Jarvis Autonomous Multi-Device System • Windows 11 Acer Aspire 3 • Local Host Port 7890
    </footer>

    <script>
        async function fetchStatus() {
            try {
                const res = await fetch('/api/status');
                const data = await res.json();
                
                // Update PC Specs
                if (data.pc) {
                    document.getElementById('pc-cpu').textContent = `CPU: ${data.pc.cpu_percent || 0}%`;
                    document.getElementById('pc-ram').textContent = `${data.pc.ram_used_gb || 0} GB / ${data.pc.ram_total_gb || 0} GB`;
                    document.getElementById('pc-disk-c').textContent = `${data.pc.disk_c_free_gb || 0} GB`;
                }

                // Update WD 1TB
                if (data.vault) {
                    document.getElementById('wd-indexed-count').textContent = `${data.vault.total_indexed_files || 0} files`;
                    document.getElementById('wd-status').textContent = data.vault.d_drive_accessible ? "Online (1TB WD)" : "Local Emulation";
                }

                // Cloud Relay
                const relayPill = document.getElementById('relay-pill');
                const relayText = document.getElementById('relay-text');
                if (data.cloud_relay && data.cloud_relay.connected) {
                    relayPill.className = "flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-xs font-semibold text-emerald-400";
                    relayText.textContent = "Cloud Relay Online (24/7)";
                } else {
                    relayPill.className = "flex items-center gap-2 px-3 py-1.5 rounded-full bg-amber-500/10 border border-amber-500/30 text-xs font-semibold text-amber-400";
                    relayText.textContent = "Connecting to Relay...";
                }
            } catch (e) {
                console.error("Status fetch error:", e);
            }
        }

        async function fetchFiles() {
            const device = document.getElementById('device-filter').value;
            const type = document.getElementById('type-filter').value;
            const q = document.getElementById('search-input').value;

            try {
                const res = await fetch(`/api/files?device=${encodeURIComponent(device)}&type=${encodeURIComponent(type)}&q=${encodeURIComponent(q)}`);
                const data = await res.json();
                const tbody = document.getElementById('files-tbody');
                
                if (!data.files || data.files.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="5" class="py-8 text-center text-slate-500">No files found matching criteria.</td></tr>';
                    return;
                }

                tbody.innerHTML = data.files.map(f => {
                    const dev = (f.device || '').toUpperCase();
                    const devBadge = dev === 'PHONE' 
                        ? '<span class="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 font-medium">Galaxy S26</span>'
                        : (dev === 'WD_1TB' 
                            ? '<span class="px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-400 font-medium">WD 1TB (D:)</span>' 
                            : '<span class="px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-400 font-medium">PC (C:)</span>');
                    
                    const sizeStr = f.size_bytes ? `${(f.size_bytes / (1024*1024)).toFixed(1)} MB` : '--';

                    return `
                    <tr class="hover:bg-slate-800/30 transition">
                        <td class="py-3 px-4 font-semibold text-slate-100 flex items-center gap-2">
                            <svg class="w-4 h-4 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z"/></svg>
                            <span>${f.file_name}</span>
                        </td>
                        <td class="py-3 px-4">${devBadge}</td>
                        <td class="py-3 px-4 font-mono text-[11px] text-slate-400 truncate max-w-xs" title="${f.file_path}">${f.file_path}</td>
                        <td class="py-3 px-4 font-mono">${sizeStr}</td>
                        <td class="py-3 px-4">
                            <button onclick="openFile('${f.file_path.replace(/\\\\/g, '\\\\\\\\')}')" class="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-cyan-400 font-medium rounded-lg text-xs">
                                Open
                            </button>
                        </td>
                    </tr>
                    `;
                }).join('');
            } catch (e) {
                console.error("Files fetch error:", e);
            }
        }

        function handleSearch(e) {
            if (e.key === 'Enter') {
                fetchFiles();
            }
        }

        async function triggerScan() {
            appendTerminal("Scanning Phone, PC C:, and 1TB WD Drive (D:)...");
            try {
                const res = await fetch('/api/action/sync', { method: 'POST' });
                const data = await res.json();
                appendTerminal(`Scan completed: Indexed ${data.indexed_count || 0} files into SQLite memory.`);
                fetchFiles();
                fetchStatus();
            } catch (e) {
                appendTerminal("Scan error: " + e.message);
            }
        }

        async function triggerBackup() {
            appendTerminal("Backing up D:\\JarvisVault\\jarvis_memory.db to C:\\JarvisBackup\\...");
            try {
                const res = await fetch('/api/action/backup', { method: 'POST' });
                const data = await res.json();
                appendTerminal("Backup completed: " + (data.backup_path || "OK"));
            } catch (e) {
                appendTerminal("Backup error: " + e.message);
            }
        }

        async function openLocalVault() {
            appendTerminal("Opening Explorer at D:\\JarvisVault...");
            try {
                await fetch('/api/action/open_vault', { method: 'POST' });
            } catch (e) {
                appendTerminal("Open vault error: " + e.message);
            }
        }

        async function executeCommand() {
            const input = document.getElementById('cmd-input');
            const cmd = input.value.trim();
            if (!cmd) return;
            input.value = '';

            appendTerminal(`PS > ${cmd}`);
            try {
                const res = await fetch('/api/action/powershell', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ command: cmd })
                });
                const data = await res.json();
                if (data.stdout) appendTerminal(data.stdout);
                if (data.stderr) appendTerminal("ERROR: " + data.stderr);
            } catch (e) {
                appendTerminal("Execution failed: " + e.message);
            }
        }

        function appendTerminal(text) {
            const term = document.getElementById('terminal-output');
            const div = document.createElement('div');
            div.textContent = text;
            term.appendChild(div);
            term.scrollTop = term.scrollHeight;
        }

        async function openFile(path) {
            appendTerminal(`Opening: ${path}`);
            try {
                await fetch('/api/action/open_file', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ path: path })
                });
            } catch (e) {
                appendTerminal("Open file error: " + e.message);
            }
        }

        // Initialize
        fetchStatus();
        fetchFiles();
        setInterval(fetchStatus, 5000);
    </script>
</body>
</html>
"""


class PCDashboardHandler(BaseHTTPRequestHandler):
    """Handles REST and HTML dashboard requests on port 7890."""

    worker_ref = None  # Reference to PCWorkerDaemon instance

    def log_message(self, format, *args):
        # Suppress noisy standard HTTP access logs
        pass

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path
        query = parse_qs(url.query)

        if path in ("/", "/index.html", "/dashboard"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_DASHBOARD.encode("utf-8"))

        elif path == "/api/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            status_data = self._get_status_data()
            self.wfile.write(json.dumps(status_data).encode("utf-8"))

        elif path == "/api/files":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            device = query.get("device", ["ALL"])[0]
            ftype = query.get("type", ["ALL"])[0]
            q = query.get("q", [""])[0]

            files_data = self._query_files(device, ftype, q)
            self.wfile.write(json.dumps({"files": files_data}).encode("utf-8"))

        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

    def do_POST(self):
        url = urlparse(self.path)
        path = url.path
        content_length = int(self.headers.get("Content-Length", 0))
        post_body = self.rfile.read(content_length) if content_length > 0 else b"{}"

        try:
            body = json.loads(post_body.decode("utf-8")) if post_body else {}
        except Exception:
            body = {}

        if path == "/api/action/sync":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            res = self._trigger_sync()
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif path == "/api/action/backup":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            res = self._trigger_backup()
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif path == "/api/action/powershell":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            cmd = body.get("command", "")
            res = self._run_powershell(cmd)
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif path == "/api/action/open_vault":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            vault_dir = "D:\\JarvisVault" if os.path.exists("D:\\") else _this_dir
            if sys.platform == "win32":
                os.system(f'explorer "{vault_dir}"')
            self.wfile.write(json.dumps({"status": "opened", "path": vault_dir}).encode("utf-8"))

        elif path == "/api/action/open_file":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            fpath = body.get("path", "")
            if sys.platform == "win32" and os.path.exists(fpath):
                os.system(f'start "" "{fpath}"')
            self.wfile.write(json.dumps({"status": "opened", "path": fpath}).encode("utf-8"))

        else:
            self.send_response(404)
            self.end_headers()

    def _get_status_data(self) -> Dict[str, Any]:
        """Calculates system metrics for PC, WD 1TB, and SQLite."""
        pc_info = {}
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory()
            pc_info = {
                "cpu_percent": cpu,
                "ram_used_gb": round(ram.used / (1024**3), 1),
                "ram_total_gb": round(ram.total / (1024**3), 1),
            }
            if sys.platform == "win32" and os.path.exists("C:\\"):
                disk_c = psutil.disk_usage("C:\\")
                pc_info["disk_c_free_gb"] = round(disk_c.free / (1024**3), 1)
        except Exception:
            pc_info = {"cpu_percent": 0, "ram_used_gb": 0, "ram_total_gb": 0, "disk_c_free_gb": 0}

        # Check WD 1TB & real DB counts
        d_accessible = sys.platform == "win32" and os.path.exists("D:\\")
        indexed_count = 0
        counts_by_dev = {}
        if PCDashboardHandler.worker_ref and hasattr(PCDashboardHandler.worker_ref, "db"):
            try:
                counts_by_dev = PCDashboardHandler.worker_ref.db.count_files_by_device()
                indexed_count = sum(counts_by_dev.values())
            except Exception as e:
                logger.error(f"Error counting files: {e}")

        ws_connected = bool(
            PCDashboardHandler.worker_ref and getattr(PCDashboardHandler.worker_ref, "ws", None) is not None
        )

        return {
            "pc": pc_info,
            "vault": {
                "d_drive_accessible": d_accessible,
                "total_indexed_files": indexed_count,
                "counts_by_device": counts_by_dev,
            },
            "cloud_relay": {
                "connected": ws_connected
            }
        }

    def _query_files(self, device: str, ftype: str, query: str) -> list:
        """Queries files from local SQLite database with optional type filter."""
        ext_groups = {
            "video": {"mp4", "mkv", "avi", "mov", "webm"},
            "document": {"pdf", "docx", "doc", "txt", "md", "pptx", "xlsx"},
            "apk": {"apk", "aab", "exe", "msi"},
            "raw": {"json", "log", "db", "csv", "xml", "sql", "py", "kt", "js"}
        }
        if PCDashboardHandler.worker_ref and hasattr(PCDashboardHandler.worker_ref, "db"):
            try:
                records = PCDashboardHandler.worker_ref.db.search_files(
                    query=query or None,
                    device=None if device == "ALL" else device.upper(),
                    limit=150
                )
                if ftype in ext_groups:
                    allowed = ext_groups[ftype]
                    records = [r for r in records if (r.get("file_extension") or "").lower() in allowed]
                return records[:60]
            except Exception as e:
                logger.error(f"Error querying SQLite: {e}")
        return []

    def _trigger_sync(self) -> Dict[str, Any]:
        if PCDashboardHandler.worker_ref and hasattr(PCDashboardHandler.worker_ref, "storage_vault"):
            try:
                res = PCDashboardHandler.worker_ref.storage_vault.scan_and_index_storage()
                total = 0
                if isinstance(res, dict):
                    for v in res.get("results", {}).values():
                        if isinstance(v, dict):
                            total += int(v.get("indexed_count", 0))
                res["indexed_count"] = total
                return res
            except Exception as e:
                return {"error": str(e), "indexed_count": 0}
        return {"indexed_count": 0, "status": "unavailable"}

    def _trigger_backup(self) -> Dict[str, Any]:
        if PCDashboardHandler.worker_ref and hasattr(PCDashboardHandler.worker_ref, "db"):
            try:
                b_path = PCDashboardHandler.worker_ref.db.perform_backup()
                return {"status": "success", "backup_path": b_path}
            except Exception as e:
                return {"error": str(e)}
        return {"error": "Database not initialized"}

    def _run_powershell(self, cmd: str) -> Dict[str, Any]:
        if PCDashboardHandler.worker_ref and hasattr(PCDashboardHandler.worker_ref, "pc_operator"):
            try:
                return PCDashboardHandler.worker_ref.pc_operator.execute_powershell(cmd)
            except Exception as e:
                return {"stderr": str(e), "stdout": ""}
        return {"stderr": "PCOperator not initialized", "stdout": ""}


def start_pc_dashboard_server(worker_instance, port: int = 7890, auto_open: bool = True):
    """
    Starts the PC Local Web Dashboard on port 7890 in a background daemon thread
    and automatically opens http://127.0.0.1:7890 in the default browser.
    """
    PCDashboardHandler.worker_ref = worker_instance
    try:
        server = HTTPServer(("127.0.0.1", port), PCDashboardHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        logger.info(f"[PC Dashboard] Control Center GUI live at http://127.0.0.1:{port}")
        
        if auto_open:
            def _open():
                time.sleep(1.5)
                try:
                    webbrowser.open(f"http://127.0.0.1:{port}")
                except Exception as e:
                    logger.debug(f"Could not auto-open browser: {e}")
            threading.Thread(target=_open, daemon=True).start()

        return server
    except Exception as e:
        logger.warning(f"Failed to start PC Dashboard on port {port}: {e}")
        return None
