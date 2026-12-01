# D022 n=100 re-run summary

Source: Colab, MyDrive/semiexpo/ai_runs/d022_rerun/ (copy of summary.md written there by the same cell), code commit 6cb760b (branch mentor_final).
Configuration (D021 release): seeds 0-99, n_jobs 10, 8 stations, split test, flex 0.25, time_limit 20 s, peak stage, E1 limits AFE 20 / bus 32 /
step 10 kW, P0 planning margin AFE 18 kW, methods B1 B2 B1p-OPT ORACLE P0; energy-conserving `_bin` (D022). Facility: 10 DS07 factories x
7 months (2019-03..09), 30-min MD, General = whole month, ToU = Mon-Fri 14-22 h, methods labelled B2 and P0@v2_e1_peak for fin_facility.
NOTE: this re-run changes two things at once versus the archived Run 4 numbers: corrected binning AND the D021 planning margin for P0
(the archived facility campaigns used Run 3 v2_e1_peak schedules without margin). Attribute differences to both.
Boundary: SIM_DATA_PROFILE (DS05 measured shapes, assumed scaling/timing); facility = SIM cell + MEASURED DS07 unsynchronised; DERIVED economics.

## Cell ladder, n=100, 15-min energy-conserving (SIM_DATA_PROFILE; source ai_runs/d022_rerun/v2_d022_n100/results.csv)

| Comparison | net kWh/instance [95% CI] | peak kW [95% CI] | TT h (a - b) [95% CI] |
|---|---|---|---|
| B1 -> P0 | 2.883 [2.776, 2.989] (wins 100/100) | 4.144 [3.451, 4.835] (wins 92/100) | -0.050 [-0.090, -0.016] (wins 0/100) |
| B2 -> P0 | 0.212 [0.167, 0.255] (wins 93/100) | 3.473 [2.806, 4.128] (wins 88/100) | -0.050 [-0.090, -0.016] (wins 0/100) |
| B1p-OPT -> P0 | 0.938 [0.883, 0.991] (wins 100/100) | 3.122 [2.360, 3.858] (wins 79/100) | -0.050 [-0.090, -0.016] (wins 0/100) |
| B1 -> B2 | 2.671 [2.561, 2.783] (wins 100/100) | 0.671 [0.565, 0.821] (wins 100/100) | 0.000 [0.000, 0.000] (wins 0/100) |
| B1 -> B1p-OPT | 1.946 [1.854, 2.042] (wins 100/100) | 1.022 [0.437, 1.626] (wins 71/100) | 0.000 [0.000, 0.000] (wins 0/100) |
| B1p-OPT -> ORACLE | 1.028 [0.975, 1.080] (wins 100/100) | 4.662 [4.019, 5.319] (wins 94/100) | 0.000 [0.000, 0.000] (wins 0/100) |
| P0 -> ORACLE | 0.091 [0.077, 0.104] (wins 94/100) | 1.541 [1.037, 2.066] (wins 66/100) | 0.050 [0.016, 0.090] (wins 10/100) |

TT column = TT(a) - TT(b): negative means P0 is later (P0 mean tardiness 0.189 h vs 0.140 h).

### Means per method

| method   |    net |    peak |     TT |      mk |   steps |   inst |   done |
|:---------|-------:|--------:|-------:|--------:|--------:|-------:|-------:|
| B1       | 8.2456 | 13.9611 | 0.1396 |  9.3625 |       0 |      0 |     10 |
| B1p-OPT  | 6.2999 | 12.9392 | 0.1396 | 10.125  |       0 |      0 |     10 |
| B2       | 5.5746 | 13.2904 | 0.1396 |  9.3625 |       7 |      5 |     10 |
| ORACLE   | 5.2718 |  8.2768 | 0.1396 |  9.645  |       0 |      0 |     10 |
| P0       | 5.3623 |  9.8176 | 0.1892 |  9.6925 |       0 |      0 |     10 |

steps / inst = ledger violation steps / instances with any (15-min scoring). P0 initial plans: {'milp_e1': 99, 'fifo_screened_ok': 1}
(no unscreened fallback in this run).

## 1-min re-scoring of the same schedules (DERIVED; n=100)

