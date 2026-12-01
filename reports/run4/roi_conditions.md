# Conditional ROI - FIN-B

**2.1-y payback for 10 cells (MV General; 4.8 y ToU) is an optimistic, conditional estimate on known CAPEX only. The archived 1.2-y figure is superseded by the D022 re-run.**

Boundary: DERIVED from SIM_DATA_PROFILE cells and MEASURED DS07 facility loads, not synchronised; billing and site results NOT_VERIFIED. FIN-B compares B2 with P0-E1-Peak on existing shared-energy hardware; the inputs report 10 factory clusters and factory-clustered bootstrap intervals. Source: `runs/r7_d022_n100/fin_fac_{gen,tou}_fx{0.21,0.24}/clustered_summary.csv` (Colab ai_runs/d022_rerun, D022 n=100 re-run); calculations: `runs/r7_roi/roi_table.csv`.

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
| 0 | 0 | 15.57 / -2402; 7.24 / -310; 4.52 / 2046; 2.13 / 9083 | 8.84 / -1016; 4.75 / 1739; 3.39 / 4126; 4.76 / 1724 | 10 / 5, 10 | - / 3, 5, 10 |
| 0 | 500 | NF / -5757; 51.00 / -3665; 9.73 / -1309; 2.85 / 5728 | NF / -4371; 10.87 / -1616; 5.67 / 771; 10.94 / -1631 | 10 / 10 | - / - |
| 0 | 1,000 | NF / -9112; NF / -7020; NF / -4664; 4.29 / 2373 | NF / -7726; NF / -4971; 17.31 / -2584; NF / -4986 | - / 10 | - / - |
| 0 | 2,000 | NF / -15822; NF / -13730; NF / -11374; NF / -4337 | NF / -14436; NF / -11681; NF / -9294; NF / -11696 | - / - | - / - |
| 2,000 | 0 | 22.95 / -4402; 10.67 / -2310; 6.66 / 46; 3.14 / 7083 | 13.03 / -3016; 7.00 / -261; 5.00 / 2126; 7.02 / -276 | - / 10 | - / - |
| 2,000 | 500 | NF / -7757; 75.18 / -5665; 14.34 / -3309; 4.20 / 3728 | NF / -6371; 16.03 / -3616; 8.36 / -1229; 16.12 / -3631 | - / 10 | - / - |
| 2,000 | 1,000 | NF / -11112; NF / -9020; NF / -6664; 6.33 / 373 | NF / -9726; NF / -6971; 25.51 / -4584; NF / -6986 | - / - | - / - |
| 2,000 | 2,000 | NF / -17822; NF / -15730; NF / -13374; NF / -6337 | NF / -16436; NF / -13681; NF / -11294; NF / -13696 | - / - | - / - |
| 5,000 | 0 | 34.02 / -7402; 15.82 / -5310; 9.87 / -2954; 4.65 / 4083 | 19.31 / -6016; 10.38 / -3261; 7.41 / -874; 10.41 / -3276 | - / 10 | - / - |
| 5,000 | 500 | NF / -10757; 111.44 / -8665; 21.25 / -6309; 6.22 / 728 | NF / -9371; 23.76 / -6616; 12.40 / -4229; 23.90 / -6631 | - / - | - / - |
| 5,000 | 1,000 | NF / -14112; NF / -12020; NF / -9664; 9.38 / -2627 | NF / -12726; NF / -9971; 37.81 / -7584; NF / -9986 | - / - | - / - |
| 5,000 | 2,000 | NF / -20822; NF / -18730; NF / -16374; NF / -9337 | NF / -19436; NF / -16681; NF / -14294; NF / -16696 | - / - | - / - |
| 10,000 | 0 | 52.47 / -12402; 24.40 / -10310; 15.23 / -7954; 7.17 / -917 | 29.78 / -11016; 16.01 / -8261; 11.43 / -5874; 16.05 / -8276 | - / - | - / - |
| 10,000 | 500 | NF / -15757; 171.87 / -13665; 32.78 / -11309; 9.59 / -4272 | NF / -14371; 36.64 / -11616; 19.12 / -9229; 36.85 / -11631 | - / - | - / - |
| 10,000 | 1,000 | NF / -19112; NF / -17020; NF / -14664; 14.47 / -7627 | NF / -17726; NF / -14971; 58.32 / -12584; NF / -14986 | - / - | - / - |
| 10,000 | 2,000 | NF / -25822; NF / -23730; NF / -21374; NF / -14337 | NF / -24436; NF / -21681; NF / -19294; NF / -21696 | - / - | - / - |
| 20,000 | 0 | 89.37 / -22402; 41.56 / -20310; 25.94 / -17954; 12.22 / -10917 | 50.73 / -21016; 27.27 / -18261; 19.47 / -15874; 27.34 / -18276 | - / - | - / - |
| 20,000 | 500 | NF / -25757; 292.73 / -23665; 55.83 / -21309; 16.34 / -14272 | NF / -24371; 62.41 / -21616; 32.56 / -19229; 62.77 / -21631 | - / - | - / - |
| 20,000 | 1,000 | NF / -29112; NF / -27020; NF / -24664; 24.65 / -17627 | NF / -27726; NF / -24971; 99.33 / -22584; NF / -24986 | - / - | - / - |
| 20,000 | 2,000 | NF / -35822; NF / -33730; NF / -31374; NF / -24337 | NF / -34436; NF / -31681; NF / -29294; NF / -31696 | - / - | - / - |
