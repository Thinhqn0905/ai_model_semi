# Conditional ROI - FIN-B

**1.2-y payback for 10 cells is an optimistic, conditional estimate on known CAPEX only.**

Boundary: DERIVED from SIM_DATA_PROFILE cells and MEASURED DS07 facility loads, not synchronised; billing and site results NOT_VERIFIED. FIN-B compares B2 with P0-E1-Peak on existing shared-energy hardware; the inputs report 10 factory clusters and factory-clustered bootstrap intervals. Source: `dashboard_v3/data/runs/run4/fin_fac_{gen,tou}_fx{0.21,0.24}/clustered_summary.csv`; calculations: `runs/r7_roi/roi_table.csv`.

Seven DS07 months are annualised by 12/7; Korean factories are evaluated under a Malaysian TNB tariff counterfactual. FX is assumed USD/MYR 0.21, with 0.24 in the CSV. ToU energy uses an unverified off-peak flat proxy. Benefits are subject to the D022 binning correction: maximum demand (MD) comes from simulated cell profiles. The site tariff, costs and applicability remain NOT_VERIFIED.

| Cost item | Status | Supplier |
|---|---|---|
| Server | USD 4,220 ESTIMATE; only priced item | WP-EC / site |
| Installation | MISSING | WP-EC / site installer |
| Integration | MISSING | WP-EC / system integrator |
| Requalification | MISSING | WP-EC / quality and test owner |
| Support OPEX | MISSING | WP-EC / support provider |
| AFE / hardware if not already existing | MISSING | WP-EC / equipment vendor |

Extra CAPEX excludes the USD 4,220 already included once. The annual_net_usd input is gross because Run 4 support OPEX is missing. Scenario net = gross - support; simple payback = (4,220 + extra CAPEX) / net if positive; otherwise no finite payback. NPV10 = net x 6.710 - (4,220 + extra CAPEX), using the specified 10-year, 8% factor. Bootstrap payback bounds invert gross benefit bounds after support; a nonpositive bound yields no finite payback. The CSV gives all MV/HV, FX, cell and cost combinations. Maximum extra CAPEX for 3/5 years = 3/5 x net - 4,220; a negative value means the known CAPEX already exceeds the threshold, so no nonnegative extra cost qualifies.

## MV sensitivity, FX 0.21 USD/MYR

DERIVED / SIM_DATA_PROFILE + unsynchronised MEASURED DS07, n=10 factory clusters. Each entry is payback years / NPV10 USD, based on unrounded input; NF = no finite payback. Threshold lists use unrounded point estimates, not bootstrap bounds. Source: `runs/r7_roi/roi_table.csv`.