| Comparison | net kWh [95% CI] | peak kW [95% CI] |
|---|---|---|
| B1 -> P0 | 2.449 [2.325, 2.576] (wins 100/100) | 4.938 [3.977, 5.980] (wins 88/100) |
| B2 -> P0 | -0.047 [-0.205, 0.089] (wins 61/100) | 1.835 [1.204, 2.446] (wins 66/100) |
| B1p-OPT -> P0 | 1.288 [1.195, 1.384] (wins 99/100) | 2.934 [1.983, 3.944] (wins 70/100) |

AFE-short instances at 1 min: {'B2': 49, 'ORACLE': 17, 'P0': 22}

## Facility billed MD reduction B2 -> P0-E1-Peak (SIM cell + MEASURED DS07, unsynchronised; factory-clustered 95% CI)

| Cells | General kW | ToU kW |
|---|---|---|
| 1 | 1.170 [0.414, 1.966] (wins 39/70) n=70 | 1.923 [0.700, 3.103] (wins 34/70) n=70 |
| 3 | 2.485 [0.391, 4.530] (wins 44/70) n=70 | 3.543 [1.961, 4.824] (wins 44/70) n=70 |
| 5 | 3.976 [1.687, 6.453] (wins 49/70) n=70 | 4.938 [2.758, 6.958] (wins 51/70) n=70 |
| 10 | 8.463 [6.890, 10.143] (wins 61/70) n=70 | 3.328 [1.483, 5.107] (wins 45/70) n=70 |

## FIN-B annual modelled benefit (gross; OPEX MISSING), MV, FX 0.21; payback = 4,220 / annual (DERIVED, known CAPEX only)

| Cells | General USD/yr | payback y | ToU USD/yr | payback y |
|---|---|---|---|---|
| 1 | 271 [101, 450] | 15.57 | 477 [178, 766] | 8.84 |
| 3 | 583 [112, 1043] | 7.24 | 888 [501, 1201] | 4.75 |
| 5 | 934 [419, 1491] | 4.52 | 1244 [711, 1738] | 3.39 |
| 10 | 1983 [1629, 2361] | 2.13 | 886 [435, 1321] | 4.76 |

Superseded archived values (padded binning, no planning margin): B2->P0 0.160 kWh / 3.66 kW; 10-cell MD 15.12 / 12.26 kW;
FIN-B 10 cells 3,482 / 3,071 USD/yr, payback 1.2 / 1.4 y.

## File bindings (sha256; files in runs/r7_d022_n100/, originals on Drive ai_runs/d022_rerun/)

- results.csv 213c2cd58b4c7a32
- schedules.parquet 9cdb7dc777c09a7c
- rescore_1min.csv 4aba5c90ee5a3d21
- fin_fac_gen_fx0.21/clustered_summary.csv 621d00e31bdf9288
- fin_fac_gen_fx0.24/clustered_summary.csv 7d27f813f1359630
- fin_fac_tou_fx0.21/clustered_summary.csv f08865dbed299fd2
- fin_fac_tou_fx0.24/clustered_summary.csv b08b8d4586a025fd

## Lead note: ToU 10 cells (3.33 kW) below ToU 5 cells (4.94 kW)
Not a significant reversal: the factory-clustered CIs overlap (10 cells [1.48, 5.11], 5 cells [2.76, 6.96]). Per-factory means vary in sign
(10 cells: Cement_1 -1.66, Steel_2 -0.95 ... Metal_2 +7.65 kW). Mean MD increment B2 / P0: 5 cells 16.1 / 11.2 kW, 10 cells 28.8 / 25.5 kW.
Mechanism: the n cells are scheduled independently (no central coordination). P0's peak level minimises each cell's own all-hours peak, not
the coincident aggregate inside the ToU window (Mon-Fri 14-22 h), so the billed-demand gain does not scale with cell count.
Implication: multi-cell ToU benefit needs coordination of cells against the facility meter (not built). Do not extrapolate per-cell MD gains
linearly. Boundary: DERIVED from SIM_DATA_PROFILE + unsynchronised MEASURED DS07; source runs/r7_d022_n100/fac_tou_{5,10}cells/facility_md.csv.
