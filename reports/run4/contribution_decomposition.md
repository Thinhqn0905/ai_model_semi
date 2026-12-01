# Contribution decomposition

These blocks describe overlapping comparisons and must never be added. DS06 uses measured DS05 battery-cycle shapes with assumed station scaling and operating windows: SIM_DATA_PROFILE, not site evidence. Paired comparisons use the same instance IDs; full profile, electrical-condition and production matching remains NOT_VERIFIED. Positive differences mean the second method is lower; TT_h differences show production comparability is incomplete. Source: `runs/r7_claims/ladder.csv`, derived from `dashboard_v3/data/runs/run4_v2_e1_peak100/results.csv`; n=100 instances, paired bootstrap 95% CI. Historical report CIs may differ because bootstrap draws differ.

## Hardware regeneration

B0 -> B1: 57.49 kWh [55.61, 59.41] per instance, SIM_DATA_PROFILE; n and raw run binding NOT_VERIFIED in `reports/ai/ai_exp12_ds06.md` as indexed by `reports/run4/claims_index.md`. This is regenerative hardware, not a software increment.

## Shared DC topology

B1 -> B2 (FIFO): 2.917 kWh [2.791, 3.046], 0.882 kW [0.697, 1.100]; TT_h difference 0.000 h [0.000, 0.000]. B1 -> B1p-OPT (in-rack optimization): 2.078 kWh [1.980, 2.178]. B1p-OPT -> P0: 0.999 kWh [0.941, 1.057], TT_h difference -0.041 h [-0.076, -0.013]. Topology and scheduling changes are entangled; an isolated topology effect is NOT_VERIFIED.

## Scheduling on shared DC

B2 -> P0: 0.160 kWh [0.081, 0.227], 3.663 kW [2.934, 4.374]; TT_h difference -0.041 h [-0.076, -0.013]. The latter means P0 has higher mean tardiness; this is not an equal-production causal estimate. B1 -> P0: 3.077 kWh [2.970, 3.185], 4.545 kW [3.742, 5.317]; same TT_h difference. This includes topology and optimization, not software alone.

Facility billed maximum-demand increment, B2 -> P0, 10 cells: General 15.12 kW [11.48, 18.12]; ToU 12.26 kW [9.14, 15.02]; n=70 facility-months, factory-clustered 95% CI. Boundary: SIM_DATA_PROFILE cell + MEASURED DS07 facility, unsynchronised counterfactual. Source: `reports/final/Run4_Final_Evaluation_Report.md`, section 10; `MyDrive/semiexpo/ai_runs/run4/fac_gen_10cells` and `MyDrive/semiexpo/ai_runs/run4/fac_tou_10cells`. Site billing impact and interval alignment NOT_VERIFIED.

D022, B2 -> P0, same 50 archived schedules, DERIVED from SIM_DATA_PROFILE, paired 95% CI: 15-minute conserving energy 0.166 kWh [0.089, 0.228], peak 3.366 kW [2.422, 4.332]; 1-minute energy -0.173 kWh [-0.492, 0.076], peak 1.796 kW [0.889, 2.655]. Source: `reports/run4/d022_resolution.md`, `runs/r7_d022/summary.csv`. Peak / billed-demand reduction is the primary software value; incremental kWh on shared DC is not established. Facility billed demand remains an unsynchronised counterfactual and has not been revalidated under D022.

Production cost of coordination: P0 minus B2 tardiness +0.041 h [0.013, 0.076], makespan +0.345 h [0.265, 0.425], n=100, SIM_DATA_PROFILE, `runs/r7_site/parity.csv`; FPY TO_BE_VALIDATED. Archived 15-minute scoring: P0 99/100 violation-free; conserving 15-minute AFE short 0/50 versus 12/50 at 1 minute. Realised P0 step reaches 17.45 kW versus the 10 kW planning cap (n=50); DERIVED from SIM_DATA_PROFILE, `reports/run4/d022_resolution.md`. Planning limits are not realised protection; independent hardware protection mandatory.

FIN-B payback of 1.2 years for 10 cells is optimistic and conditional on known CAPEX only, n=10 factory clusters, DERIVED from SIM_DATA_PROFILE + unsynchronised MEASURED DS07. Installation, integration, requalification and support are missing; site applicability NOT_VERIFIED. Source: `reports/run4/roi_conditions.md`.

## AI and perfect information

P0 -> ORACLE: 0.093 kWh [0.076, 0.110], 1.523 kW [1.072, 1.988], TT_h difference 0.041 h [0.013, 0.076]; n=100, SIM_DATA_PROFILE, `runs/r7_claims/ladder.csv`. Perfect-duration information is an optimistic diagnostic upper bound, not a demonstrated AI gain; production differs.

P0 -> P5s: -0.004 kWh [-0.010, 0.004], n=100, SIM_DATA_PROFILE; no demonstrated energy gain. AI-BILL P0-E1-Peak -> AI: -0.84 kW [-2.70, 1.31], n=12 facility-months, SIM_DATA_PROFILE cell + MEASURED DS07 unsynchronised counterfactual; no demonstrated gain. Sources: `reports/final/Run4_Final_Evaluation_Report.md` sections 4-5, `MyDrive/semiexpo/ai_runs/run3/v2_p5/results.csv`, `MyDrive/semiexpo/ai_runs/run4/fac_aibill_*/facility_md.csv`. D017 station scheduling AI and D020 AI-BILL are NO-GO; ETA remains advisory.
