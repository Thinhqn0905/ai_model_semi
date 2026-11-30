"""P03 Energy Management: before/after M0 ledger on one workload, balanced energy flow, baseline ladder (n=100)."""
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from core import replay, state, ui, svc_energy as se
from core.evidence import SIM_DATA, DERIVED, REPLAY, na

FLOWS = [('p_import', 'AC import at M0', 1), ('p_export', 'AC export at M0', -1), ('direct', 'Shared-link direct reuse', 1),
         ('self_use', 'In-rack self-use', 1), ('dump', 'Dumped', 1)]


def _series_fig(series):
    """series: {method: ledger DataFrame}. One row per flow, one coloured trace per method (both always drawn)."""
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.07,
                        subplot_titles=('M0 grid power: + import / − export (kW)', 'Reuse inside the cell (kW)',
                                        'Station source vs sink at DUT boundary (kW)'))
    for m, df in series.items():
        c = ui.METHOD_COLORS.get(m, '#333')
        fig.add_scatter(x=df.t_h, y=df.p_import, name=f'{m} import', line=dict(color=c, shape='hv'), row=1, col=1, legendgroup=m)
        fig.add_scatter(x=df.t_h, y=-df.p_export, name=f'{m} export', line=dict(color=c, dash='dot', shape='hv'), row=1, col=1, legendgroup=m)
        if replay.TOPOLOGY.get(m) == 'DC':      # no shared link in B1/B1p: not drawn (would be a fabricated zero)
            fig.add_scatter(x=df.t_h, y=df.direct, name=f'{m} direct reuse', line=dict(color=c, shape='hv'), row=2, col=1, legendgroup=m)
        if replay.TOPOLOGY.get(m) in ('DC', 'B1p'):
            fig.add_scatter(x=df.t_h, y=df.self_use, name=f'{m} in-rack self-use', line=dict(color=c, dash='dash', shape='hv'), row=2, col=1, legendgroup=m)
        fig.add_scatter(x=df.t_h, y=df.sink_kw, name=f'{m} sink (charging)', line=dict(color=c, shape='hv'), row=3, col=1, legendgroup=m)
        fig.add_scatter(x=df.t_h, y=-df.source_kw, name=f'{m} source (discharging)', line=dict(color=c, dash='dot', shape='hv'), row=3, col=1, legendgroup=m)
    fig.add_hline(y=20, line=dict(color=ui.COLORS['reject'], dash='dash'), annotation_text='AFE 20 kW', row=1, col=1)
    fig.update_xaxes(title_text='time from workload start (h)', row=3, col=1)
    fig.update_layout(height=720, hovermode='x unified', **ui.PLOT)
    return fig


def _sankey_fig(totals, title):
    labels, src, tgt, val, imb = se.sankey(totals)
    color = ['#0F2233'] + [ui.COLORS['reject'] if 'shortfall' in l else ui.COLORS['source'] if 'recovered' in l or 'export' in l
                           else ui.COLORS['sink'] if 'import' in l or 'charge' in l else ui.COLORS['na'] for l in labels[1:]]
    fig = go.Figure(go.Sankey(node=dict(label=[f'{l}' for l in labels], color=color, pad=14, thickness=14),
                              link=dict(source=src, target=tgt, value=val, hovertemplate='%{value:.2f} kWh<extra></extra>'),
                              valueformat='.2f', valuesuffix=' kWh'))
    fig.update_layout(title=title, height=360, margin=dict(l=10, r=10, t=40, b=10))
    return fig, imb


