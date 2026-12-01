"""P07 adapters: billed demand (campaign facility_md.csv), monthly FIN-B results and the FIN-B scenario calculator.

Sources (read-only, Run 4 Colab outputs): runs/run4/fac_*/facility_md.csv and runs/run4/fin_fac_*_fx*/ (fin_facility.build output).
Rules kept from the source pipeline: billed MD = 30-min aligned max (General whole month, ToU Mon-Fri 14-22 h), never the
instantaneous cell peak; multi-cell MD comes from the n-cell simulation, never from scaling 1-cell results.
"""
from functools import lru_cache
import numpy as np
import pandas as pd
from core import data, paths

TARGET = 'P0@v2_e1_peak'                     # P0-E1-Peak, the Run 4 default engine, inside the facility campaigns
LABEL = {'B2': 'B2 shared DC, FIFO', TARGET: 'P0-E1-Peak (ReGenATE)', 'B1p-OPT': 'B1p-OPT in-rack, optimised',
         'ORACLE@v2_e1_peak': 'ORACLE (not deployable)', 'P0': 'P0 without E1/peak (Run 3 engine)', 'ORACLE': 'ORACLE (Run 3 engine)'}
SHOWN = ('B2', TARGET, 'B1p-OPT', 'ORACLE@v2_e1_peak')
TARIFF = {('general', 'MV'): 'TAR01_MY_TNB_RP4_MV_general', ('general', 'HV'): 'TAR01_MY_TNB_RP4_HV_general',
          ('tou', 'MV'): 'TAR01_MY_TNB_RP4_MV_TOU', ('tou', 'HV'): 'TAR01_MY_TNB_RP4_HV_TOU'}
BASE_CAPEX_USD = 4220.0                      # FIN-B server/software/meters, economics_v3.yaml, ESTIMATE
FIN_B_MISSING = ('installation', 'requalification', 'annual_support')
HORIZON_Y = 10


def facilities():
    return sorted(data.facility_md('general', 1).facility.unique())


def months():
    return sorted(data.facility_md('general', 1).month.unique())


def md_rows(rule, cells, facility=None, month=None):
    df = data.facility_md(rule, cells)
    df = df[df.method.isin(SHOWN)]
    if facility:
        df = df[df.facility == facility]
    if month:
        df = df[df.month == month]
    df = df.copy()
    df['coincidence'] = df.md_increment_kw / df.cell_peak_kw.where(df.cell_peak_kw > 0)
    return df


@lru_cache(maxsize=None)
def md_reduction(rule, cells, base='B2', method=TARGET):
    """Factory-clustered paired MD reduction (base - method), kW, n facility-months (regenate.evaluation.stats)."""
    from regenate.evaluation.stats import cluster_paired_ci
    df = data.facility_md(rule, cells)
    pv = df.pivot_table(index=['facility', 'month'], columns='method', values='md_kw', aggfunc='first')
    if base not in pv or method not in pv:
        return None
    pv = pv[[base, method]].dropna()
    return cluster_paired_ci(pv[base], pv[method], pv.index.get_level_values(0))


def monthly(rule, fx, voltage, cells, facility=None):
    m = data.finance(rule, fx, 'monthly')
    if m is None: return pd.DataFrame()
    m = m[(m.option == 'FIN-B') & (m.tariff == TARIFF[(rule, voltage)]) & (m.n_cells == cells)]
    return m[m.facility == facility] if facility else m


def clustered(rule, fx, voltage, cells, option='FIN-B'):
    c = data.finance(rule, fx, 'clustered_summary')
    c = c[(c.option == option) & (c.tariff == TARIFF[(rule, voltage)]) & (c.n_cells == cells)]
    return None if c.empty else c.iloc[0]


def per_factory(rule, fx, voltage, cells):
    s = data.finance(rule, fx, 'facility_summary')
    if s is None: return pd.DataFrame(columns=['annual_gross_local', 'facility'])
    return s[(s.option == 'FIN-B') & (s.tariff == TARIFF[(rule, voltage)]) & (s.n_cells == cells)]


