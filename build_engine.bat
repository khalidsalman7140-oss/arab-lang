
@echo off
chcp 65001 >nul
setlocal
title ARAB Engine Builder

cd /d "%~dp0"

echo ==========================================
echo       ARAB - Build Standalone Engine
echo ==========================================

if not exist "arab.py" (
    echo ERROR: arab.py not found in project root.
    pause
    exit /b 1
)

echo.
echo [1/4] Checking Python...

python --version
if errorlevel 1 (
    echo ERROR: Python is not available on the developer machine.
    pause
    exit /b 1
)

echo.
echo [2/4] Installing PyInstaller...

python -m pip install pyinstaller
if errorlevel 1 (
    echo ERROR: PyInstaller installation failed.
    pause
    exit /b 1
)

echo.
echo [3/4] Preparing output directory...

if not exist "vscode-extension\bin\win32-x64" (
    mkdir "vscode-extension\bin\win32-x64"
)

if not exist "build\pyinstaller" (
    mkdir "build\pyinstaller"
)

echo.
echo [4/4] Building ARAB executable...

python -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onefile ^
    --console ^
    --name arab ^
    --collect-all arab ^
    --distpath "vscode-extension\bin\win32-x64" ^
    --workpath "build\pyinstaller" ^
    --specpath "build\pyinstaller" ^
    "arab.py"

if errorlevel 1 (
    echo.
    echo BUILD FAILED.
    pause
    exit /b 1
)

if not exist "vscode-extension\bin\win32-x64\arab.exe" (
    echo ERROR: arab.exe was not created.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo BUILD SUCCESSFUL
echo ==========================================
echo Output:
echo vscode-extension\bin\win32-x64\arab.exe
echo.

pause
-