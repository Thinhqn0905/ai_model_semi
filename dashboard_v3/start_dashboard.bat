@echo off
rem ReGenATE Dashboard V3 - offline simulation / replay only. Opens http://localhost:8501
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  python -m venv .venv || exit /b 1
  .venv\Scripts\python -m pip install -r requirements.txt || exit /b 1
  .venv\Scripts\python -m playwright install chromium
)
.venv\Scripts\python -m streamlit run app.py --browser.gatherUsageStats false