def demand_rate(rule, voltage):
    from regenate.economics.fin_facility import tariff_rates
    return tariff_rates(data.tariff(TARIFF[(rule, voltage)]))     # (demand MYR/kW/month, flat energy proxy MYR/kWh, currency)


def tariff_availability():
    """Which tariffs can be billed with the packaged campaigns (only TNB RP4 has facility/finance runs)."""
    from regenate.economics.fin_facility import tariff_rates
    rows = []
    for tid in data.tariff_ids():
        t = data.tariff(tid)
        campaign = tid in TARIFF.values()
        try:
            d, e, cur = tariff_rates(t)
            payable = f'payable rates found ({cur})'
        except ValueError as exc:
            payable = f'not billable: {exc}'
        status = t.get('tariff_status') or t.get('boundary', '')
        rows.append(dict(tariff=tid, status=status, rates=payable,
                         scenario='available' if campaign else 'UNAVAILABLE — no facility/finance campaign for this tariff'))
    return pd.DataFrame(rows)


@lru_cache(maxsize=16)
def ds07_month(facility, month):
    """MEASURED 1-min facility kW for one month (gaps stay NaN), from the packaged DS07 zip."""
    from regenate.evaluation.facility import load_ds07
    s = load_ds07(paths.DS07_ZIP, facility)
    return s[s.index.strftime('%Y-%m') == month]


def illustrative_overlay(facility, month, cell_slots_kw, block_h):
    """1-min background + ONE cell whose net trace (15-min slots) repeats every block_h hours. ILLUSTRATIVE only:
    the campaign drew a different held-out workload per block; its billed MD values come from facility_md.csv."""
    from regenate.evaluation.facility import month_blocks, place, to_minutes
    bg = ds07_month(facility, month)
    cell = place(month_blocks(month, block_h), [to_minutes(cell_slots_kw)] * len(month_blocks(month, block_h)), bg.index)
    return pd.DataFrame({'facility_kw': bg, 'cell_kw': cell, 'combined_kw': bg + cell})


def annuity(rate, years=HORIZON_Y):
    if rate < 0:
        raise ValueError('discount rate must be >= 0')
    return float(years) if rate == 0 else float(sum(1 / (1 + rate) ** y for y in range(1, years + 1)))


def scenario(gross_local, fx, realization=1.0, extra_capex=0.0, opex=0.0, rate=0.08, base_capex=BASE_CAPEX_USD):
    """FIN-B calculator on a saved annual gross benefit (local currency, OPEX not included in the source).
    net = gross * fx * realization - opex; payback only when net > 0. Same formulas as fin_facility.financials at rate 0.08."""
    for name, v in dict(fx=fx, realization=realization, extra_capex=extra_capex, opex=opex, rate=rate, base_capex=base_capex).items():
        if v is None or not np.isfinite(v):
            raise ValueError(f'{name} must be a finite number')
    if fx <= 0:
        raise ValueError('FX must be > 0')
    if realization < 0 or extra_capex < 0 or opex < 0 or base_capex < 0:
        raise ValueError('realization, costs must be >= 0')
    if rate > 1:
        raise ValueError('discount rate must be a fraction <= 1')
    gross_usd = gross_local * fx * realization
    net = gross_usd - opex
    capex = base_capex + extra_capex
    pv = annuity(rate)
    return dict(gross_usd=gross_usd, opex_usd=opex, net_usd=net, capex_usd=capex,
                payback_y=(capex / net if net > 0 else np.nan), finite_payback=net > 0,
                npv_usd=net * pv - capex,
                # ceiling = max TOTAL upfront CAPEX that still pays back in N years (source definition); headroom = ceiling - CAPEX
                capex_ceiling_3y=3 * net, capex_ceiling_5y=5 * net, capex_ceiling_10y_disc=net * pv,
                headroom_3y=3 * net - capex, headroom_5y=5 * net - capex,
                breakeven_realization_5y=((capex / 5 + opex) / (gross_local * fx) if gross_local * fx > 0 else np.nan))
