@echo off
title Mixed Jarvis - Windows EXE Builder
echo ====================================================================
echo Building Standalone MixedJarvisWorker.exe for Windows 11 (Acer Aspire 3)
echo ====================================================================

cd /d "%~dp0"

REM Activate virtual environment if present
if exist "..\venv\Scripts\activate.bat" (
    call ..\venv\Scripts\activate.bat
)

echo [1/3] Ensuring PyInstaller and dependencies are installed...
pip install pyinstaller -r ..\requirements.txt

echo.
echo [2/3] Compiling standalone MixedJarvisWorker.exe with PyInstaller...
pyinstaller --clean --noconfirm MixedJarvisWorker.spec

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Build failed! Check the output above.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [3/3] Copying built executable to pc_worker directory...
if exist "dist\MixedJarvisWorker.exe" (
    copy /y "dist\MixedJarvisWorker.exe" "MixedJarvisWorker.exe"
    copy /y "dist\MixedJarvisWorker.exe" "..\MixedJarvisWorker.exe"
    echo.
    echo ====================================================================
    echo SUCCESS! Standalone Windows executable created:
    echo   - pc_worker\MixedJarvisWorker.exe
    echo   - MixedJarvisWorker.exe (in root folder)
    echo.
    echo You can now double-click MixedJarvisWorker.exe to run without Python!
    echo ====================================================================
) else (
    echo [ERROR] Could not find dist\MixedJarvisWorker.exe
)

pause
