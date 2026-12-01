@echo off
rem Unit/integration/golden (pytest incl. Streamlit AppTest) and Playwright E2E; logs in logs\
cd /d "%~dp0"
if not exist logs mkdir logs
set PYTHONIOENCODING=utf-8
.venv\Scripts\python -m pytest -m "not e2e" -q > logs\pytest_unit_log.txt 2>&1
.venv\Scripts\python -m pytest -m e2e -v tests\e2e > logs\pytest_e2e_log.txt 2>&1
type logs\pytest_unit_log.txt & type logs\pytest_e2e_log.txt
