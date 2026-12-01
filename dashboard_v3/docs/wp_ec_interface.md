# WP-EC ↔ Dashboard finance interface

WP-EC owns cost sources and values. The dashboard (P07, tab "WP-EC cost model") owns presentation and the calculator.
Adapter: `core/finance_interface.py`; tests: `tests/test_p07.py`.

## Input: `cost_model.csv` (template `data/wp_ec/02_cost_model.csv`, UTF-8, one row per cost item)

| column | allowed values / rule |
|---|---|
| cost_id | unique, non-empty |
| FIN_case | `FIN-A`, `FIN-B`, `FIN-C` (P07 uses `FIN-B` rows only) |
| item | free text, e.g. `installation`, `requalification`, `annual_support` |
| one_time_or_recurring | `one_time` (CAPEX) or `recurring` (OPEX per year) |
| scope_fixed_or_per_cell_or_per_station | `fixed` ×1, `per_cell` ×cells, `per_station` ×cells×8 (8 stations/cell, ASSUMED) |
| quantity_rule | free text (documentation only) |
| unit | `USD` for one_time, `USD/yr` for recurring |
| low, base, high | numbers, 0 ≤ low ≤ base ≤ high; all empty when `evidence_status=MISSING` |
| currency | `USD` only (convert before import; the app's FX input applies to tariff savings, not to costs) |
| evidence_status | `QUOTED`, `ESTIMATE`, `ASSUMED`, `MISSING` |
| source | free text (quote number, document) |
| already_in_base_capex | `true` / `false` |
| notes | free text |

Any error rejects the whole file (the page shows each error and keeps the manual inputs). Nothing is coerced to 0.

## Double-count rule for the USD 4,220 base CAPEX
- USD 4,220 (server/software/meters, `economics_v3.yaml`, ESTIMATE) is always in CAPEX.
- Rows with `already_in_base_capex=true` are listed but never added.
- One-time rows whose `item` contains `server`, `software` or `meters` must be marked `already_in_base_capex=true`;
  otherwise the file is rejected (they would be counted twice).
- `MISSING` rows are reported as missing; they keep the result labelled OPTIMISTIC.

## Calculation (P07, `core/svc_econ.scenario`)
- gross USD/yr = saved `annual_gross_local` (MYR, factory-clustered mean, `runs/run4/fin_fac_*/clustered_summary.csv`) × FX × realization
- net USD/yr = gross − recurring costs
- CAPEX = 4,220 + one-time costs
- payback = CAPEX / net only when net > 0, otherwise "no finite payback"
- NPV = net × Σ 1/(1+r)^y, y=1..10 − CAPEX; CAPEX ceiling N y = N × net; headroom = ceiling − CAPEX
- At FX 0.21/0.24, realization 1, no extra cost and r = 8 % the result equals the saved campaign row (checked on the page and in tests).

## Output: scenario export (P07 "Export scenario") — columns of `data/wp_ec/03_economics_results.csv`
`scenario_id, FIN_case, baseline, policy, cell_count, tariff, fx, annual_bill_saving_usd, annual_incremental_opex_usd, annual_net_usd,
capex_usd, payback_years, npv10_usd, capex_ceiling_3y, capex_ceiling_5y, extra_cost_headroom_3y, extra_cost_headroom_5y,
benefit_range, coverage, assumptions, decision` plus `realization, discount_rate, evidence`.
`annual_bill_saving_usd` is the modeled gross benefit (billed-demand + cell energy), not a site bill.

## Boundaries
SIM_DATA_PROFILE cells + MEASURED DS07 (not synchronised), TNB RP4 tariffs as geographic counterfactual, annualisation 12/7 and FX ASSUMED.
No site saving or payback is claimed.
