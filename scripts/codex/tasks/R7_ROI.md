# R7_ROI — conditional ROI: missing-cost items, payback/NPV sensitivity, break-even extra cost (no new economic model)
Account: .codex-C. Effort: medium.
Owner files: scripts/roi_conditions.py (new), runs/r7_roi/ (new), reports/run4/roi_conditions.md (new)
Read: AGENTS.md, scripts/codex/tasks/R7_common.txt, reports/run4/economics_run4.md, configs/economics_v3.yaml (or the economics_v3.yaml the report
  names), src/regenate/economics/fin_facility.py (formulas only), dashboard_v3/data/runs/run4/fin_fac_{gen,tou}_fx{0.21,0.24}/clustered_summary.csv
Contract:
1. scripts/roi_conditions.py reads the four clustered_summary.csv files, option FIN-B, n_cells 1/3/5/10, MV+HV, and computes for
   extra_capex in {0, 2000, 5000, 10000, 20000} USD and support_opex in {0, 500, 1000, 2000} USD/yr:
   net = annual_net_usd - support_opex (annual_net_usd is GROSS; Run 4 OPEX is MISSING); payback = (4220 + extra_capex)/net if net > 0 else
   "no finite payback"; NPV10 = net*6.710 - (4220 + extra_capex); max extra_capex for 3-y and 5-y payback. Also carry the bootstrap lo/hi of
   annual_net_usd into payback ranges. Assert-based self-check: 10 cells MV General FX 0.21, extra 0, opex 0 -> payback 1.21 y (+-0.01).
   Output runs/r7_roi/roi_table.csv.
2. roi_conditions.md: cost-item table (server USD 4,220 ESTIMATE = the only priced item; installation, integration, requalification, support
   OPEX, AFE/hardware if not existing = MISSING) with who must supply it (WP-EC); headline wording "1.2-y payback for 10 cells is an
   optimistic, conditional estimate on known CAPEX only"; the sensitivity table (MV General/ToU, FX 0.21); which cell counts stay <= 3 y / 5 y
   under each missing-cost level; FX and annualisation assumptions (7 DS07 months x 12/7, Korean factories, TNB counterfactual); note that
   benefits are subject to the D022 binning correction (MD from simulated cell profiles); no double counting of the 4,220.
Gate: `PYTHONPATH=src python scripts/roi_conditions.py` passes its self-check and writes runs/r7_roi/roi_table.csv; report exists.
