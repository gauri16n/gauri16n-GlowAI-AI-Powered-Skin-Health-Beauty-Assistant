@echo off
cd /d "%~dp0"

IF NOT EXIST ".venv\Scripts\activate.bat" (
    echo ⚠️ Virtual environment not found. Creating one now, this takes a few seconds...
    py -3.11 -m venv .venv
    if errorlevel 1 (
        echo Python 3.11 is required. Install Python 3.11 and try again.
        pause
        exit /b 1
    )
)

echo ⚡ Fast starting GlowAI...
call .venv\Scripts\activate.bat

echo 🛠️ Installing dashboard and API packages...
python -m pip install -r requirements.txt -r requirements-api.txt

echo Starting FastAPI Backend...
start /B python -m uvicorn src.api.main:app --reload

echo Waiting for API to start...
timeout /t 3 /nobreak > nul

echo Starting Streamlit Dashboard...
python -m streamlit run glowai_dashboard.py
