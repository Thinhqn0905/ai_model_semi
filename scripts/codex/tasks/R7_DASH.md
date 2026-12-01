# R7_DASH — Dashboard V3: bind the D022 n=100 re-run as the default verified campaign
Account: .codex-B. Effort: medium.
Owner files: dashboard_v3/core/*.py, dashboard_v3/views/*.py, dashboard_v3/config/demo_manifest.json, dashboard_v3/config/provenance.csv,
  dashboard_v3/tests/*.py (not tests/e2e), dashboard_v3/golden_checks.csv, dashboard_v3/known_limitations.md, dashboard_v3/ui_change_log.md,
  dashboard_v3/README.md. Do NOT edit ../src (backend), dashboard_v3/data/runs/* except reading.
Read: AGENTS.md, this file, dashboard_v3/README.md, dashboard_v3/core/paths.py, dashboard_v3/core/data.py, dashboard_v3/core/svc_overview.py,
  dashboard_v3/core/svc_econ.py, dashboard_v3/core/svc_safety.py, dashboard_v3/known_limitations.md,
  dashboard_v3/data/runs/d022_n100/summary.md (binding numbers + mechanism notes)
Context: research decision D022 (energy-conserving binning) and a full n=100 re-run supersede the archived Run 4 numbers. New inputs (local,
  not committed) under dashboard_v3/data/runs/d022_n100/: results.csv, schedules.parquet (seeds 0-99, methods B1 B2 B1p-OPT ORACLE P0),
  rescore_1min.csv (columns i, m, net, peak, short), fac_{gen,tou}_{1,3,5,10}cells/facility_md.csv (methods B2, B1p-OPT, P0@v2_e1_peak,
  ORACLE@v2_e1_peak), fin_fac_{gen,tou}_fx{0.21,0.24}/clustered_summary.csv.
Contract:
1. paths.py: add campaign id 'd022_n100' to the allowlist and make it the default for cell KPIs, ladder, schedules/Gantt (it has schedules for
   all 100 seeds), facility MD and FIN-B (FACILITY / FINANCE maps point to d022_n100). Keep the archived Run 4 campaigns selectable, labelled
   "archived Run 4 (padded binning, superseded by D022)". Keep run4_v2_safe_chk_final as the archived failure case (s62) and label it so.
2. KPI cards / P03 / P06 / P07 / P08 must show the new numbers (they come from the files; do not hardcode) and the 1-min sensitivity from
   rescore_1min.csv: B2->P0 energy at 1 min is not established (CI includes 0); peak reduction is robust. P06: AFE-short instances at 1 min
   (P0 22/100, B2 49/100) next to 0/100 at 15 min, with "planning limits are not realised protection".
3. golden_checks.csv + tests/test_golden.py: replace superseded expectations with the summary.md values (B2->P0 0.212 kWh, 3.473 kW;
   B1->P0 2.883 kWh; 10-cell MD 8.463 / 3.328 kW; FIN-B 10 cells 1,983 / 886 USD; payback 2.13 y; P0 violations 0/100; 1-min B2->P0 -0.047).
   Keep the archived checks in a separate 'archived' group if the tests use them.
4. known_limitations.md + ui_change_log.md: D022 entry; multi-cell ToU note (cells scheduled independently; see summary.md).
Gate: from dashboard_v3/: `python -m pytest -q -p no:cacheprovider -m "not e2e"` passes; `python -c "import app"` style smoke is not enough —
  run `python -m pytest -q -p no:cacheprovider -m e2e tests/e2e` too (Playwright, starts its own server) and report both counts.
Evidence: SIM_DATA_PROFILE / DERIVED; no new research numbers are computed in the app beyond reading these files and paired CIs.

## Continuation (lead review after GATE_FAIL — fix exactly these, then rerun both gates)
Lead reran `python -m pytest -q -p no:cacheprovider -m "not e2e"` and found:
A. Stale expectations in tests other than test_golden.py (tests/test_p01_p08.py, test_p02_p03.py, test_p05_p06.py, test_p07.py, test_core.py):
   3.077 -> 2.883 (B1->P0), 0.16 -> 0.212 (B2->P0), 2.078 -> 1.946 (B1->B1p-OPT), B2 violation steps 13 -> 7 (instances 9 -> 5),
   P0 violation instances 1 -> 0, 15.12 -> 8.463 / 12.26 -> 3.328, 3482 -> 1983 (USD). Update them to the d022_n100 values from
   summary.md (do not loosen tolerances); keep archived-campaign tests only where they explicitly select an archived campaign.
B. Code bugs: KeyError '15min' / ('15min', 'B2 -> P0') / ('P0', '15min') in the resolution-sensitivity path (P03/P06 services read the old
   data/derived/resolution_check.csv layout with column res in {15min,1min}); for d022_n100 the 15-min values come from results.csv and the
   1-min values from rescore_1min.csv (i, m, net, peak, short). Build one tidy frame with res in {15min, 1min} and make both campaigns work.
C. The failure case must stay run4_v2_safe_chk_final (s62); a test asserts this and the code now returns d022_n100.
D. Do not commit test logs; write gate outputs to dashboard_v3/logs/r7_dash_unit.txt and r7_dash_e2e.txt only.
Gate: both suites fully pass (report counts).
