@echo off
REM ============================================================
REM   RUN JARVIS — run.bat
REM   Double-click to start Jarvis (voice + gesture)
REM ============================================================

cd /d "%~dp0"
call env\Scripts\activate.bat
python jarvis.py
pause
