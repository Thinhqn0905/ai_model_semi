import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'runs/r7_roi/roi_table.csv'
REPORT = ROOT / 'reports/run4/roi_conditions.md'
CAPEX = 4220
EXTRAS = (0, 2000, 5000, 10000, 20000)
OPEX = (0, 500, 1000, 2000)
CELLS = (1, 3, 5, 10)


def payback(capex, net):
    return capex / net if net > 0 else 'no finite payback'


rows = []
for tariff in ('gen', 'tou'):
    for fx in ('0.21', '0.24'):
        source = f'runs/r7_d022_n100/fin_fac_{tariff}_fx{fx}/clustered_summary.csv'  # D022 n=100 re-run (supersedes archived Run 4 FIN)
        with (ROOT / source).open(newline='', encoding='utf-8') as f:
            selected = [r for r in csv.DictReader(f) if r['option'] == 'FIN-B' and int(r['n_cells']) in CELLS]
        assert len(selected) == 8
        assert {(int(r['n_cells']), r['tariff'].split('_')[-2]) for r in selected} == {(n, v) for n in CELLS for v in ('MV', 'HV')}
        for r in selected:
            gross, lo, hi = (float(r[k]) for k in ('annual_net_usd', 'annual_net_usd_lo', 'annual_net_usd_hi'))
            assert lo <= gross <= hi
            for extra in EXTRAS:
                for support in OPEX:
                    net = gross - support
                    rows.append(dict(source=source, boundary=r['boundary'], option='FIN-B', tariff=tariff, voltage=r['tariff'].split('_')[-2], fx_usd_per_myr=fx, n_cells=int(r['n_cells']), n_facilities=int(r['n_facilities']), annual_gross_usd=gross, annual_gross_lo_usd=lo, annual_gross_hi_usd=hi, extra_capex_usd=extra, support_opex_usd_per_year=support, annual_net_usd=net, payback_years=payback(CAPEX + extra, net), payback_lo_years=payback(CAPEX + extra, hi - support), payback_hi_years=payback(CAPEX + extra, lo - support), npv10_usd=net * 6.710 - CAPEX - extra, max_extra_capex_3y_usd=3 * net - CAPEX, max_extra_capex_5y_usd=5 * net - CAPEX))

check = next(r for r in rows if r['tariff'] == 'gen' and r['voltage'] == 'MV' and r['fx_usd_per_myr'] == '0.21' and r['n_cells'] == 10 and r['extra_capex_usd'] == 0 and r['support_opex_usd_per_year'] == 0)
assert abs(check['payback_years'] - 2.13) <= 0.01  # 4,220 / 1,983 USD (D022 n=100)
assert payback(4220, 0) == 'no finite payback'
OUT.parent.mkdir(parents=True, exist_ok=True)
with OUT.open('w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

lines = [
    '# Conditional ROI - FIN-B', '',
    '**2.1-y payback for 10 cells (MV General; 4.8 y ToU) is an optimistic, conditional estimate on known CAPEX only. The archived 1.2-y figure is superseded by the D022 re-run.**', '',
    'Boundary: DERIVED from SIM_DATA_PROFILE cells and MEASURED DS07 facility loads, not synchronised; billing and site results NOT_VERIFIED. FIN-B compares B2 with P0-E1-Peak on existing shared-energy hardware; the inputs report 10 factory clusters and factory-clustered bootstrap intervals. Source: `runs/r7_d022_n100/fin_fac_{gen,tou}_fx{0.21,0.24}/clustered_summary.csv` (Colab ai_runs/d022_rerun, D022 n=100 re-run); calculations: `runs/r7_roi/roi_table.csv`.', '',
    'Seven DS07 months are annualised by 12/7; Korean factories are evaluated under a Malaysian TNB tariff counterfactual. FX is assumed USD/MYR 0.21, with 0.24 in the CSV. ToU energy uses an unverified off-peak flat proxy. Benefits are subject to the D022 binning correction: maximum demand (MD) comes from simulated cell profiles. The site tariff, costs and applicability remain NOT_VERIFIED.', '',
    '| Cost item | Status | Supplier |', '|---|---|---|',
    '| Server | USD 4,220 ESTIMATE; only priced item | WP-EC / site |',
    '| Installation | MISSING | WP-EC / site installer |',
    '| Integration | MISSING | WP-EC / system integrator |',
    '| Requalification | MISSING | WP-EC / quality and test owner |',
    '| Support OPEX | MISSING | WP-EC / support provider |',
    '| AFE / hardware if not already existing | MISSING | WP-EC / equipment vendor |', '',
    'Extra CAPEX excludes the USD 4,220 already included once. The annual_net_usd input is gross because Run 4 support OPEX is missing. Scenario net = gross - support; simple payback = (4,220 + extra CAPEX) / net if positive; otherwise no finite payback. NPV10 = net x 6.710 - (4,220 + extra CAPEX), using the specified 10-year, 8% factor. Bootstrap payback bounds invert gross benefit bounds after support; a nonpositive bound yields no finite payback. The CSV gives all MV/HV, FX, cell and cost combinations. Maximum extra CAPEX for 3/5 years = 3/5 x net - 4,220; a negative value means the known CAPEX already exceeds the threshold, so no nonnegative extra cost qualifies.', '',
    '## MV sensitivity, FX 0.21 USD/MYR', '',
    'DERIVED / SIM_DATA_PROFILE + unsynchronised MEASURED DS07, n=10 factory clusters. Each entry is payback years / NPV10 USD, based on unrounded input; NF = no finite payback. Threshold lists use unrounded point estimates, not bootstrap bounds. Source: `runs/r7_roi/roi_table.csv`.', '',
    '| Extra CAPEX USD | Support USD/year | General: 1 / 3 / 5 / 10 cells | ToU: 1 / 3 / 5 / 10 cells | General cells <=3y / <=5y | ToU cells <=3y / <=5y |',
    '|---:|---:|---|---|---|---|'
]
for extra in EXTRAS:
    for support in OPEX:
        groups = [[next(r for r in rows if r['tariff'] == tariff and r['voltage'] == 'MV' and r['fx_usd_per_myr'] == '0.21' and r['n_cells'] == n and r['extra_capex_usd'] == extra and r['support_opex_usd_per_year'] == support) for n in CELLS] for tariff in ('gen', 'tou')]
        def values(group):
            return '; '.join(f"{r['payback_years']:.2f} / {r['npv10_usd']:.0f}" if isinstance(r['payback_years'], float) else f"NF / {r['npv10_usd']:.0f}" for r in group)
        def threshold(group):
            return ' / '.join(', '.join(str(r['n_cells']) for r in group if isinstance(r['payback_years'], float) and r['payback_years'] <= y) or '-' for y in (3, 5))
        lines.append(f'| {extra:,} | {support:,} | {values(groups[0])} | {values(groups[1])} | {threshold(groups[0])} | {threshold(groups[1])} |')
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(f'Self-check passed; wrote {len(rows)} rows to {OUT} and report to {REPORT} [DERIVED / SIM_DATA_PROFILE; NOT_VERIFIED]')
