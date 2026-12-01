# Mentor presentation storyline
Boundaries: SIM_DATA_PROFILE uses DS05 battery-cycle shapes with assumed scaling and timing; MEASURED facility backgrounds are unsynchronised. Site applicability and outcomes are NOT_VERIFIED. Intervals are paired 95% CIs unless specified. Sources accompany each result.

## Main: ReGenATE coordinates existing regeneration
- Regenerative equipment already recovers energy; timing mismatch can leave residual energy available for reuse.
- Coordinate eligible starts around production needs; site compatibility is NOT_VERIFIED.
Visual: dashboard P01.
Speaker note: The reference is a battery-cycling cell; semiconductor applicability needs measurement. Source: reports/final/claims_ledger_mentor.md.

## Main: Problem and solution
- Match returning and consuming stations by shifting only eligible starts within approved windows.
- Engineers approve plans; recipes and active tests remain unchanged. Site deployment NOT_VERIFIED.
Visual: dashboard P04.
Speaker note: The deterministic optimizer proposes schedules; independent protection remains in control. Source: reports/run4/shadow_mode_protocol.md.

## Main: Safety and production first
- D022 P0 has 0/100 recorded 15-min violations; B2 has 7 steps in 5/100 instances; 1-min AFE short affects P0 22/100 and B2 49/100; CI not reported, SIM_DATA_PROFILE / DERIVED, source `runs/r7_d022_n100/summary.md`. P0 starts: 99 milp_e1 and 1 fifo_screened_ok, no unscreened fallback. Independent protection remains mandatory.
- In the separate s62 recheck, padded DC demand was 21.04 kW vs 20 kW DC limit; conserving scoring gives 19.23 kW and 1-min scoring 27.28 kW, n=2 instances, DERIVED from SIM_DATA_PROFILE. Source: reports/run4/d022_resolution.md.
- Engineer approval and independent hardware protection are mandatory; actual protection and FPY are NOT_VERIFIED.
Visual: dashboard P06.
Speaker note: AC import is a different quantity from DC demand. Never treat the model as a protection device.

## Main: What is measured / simulated / to be validated
- MEASURED: held-out DS05 battery cycles and DS07 facility loads; facility loads are unsynchronised with simulated cells. Source: reports/run4/ai_eta.md; reports/run4/facility_billing.md.
- SIM_DATA_PROFILE: schedules and energy use battery-cycle shapes with assumed scaling and timing. Source: reports/run4/d022_resolution.md.
- TO_BE_VALIDATED / NOT_VERIFIED: synchronized site energy, production parity, equipment protection and complete ROI. Source: reports/run4/shadow_mode_protocol.md.
Visual: dashboard P01, arranged in three columns.
Speaker note: Measured proxy data do not establish site performance.

## Main: Where the value comes from
- Hardware: existing regeneration; shared DC: potential direct transfer; these are distinct physical contributions.
- Scheduling changes eligible overlap; AI supplies advisory ETA. Contributions overlap and must not be added. Boundary: SIM_DATA_PROFILE; source: reports/final/claims_ledger_mentor.md.
- Primary KPI: incremental grid energy at M0 versus regenerative AC baseline B1; attribution and matched production remain NOT_VERIFIED. Source: reports/run4/production_parity.md.
Visual: dashboard P03.
Speaker note: The combined comparison is not a software-only or AI effect.

## Main: Cell energy and peak depend on resolution
- B1 -> P0: 2.883 kWh/instance [2.776, 2.989] and 4.144 kW [3.451, 4.835]; B2 -> P0: 0.212 kWh/instance [0.167, 0.255] and 3.473 kW [2.806, 4.128]; paired 95% CI, n=100, SIM_DATA_PROFILE. P0 tardiness is +0.050 h [0.016, 0.090] vs B2; equal production NOT_VERIFIED. Source: `runs/r7_d022_n100/summary.md`. At 1 min B2 -> P0 is -0.047 kWh/instance [-0.205, 0.089] and 1.835 kW [1.204, 2.446], paired 95% CI, n=100, DERIVED from SIM_DATA_PROFILE; energy benefit is not established. Source: `runs/r7_d022_n100/summary.md`.
- Unmet AFE demand can lower recorded energy; equivalent service and site savings are NOT_VERIFIED.
Visual: dashboard P03.
Speaker note: Corrected binning and the D021 planning margin both changed.

## Main: Scheduling increment and production
- At 1 min B2 -> P0 is -0.047 kWh/instance [-0.205, 0.089] and 1.835 kW [1.204, 2.446], paired 95% CI, n=100, DERIVED from SIM_DATA_PROFILE; energy benefit is not established. Source: `runs/r7_d022_n100/summary.md`.
- P0 minus B2 tardiness +0.050 h/instance [0.016, 0.090], paired 95% CI, n=100, SIM_DATA_PROFILE; source `runs/r7_d022_n100/summary.md`.
Visual: dashboard P03.
Speaker note: Shared-DC incremental energy benefit is not established; production parity requires validation.

