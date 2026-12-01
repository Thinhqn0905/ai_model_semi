# D022 - Resolution sensitivity and conserved trace energy

Boundary for all results below: DERIVED from SIM_DATA_PROFILE (DS05 traces, assumed scaling and timing); simulated M0 ledger, not a site measurement. Source: `runs/r7_d022/rescored.csv` and `runs/r7_d022/summary.csv`. The main campaign is `run4_v2_e1_peak_b`, n=50, seeds 50-99; seeds 0-49 have no archived schedules. All methods use the same instances and electrical parameters (20 kW AFE, 32 kW bus, 10 kW planned step), with archived schedules unchanged. Comparisons do not establish matched tardiness or throughput anew; those remain an archived-schedule limitation.

The old final partial 15-minute bin averaged its existing samples and implicitly repeated that average to fill the slot. The fix divides the sum by the full bin width, equivalent to zero-padding; rendered input and recovered trace energies are conserved. The local old function is used only for historical rescoring.

Regression: `python -m pytest -q tests/test_bench_v2_bin.py tests/test_v2_campaign.py tests/test_ledger.py tests/test_milp.py tests/test_screen_v2.py` -> 46 passed; `runs/r7_d022/pytest.log`, TEST (synthetic and DS05-profile CPU). No expected-change failures. `python scripts/verify_resolution.py runs/r7_d022/rescored.csv` -> max absolute archived padded net difference 7.11e-15 kWh across both campaigns, `runs/r7_d022/rescore.log`, DERIVED from SIM_DATA_PROFILE.

## Main campaign results

Method values are means per instance. Short = number of instances / steps with unmet AFE demand; DC step is the maximum absolute adjacent realised residual-DC change. AFE short and DC step are DC-topology metrics; B1 and B1p-OPT do not use the shared central AFE.

| Setting | Method | Net kWh | Peak kW | Self-use kWh | AFE short instances / steps | Max DC step kW |
|---|---|---:|---:|---:|---:|---:|
| 15min_padded | B1 | 11.091 | 15.170 | 0.000 | N/A | N/A |
| 15min_padded | B2 | 8.112 | 14.132 | 13.669 | 6 / 10 | 20.21 |
| 15min_padded | B1p-OPT | 9.019 | 14.142 | 13.669 | N/A | N/A |
| 15min_padded | P0 | 8.007 | 10.764 | 13.669 | 1 / 1 | 16.26 |
| 15min_padded | ORACLE | 7.928 | 9.030 | 13.669 | 0 / 0 | 9.87 |
| 15min_conserving | B1 | 7.761 | 13.951 | 0.000 | N/A | N/A |
| 15min_conserving | B2 | 5.056 | 13.172 | 13.298 | 4 / 6 | 20.34 |
| 15min_conserving | B1p-OPT | 5.822 | 12.904 | 13.298 | N/A | N/A |
| 15min_conserving | P0 | 4.890 | 9.806 | 13.298 | 0 / 0 | 17.45 |
| 15min_conserving | ORACLE | 4.826 | 8.324 | 13.298 | 0 / 0 | 11.45 |
| 1min | B1 | 7.761 | 21.349 | 0.000 | N/A | N/A |
| 1min | B2 | 5.148 | 17.936 | 0.413 | 23 / 238 | 54.50 |
| 1min | B1p-OPT | 6.607 | 19.559 | 0.413 | N/A | N/A |
| 1min | P0 | 5.320 | 16.140 | 0.413 | 12 / 87 | 41.14 |
| 1min | ORACLE | 5.245 | 15.263 | 0.413 | 6 / 42 | 41.14 |

Paired differences are baseline minus comparator, with percentile 95% paired bootstrap CI (10,000 resamples, seed 0); positive means comparator is lower. Units are kWh/instance for net and kW for peak.

| Setting | Comparison | Net mean [95% CI] | Peak mean [95% CI] |
|---|---|---:|---:|
| 15min_padded | B1 -> P0 | 3.084 [2.918, 3.255] | 4.405 [3.286, 5.547] |
| 15min_padded | B2 -> P0 | 0.105 [-0.039, 0.220] | 3.368 [2.349, 4.414] |
| 15min_padded | B1p-OPT -> P0 | 1.012 [0.933, 1.091] | 3.378 [2.170, 4.639] |
| 15min_padded | B1p-OPT -> ORACLE | 1.091 [1.011, 1.169] | 5.112 [4.091, 6.215] |
| 15min_conserving | B1 -> P0 | 2.872 [2.710, 3.037] | 4.145 [3.141, 5.160] |
| 15min_conserving | B2 -> P0 | 0.166 [0.089, 0.228] | 3.366 [2.422, 4.332] |
| 15min_conserving | B1p-OPT -> P0 | 0.932 [0.856, 1.008] | 3.098 [2.012, 4.226] |
| 15min_conserving | B1p-OPT -> ORACLE | 0.996 [0.920, 1.071] | 4.580 [3.540, 5.682] |
| 1min | B1 -> P0 | 2.441 [2.257, 2.634] | 5.209 [3.697, 6.819] |
| 1min | B2 -> P0 | -0.173 [-0.492, 0.076] | 1.796 [0.889, 2.655] |
| 1min | B1p-OPT -> P0 | 1.287 [1.152, 1.424] | 3.419 [1.910, 4.975] |
| 1min | B1p-OPT -> ORACLE | 1.362 [1.259, 1.467] | 4.296 [2.863, 5.821] |

## Safe re-check and s62

`run4_v2_safe_chk_final` contains P0 only, n=2; it is a separate re-check, not a 50-instance comparison. Source and boundary as above.

| Setting | Mean net kWh | AFE short instances / steps | Max DC step kW | s62 P0 max DC demand kW |
|---|---:|---:|---:|---:|
| 15min_padded | 12.090 | 1 / 1 | 13.49 | 21.04 |
| 15min_conserving | 8.567 | 0 / 0 | 10.79 | 19.23 |
| 1min | 8.470 | 1 / 15 | 17.39 | 27.28 |

## Replacement wording and limits

- Replace the archived padded B2 -> P0 headline with: "For the same 50 archived schedules, energy-conserving 15-minute scoring gives 0.166 kWh/instance lower net energy for P0 than B2 (95% paired CI 0.089 to 0.228); at 1 minute the difference is -0.173 kWh (CI -0.492 to 0.076), which includes zero." Both are DERIVED from SIM_DATA_PROFILE, and the resolution sensitivity prevents a robust energy-benefit claim.
- Replace padded absolute net-energy headlines with the conserving table above; B1 -> P0 is 2.872 kWh/instance (CI 2.710 to 3.037) at 15 minutes, versus 2.441 (CI 2.257 to 2.634) at 1 minute. The in-rack comparison is also resolution-sensitive.
- Do not claim the 20 kW AFE constraint is satisfied in realised operation: P0 has 0/50 short instances at conserving 15-minute resolution but 12/50 at 1 minute; s62 demand reaches 27.28 kW at 1 minute. The archived 15-minute padded s62 value is 21.04 kW DC. Likewise the 10 kW cap is a planning constraint: realised P0 reaches 17.45 kW per 15-minute step in the conserving re-score. All values DERIVED from SIM_DATA_PROFILE.
- Schedules were planned using padded profiles and are not re-optimised. Averaging within a 15-minute slot can create artificial self-use and netting across stations and hide short AFE peaks. One-minute data are still averaged over one minute, not instantaneous measurements. When the AFE is short, unmet demand reduces recorded grid energy; net kWh alone cannot establish a feasible or equivalent-service saving. No board, factory, or production validation follows from this sensitivity check.
