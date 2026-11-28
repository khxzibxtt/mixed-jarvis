@echo off
title Mixed Jarvis - PC Worker Daemon (Windows 11)
echo ===================================================
echo Starting Mixed Jarvis PC Worker Daemon...
echo Host: Acer Aspire 3
echo Vault: D:\JarvisVault\jarvis_memory.db
echo Backup: C:\JarvisBackup\
echo ===================================================

cd /d "%~dp0\.."

REM Activate virtual environment if present
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

REM Set Python Path
set PYTHONPATH=%CD%

REM Run Worker Daemon with auto-restart on unexpected crash
:loop
if exist "MixedJarvisWorker.exe" (
    echo Launching MixedJarvisWorker.exe...
    MixedJarvisWorker.exe
) else if exist "pc_worker\MixedJarvisWorker.exe" (
    echo Launching pc_worker\MixedJarvisWorker.exe...
    pc_worker\MixedJarvisWorker.exe
) else (
    echo Launching python daemon...
    python -m mixed_jarvis.pc_worker.worker_daemon
)
echo [WARNING] Daemon exited. Restarting in 5 seconds...
timeout /t 5
goto loop
