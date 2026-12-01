# Contribution decomposition
These overlapping comparisons must not be added. DS05 cycle shapes have assumed scaling and timing, SIM_DATA_PROFILE. Matched instances do not establish equal production. Paired 95% CI, n=100; source `runs/r7_d022_n100/summary.md`.

## Hardware regeneration
B0 -> B1: 57.49 kWh [55.61, 59.41] per instance, SIM_DATA_PROFILE; n and raw run binding NOT_VERIFIED in `reports/ai/ai_exp12_ds06.md` as indexed by `reports/run4/claims_index.md`. This is regenerative hardware, not a software increment.

## Shared DC topology
B1 -> B2: 2.671 kWh/instance [2.561, 2.783], 0.671 kW [0.565, 0.821]; B1 -> B1p-OPT: 1.946 kWh/instance [1.854, 2.042]; B1p-OPT -> P0: 0.938 kWh/instance [0.883, 0.991], n=100, paired 95% CI, SIM_DATA_PROFILE, source `runs/r7_d022_n100/summary.md`. Topology and scheduling are entangled.

## Scheduling on shared DC
B1 -> P0: 2.883 kWh/instance [2.776, 2.989] and 4.144 kW [3.451, 4.835]; B2 -> P0: 0.212 kWh/instance [0.167, 0.255] and 3.473 kW [2.806, 4.128]; paired 95% CI, n=100, SIM_DATA_PROFILE. P0 tardiness is +0.050 h [0.016, 0.090] vs B2; equal production NOT_VERIFIED. Source: `runs/r7_d022_n100/summary.md`.
B2 -> P0, 10 cells: General 8.463 kW [6.890, 10.143], ToU 3.328 kW [1.483, 5.107], factory-clustered 95% CI, n=70 facility-months, DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED DS07; source `runs/r7_d022_n100/summary.md`.
At 1 min B2 -> P0 is -0.047 kWh/instance [-0.205, 0.089] and 1.835 kW [1.204, 2.446], paired 95% CI, n=100, DERIVED from SIM_DATA_PROFILE; energy benefit is not established. Source: `runs/r7_d022_n100/summary.md`.
D022 P0 has 0/100 recorded 15-min violations; B2 has 7 steps in 5/100 instances; 1-min AFE short affects P0 22/100 and B2 49/100; CI not reported, SIM_DATA_PROFILE / DERIVED, source `runs/r7_d022_n100/summary.md`. P0 starts: 99 milp_e1 and 1 fifo_screened_ok, no unscreened fallback. Independent protection remains mandatory. B1 -> P0: 2.883 kWh/instance [2.776, 2.989] and 4.144 kW [3.451, 4.835]; B2 -> P0: 0.212 kWh/instance [0.167, 0.255] and 3.473 kW [2.806, 4.128]; paired 95% CI, n=100, SIM_DATA_PROFILE. P0 tardiness is +0.050 h [0.016, 0.090] vs B2; equal production NOT_VERIFIED. Source: `runs/r7_d022_n100/summary.md`. Realised P0 step reaches 17.45 kW vs 10 kW planning cap in the separate n=50 conserving rescore, DERIVED from SIM_DATA_PROFILE, CI not reported; `reports/run4/d022_resolution.md`.
FIN-B B2 -> P0, 10 cells, MV General gross USD 1,983/year [1,629, 2,361], payback 2.13 years; ToU USD 886/year [435, 1,321], payback 4.76 years; n=70 facility-months, factory-clustered 95% CI on benefit, payback CI not reported, DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED DS07 and ASSUMED costs. Known CAPEX USD 4,220 only; OPEX, installation, integration and requalification MISSING. Source `runs/r7_d022_n100/summary.md`.

## AI and perfect information
P0 -> ORACLE: 0.091 kWh/instance [0.077, 0.104], 1.541 kW [1.037, 2.066], paired 95% CI, n=100, SIM_DATA_PROFILE, source `runs/r7_d022_n100/summary.md`. Perfect information is diagnostic; production differs.
P0 -> P5s: -0.004 kWh [-0.010, 0.004], n=100, SIM_DATA_PROFILE; no demonstrated energy gain. AI-BILL P0-E1-Peak -> AI: -0.84 kW [-2.70, 1.31], n=12 facility-months, SIM_DATA_PROFILE cell + MEASURED DS07 unsynchronised counterfactual; no demonstrated gain. Sources: `reports/final/Run4_Final_Evaluation_Report.md` sections 4-5, `MyDrive/semiexpo/ai_runs/run3/v2_p5/results.csv`, `MyDrive/semiexpo/ai_runs/run4/fac_aibill_*/facility_md.csv`. D017 station scheduling AI and D020 AI-BILL are NO-GO; ETA remains advisory.

Superseded (padded binning): archived B2 -> P0 was 0.160 kWh/instance and 3.66 kW; 10-cell General / ToU billed MD was 15.12 / 12.26 kW; n=100 cell instances / 70 facility-months, SIM_DATA_PROFILE + unsynchronised MEASURED, CI and details: `runs/r7_d022_n100/summary.md`. The correction also changes the P0 planning margin.
