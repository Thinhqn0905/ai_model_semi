# `scripts/`: stand-alone analysis scripts

Run from the repository root with `PYTHONPATH=src`. Each script reads campaign outputs and writes a small CSV or report. None of them re-optimises schedules.

| Script | Purpose | Input | Output |
|---|---|---|---|
| `verify_resolution.py <out.csv>` | Re-scores archived schedules at three settings: 15 min padded (old `_bin`), 15 min conserving (D022) and 1 min. Prints paired contrasts | `dashboard_v3/data/runs/` campaigns | `<out.csv>`, plus `summary.csv` next to it |
| `contribution_ladder.py` | Rung contrasts with paired CIs: B1→B1p-OPT, B1→B2, B2→P0, B1p-OPT→P0, P0→ORACLE. Also a regression check at the archived setting (B1→P0 3.077, B2→P0 0.160) | archived `run4_v2_e1_peak100/results.csv` | `runs/r7_claims/ladder.csv` |
| `production_parity.py` | Tardiness, makespan, completed jobs and violations per method, with paired P0−baseline CIs. Self-check: every job completes | `runs/r7_d022_n100/results.csv` | `runs/r7_site/parity.csv` |
| `test_condition_integrity.py [--max_inst N]` | FPY proxy in two checks: (1) recipe invariance per job (duration, release, deadline, eligibility, no overlap); (2) DC bus twin on B2 and P0 | `runs/r7_d022_n100/schedules.parquet`, `data/ds05_proc` | `runs/r7_fpy/recipe_check.csv`, `runs/r7_fpy/bus_check.csv` |
| `roi_conditions.py` | Conditional ROI: payback by cell count, tariff and FX. Asserts the 10-cell payback | `runs/r7_d022_n100/fin_fac_*` | `runs/r7_roi/roi_table.csv` |
| `download_public_data.py <article> <version> <out> [--sha256-json f]` | Downloads one Figshare dataset version, with checksum checks and safe zip extraction | Figshare API | `<out>/` |
| `colab_collect_run4.py` | Collects local and Drive figure inputs for Run 4 | Drive `ai_runs/` | figure input folder |
| `assemble_final_report.py` | Builds `reports/final/Run4_Final_Evaluation_Report.md` from `reports/final/parts/` | report parts | final report |
| `shoot_dashboard.py --out <dir>` | Takes screenshots of the legacy dashboard with Playwright | running app | PNG files |

Runtime on a laptop: `test_condition_integrity.py` takes about 15 minutes for 100 instances. The other scripts finish in seconds.