| Extra CAPEX USD | Support USD/year | General: 1 / 3 / 5 / 10 cells | ToU: 1 / 3 / 5 / 10 cells | General cells <=3y / <=5y | ToU cells <=3y / <=5y |
|---:|---:|---|---|---|---|
| 0 | 0 | 8.72 / -972; 4.03 / 2814; 3.04 / 5094; 1.21 / 19142 | 9.81 / -1334; 5.04 / 1402; 3.28 / 4420; 1.37 / 16388 | 10 / 3, 5, 10 | 10 / 5, 10 |
| 0 | 500 | NF / -4327; 7.70 / -541; 4.75 / 1739; 1.42 / 15787 | NF / -4689; 12.49 / -1953; 5.36 / 1065; 1.64 / 13033 | 10 / 5, 10 | 10 / 10 |
| 0 | 1,000 | NF / -7682; 87.39 / -3896; 10.88 / -1616; 1.70 / 12432 | NF / -8044; NF / -5308; 14.67 / -2290; 2.04 / 9678 | 10 / 10 | 10 / 10 |
| 0 | 2,000 | NF / -14392; NF / -10606; NF / -8326; 2.85 / 5722 | NF / -14754; NF / -12018; NF / -9000; 3.94 / 2968 | 10 / 10 | - / 10 |
| 2,000 | 0 | 12.85 / -2972; 5.93 / 814; 4.48 / 3094; 1.79 / 17142 | 14.46 / -3334; 7.42 / -598; 4.83 / 2420; 2.03 / 14388 | 10 / 5, 10 | 10 / 5, 10 |
| 2,000 | 500 | NF / -6327; 11.34 / -2541; 7.00 / -261; 2.09 / 13787 | NF / -6689; 18.41 / -3953; 7.90 / -935; 2.42 / 11033 | 10 / 10 | 10 / 10 |
| 2,000 | 1,000 | NF / -9682; 128.81 / -5896; 16.03 / -3616; 2.51 / 10432 | NF / -10044; NF / -7308; 21.62 / -4290; 3.00 / 7678 | 10 / 10 | - / 10 |
| 2,000 | 2,000 | NF / -16392; NF / -12606; NF / -10326; 4.20 / 3722 | NF / -16754; NF / -14018; NF / -11000; 5.81 / 968 | - / 10 | - / - |
| 5,000 | 0 | 19.05 / -5972; 8.80 / -2186; 6.64 / 94; 2.65 / 14142 | 21.44 / -6334; 11.00 / -3598; 7.16 / -580; 3.00 / 11388 | 10 / 10 | - / 10 |
| 5,000 | 500 | NF / -9327; 16.82 / -5541; 10.38 / -3261; 3.09 / 10787 | NF / -9689; 27.29 / -6953; 11.70 / -3935; 3.59 / 8033 | - / 10 | - / 10 |
| 5,000 | 1,000 | NF / -12682; 190.93 / -8896; 23.76 / -6616; 3.72 / 7432 | NF / -13044; NF / -10308; 32.05 / -7290; 4.45 / 4678 | - / 10 | - / 10 |
| 5,000 | 2,000 | NF / -19392; NF / -15606; NF / -13326; 6.22 / 722 | NF / -19754; NF / -17018; NF / -14000; 8.61 / -2032 | - / - | - / - |
| 10,000 | 0 | 29.37 / -10972; 13.56 / -7186; 10.24 / -4906; 4.08 / 9142 | 33.06 / -11334; 16.97 / -8598; 11.04 / -5580; 4.63 / 6388 | - / 10 | - / 10 |
| 10,000 | 500 | NF / -14327; 25.94 / -10541; 16.01 / -8261; 4.77 / 5787 | NF / -14689; 42.09 / -11953; 18.05 / -8935; 5.53 / 3033 | - / 10 | - / - |
| 10,000 | 1,000 | NF / -17682; 294.48 / -13896; 36.65 / -11616; 5.73 / 2432 | NF / -18044; NF / -15308; 49.43 / -12290; 6.87 / -322 | - / - | - / - |
| 10,000 | 2,000 | NF / -24392; NF / -20606; NF / -18326; 9.60 / -4278 | NF / -24754; NF / -22018; NF / -19000; 13.27 / -7032 | - / - | - / - |
| 20,000 | 0 | 50.03 / -20972; 23.10 / -17186; 17.45 / -14906; 6.96 / -858 | 56.31 / -21334; 28.91 / -18598; 18.81 / -15580; 7.89 / -3612 | - / - | - / - |
| 20,000 | 500 | NF / -24327; 44.17 / -20541; 27.27 / -18261; 8.12 / -4213 | NF / -24689; 71.68 / -21953; 30.75 / -18935; 9.42 / -6967 | - / - | - / - |
| 20,000 | 1,000 | NF / -27682; 501.56 / -23896; 62.42 / -21616; 9.76 / -7568 | NF / -28044; NF / -25308; 84.19 / -22290; 11.69 / -10322 | - / - | - / - |
| 20,000 | 2,000 | NF / -34392; NF / -30606; NF / -28326; 16.35 / -14278 | NF / -34754; NF / -32018; NF / -29000; 22.61 / -17032 | - / - | - / - |
