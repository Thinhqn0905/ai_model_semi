# Mentor and judge Q&A

## Is this proven at a factory?
No site validation is available; site outcomes are NOT_VERIFIED. Source: reports/run4/shadow_mode_protocol.md.

## Why AI if it gives no energy gain?
ETA supports engineer visibility; deterministic scheduling remains the operational proposal. Downstream AI energy benefit is not demonstrated, SIM_DATA_PROFILE. Source: reports/final/claims_ledger_mentor.md.

## What if FPY drops?
Stop and investigate; protect quality and test integrity. Actual FPY and production parity are NOT_VERIFIED. Source: reports/run4/shadow_mode_protocol.md.

## What is the payback?
About 1.2 years for 10 cells with USD 4,220 known CAPEX, n=70 facility-months, DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED and ASSUMED costs (subject to D022 correction). Installation, integration, requalification, support and extra hardware costs are missing. Source: reports/run4/roi_conditions.md.

## How sensitive is payback?
Adding USD 2,000 CAPEX and USD 500/year support gives 2.09 years in the 10-cell General scenario, n=10 factory clusters, DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED and ASSUMED costs (subject to D022 correction). Source: reports/run4/roi_conditions.md.

## What happened in s62?
In the separate recheck, padded DC demand was 21.04 kW against a 20 kW DC limit; conserving 15-min gives 19.23 kW and 1-min gives 27.28 kW, n=2 instances, DERIVED from SIM_DATA_PROFILE. Source: reports/run4/d022_resolution.md.

## Why does 1-min versus 15-min scoring matter?
B2 minus P0 is 0.166 [0.089, 0.228] kWh/instance conserving 15-min versus -0.173 [-0.492, 0.076] at 1-min, n=50, paired 95% CI, DERIVED from SIM_DATA_PROFILE. Averaging and AFE shortfalls affect results; energy benefit is not established. Source: reports/run4/d022_resolution.md.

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
No: P0 minus B2 tardiness is +0.041 [0.013, 0.076] h/instance and makespan +0.345 [0.265, 0.425] h/instance, n=100, paired 95% CI, SIM_DATA_PROFILE. Site FPY is NOT_VERIFIED. Source: reports/run4/production_parity.md.

## What if source and sink do not overlap?
Direct reuse may be small or absent; measure residual source and flexibility at the intended site, NOT_VERIFIED. Source: reports/final/qa_backup_run4.md.

## What does the oracle represent?
A simulated perfect-information reference, not achieved AI benefit, SIM_DATA_PROFILE. Source: reports/final/claims_ledger_mentor.md.

## What is the next site step?
Read-only shadow mode at one compatible cell with synchronized metering and production records; site evidence is NOT_VERIFIED. Actual FPY and realized savings require subsequent validation. Source: reports/run4/shadow_mode_protocol.md.

## Are facility estimates actual bills?
No; 10-cell B2 -> P0-E1-Peak counterfactual billed demand is 15.12 [11.48, 18.12] kW General and 12.26 [9.14, 15.02] kW ToU, n=70 facility-months, factory-clustered 95% CI, DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED (subject to D022 correction). Source: reports/run4/facility_billing.md.

## What happened to the B2 electrical violations?
The archived model recorded 13 violation steps in 9 of 100 instances, DERIVED from SIM_DATA_PROFILE. Source: reports/run4/lead_verification_2026-11-30.md.

## Can we claim water or fab-wide savings?
No; water requires metering and this reference cell cannot support fab-wide extrapolation, NOT_VERIFIED. Source: reports/final/qa_backup_run4.md.
