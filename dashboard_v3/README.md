# ReGenATE Dashboard V3

ReGenATE — Intelligent Energy Coordination for Regenerative Test Cells. This is a Streamlit demonstrator of the D022 n=100 campaign (SIM_DATA_PROFILE / DERIVED). Archived Run 4 used padded binning and is superseded. The rerun changes both binning and the D021 planning margin:
- P0-E1-Peak production-constrained scheduling
- electrical screening
- engineer approval
- ETA advisory AI
- facility billing and FIN-B economics

**OFFLINE SIMULATION / REPLAY ONLY.** The app is not connected to any factory, PLC, MES or ATE. "Approve" writes a simulated audit record and sends no command. Nothing here is certified safe, and no savings are guaranteed; see `known_limitations.md`.

## In the repository (branch `dashboard-v3`)
`data/` (177 MB of allowlisted inputs) and the `src/` copy are not committed. The app uses the repo backend `../src`.
Before running, copy `data/` from `ReGenATE_Dashboard_V3_Release.zip` into `dashboard_v3/data/`, or set `REGENATE_V3_DATA` to that folder.
The sha256 of every data file is listed in `input_manifest.csv`.

## Run (Windows)
```
start_dashboard.bat          # first run creates .venv and installs requirements; then opens http://localhost:8501
run_tests.bat                # unit + golden + E2E; logs in logs/
```
Manual alternative:
```
python -m venv .venv && .venv\Scripts\python -m pip install -r requirements.txt && .venv\Scripts\python -m playwright install chromium
.venv\Scripts\python -m streamlit run app.py
.venv\Scripts\python -m pytest -m "not e2e"        # unit, integration, golden (AppTest included)
.venv\Scripts\python -m pytest -m e2e tests/e2e     # Playwright, headless Chromium, starts its own server
```

**Tested environment:** Python 3.11.9 on Windows 11. Versions are pinned in `requirements.txt` (the lead's environment was Python 3.10.11). Clean-install evidence is in `logs/g01_clean_install_log.txt`.

**Environment overrides:**
- `REGENATE_V3_DATA` sets the data folder (default `data/`).
- `REGENATE_V3_RUNTIME` sets the writable audit and export folder (default `runtime/`).

## Pages
| Page | Content |
|---|---|
| P01 Control Center | Scenario, KPI cards (each with baseline, scope, unit, evidence), energy flow, data readiness, shortcuts, export |
| P02 Test Cell Monitoring | 8-station replay with play/pause/step/seek/speed, station cards, M0–M4 availability |
| P03 Energy Management | Before/after ledger, balanced Sankey, baseline ladder with paired CIs, resolution sensitivity |
| P04 Scheduling & Approval | Gantt before/after, objective hierarchy, replay or live solve, screening, approval state machine, audit trail |
| P05 AI Intelligence | T1 AI18 real inference, T2 RF saved-prediction replay, benchmark |
| P06 Electrical Safety | E1 limits, pass/fail/fallback cases, bus twin, D021 closure kept separate from sizing, 1-min sensitivity |
| P07 Facility & Economics | DS07 + cell billed MD, multi-cell, tariffs, FIN-B calculator with guards, WP-EC cost-model upload |
| P08 Research & Validation | Ladder, decomposition, AI NO-GO, electrical campaigns, provenance, limitations, export |

## Layout
```
app.py, core/, views/       app (see ui_change_log.md for the architecture)
src/regenate/               research backend, unchanged copy
data/                       read-only allowlisted inputs (input_manifest.csv: sha256 + source per file)
data/derived/               DERIVED sensitivity (scripts/resolution_check.py)
config/                     demo_manifest.json (explicit allowlist, default workload, failure cases), provenance.csv
docs/wp_ec_interface.md     WP-EC finance interface schema
tests/, tests/e2e/          pytest (unit/AppTest/golden) and Playwright E2E
screenshots/, slides/       real app screenshots; slide assets with captions
logs/                       acceptance_report.md, test logs, golden_observed.csv
scripts/                    shoot_v3.py, resolution_check.py, build_manifest.py
runtime/                    writable (audit_log.csv); not shipped
```

## Documents
- `logs/acceptance_report.md`: gates G01–G11 with evidence
- `demo_script.md`: 2–4 minute walkthrough
- `known_limitations.md`
- `ui_change_log.md`
- `data_dictionary.md`
- `golden_checks.csv`
- `input_manifest.csv`

## Desktop launcher (Windows)
`ReGenATE_Dashboard.exe` is a small launcher, not a self-contained bundle. It starts `python -m streamlit run app.py` with the installed Python (requirements must be installed), opens the browser, and stops the server when its window is closed.
Build it with:
`python -m PyInstaller --onefile --console --name ReGenATE_Dashboard --distpath . scripts/launcher.py`
