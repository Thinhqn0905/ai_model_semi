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
- Archived P0 scoring: 99/100 instances without recorded violations, SIM_DATA_PROFILE; this is not safety validation. Source: reports/run4/production_parity.md.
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
- Archived padded B1 -> P0: 3.077 [2.970, 3.185] kWh/instance and 4.545 [3.742, 5.317] kW peak, n=100, SIM_DATA_PROFILE; unequal tardiness. Source: reports/final/claims_ledger_mentor.md.
- Conserving 15-min B1 -> P0: 2.872 [2.710, 3.037] kWh/instance and 4.145 [3.141, 5.160] kW; 1-min: 2.441 [2.257, 2.634] kWh/instance and 5.209 [3.697, 6.819] kW, n=50, DERIVED from SIM_DATA_PROFILE. Source: reports/run4/d022_resolution.md.
- Unmet AFE demand can lower recorded energy; equivalent service and site savings are NOT_VERIFIED.
Visual: dashboard P03.
Speaker note: Rescoring retains archived schedules and does not re-optimize them.

## Main: Scheduling increment and production
- Archived padded B2 -> P0: 0.160 [0.081, 0.227] kWh/instance and 3.663 [2.934, 4.374] kW, n=100, SIM_DATA_PROFILE; unequal tardiness. Source: reports/final/claims_ledger_mentor.md.
- Conserving 15-min B2 -> P0: 0.166 [0.089, 0.228] kWh/instance and 3.366 [2.422, 4.332] kW; 1-min: -0.173 [-0.492, 0.076] kWh/instance and 1.796 [0.889, 2.655] kW, n=50, DERIVED from SIM_DATA_PROFILE. Source: reports/run4/d022_resolution.md.
- P0 minus B2 tardiness +0.041 [0.013, 0.076] h/instance and makespan +0.345 [0.265, 0.425] h/instance, n=100, SIM_DATA_PROFILE. Source: reports/run4/production_parity.md.
Visual: dashboard P03.
Speaker note: Shared-DC incremental energy benefit is not established; production parity requires validation.

## Main: AI: honest contribution
- T1 AI18 ETA MAE: 290.7 -> 116.5 min versus previous cycle, n=2,210 cycles; T2 RF: 154.4 -> 62.0 min, n=24,141 samples; MEASURED held-out DS05 battery proxy, CI NOT_VERIFIED. Source: reports/run4/ai_eta.md.
- No downstream AI energy gain demonstrated; AI is advisory, while deterministic P0 schedules. Source: reports/final/claims_ledger_mentor.md.
Visual: dashboard P05.
Speaker note: Improved prediction does not establish energy or production benefit.

## Main: Facility demand is a counterfactual
- B2 -> P0-E1-Peak, 10 cells: General 15.12 [11.48, 18.12] kW and ToU 12.26 [9.14, 15.02] kW billed demand reduction, n=70 facility-months, factory-clustered 95% CI; DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED DS07 (subject to D022 correction). Source: reports/run4/facility_billing.md.
- These are tariff scenarios, not site bills; actual tariff and synchronized performance NOT_VERIFIED.
Visual: dashboard P07.
Speaker note: The simulated cells and facility backgrounds were not recorded together.

## Main: ROI is conditional
- Known CAPEX estimate USD 4,220; General tariff payback about 1.2 years for 10 cells, n=70 facility-months, DERIVED from SIM_DATA_PROFILE plus unsynchronised MEASURED and ASSUMED costs (subject to D022 correction). Source: reports/run4/roi_conditions.md.
- With USD 2,000 extra CAPEX and USD 500/year support, payback is 2.09 years under the same 10-cell General scenario; DERIVED and ASSUMED, n=10 factory clusters (subject to D022 correction). Source: reports/run4/roi_conditions.md.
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
- P0 AFE short instances: 0/50 at conserving 15-min versus 12/50 at 1-min; DERIVED from SIM_DATA_PROFILE. Source: reports/run4/d022_resolution.md.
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
