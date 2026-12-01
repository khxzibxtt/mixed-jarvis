# -*- mode: python ; coding: utf-8 -*-
# Mixed Jarvis - PyInstaller Spec File for Windows 11 (Acer Aspire 3)
# Produces a completely self-contained MixedJarvisWorker.exe

import sys
import os

block_cipher = None

project_root = os.path.abspath(os.path.join(SPECPATH, ".."))
tools_dir = os.path.abspath(os.path.join(SPECPATH, "tools"))
shared_dir = os.path.abspath(os.path.join(project_root, "shared"))

a = Analysis(
    ['worker_daemon.py'],
    pathex=[SPECPATH, tools_dir, project_root, shared_dir],
    binaries=[],
    datas=[
        (tools_dir, 'tools'),
        (shared_dir, 'shared'),
    ],
    hiddenimports=[
        'psutil',
        'websockets',
        'httpx',
        'sqlite3',
        'pydantic',
        'asyncio',
        'zipfile',
        'hashlib',
        'mss',
        'mss.windows',
        'PIL',
        'PIL.Image',
        'PIL.ImageGrab',
        'database',
        'tools',
        'tools.storage_vault',
        'tools.pc_operator',
        'tools.personal_intelligence',
        'storage_vault',
        'pc_operator',
        'personal_intelligence',
        'shared',
        'shared.constants',
        'shared.protocol',
        'constants',
        'protocol',
        'pc_worker',
        'pc_worker.database',
        'pc_worker.tools',
        'pc_worker.tools.storage_vault',
        'pc_worker.tools.pc_operator',
        'pc_worker.tools.personal_intelligence',
        'dashboard',
        'pc_worker.dashboard',
        'mixed_jarvis',
        'mixed_jarvis.shared',
        'mixed_jarvis.shared.constants',
        'mixed_jarvis.shared.protocol',
        'mixed_jarvis.pc_worker',
        'mixed_jarvis.pc_worker.database',
        'mixed_jarvis.pc_worker.tools',
        'mixed_jarvis.pc_worker.tools.storage_vault',
        'mixed_jarvis.pc_worker.tools.pc_operator',
        'mixed_jarvis.pc_worker.tools.personal_intelligence'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='MixedJarvisWorker',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
