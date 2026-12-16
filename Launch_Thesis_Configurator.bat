@echo off
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
    py -3 "%~dp0thesis_configurator.py"
) else (
    python "%~dp0thesis_configurator.py"
)
if errorlevel 1 (
    echo.
    echo Configurator could not run. Install Python 3 with Tcl/Tk support and try again.
    pause
)
