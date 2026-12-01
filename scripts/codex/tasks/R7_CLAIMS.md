# R7_CLAIMS — claims ledger: measured vs simulated vs to-be-validated; separate incremental contributions
Account: .codex-A. Effort: medium.
Owner files: reports/final/claims_ledger_mentor.md (new), reports/run4/contribution_decomposition.md (rewrite), scripts/contribution_ladder.py (new),
  runs/r7_claims/ (new)
Read: AGENTS.md, scripts/codex/tasks/R7_common.txt, reports/run4/lead_verification_2026-11-30.md, reports/run4/contribution_decomposition.md,
  reports/run4/claims_index.md, reports/final/Run4_Final_Evaluation_Report.md (sections with headline numbers only), src/regenate/evaluation/stats.py
Contract:
1. scripts/contribution_ladder.py: from dashboard_v3/data/runs/run4_v2_e1_peak100/results.csv (n=100) compute paired mean + 95 % CI
   (evaluation/stats) of net_kwh and peak_import_kw for exactly these separate rungs: B1->B1p-OPT (in-rack optimisation),
   B1->B2 (shared DC + FIFO), B2->P0 (scheduling on shared DC = the ReGenATE software increment),
   B1p-OPT->P0, P0->ORACLE gap (value of perfect duration knowledge = AI upper bound). Also TT_h differences (production). Output
   runs/r7_claims/ladder.csv. If runs/r7_d022/summary.csv exists, add its 15min_conserving and 1min rows as sensitivity columns; otherwise
   cite lead_verification values as DERIVED (n=50).
2. contribution_decomposition.md: rewrite cleanly (fix the "?" mojibake arrows) with four separate blocks that are never added:
   (a) hardware regeneration (B0->B1, cite existing 57.49 kWh source), (b) shared-DC topology, (c) scheduling (B2->P0), (d) AI (P0->P* and
   AI-BILL: no demonstrated gain; D017/D020 NO-GO; ETA advisory only). Add facility billed-MD rows (B2->P0 10 cells 15.12 / 12.26 kW) labelled
   SIM cell + MEASURED DS07 unsynchronised counterfactual.
3. claims_ledger_mentor.md: one table of every headline claim used in report/slides: claim | value | unit | baseline | n | category
   (MEASURED / SIMULATED / TO_BE_VALIDATED) | boundary | source | approved wording. Include the corrections list from lead verification
   (13 steps in 9 instances; s53 unscreened in n=100; s62 DC 21.04 kW; realised step 16.3 kW; D022 sensitivity) and a "do not say" list.
Gate: `PYTHONPATH=src python scripts/contribution_ladder.py` writes runs/r7_claims/ladder.csv; B1->P0 and B2->P0 rows equal 3.077 / 0.160 kWh
  (+-0.001) at the archived setting; both md files exist.

## Revision 2 (lead, after R7_D022 finished — do this now)
Additional Read: reports/run4/d022_resolution.md, runs/r7_d022/summary.csv (final), runs/r7_site/parity.csv, reports/run4/roi_conditions.md.
1. Update both md files with the FINAL D022 values (15min_conserving and 1min, n=50, CIs) from d022_resolution.md; remove any provisional
   sensitivity values. Approved headline for the cell: peak reduction B2->P0 is robust across resolutions (3.37 kW 15-min conserving,
   1.80 kW [0.89, 2.66] at 1 min); energy B2->P0 is NOT robust (0.166 [0.089, 0.228] at 15 min conserving, -0.173 [-0.492, 0.076] at 1 min)
   -> wording: "peak / billed-demand reduction is the primary software value; incremental kWh on shared DC is not established".
2. Add production rows from runs/r7_site/parity.csv: P0 vs B2 tardiness +0.041 h [0.013, 0.076], makespan +0.345 h [0.265, 0.425] (cost of
   coordination in simulation; FPY TO_BE_VALIDATED) and ROI wording from roi_conditions.md.
3. Safety wording: 99/100 violation-free at archived 15-min scoring; P0 AFE short 0/50 (15-min conserving) vs 12/50 at 1 min; realised step
   up to 17.45 kW vs 10 kW planning cap -> "planning limits are not realised protection; independent hardware protection mandatory".
Gate: ladder script still reproduces 3.077 / 0.160; grep finds no provisional D022 values and no scripts/codex/tasks citation.