## Main: AI: honest contribution
- T1 AI18 ETA MAE: 290.7 -> 116.5 min versus previous cycle, n=2,210 cycles; T2 RF: 154.4 -> 62.0 min, n=24,141 samples; MEASURED held-out DS05 battery proxy, CI NOT_VERIFIED. Source: reports/run4/ai_eta.md.
- No downstream AI energy gain demonstrated; AI is advisory, while deterministic P0 schedules. Source: reports/final/claims_ledger_mentor.md.
Visual: dashboard P05.
Speaker note: Improved prediction does not establish energy or production benefit.

## Main: Facility demand is a counterfactual
- B2 -> P0, 10 cells: General 8.463 kW [6.890, 10.143], ToU 3.328 kW [1.483, 5.107], factory-clustered 95% CI, n=70 facility-months, DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED DS07; source `runs/r7_d022_n100/summary.md`.
- These are tariff scenarios, not site bills; actual tariff and synchronized performance NOT_VERIFIED.
Visual: dashboard P07.
Speaker note: The simulated cells and facility backgrounds were not recorded together.

## Main: ROI is conditional
- FIN-B B2 -> P0, 10 cells, MV General gross USD 1,983/year [1,629, 2,361], payback 2.13 years; ToU USD 886/year [435, 1,321], payback 4.76 years; n=70 facility-months, factory-clustered 95% CI on benefit, payback CI not reported, DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED DS07 and ASSUMED costs. Known CAPEX USD 4,220 only; OPEX, installation, integration and requalification MISSING. Source `runs/r7_d022_n100/summary.md`.
- With USD 2,000 extra CAPEX and USD 500/year support, General payback is 4.20 years for 10 cells, n=10 factory clusters, DERIVED / ASSUMED, CI not reported; source `reports/run4/roi_conditions.md`.
- Installation, integration, requalification, support and any additional hardware costs are missing; site ROI NOT_VERIFIED.
Visual: dashboard P07.
Speaker note: Sensitivity is illustrative, not a complete investment case.

## Main: Next proof: read-only shadow mode
- At one compatible cell, collect synchronized station and facility power, production events and approved windows; site data NOT_VERIFIED.
- Evaluate incremental M0 energy, demand, production parity and full ROI; shadow recommendations do not establish actual FPY or realized savings.
- Controlled deployment requires separate approval, independent protection and production validation. Source: reports/run4/shadow_mode_protocol.md.
Visual: dashboard P08.
Speaker note: The shadow system logs recommendations and never controls equipment.

## Backup: Timing and AFE sensitivity
- D022 P0 has 0/100 recorded 15-min violations; B2 has 7 steps in 5/100 instances; 1-min AFE short affects P0 22/100 and B2 49/100; CI not reported, SIM_DATA_PROFILE / DERIVED, source `runs/r7_d022_n100/summary.md`. P0 starts: 99 milp_e1 and 1 fifo_screened_ok, no unscreened fallback. Independent protection remains mandatory.
- Averaging hides peaks; unmet demand affects net energy, so equivalent-service savings are NOT_VERIFIED.
Visual: dashboard P06.
Speaker note: Even minute-level data do not represent instantaneous peaks.

## Backup: Planning versus realized limits
- P0 realized DC step reaches 17.45 kW against 10 kW planning cap, n=50, conserving 15-min, DERIVED from SIM_DATA_PROFILE. Source: reports/run4/d022_resolution.md.
- Archived s53 used an unscreened fallback; separate recheck used screened fallback, n=100 archived instances, SIM_DATA_PROFILE. Source: reports/run4/lead_verification_2026-11-30.md.
Visual: dashboard P06.
Speaker note: Independent protection is required regardless of scheduler screening.

## Backup: Production comparison
- All jobs completed in the archived simulation, but P0 tardiness and makespan increased versus B2; n=100 per method, SIM_DATA_PROFILE. Source: reports/run4/production_parity.md.
- FPY, test integrity and site delivery are TO_BE_VALIDATED.
Visual: dashboard P04.
Speaker note: Matching instances alone does not establish equal production outcomes.

## Backup: Evaluation and acceptance
- Compare matched instances, profiles, bus limits and tardiness; report paired mean and CI for energy, peak, matching, production and excursions.
- Assess P minus P0 and Oracle minus P; perfect information is a diagnostic, not a deployable result. Site validation NOT_VERIFIED. Source: reports/final/claims_ledger_mentor.md.
Visual: dashboard P08.
Speaker note: Agree acceptance margins with site owners before collection.

Superseded (padded binning): archived B2 -> P0 was 0.160 kWh/instance and 3.66 kW; 10-cell General / ToU billed MD was 15.12 / 12.26 kW; n=100 cell instances / 70 facility-months, SIM_DATA_PROFILE + unsynchronised MEASURED, CI and details: `runs/r7_d022_n100/summary.md`. The correction also changes the P0 planning margin.
