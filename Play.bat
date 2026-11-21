@echo off
setlocal
cd /d "%~dp0"
title Tic Tac Toe AI
call py -3 -c "import sys; import tkinter as tk; assert sys.version_info >= (3, 10); r=tk.Tk(); r.withdraw(); r.destroy()" >nul 2>&1
if not errorlevel 1 (
    call py -3 app.py
    goto finished
)
call python -c "import sys; import tkinter as tk; assert sys.version_info >= (3, 10); r=tk.Tk(); r.withdraw(); r.destroy()" >nul 2>&1
if not errorlevel 1 (
    call python app.py
    goto finished
)
echo Install Python 3.10 or later with Tcl/Tk support and the Python launcher.
echo Download: https://www.python.org/downloads/windows/
pause
exit /b 1
:finished
if errorlevel 1 (
    echo The game could not start. Read the error above.
    pause
    exit /b 1
)
endlocal