def render():
    s = state.sel()
    inst_id, base, pol = s['instance'], s['comparator'], s['policy']
    tabs = st.tabs(['Before / after on this workload', 'Energy-flow balance', 'Baseline ladder (n = 100)'])

    with tabs[0]:
        st.caption(f'Workload **{inst_id}** · comparator **{ui.METHOD_LABEL.get(base, base)}** vs **{ui.METHOD_LABEL[pol]}** · '
                   'same instance, same measured DS05 cycles, same ledger. Re-rendered from archived schedules '
                   f'(campaign {se.CID}); totals verified against results.csv.')
        series, tots, ok = {}, {}, {}
        for m in (base, pol):
            out = replay.ledger_series(se.CID, inst_id, m)
            v = replay.verify(se.CID, inst_id, m)
            if out is not None:
                series[m], tots[m] = out
                ok[m] = bool(v and v['ok'])
        if len(series) < 2:
            st.warning(na(f'schedule for {[m for m in (base, pol) if m not in series]} not archived for {inst_id}'))
        cols = st.columns(5)
        if base in tots and pol in tots:
            b, p = tots[base], tots[pol]
            ui.kpi(cols[0], 'Net grid energy (M0)', b['net_kwh'] - p['net_kwh'], 'kWh saved', base, 'this workload, 1 instance', SIM_DATA)
            ui.kpi(cols[1], 'Peak import (M0)', b['peak_import_kw'] - p['peak_import_kw'], 'kW lower', base, 'this workload; negative = P0 higher', SIM_DATA)
            ui.kpi(cols[2], 'Direct reuse (shared link)', p['direct_reuse_kwh'], 'kWh', '', pol, SIM_DATA)
            ui.kpi(cols[3], 'Matching ratio', p['direct_reuse_kwh'] / p['recoverable_kwh'] if p['recoverable_kwh'] > 0 else na('no recoverable'),
                   '', '', f'{pol}: direct / recoverable', DERIVED, fmt='{:.1%}')
            ui.kpi(cols[4], 'Replay check', 'match' if all(ok.values()) else 'MISMATCH', '', '', 'vs archived results.csv', REPLAY, fmt='{}')
            st.plotly_chart(_series_fig(series), width='stretch')
            rows = [{'method': m, 'import kWh': t['import_kwh'], 'export kWh': t['export_kwh'], 'net kWh': t['net_kwh'],
                     'peak import kW': t['peak_import_kw'], 'self-use kWh': t['self_use_kwh'],
                     'direct reuse kWh': t['direct_reuse_kwh'] if replay.TOPOLOGY.get(m) == 'DC' else None,
                     'recoverable kWh': t['recoverable_kwh'], 'dump kWh': t['dump_kwh'], 'loss kWh': t['loss_kwh'],
                     'AFE shortfall slots': t['afe_violation_steps']} for m, t in tots.items()]
            st.dataframe(pd.DataFrame(rows).set_index('method').round(3), width='stretch')
            st.caption('kW = instantaneous power per 15-min slot; kWh = energy integrated over the workload (Σ kW·0.25 h). '
                       'Blank direct reuse = no shared link in that topology (not zero). One instance: no confidence interval; '
                       'a single workload can go either way (see the n = 100 ladder tab for the paired mean and CI).')
        st.warning('Resolution caveat (inference): these traces use the archived 15-min scoring grid. Re-rendered at the native '
                   '1-min DS05 resolution, in-station self-use nearly vanishes and peaks rise — see "Resolution sensitivity" in the '
                   'Baseline ladder tab.')
        ui.evidence_note(SIM_DATA, REPLAY)

    with tabs[1]:
        st.caption('Per-schedule energy balance at the cell boundary from the backend ledger: inputs = outputs (imbalance shown). '
                   'Flows with zero energy are not drawn.')
        cols = st.columns(2)
        for c, m in zip(cols, (base, pol)):
            if m in tots:
                fig, imb = _sankey_fig(tots[m], ui.METHOD_LABEL.get(m, m))
                c.plotly_chart(fig, width='stretch')
                c.caption(f'Balance check: |in − out| = {abs(imb):.2e} kWh. Internal routes: in-rack self-use '
                          f'{tots[m]["self_use_kwh"]:.2f} kWh' + (f', shared-link direct {tots[m]["direct_reuse_kwh"]:.2f} kWh'
                                                                    if replay.TOPOLOGY.get(m) == 'DC' else ', no shared link') + '.')
            else:
                c.info(na(f'no archived schedule for {m}'))
        ui.evidence_note(SIM_DATA, DERIVED)

    with tabs[2]:
        lad = se.ladder()
        st.caption(f'Campaign {se.LADDER_CID}: 100 paired DS06 instances, Run 4 default engine (E1 limits). Means per instance.')
        fig = go.Figure(go.Bar(x=list(lad.index), y=lad.net_kwh, hovertext=[ui.METHOD_LABEL.get(m, m) for m in lad.index],
                               marker_color=[ui.METHOD_COLORS.get(m) for m in lad.index], text=lad.net_kwh.round(2), textposition='outside',
                               cliponaxis=False))
        fig.update_layout(height=320, yaxis_title='net M0 kWh / instance', yaxis_range=[0, lad.net_kwh.max() * 1.18], **ui.PLOT)
        st.plotly_chart(fig, width='stretch')
        show = lad.drop(columns='n').rename(columns={'net_kwh': 'net kWh', 'import_kwh': 'import kWh', 'export_kwh': 'export kWh',
                                   'peak_import_kw': 'peak kW', 'TT_h': 'tardiness h', 'direct_reuse_kwh': 'direct reuse kWh',
                                   'violation_steps': 'viol. steps', 'instances_with_violation': 'viol. instances',
                                   'R_match': 'matching ratio'}).round(3)
        for c in ('direct reuse kWh', 'matching ratio'):    # no shared link: say so instead of a blank/None/0
            show[c] = show[c].map(lambda v: 'n/a (no link)' if v != v else f'{v:.3f}')
        st.dataframe(show, width='stretch')
        st.caption('Means over n = 100 paired instances. B1 = regen-to-AC FIFO, B1p-OPT = in-rack reuse optimised, B2 = shared DC FIFO, '
                   'P0 = P0-E1-Peak (ReGenATE), ORACLE = perfect foresight (not deployable). Violations are counted as violating STEPS '
                   'and as INSTANCES separately (B2: 13 steps in 9 of 100 instances). Matching ratio = Σ direct reuse / Σ recoverable.')

        st.subheader('What each layer adds (paired, 95 % bootstrap CI)')
        dec = se.paired_rows(se.DECOMPOSITION)
        figd = go.Figure(go.Bar(x=dec.step, y=dec['mean'], error_y=dict(type='data', symmetric=False, array=dec.hi - dec['mean'],
                                arrayminus=dec['mean'] - dec.lo), marker_color=['#8A94A6', '#E0A458', '#1B9E77', '#2F6FB3'],
                                hovertext=dec.layer))
        figd.update_layout(height=320, yaxis_title='kWh saved per instance', **ui.PLOT)
        st.plotly_chart(figd, width='stretch')
        st.dataframe(dec.drop(columns='n').rename(columns={'mean': 'kWh saved', 'lo': 'CI low', 'hi': 'CI high', 'wins': 'wins /100'})
                     .round(3), width='stretch', hide_index=True,
                     column_config={'layer': st.column_config.TextColumn(width='large')})
        tot = se.paired_rows([('B1', 'P0', '')]).iloc[0]
        st.info(f'B1 → P0 = {tot["mean"]:.3f} kWh/instance is **topology plus scheduling**, not a software-only result: '
                f'{dec["mean"][0]:.2f} kWh comes from in-rack reuse that vendor equipment already provides, '
                f'{dec["mean"][1]:.2f} kWh from the shared DC topology with FIFO, and **{dec["mean"][2]:.3f} kWh** '
                f'[{dec.lo[2]:.3f}, {dec.hi[2]:.3f}] from ReGenATE scheduling on the same shared DC (FIN-B software comparison). '
                'Layers are paired differences on one campaign; production parity across layers is not verified.')
        eq = se.equal_tt('B2', 'P0')
        if eq and eq['paired']:
            p = eq['paired']
            st.warning(f'Tardiness: P0 mean {lad.TT_h.get("P0", float("nan")):.2f} h vs {lad.TT_h.get("B2", float("nan")):.2f} h for '
                       f'FIFO/one-shot methods (one-shot methods know true durations). P0 has equal tardiness to B2 on '
                       f'{eq["n_equal"]}/{eq["n_total"]} instances; on that equal-production subset B2 → P0 = {p["mean"]:.3f} kWh '
                       f'[{p["lo"]:.3f}, {p["hi"]:.3f}].')
        _resolution_section()
        ui.evidence_note(SIM_DATA, DERIVED)


