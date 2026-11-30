# Lead verification of the Dashboard V3 QA findings (2026-11-30)

The lead re-checked the QA findings in `known_limitations.md` and `logs/acceptance_report.md` independently. The check used only the repo backend (`src/regenate`: `bench_v2.render_traces` + `electrical.ledger`) and none of the V3 `core/` code.
- Inputs: archived schedules `run4_v2_e1_peak_b` (seeds 50-99, 5 methods) and `run4_v2_safe_chk_final`.
- Electrical limits: AFE 20 kW, bus 32 kW, step 10 kW.
- Nothing was re-optimised.
- Boundary: DERIVED from SIM_DATA_PROFILE.
- Sanity check: rescoring at 15 min reproduces the archived `net_kwh` (max |diff| 7e-15).

| Finding | Verdict | Evidence |
|---|---|---|
| "13/100 B2 violations" is 13 steps in 9 instances | CONFIRMED | `run4_v2_e1_peak100/results.csv`: B2 has 13 violation steps; 9 instances have more than 0 |
| s53 is `fifo_unscreened` in `run4_v2_safe_p0` | CONFIRMED | `initial_plan`: 99 `milp_e1`, 1 `fifo_unscreened` (s53). The screened fallback appears only in the 2-instance re-check `v2_safe_chk_final`. The D021 wording "0 unscreened fallbacks" is wrong for the n=100 campaign. |
| s62 "20.62 vs 20 kW" compares AC with DC | CONFIRMED | The AFE cap applies to the DC residual demand. Max DC demand is 21.04 kW (1 step, 0.26 kWh short). 20.62 kW is the AC import. |
| The 10 kW step limit holds only on the planning profiles | CONFIRMED | Realised net residual DC step at 15 min: P0 up to 16.3 kW (13.5 kW in s62); B2 up to 20.2 kW |
| 1-min scoring changes the conclusions | CONFIRMED | Table below |

| Method (mean over 50) | net kWh 15 min | net kWh 1 min | self-use kWh 15 → 1 min | AFE-short instances 15 → 1 min |
|---|---|---|---|---|
| B1 | 11.091 | 7.761 | 0 → 0 | 0 → 0 |
| B1p-OPT | 9.019 | 6.607 | 13.67 → 0.41 | 0 → 0 |
| B2 | 8.112 | 5.148 | 13.67 → 0.41 | 6 → 23 |
| P0 | 8.007 | 5.320 | 13.67 → 0.41 | 1 → 12 |
| ORACLE | 7.928 | 5.245 | 13.67 → 0.41 | 0 → 6 |

Paired differences (kWh per instance), 15 min → 1 min:
- B2 − P0: +0.105 → **−0.173**
- B1 − P0: 3.084 → 2.441
- B1p-OPT − P0: 1.012 → 1.287

## Additional root cause found by the lead
`regenate.data.bench_v2._bin` pads the last partial 15-min bin of every job with that bin's mean, so it counts as a full slot. **Energy is therefore not conserved on the 15-min grid.** Example s50: rendered input is 60.06 kWh against 56.45 kWh in the trace (+6.4 %); recovered energy is +7.8 %.

This padding explains the whole level shift of B1 (11.09 → 7.76 kWh/instance). With energy-conserving binning on the same 15-min grid:
- B1 − P0 = 2.872
- B2 − P0 = 0.166
- B1p-OPT − P0 = 0.932
- P0 AFE steps = 0

What remains between 15 min and 1 min is the averaging artefact, in two parts:
- Self-use within a slot, and netting across stations within a slot, are not physical at 1 min.
- Short peaks above the 20 kW AFE are hidden by the averaging.

## Status
These findings affect the Run 4 headline numbers: B2 → P0 energy, the safety claims, and the step-limit claim. They need a lead decision (D022) before the numbers are presented again. The research results stay frozen; the dashboard shows these findings as sensitivity only.
