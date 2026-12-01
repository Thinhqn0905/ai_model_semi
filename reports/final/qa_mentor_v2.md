# Mentor and judge Q&A

## Is this proven at a factory?
No site validation is available; site outcomes are NOT_VERIFIED. Source: reports/run4/shadow_mode_protocol.md.

## Why AI if it gives no energy gain?
ETA supports engineer visibility; deterministic scheduling remains the operational proposal. Downstream AI energy benefit is not demonstrated, SIM_DATA_PROFILE. Source: reports/final/claims_ledger_mentor.md.

## What if FPY drops?
Stop and investigate; protect quality and test integrity. Actual FPY and production parity are NOT_VERIFIED. Source: reports/run4/shadow_mode_protocol.md.

## What is the payback?
FIN-B B2 -> P0, 10 cells, MV General gross USD 1,983/year [1,629, 2,361], payback 2.13 years; ToU USD 886/year [435, 1,321], payback 4.76 years; n=70 facility-months, factory-clustered 95% CI on benefit, payback CI not reported, DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED DS07 and ASSUMED costs. Known CAPEX USD 4,220 only; OPEX, installation, integration and requalification MISSING. Source `runs/r7_d022_n100/summary.md`.

## How sensitive is payback?
Adding USD 2,000 CAPEX and USD 500/year support gives 4.20 years for 10 cells, General, n=10 factory clusters, DERIVED / ASSUMED, CI not reported; source `reports/run4/roi_conditions.md`.

## What happened in s62?
In the separate recheck, padded DC demand was 21.04 kW against a 20 kW DC limit; conserving 15-min gives 19.23 kW and 1-min gives 27.28 kW, n=2 instances, DERIVED from SIM_DATA_PROFILE. Source: reports/run4/d022_resolution.md.

## Why does 1-min versus 15-min scoring matter?
At 1 min B2 -> P0 is -0.047 kWh/instance [-0.205, 0.089] and 1.835 kW [1.204, 2.446], paired 95% CI, n=100, DERIVED from SIM_DATA_PROFILE; energy benefit is not established. Source: `runs/r7_d022_n100/summary.md`. B1 -> P0: 2.883 kWh/instance [2.776, 2.989] and 4.144 kW [3.451, 4.835]; B2 -> P0: 0.212 kWh/instance [0.167, 0.255] and 3.473 kW [2.806, 4.128]; paired 95% CI, n=100, SIM_DATA_PROFILE. P0 tardiness is +0.050 h [0.016, 0.090] vs B2; equal production NOT_VERIFIED. Source: `runs/r7_d022_n100/summary.md`.

## Does the hardware already recover energy?
Yes; the additional hypothesis concerns coordination and direct reuse of residual energy. Site compatibility NOT_VERIFIED. Source: reports/final/claims_ledger_mentor.md.

## Why use B1?
B1 represents regenerative return to AC; the primary KPI is incremental grid energy at M0 versus B1, SIM_DATA_PROFILE. Source: reports/final/claims_ledger_mentor.md.

## Can recipes or active tests change?
No; eligible starts may move within approved windows. Site deployment is NOT_VERIFIED. Source: reports/run4/shadow_mode_protocol.md.

## Are modeled limits sufficient for safety?
No; independent protection and equipment qualification are necessary. Hardware protection is NOT_VERIFIED. Source: reports/run4/d022_resolution.md.

## What is the reference cell?
Battery cycling supplies measured proxy profiles; scaling and timing are assumed, SIM_DATA_PROFILE. Semiconductor applicability is NOT_VERIFIED. Source: reports/final/claims_ledger_mentor.md.

## Are production outcomes matched?
No: P0 minus B2 tardiness is +0.050 h/instance [0.016, 0.090], n=100, paired 95% CI, SIM_DATA_PROFILE; site FPY NOT_VERIFIED. Source `runs/r7_d022_n100/summary.md`.

## What if source and sink do not overlap?
Direct reuse may be small or absent; measure residual source and flexibility at the intended site, NOT_VERIFIED. Source: reports/final/qa_backup_run4.md.

## What does the oracle represent?
A simulated perfect-information reference, not achieved AI benefit, SIM_DATA_PROFILE. Source: reports/final/claims_ledger_mentor.md.

## What is the next site step?
Read-only shadow mode at one compatible cell with synchronized metering and production records; site evidence is NOT_VERIFIED. Actual FPY and realized savings require subsequent validation. Source: reports/run4/shadow_mode_protocol.md.

## Are facility estimates actual bills?
No; B2 -> P0, 10 cells: General 8.463 kW [6.890, 10.143], ToU 3.328 kW [1.483, 5.107], factory-clustered 95% CI, n=70 facility-months, DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED DS07; source `runs/r7_d022_n100/summary.md`.

## What happened to the B2 electrical violations?
D022 P0 has 0/100 recorded 15-min violations; B2 has 7 steps in 5/100 instances; 1-min AFE short affects P0 22/100 and B2 49/100; CI not reported, SIM_DATA_PROFILE / DERIVED, source `runs/r7_d022_n100/summary.md`. P0 starts: 99 milp_e1 and 1 fifo_screened_ok, no unscreened fallback. Independent protection remains mandatory.

## Can we claim water or fab-wide savings?
No; water requires metering and this reference cell cannot support fab-wide extrapolation, NOT_VERIFIED. Source: reports/final/qa_backup_run4.md.

Superseded (padded binning): archived B2 -> P0 was 0.160 kWh/instance and 3.66 kW; 10-cell General / ToU billed MD was 15.12 / 12.26 kW; n=100 cell instances / 70 facility-months, SIM_DATA_PROFILE + unsynchronised MEASURED, CI and details: `runs/r7_d022_n100/summary.md`. The correction also changes the P0 planning margin.
