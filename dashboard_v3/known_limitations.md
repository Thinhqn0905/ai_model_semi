# Known limitations — ReGenATE Dashboard V3

Simulation acceptance only. Nothing here is site acceptance, protection qualification, or a site saving.

## 1. Scope and connection
- **Offline simulation / replay only.** There is no connection to a factory, PLC, MES or ATE. "Approve" writes a simulated row to `runtime/audit_log.csv` and sends no command.
- **The reference cell is ASSUMED.** It is a Chroma 17020-type battery cycling cell modelled as 8 stations × 25 modules × 0.24 kW = 48 kW/cell, with AFE 20 kW, bus 32 kW and step 10 kW. These are benchmark values, not vendor ratings.
- **Semiconductor applicability is not verified.** It is pending mentor confirmation (D007/D008).

## 2. Missing data and fields (shown as N/A, never as 0)
- **M1 bus voltage and current.** There is no time series. The bus twin returns only V min/max, I peak and violation events, so the twin outputs are labelled modelled (ASSUMED parameters).
- **Station current, M3 auxiliary/thermal loads (zero in DS06), M4 MES/ATE events.** These are unavailable.
- **Telemetry granularity.** It is per module (one DS05 module V and ambient T per job), not per station.
- **Run 4 time series and schedules.** Run 4 archived no `timeseries.parquet`. Per-slot ledgers are re-rendered from archived schedules plus packaged DS05. This reproduces `results.csv` exactly (test `G-LED-1`).
- **Frozen jobs and earlier accepted plans.** The rolling replan log was not archived, so jobs frozen per replan are not shown. The "prior accepted plan" is known only by its type (`milp_e1`, `fifo_screened_ok`).
- **DS05 provenance.** The DS05 processed subset was rebuilt locally from DS5.zip and is not hash-bound to the Colab copy. It reproduces the archived B1/B2/P0 rows for the replayed workloads.
- **Facility data.** Facility 1-min import/export and full facility bills were not archived. P07 shows a partial bill (cell energy plus billed MD) and an ILLUSTRATIVE overlay. The campaign's sampling pool and seed are not packaged.
- **Tariffs.** VN (actual and trial, `TRIAL_NOT_PAYABLE`) and SG tariffs exist only in the registry. There are no billing results for them, so they are shown as unavailable.

## 3. AI
- **T1 AI18** runs real inference from the packaged `cycle_models.joblib`. It reproduces MAE 116.46 min (previous cycle 290.68) on 2,210 held-out DS05 cycles.
- **T2 RF** is SAVED_PREDICTION_REPLAY only. `eta_models.joblib` (129.6 MB) is missing, so real-time RF inference is BLOCKED.
- **ETA metric file boundary.** The ETA metric files carry `boundary=NOT_VERIFIED_INPUT_DATA`, and the KPI cards show that label.
- **AI is advisory only.** AI scheduling, monitoring and AI-BILL are NO-GO (D017/D020). Skill 0.60 means a reduction in MAE compared with the previous cycle, not accuracy.

## 4. Electrical safety and the wording of results
- **Violations are counted in steps.** In `results.csv`, `violations` counts violating STEPS. B2 has **13 steps in 9/100 instances**. Earlier slides and reports say "13/100", which is wrong as an instance count.
- **s62.** M0 peak 20.62 kW is the **AC** import with the AFE saturated at 20 kW DC (20/0.97). The actual violation is DC-side AFE demand of 21.04 kW against the 20 kW limit, with 0.259 kWh unmet. The dashboard compares on the DC side.
- **s53.** In `run4_v2_safe_p0` (n=100) s53 has `initial_plan=fifo_unscreened`. Only the 2-instance re-run `run4_v2_safe_chk_final` records `fifo_screened_ok`. "Zero unscreened fallbacks" (D021) rests on that re-run.
- **Step limit.** The 10 kW/slot step limit is enforced on recipe (planning) profiles in the MILP. On realised traces s50 P0 reaches 13.1 kW/slot. The dashboard shows this as advisory, and the campaign does not score it.
- **Bus twin.** It uses ASSUMED parameters and screens ±2 s windows around slot boundaries. It is not protection. For s62 the twin bus collapses (V→0), so its current is not meaningful.
- **Live solve.** A live solve whose plan differs from the archive is screened with `core.screening.screen_plan`. A timed-out live solve cannot kill its worker thread; its result is discarded and never released.

