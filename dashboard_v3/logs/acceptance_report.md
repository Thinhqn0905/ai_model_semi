# Acceptance report — ReGenATE Dashboard V3 (requirements 01 §8, gates G01–G11)

**Date:** 2026-11-30. **Scope:** simulation acceptance of the demonstrator. **Industrial site acceptance:** not performed.

## Status values

| Status | Meaning |
|---|---|
| PASS | Evidence shown and checked |
| PARTIAL | Works, but with a stated gap |
| FAIL | Does not work |
| BLOCKED | Input missing |

## Test totals

| Suite | Result | Log |
|---|---|---|
| Unit / integration / golden (pytest, includes Streamlit AppTest) | 82 passed | `logs/pytest_unit_log.txt` |
| E2E (Playwright, headless Chromium) | 13 passed | `logs/pytest_e2e_log.txt` |
| Golden checks | 18/18 PASS | `logs/golden_observed.csv` |

## Gates

| Gate | Status | Evidence | Notes |
|---|---|---|---|
| **G01 Clean install** | PASS | `logs/g01_clean_install_log.txt` | Fresh copy in `k:\tmp\regenate_v3_clean` (no `runtime/`, no caches). New venv from `requirements.txt`; Python 3.11.9; versions listed in the log. No dependency on drive D or Google Drive: all inputs are under `data/`, paths are relative (`core/paths.py`). The lead's Python 3.10 was not re-tested. |
| **G02 Navigation** | PASS | E2E `test_page_loads_with_banner[*]` (8 pages); `scripts/shoot_v3.py` | All 8 pages load. 0 `stException` at 1920 and at 1366. Empty or missing data shows N/A with a reason (for example comparator B1 at facility level, VN/SG tariffs). Browser console: only Streamlit's own 404s on `<page>/_stcore/health` and on static resources (filtered and documented in the E2E file). |
| **G03 Data integrity** | PASS | `core/paths.py` allowlist; `test_core.py::test_allowlist_rejects_unknown_campaign`; `input_manifest.csv`; `golden_checks.csv` | No fixture or obsolete campaign is on the runtime path: `rolling_v1`, `biz_v1`, `tmp_pytest*` and the research archive are excluded. Every data file has a sha256 checksum, and all 88 match the handoff `INPUT_MANIFEST.csv`. KPIs trace to a file and a campaign (P01 cards and the export). The golden values reproduce. |
| **G04 Interaction** | PASS | E2E `test_sidebar_selection_changes_kpis`; `tests/test_p01_p08.py` | Changing the comparator, cell count or tariff rule changes the KPI text. Unavailable combinations show N/A, never 0. P01 and P07 MD/FIN values are identical for all 16 MD and 16 FIN combinations (QA cross-check). |
| **G05 Replay** | PASS | E2E `test_p02_step_and_seek_change_timestamp`; `tests/test_p02_p03.py`; golden `G-LED-1` | Play/pause, step, seek and speed work. One timestamp drives the cards and both charts. The Gantt before/after uses the same workload and time axis. The replayed ledger equals the archived `results.csv` (max diff 3.6e-15). |
| **G06 AI** | PARTIAL | golden `G-AI-1..3`; `tests/test_p05_p06.py` | **T1 AI18:** real inference from the packaged artifact. MAE 116.46 vs previous 290.68 min (n=2,210). Feature order matches the manifest and the temporal cutoff is checked. An invalid model falls back to a labelled replay (tested). **T2 RF:** `eta_models.joblib` is MISSING, so only SAVED_PREDICTION_REPLAY is available (MAE 62.05). Real-time T2 inference is BLOCKED. |
| **G07 Safety / approval** | PASS (simulation) | E2E `test_p04_success_approve_writes_audit`, `test_p04_failure_blocks_approve_and_reject_keeps_prior`; `tests/test_p04.py`; golden `G-SAFE-1..3` | s50: screened PASS, approve writes an audit row. s62: screened FAIL (DC-side AFE demand 21.04 kW > 20 kW), Approve is disabled, Reject keeps the prior plan. Timeout, invalid and missing screening all lead to no release (unit tests). FIFO is never labelled SAFE. **Caveat:** at 1-min resolution P0 shows AFE shortfall on 12/50 workloads against 1/50 at 15 min (`data/derived/resolution_check.csv`). The gate passes for the app workflow only, not as physical safety evidence. |
| **G08 Economics** | PASS | `tests/test_p07.py`; golden `G-BILL-1/2`, `G-FIN-1/2`; E2E `test_p07_large_opex_gives_no_finite_payback` | Reproduces MD 15.12 / 12.26 kW and FIN-B USD 3,482/yr, payback 1.21 y. The sensitivity formula and guards are tested. Net ≤ 0 gives "no finite payback". Base CAPEX 4,220 is never counted twice (WP-EC validator). **Optimistic:** installation, requalification and support OPEX are MISSING. |
| **G09 Visual** | PARTIAL | `screenshots/*_1920.png`, `screenshots/*_1366.png` | All 8 pages at 1920×1080 and 1366×768. The offline banner is visible on every page and legends are present. Known minor issue: at 1366 px some wide tables (P03 resolution table, P04 audit trail) scroll inside their own frame. There is no page-level horizontal overflow. |
| **G10 Demo** | PASS | `demo_script.md`; E2E workflows; `screenshots/p04_*`, `p07_*cost_sensitivity*`, `p03_*resolution*`, `p06_*resolution*` | Walkthrough: load data → telemetry → ETA → schedule → screening → review → billing/economics → export. It covers a success case and a failure case, and the mode (replay / inference / solve) is labelled at every step. Live solve was verified by Agent B (s50, about 18 s, diff 0 against the archive); it is not part of the automated E2E because of run time. No video recorded. |
| **G11 Reproducibility** | PASS | `README.md`; `requirements.txt`; `input_manifest.csv`; `config/demo_manifest.json`; `data_dictionary.md`; `start_dashboard.bat`, `run_tests.bat`; `known_limitations.md`; release zip re-tested after unzip | The package runs standalone from the zip (see the final section). |

## Research-integrity findings surfaced during QA
Details are in `known_limitations.md`.

1. **"13/100 violations" is wrong as an instance count.** It is 13 steps in 9/100 instances.
2. **s62 "20.62 vs 20 kW" compares AC with DC.** The DC-side demand is 21.04 kW against the 20 kW limit.
3. **s53 is `fifo_unscreened` in `run4_v2_safe_p0`** and is screened only in the 2-instance re-run.
4. **The 10 kW step limit holds only on the planning profiles.** Realised traces reach 13.1 kW/slot.
5. **Scoring at 1-min instead of 15-min changes the conclusions.**
   - P0 AFE shortfall: 1/50 → 12/50 workloads.
   - B2→P0 energy: +0.105 → −0.173 kWh/instance.
   - In-rack self-use: 13.67 → 0.41 kWh/instance, so the 15-min value is an averaging artefact.

## Release package
`09_output/ReGenATE_Dashboard_V3_Release.zip` (207 files, ~149 MB; excludes .venv, runtime/, caches). Unzipped into a fresh folder and re-tested with the clean-install venv: **82 unit/golden passed, 13 E2E passed** (`logs/release_zip_check_log.txt`). After that check only `logs/` text files were added and the zip rebuilt.
