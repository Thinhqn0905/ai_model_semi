# R7_SITE — production parity evidence + real-site shadow-mode validation protocol
Account: .codex-E. Effort: medium.
Owner files: scripts/production_parity.py (new), runs/r7_site/ (new), reports/run4/production_parity.md (new),
  reports/run4/shadow_mode_protocol.md (new)
Read: AGENTS.md, scripts/codex/tasks/R7_common.txt, reports/run4/mentor_data_request.md, docs/target_cell_spec.md, docs/system_spec.md,
  reports/run3/e1_electrical_constraints.md (safety closure section), src/regenate/evaluation/stats.py
Contract:
1. scripts/production_parity.py: from dashboard_v3/data/runs/run4_v2_e1_peak100/results.csv (n=100) per method (B1, B2, B1p-OPT, P0,
   ORACLE): mean TT_h, makespan_h, completed_jobs, violations (steps and instances separately); paired mean + 95 % CI of TT_h and makespan_h
   for P0 vs B2 and P0 vs B1. Output runs/r7_site/parity.csv. Self-check: completed_jobs == n_jobs for every row (else report).
2. production_parity.md: table + plain statement of what is and is not shown: tardiness/makespan/completion are SIMULATED; FPY, test
   integrity, cycle time on real equipment, delivery = TO_BE_VALIDATED (not modelled); P0 has higher mean tardiness than one-shot methods
   (rolling P0 does not know true durations) - state it; recipes, speeds, durations never changed by the scheduler (only start time and
   station within the allowed window).
3. shadow_mode_protocol.md: read-only shadow mode at ONE compatible real test cell: scope and no-control guarantee (no commands to
   PLC/MES/ATE); synchronised data list with resolution and owner (station power profiles >= 1 s or 1 min, start-time flexibility windows,
   M0/M1 meters, production/FPY results, actual tariff and MD interval, equipment protection limits); duration (e.g. 4-8 weeks); method
   (P0 recommendations logged next to actual operation, engineer approval recorded, counterfactual energy at 1-min resolution); acceptance
   criteria (incremental energy vs actual operation with paired CI, billed MD effect, production parity non-inferiority on TT/throughput/FPY,
   zero hard-limit violations in recommendations, protection independent); stop rules; step to a controlled pilot only after passing;
   reuse mentor_data_request.md items.
Gate: `PYTHONPATH=src python scripts/production_parity.py` writes runs/r7_site/parity.csv and passes its self-check; both md files exist.