## 5. Resolution sensitivity (DERIVED, `data/derived/resolution_check.csv`, `scripts/resolution_check.py`)
The archived schedules were re-scored with the same backend ledger and E1 parameters, at 1 min (native DS05) instead of the campaign's 15-min grid (n = 50 workloads, seeds 50–99). Archived KPIs are unchanged; this is a scoring sensitivity only.

| Quantity | 15 min | 1 min |
|---|---|---|
| B1 → P0 net kWh/instance | 3.084 | 2.441 |
| B2 → P0 net kWh/instance | +0.105 [−0.039, 0.220], 42/50 | −0.173 [−0.492, 0.076], 30/50 |
| In-station self-use kWh/instance | 13.67 | 0.41 |
| Instances with AFE shortfall: P0 / B2 / ORACLE | 1 / 6 / 0 | 12 / 23 / 6 |
| P0 mean peak import kW | 10.76 | 16.14 |

Reading (inference):
- **AFE compliance holds only on the 15-min grid.** 15-min averaging hides intra-slot peaks, so "99/100 violation-free" is not supported at 1 min. Independent hardware protection is required.
- **The 15-min "in-rack reuse" is mostly an averaging artefact.** Charge and discharge minutes are mixed in one bin. This inflates B1 → B1p-OPT (2.08 kWh) and the shared-DC reuse figures.
- **The software increment B2 → P0 is not significant.** At n = 50 its CI includes 0 even at 15 min.
- **The 1-min comparison is not a clean like-for-like.** B2's unmet AFE demand (19.3 kWh in total) is not imported energy, which lowers its import figure.
- **Billed MD is not affected.** A 30-min MD is the mean of two aligned 15-min bins, so billed MD is unaffected by this averaging.

## 6. Energy and production comparisons
- **Most of B1 → P0 = 3.077 kWh is topology plus scheduling, not software.** B1 → B1p-OPT is 2.078 kWh (in-rack, a vendor capability), B1p-OPT → B2 is 0.839 kWh, and B2 → P0 is 0.160 [0.080, 0.229] kWh.
- **Tardiness.** Rolling P0 has mean tardiness 0.18 h against 0.14 h for one-shot methods, which know the true durations. On 91/100 instances P0 and B2 have equal tardiness, and on that subset B2 → P0 = 0.158 kWh.
- **Default demo workload s50.** On s50, P0's peak is 4.27 kW higher than B2's (15.10 vs 10.83 kW). Across n = 100, P0's mean peak is lower. The page shows this; it is not hidden.

## 7. Facility and economics
- **Counterfactual billing.** Simulated DS06 cells are added to measured Korean DS07 factory loads (Asia/Seoul clock, unsynchronised) under Malaysian TNB tariffs. These are counterfactuals, not site bills. Holidays are treated as weekdays (NOT_VERIFIED).
- **FIN-B benefit.** It is the gross modelled benefit, and about 98 % of it comes from the demand charge.
  - Known CAPEX is USD 4,220 (ESTIMATE), held constant for 1–10 cells.
  - Installation, requalification and support OPEX are MISSING, so every payback is OPTIMISTIC.
  - A support OPEX of USD 1,358/yr (deck retrofit figure, if it applied) would make 1 cell never pay back.
- **FX.** Campaign FX is 0.21 / 0.24 USD per MYR (ASSUMED). The deck uses 1 USD = 4.06 MYR (0.246). P07 offers a custom FX as a DERIVED conversion of `annual_gross_local`.
- **Annualisation and ranges.** Annualisation is 7 DS07 months × 12/7. Ranges are scaled from factory-clustered CIs.

## 8. Engineering notes
- **No hot reload.** Streamlit does not hot-reload `views/*` modules imported by `app.py`; restart the server after editing them.
- **Benign browser console noise.** Deep URLs produce 404s on `<page>/_stcore/health` and on static resources. These come from Streamlit, and the E2E suite filters and documents them.
- **Default URL.** The default page is served at `/`, not `/p01_control`.
- **IDE warnings.** The IDE flags `regenate.*` imports as missing. This is a false positive: `core/paths.py` adds `src/` to `sys.path` at runtime.

## D022 supersession (SIM_DATA_PROFILE / DERIVED)
D022 n=100 supersedes the archived Run 4 padded-binning results. The rerun changes both binning and the D021 P0 planning margin. At 1 min B2 ? P0 energy is not established (CI includes zero), while peak reduction is robust. Planning limits are not realised protection. Multi-cell ToU cells are scheduled independently, not against the facility meter; benefits need not scale linearly. See data/runs/d022_n100/summary.md. Earlier numerical sections above describe archived Run 4.