def _resolution_section():
    with st.expander('Resolution sensitivity — DERIVED lead check (limitation of the archived 15-min scoring)', expanded=True):
        d = se.resolution_check()
        if d is None:
            st.info(na('data/derived/resolution_check.csv not available'))
            return
        means, pairs = se.resolution_summary(d)
        n = d.i.nunique()
        st.markdown(f'The **same archived schedules** ({n} workloads, campaign {se.CID}) were re-rendered with the backend\'s own '
                    '`render_traces` at **1-min** (native DS05 resolution) instead of the **15-min** grid used to score every '
                    'archived campaign. Archived KPIs elsewhere on this page are unchanged.')
        cols = st.columns(4)
        r = pairs.set_index(['resolution', 'step'])
        for c, (res, step) in zip(cols, [('15min', 'B2 → P0'), ('1min', 'B2 → P0'), ('15min', 'B1 → P0'), ('1min', 'B1 → P0')]):
            if (res, step) in r.index:
                x = r.loc[(res, step)]
                ui.kpi(c, f'{step} net energy @ {res}', x['mean'], 'kWh saved', step.split(' ')[0],
                       f'95 % CI [{x.lo:.3f}, {x.hi:.3f}] · {int(x.wins)}/{int(x.n)} wins', DERIVED)
        fig = make_subplots(rows=1, cols=3, subplot_titles=('Net M0 kWh / instance', 'Peak import kW', 'In-station self-use kWh'))
        for k, col in enumerate(('net', 'peak', 'self'), start=1):
            for res, colr in (('15min', '#8A94A6'), ('1min', '#0F2233')):
                fig.add_bar(x=means.index, y=means[(col, res)], name=res, marker_color=colr, showlegend=(k == 1), row=1, col=k)
        fig.update_layout(height=320, barmode='group', **ui.PLOT)
        st.plotly_chart(fig, width='stretch')
        tbl = means.copy()
        tbl.columns = [f'{a} @ {b}' for a, b in tbl.columns]
        tbl = tbl.rename(columns=lambda c: c.replace('net', 'net kWh').replace('peak', 'peak kW').replace('self', 'self-use kWh')
                         .replace('afe_steps', 'AFE-shortfall steps'))
        st.dataframe(tbl.round(3), width='stretch')
        st.markdown(
            '**Reading (inference, not a new result):** at 15 min a bin can mix charging and discharging minutes of the same '
            'station, so the ledger nets them as "in-rack self-use" (13.67 → 0.41 kWh/instance at 1 min). Much of the '
            'archived in-rack reuse is therefore an averaging artifact, peaks are understated, and AFE-shortfall steps appear at '
            '1 min (counted in 1-min steps, not comparable to 15-min steps). The ReGenATE software increment B2 → P0 is not robust '
            'to resolution: positive at 15 min, negative with a CI including zero at 1 min. The schedules were optimised on the '
            '15-min grid; a 1-min-optimised plan was not run (research freeze), so this bounds the scoring, not the optimiser.')
        st.caption(f'Source: data/derived/resolution_check.csv (lead, DERIVED; SIM_DATA_PROFILE inputs). n = {n} paired workloads; '
                   'paired 95 % bootstrap CI, 10 000 resamples, seed 0.')
