@echo off
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [*] .venv not found, creating...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] failed to create .venv
        pause
        exit /b 1
    )
    call ".venv\Scripts\activate.bat"
    pip install -e .
) else (
    call ".venv\Scripts\activate.bat"
)

python main.py
pause