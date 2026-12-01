"""P07 Facility & Economics — billed demand at the facility meter and the FIN-B investment case (offline replay of Run 4 outputs).

Every number is read from runs/run4/fac_*/facility_md.csv or runs/run4/fin_fac_*/ (Colab campaign outputs) or DERIVED here from
them with the stated formula. Facility load (DS07) is MEASURED but not synchronised with the simulated cell (SIM_DATA_PROFILE).
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yaml
from core import evidence as ev, finance_interface as fi, paths, replay, state, svc_econ as se, ui

RULE_TXT = {'general': 'General: max 30-min demand over the whole month', 'tou': 'ToU: max 30-min demand inside Mon–Fri 14:00–22:00 only'}


def _fmt(x, f='{:,.0f}'):
    return f.format(x) if x is not None and np.isfinite(x) else 'N/A'


def _fx_value(s):
    return float(s)


def _header(s, voltage):
    comp = s['comparator']
    c = st.columns(5)
    red = se.md_reduction(s['rule'], s['cells'], base=comp if comp != 'B1' else 'B2')
    if comp == 'B1':
        ui.kpi(c[0], 'Billed MD reduction', ev.na('no B1 in facility campaigns'), 'kW', evidence=ev.BLOCKED)
    else:
        ui.kpi(c[0], 'Billed MD reduction', red['mean'], 'kW', baseline=comp,
               scope=f'{s["cells"]} cell(s), 30-min MD, 95% CI [{red["lo"]:.2f}, {red["hi"]:.2f}], n={red["n"]} fac-months',
               evidence=ev.SIM_DATA + ' + ' + ev.MEASURED, fmt='{:,.2f}')
    md = se.md_rows(s['rule'], s['cells'])
    co = md.groupby('method').coincidence.median()
    ui.kpi(c[1], 'Peak coincidence (median)', co.get(se.TARGET, np.nan), '', baseline=f'B2 {co.get("B2", np.nan):.2f}',
           scope='MD increment ÷ instantaneous cell peak', evidence=ev.DERIVED, fmt='{:.2f}')
    cl = se.clustered(s['rule'], s['fx'], voltage, s['cells'])
    if cl is None:
        for col in c[2:]:
            ui.kpi(col, 'FIN-B', ev.na('no saved finance row'), evidence=ev.BLOCKED)
        return
    sc = se.scenario(cl.annual_gross_local, _fx_value(s['fx']))
    ui.kpi(c[2], 'Annual modeled benefit', sc['gross_usd'], 'USD/yr', baseline='B2 (FIN-B)',
           scope=f'gross, OPEX missing, FX {s["fx"]}', evidence=ev.ASSUMED + ' FX/annualisation', fmt='{:,.0f}')
    ui.kpi(c[3], 'Payback (optimistic)', sc['payback_y'] if sc['finite_payback'] else 'no finite payback', 'years',
           scope='known CAPEX USD 4,220 only', evidence=ev.DERIVED, fmt='{:.1f}')
    ui.kpi(c[4], 'NPV 10 y @ 8 %', sc['npv_usd'], 'USD', scope='missing costs excluded', evidence=ev.DERIVED, fmt='{:,.0f}')


def _facility_tab(s):
    a, b = st.columns(2)
    fac = a.selectbox('Factory (DS07)', se.facilities(), key='p07_fac', index=se.facilities().index('Forge_1') if 'Forge_1' in se.facilities() else 0)
    month = b.selectbox('Month', se.months(), key='p07_month', index=se.months().index('2019-08') if '2019-08' in se.months() else 0)
    rows = se.md_rows(s['rule'], s['cells'], fac, month)
    st.markdown(f'**{RULE_TXT[s["rule"]]}**. {s["cells"]} cell(s) behind one meter. Billed demand (30-min MD) is never the instantaneous cell peak.')
    # overlay: measured facility + one cell (the selected workload, repeated) — illustrative, for the coincidence picture only
    with st.spinner('Rendering workload traces (first load re-builds the DS06 instance)…'):
        cells = {}
        for m in ('B2', 'P0'):
            out = replay.ledger_series(se_cid(), s['instance'], m)
            if out is not None:
                cells[m] = (out[0].p_import - out[0].p_export).to_numpy()
    block_h = float(rows.block_h.iloc[0]) if len(rows) else 15.0
    fig = go.Figure()
    bg = se.ds07_month(fac, month)
    bg15 = bg.resample('15min').mean()
    for m, col in (('B2', ui.METHOD_COLORS['B2']), ('P0', ui.METHOD_COLORS['P0'])):
        if m in cells:
            ov = se.illustrative_overlay(fac, month, cells[m], block_h).combined_kw.resample('15min').mean()
            fig.add_trace(go.Scatter(x=ov.index, y=ov.values, name=f'Facility + 1 cell {ui.METHOD_LABEL.get(m, m)} (illustrative)',
                                     line=dict(color=col, width=1)))
    fig.add_trace(go.Scatter(x=bg15.index, y=bg15.values, name='Facility only (MEASURED DS07)', line=dict(color='#0F2233', width=1.2)))
    for r in rows.itertuples():
        if r.method in ('B2', se.TARGET) and isinstance(r.md_time, str) and r.md_time not in ('None', 'nan'):
            fig.add_vline(x=pd.Timestamp(r.md_time), line_dash='dot',
                          line_color=ui.METHOD_COLORS['B2' if r.method == 'B2' else 'P0'])
    if s['rule'] == 'tou':
        for d in pd.date_range(month + '-01', periods=bg.index.days_in_month[0] if len(bg) else 30, freq='D'):
            if d.weekday() < 5:
                fig.add_vrect(x0=d + pd.Timedelta(hours=14), x1=d + pd.Timedelta(hours=22), fillcolor='#FFC857', opacity=0.12, line_width=0)
    fig.update_layout(**ui.PLOT, height=360, title=f'{fac} {month}: 15-min mean kW (dotted = campaign 30-min MD time, {s["cells"]} cell(s))',
                      yaxis_title='kW')
    st.plotly_chart(fig, width="stretch")
    st.caption('ILLUSTRATIVE overlay: the selected workload repeated every %.0f h for ONE cell. The campaign drew a different held-out '
               'workload per block and per cell, so this overlay does not reproduce the billed MD below. DS07 (Korea, local Asia/Seoul '
               'clock) and the cell are NOT synchronised; TNB windows are applied to the DS07 clock as a counterfactual.%s' %
               (block_h, ' Shaded = ToU peak window (holidays treated as weekdays; holiday rule NOT_VERIFIED).' if s['rule'] == 'tou' else ''))
    if rows.empty:
        st.info(ev.na('no campaign row for this factory/month'))
        return
    t = rows.assign(method=rows.method.map(se.LABEL))[['method', 'md_bg_kw', 'md_kw', 'md_increment_kw', 'md_time', 'cell_peak_kw', 'coincidence']]
    t.columns = ['Method', 'Facility MD kW', 'Billed MD kW', 'Increment kW', 'MD interval start', 'Cell peak kW (not billed)', 'Coincidence']
    st.dataframe(t.style.format(precision=2), hide_index=True, width="stretch")
    full = se.md_rows(s['rule'], s['cells'])
    pv = full.pivot_table(index=['facility', 'month'], columns='method', values='md_kw').dropna(subset=['B2', se.TARGET])
    d = (pv['B2'] - pv[se.TARGET]).rename('kW').reset_index()
    fig2 = go.Figure(go.Box(x=d.facility, y=d.kW, boxpoints='all', marker_color=ui.METHOD_COLORS['P0'], name='B2 − P0-E1-Peak'))
    fig2.add_hline(y=0, line_color='#999')
    fig2.update_layout(**ui.PLOT, height=300, title='Billed MD reduction per factory-month (B2 − P0-E1-Peak); below 0 = P0 worse', yaxis_title='kW')
    st.plotly_chart(fig2, width="stretch")
    with st.expander('Provenance'):
        st.write(f'Source: `{paths.FACILITY[(s["rule"], s["cells"])]}/facility_md.csv` (Run 4, Colab). Boundary: {rows.boundary.iloc[0]}. '
                 f'Coverage of DS07 minutes this month: {rows.coverage.iloc[0]:.1%}. Coincidence = MD increment ÷ instantaneous cell peak (DERIVED).')


def se_cid():
    return state.sel()['campaign']


def _bill_tab(s, voltage):
    fac, month = st.session_state.get('p07_fac', se.facilities()[0]), st.session_state.get('p07_month', se.months()[0])
    d_rate, e_rate, cur = se.demand_rate(s['rule'], voltage)
    fx = _fx_value(s['fx'])
    st.markdown(f'**{fac} {month}**, {s["cells"]} cell(s), tariff `{se.TARIFF[(s["rule"], voltage)]}` (SOURCE_REPORTED, verified p.2 of the TNB PDF). '
                f'Demand rate {d_rate:.2f} {cur}/kW/month; cell energy priced at the flat proxy {e_rate:.4f} {cur}/kWh.')
    rows = se.md_rows(s['rule'], s['cells'], fac, month)
    if rows.empty:
        st.info(ev.na('no campaign row')); return
    b = rows[['method', 'md_kw', 'cell_kwh']].copy()
    b['Demand charge'] = b.md_kw * d_rate
    b['Cell energy charge (proxy)'] = b.cell_kwh * e_rate
    b['Partial bill'] = b['Demand charge'] + b['Cell energy charge (proxy)']
    base = b.set_index('method').loc['B2', 'Partial bill'] if 'B2' in set(b.method) else np.nan
    b['Δ vs B2'] = b['Partial bill'] - base
    b['Δ vs B2 (USD)'] = b['Δ vs B2'] * fx
    b['method'] = b.method.map(se.LABEL)
    fig = go.Figure()
    for col, color in (('Demand charge', ui.COLORS['import_']), ('Cell energy charge (proxy)', ui.COLORS['export'])):
        fig.add_trace(go.Bar(x=b.method, y=b[col], name=col, marker_color=color))
    fig.update_layout(**ui.PLOT, barmode='stack', height=320, title=f'Partial monthly bill components ({cur}, DERIVED)', yaxis_title=cur)
    st.plotly_chart(fig, width="stretch")
    st.dataframe(b.rename(columns={'method': 'Method', 'md_kw': 'Billed MD kW', 'cell_kwh': 'Cell kWh'}).style.format(precision=2),
                 hide_index=True, width="stretch")
    st.caption('PARTIAL bill (DERIVED): demand charge on the billed 30-min MD of facility + cell, plus cell energy at a flat proxy rate. '
               'Excluded: facility energy charge (identical for every method), fixed fees, ICPT/surcharges, taxes, export credit, ToU energy '
               'allocation of cell kWh (no load-time weights). Not a payable bill.')
    m = se.monthly(s['rule'], s['fx'], voltage, s['cells'], fac)
    if m.empty:
        st.info(ev.na('no saved FIN-B monthly rows')); return
    fig2 = go.Figure([go.Bar(x=m.month, y=m.demand_saving, name='Demand-charge saving', marker_color=ui.COLORS['import_']),
                      go.Bar(x=m.month, y=m.energy_saving, name='Energy saving', marker_color=ui.COLORS['export'])])
    fig2.update_layout(**ui.PLOT, barmode='relative', height=300, title=f'FIN-B saving by month, {fac} (B2 → P0-E1-Peak, {cur}; saved campaign rows)',
                       yaxis_title=cur)
    st.plotly_chart(fig2, width="stretch")
    with st.expander('Provenance'):
        st.write(f'Saving rows: `{paths.FINANCE[(s["rule"], s["fx"])]}/monthly.csv` (regenate.economics.fin_facility.build). '
                 'Demand saving = (B2 − P0-E1-Peak) MD increment × demand rate. Energy saving uses the DS06 paired equal-tardiness instance '
                 f'mean × instances per month (basis: "{m.energy_basis.iloc[0]}"), not the facility-run cell kWh above. Tariff flag: {m.tariff_flag.iloc[0]}.')


def _multicell_tab(s, voltage):
    rows = []
    for rule in ('general', 'tou'):
        for c in state.CELLS:
            r = se.md_reduction(rule, c)
            rows.append(dict(rule=rule, cells=c, **{k: r[k] for k in ('mean', 'lo', 'hi', 'n', 'cluster_wins', 'n_clusters')}))
    df = pd.DataFrame(rows)
    fig = go.Figure()
    for rule, color in (('general', ui.COLORS['sink']), ('tou', ui.COLORS['source'])):
        g = df[df.rule == rule]
        fig.add_trace(go.Scatter(x=g.cells, y=g['mean'], mode='lines+markers', name=state.RULES[rule], line=dict(color=color),
                                 error_y=dict(type='data', symmetric=False, array=g.hi - g['mean'], arrayminus=g['mean'] - g.lo)))
    one = df[(df.rule == s['rule']) & (df.cells == 1)]['mean'].iloc[0]
    fig.add_trace(go.Scatter(x=list(state.CELLS), y=[one * c for c in state.CELLS], mode='lines', name='1-cell × N (NOT used)',
                             line=dict(dash='dash', color='#999')))
    st.caption('D022: cells are scheduled independently; ToU gains need not scale linearly (SIM_DATA_PROFILE + unsynchronised MEASURED; DERIVED).')
    fig.update_layout(**ui.PLOT, height=340, title='Billed MD reduction B2 → P0-E1-Peak vs cells (simulated n-cell campaigns, factory-clustered 95% CI)',
                      xaxis_title='cells behind one meter', yaxis_title='kW', xaxis=dict(tickvals=list(state.CELLS)))
    st.plotly_chart(fig, width="stretch")
    st.caption('Each cell count is its own simulation (independent scheduling per cell behind one meter, not centralised AI scheduling). '
               'The dashed line shows why 1-cell results must not be scaled linearly.')
    t = df.assign(rule=df.rule.map(state.RULES)).rename(columns={'mean': 'kW', 'lo': 'CI lo', 'hi': 'CI hi', 'n': 'fac-months',
                                                                    'cluster_wins': 'factories won'})
    st.dataframe(t.style.format(precision=2), hide_index=True, width="stretch")
    st.subheader('Tariff scenarios')
    st.dataframe(se.tariff_availability(), hide_index=True, width="stretch")
    st.caption('TNB RP4 (Malaysia) is a geographic counterfactual for Korean DS07 factories, not their actual tariff. Vietnam EVN two-component '
               'trial is not payable; Vietnam actual and Singapore have no facility/finance campaign, so no bill is drawn for them.')


def _cost_inputs(s):
    st.markdown('**Scenario inputs**')
    c = st.columns(5)
    fx_mode = c[0].radio('FX source', [f'campaign {s["fx"]}', 'custom (DERIVED)'], key='p07_fxmode')
    fx = _fx_value(s['fx'])
    if fx_mode.startswith('custom'):
        fx = c[0].number_input('USD per MYR', min_value=0.01, max_value=1.0, value=round(1 / 4.06, 4), step=0.005, format='%.4f', key='p07_fx')
    real = c[1].slider('Realization factor', 0.0, 1.5, 1.0, 0.05, key='p07_real', help='Share of the modeled benefit realised on site (ASSUMED).')
    rows = st.session_state.get('p07_wpec_rows')
    if rows is not None and len(rows):
        x = fi.extra_costs(rows, s['cells'])
        extra, opex = x['extra_capex'], x['extra_opex']
        c[2].metric('Extra CAPEX (WP-EC file)', f'{extra:,.0f} USD'); c[3].metric('Support OPEX (WP-EC file)', f'{opex:,.0f} USD/yr')
        missing = x['missing']
    else:
        extra = c[2].number_input('Extra CAPEX (USD)', min_value=0.0, max_value=1e6, value=0.0, step=500.0, key='p07_extra',
                                  help='Installation, requalification… on top of the USD 4,220 base estimate.')
        opex = c[3].number_input('Support OPEX (USD/yr)', min_value=0.0, max_value=1e5, value=0.0, step=100.0, key='p07_opex')
        missing = [m for m in se.FIN_B_MISSING if not ((m == 'annual_support' and opex > 0) or (m != 'annual_support' and extra > 0))]
    rate = c[4].number_input('Discount rate (%)', min_value=0.0, max_value=30.0, value=8.0, step=0.5, key='p07_rate') / 100
    return fx, fx_mode.startswith('custom'), real, extra, opex, rate, missing


def _finance_tab(s, voltage):
    cl = se.clustered(s['rule'], s['fx'], voltage, s['cells'])
    if cl is None:
        st.info(ev.na('no saved FIN-B result for this tariff/cell count')); return
    fx, custom, real, extra, opex, rate, missing = _cost_inputs(s)
    try:
        sc = se.scenario(cl.annual_gross_local, fx, real, extra, opex, rate)
    except ValueError as exc:
        st.error(f'Invalid input: {exc}'); return
    lo = se.scenario(cl.annual_gross_local_lo, fx, real, extra, opex, rate)
    hi = se.scenario(cl.annual_gross_local_hi, fx, real, extra, opex, rate)
    k = st.columns(6)
    evx = ev.DERIVED + (' (custom FX)' if custom else '')
    ui.kpi(k[0], 'Modeled benefit', sc['gross_usd'], 'USD/yr', baseline='B2', scope=f'range {_fmt(lo["gross_usd"])}–{_fmt(hi["gross_usd"])}', evidence=evx, fmt='{:,.0f}')
    ui.kpi(k[1], 'Net after OPEX', sc['net_usd'], 'USD/yr', scope=f'OPEX {opex:,.0f}', evidence=evx, fmt='{:,.0f}')
    ui.kpi(k[2], 'CAPEX', sc['capex_usd'], 'USD', scope=f'4,220 base + {extra:,.0f}', evidence=ev.ASSUMED, fmt='{:,.0f}')
    ui.kpi(k[3], 'Payback', sc['payback_y'] if sc['finite_payback'] else 'no finite payback', 'years',
           scope=f'range {_fmt(hi["payback_y"], "{:.1f}")}–{_fmt(lo["payback_y"], "{:.1f}")} y', evidence=evx, fmt='{:.1f}')
    ui.kpi(k[4], f'NPV {se.HORIZON_Y} y', sc['npv_usd'], 'USD', scope=f'@ {rate:.1%}', evidence=evx, fmt='{:,.0f}')
    ui.kpi(k[5], '5-y CAPEX headroom', sc['headroom_5y'], 'USD', scope='5×net − CAPEX', evidence=evx, fmt='{:,.0f}')
    if not sc['finite_payback']:
        ui.show_chip('reject', 'Net benefit ≤ 0: no finite payback')
    if missing:
        ui.show_chip('warn', 'OPTIMISTIC — missing costs: ' + ', '.join(missing))
    elif st.session_state.get('p07_wpec_rows') is None:
        ui.show_chip('info', 'Costs are user-entered ASSUMED values, not WP-EC sourced')
    st.caption(f'Benefit definition: annual gross modeled saving of B2 → P0-E1-Peak (billed-demand charge + cell energy), annualised 12/7 from '
               f'7 DS07 months, factory-clustered mean (range = 95% cluster CI), converted at {fx:.4f} USD/MYR, × realization {real:.2f}. '
               f'Saved source rows exclude OPEX. Break-even realization for a 5-y payback: {_fmt(sc["breakeven_realization_5y"], "{:.2f}")}.')
    if not custom and real == 1 and extra == 0 and opex == 0 and abs(rate - 0.08) < 1e-12:
        ok = abs(sc['net_usd'] - cl.annual_net_usd) < 0.5 and abs(sc['npv_usd'] - cl.npv) < 0.5
        ui.show_chip('ok' if ok else 'reject', 'Reproduces saved campaign result (annual net, NPV)' if ok else 'Mismatch with saved campaign row')
    a, b = st.columns(2)
    split = pd.DataFrame({'part': ['Billed-demand charge', 'Cell energy'], 'MYR': [cl.annual_demand_local, cl.annual_energy_local]})
    share = cl.annual_demand_local / cl.annual_gross_local if cl.annual_gross_local else np.nan
    f1 = go.Figure(go.Bar(x=split.MYR, y=split.part, orientation='h', marker_color=[ui.COLORS['import_'], ui.COLORS['export']],
                          text=[f'{v:,.0f}' for v in split.MYR], textposition='auto'))
    f1.update_layout(**ui.PLOT, height=230, title=f'Where the benefit comes from: {share:.0%} billed demand', xaxis_title='MYR/yr')
    a.plotly_chart(f1, width="stretch")
    pf = se.per_factory(s['rule'], s['fx'], voltage, s['cells']).sort_values('annual_gross_local')
    if pf.empty: b.info('N/A ? D022 per-factory finance rows were not packaged.')
    vals = pf.annual_gross_local * fx * real - opex
    f2 = go.Figure(go.Bar(x=vals, y=pf.facility, orientation='h', marker_color=np.where(vals > 0, ui.COLORS['ok'], ui.COLORS['reject'])))
    f2.update_layout(**ui.PLOT, height=300, title='Net benefit per DS07 factory (USD/yr)', xaxis_title='USD/yr')
    b.plotly_chart(f2, width="stretch")
    # sensitivity: payback over extra CAPEX x realization
    caps = [0, 2000, 5000, 10000, 20000]; reals = [0.5, 0.75, 1.0, 1.25]
    z = [[se.scenario(cl.annual_gross_local, fx, r, x, opex, rate)['payback_y'] for x in caps] for r in reals]
    f3 = go.Figure(go.Heatmap(z=z, x=[f'+{x:,}' for x in caps], y=[f'{r:.2f}' for r in reals], colorscale='RdYlGn_r', zmin=0, zmax=15,
                              text=[[('∞' if not np.isfinite(v) else f'{v:.1f}') for v in row] for row in z], texttemplate='%{text}',
                              colorbar=dict(title='years')))
    f3.update_layout(**ui.PLOT, height=280, title=f'Payback sensitivity (years): extra CAPEX USD × realization; OPEX {opex:,.0f}/yr',
                     xaxis_title='extra CAPEX on top of 4,220', yaxis_title='realization')
    st.plotly_chart(f3, width="stretch")
    cells = []
    for c in state.CELLS:
        r = se.clustered(s['rule'], s['fx'], voltage, c)
        if r is not None:
            x = se.scenario(r.annual_gross_local, fx, real, extra, opex, rate)
            cells.append(dict(cells=c, net=x['net_usd'], payback=x['payback_y']))
    cdf = pd.DataFrame(cells)
    f4 = go.Figure(go.Bar(x=cdf.cells.astype(str), y=cdf.net, name='net USD/yr', marker_color=ui.COLORS['optimized'],
                          text=[('no payback' if not np.isfinite(p) else f'{p:.1f} y') for p in cdf.payback], textposition='outside'))
    f4.update_layout(**ui.PLOT, height=300, title='Net benefit and payback by cell count (same inputs)', xaxis_title='cells', yaxis_title='USD/yr')
    st.plotly_chart(f4, width="stretch")
    with st.expander('FIN-C comparator (conditional) and provenance'):
        from regenate.economics.fin_options import costs
        cfg = yaml.safe_load(paths.ECON_CFG.read_text(encoding='utf-8-sig'))
        cc, cm = costs(cfg['cases']['FIN-C'])
        fc = se.clustered(s['rule'], s['fx'], voltage, s['cells'], 'FIN-C')
        if fc is not None:
            xc = se.scenario(fc.annual_gross_local, fx, real, 0, opex, rate, base_capex=cc['capex'])
            st.write(f'FIN-C (full retrofit, baseline {"B1p-OPT"}): modeled benefit {xc["gross_usd"]:,.0f} USD/yr, known CAPEX {cc["capex"]:,.0f} USD '
                     f'(meters + server + converter/bus/safety ESTIMATES), payback {_fmt(xc["payback_y"], "{:.1f}")} y; missing: {", ".join(cm)}. Not preferred (D009).')
        st.write(f'FIN-B source: `{paths.FINANCE[(s["rule"], s["fx"])]}/clustered_summary.csv`, tariff `{se.TARIFF[(s["rule"], voltage)]}`, '
                 f'boundary {cl.boundary}, qualification {cl.qualification}, missing in source: {cl.missing}. '
                 'Formulas: net = gross × FX × realization − OPEX; payback = CAPEX / net (net > 0 only); NPV = net × annuity(rate, 10) − CAPEX.')
    out = pd.DataFrame([dict(scenario_id=f'FIN-B_{s["rule"]}_{voltage}_{s["cells"]}c', FIN_case='FIN-B', baseline='B2', policy='P0-E1-Peak',
                             cell_count=s['cells'], tariff=se.TARIFF[(s['rule'], voltage)], fx=fx, realization=real,
                             annual_bill_saving_usd=sc['gross_usd'], annual_incremental_opex_usd=opex, annual_net_usd=sc['net_usd'],
                             capex_usd=sc['capex_usd'], payback_years=sc['payback_y'], npv10_usd=sc['npv_usd'], discount_rate=rate,
                             capex_ceiling_3y=sc['capex_ceiling_3y'], capex_ceiling_5y=sc['capex_ceiling_5y'],
                             extra_cost_headroom_3y=sc['headroom_3y'], extra_cost_headroom_5y=sc['headroom_5y'],
                             benefit_range=f'{lo["gross_usd"]:.0f}-{hi["gross_usd"]:.0f}', coverage='70 factory-months, 10 DS07 factories',
                             assumptions='annualised 12/7; FX ' + ('custom DERIVED' if custom else 'campaign') + '; missing: ' + ';'.join(missing),
                             decision='OPTIMISTIC_BREAK_EVEN_ONLY' if missing else 'COSTED', evidence=evx)])
    st.download_button('Export scenario (CSV, WP-EC results schema)', out.to_csv(index=False), file_name='regenate_finb_scenario.csv', mime='text/csv')


def _wpec_tab(s):
    st.markdown('Upload a WP-EC `cost_model.csv` (schema: `docs/wp_ec_interface.md`, template `data/wp_ec/02_cost_model.csv`). '
                'Valid FIN-B rows replace the manual extra CAPEX/OPEX fields. The USD 4,220 base CAPEX is never counted twice.')
    up = st.file_uploader('cost_model.csv', type=['csv'], key='p07_upload')
    if up is None:
        st.session_state['p07_wpec_rows'] = None
        st.info('No WP-EC cost model loaded: installation, requalification and annual support stay MISSING (payback is optimistic).')
        return
    try:
        rows, errors = fi.validate(fi.read(up.getvalue()))
    except Exception as exc:                       # malformed CSV must not crash the page
        rows, errors = pd.DataFrame(), [f'cannot parse CSV: {exc}']
    if errors:
        st.session_state['p07_wpec_rows'] = None
        ui.show_chip('reject', f'Rejected: {len(errors)} error(s); manual inputs remain in use')
        st.write('\n'.join(f'- {e}' for e in errors))
        return
    st.session_state['p07_wpec_rows'] = rows
    x = fi.extra_costs(rows, s['cells'])
    ui.show_chip('ok', f'Accepted {len(rows)} FIN-B row(s)')
    st.write(f'For {s["cells"]} cell(s): extra CAPEX {x["extra_capex"]:,.0f} USD, support OPEX {x["extra_opex"]:,.0f} USD/yr; '
             f'excluded as already in base CAPEX: {x["excluded_in_base"] or "none"}; MISSING: {x["missing"] or "none"}.')
    st.dataframe(rows, hide_index=True, width="stretch")


def render():
    s = state.sel()
    voltage = st.radio('Supply voltage (TNB RP4)', ['MV', 'HV'], horizontal=True, key='p07_voltage',
                       help='Same simulated billed demand; only the tariff rates differ.')
    _header(s, voltage)
    st.caption('SIM_DATA_PROFILE cell(s) + MEASURED DS07 facility load, not synchronised; TNB tariff is a geographic counterfactual. '
               'Potential, not site savings. FIN-B = software on existing compatible shared-energy hardware; baseline B2.')
    tabs = st.tabs(['Facility demand', 'Monthly bill', 'Multi-cell & tariffs', 'FIN-B economics', 'WP-EC cost model'])
    with tabs[0]:
        _facility_tab(s)
    with tabs[1]:
        _bill_tab(s, voltage)
    with tabs[2]:
        _multicell_tab(s, voltage)
    with tabs[4]:
        _wpec_tab(s)
    with tabs[3]:
        _finance_tab(s, voltage)

# D022 facility results use independently scheduled cells; ToU gains need not scale linearly.
