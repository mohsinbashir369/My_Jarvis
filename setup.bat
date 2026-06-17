@echo off
REM ============================================================
REM   JARVIS SETUP — setup.bat
REM   Run this once to install everything
REM ============================================================

echo.
echo  ============================================
echo    JARVIS AI ASSISTANT — SETUP
echo  ============================================
echo.

REM Check Python
python --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo [ERROR] Python not found. Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
python -m venv env
IF ERRORLEVEL 1 (
    echo [ERROR] Failed to create venv.
    pause
    exit /b 1
)

echo [2/4] Activating virtual environment...
call env\Scripts\activate.bat

echo [3/4] Upgrading pip...
python -m pip install --upgrade pip --quiet

echo [4/4] Installing all dependencies...
pip install -r requirements.txt

echo.
echo  ============================================
echo    SETUP COMPLETE!
echo  ============================================
echo.
echo  To run Jarvis:
echo    env\Scripts\activate
echo    python jarvis.py
echo.
echo  Modes:
echo    python jarvis.py              ^(voice + gesture^)
echo    python jarvis.py --voice      ^(voice only^)
echo    python jarvis.py --gesture    ^(gesture only^)
echo.
pause
