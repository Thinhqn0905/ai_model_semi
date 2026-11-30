"""P01 Control Center: scenario, readiness, evidence-labelled KPIs, energy-flow status, shortcuts. No raw tables here."""
import plotly.graph_objects as go
import streamlit as st
from core import data, export, state, svc_overview as ov, ui
from core.evidence import SIM_DATA

SHORTCUTS = [('p02_monitoring', 'Replay cell'), ('p04_scheduling', 'Schedule & approve'),
             ('p06_safety', 'Safety pass / fail'), ('p07_economics', 'Bill & payback'), ('p08_research', 'Evidence & limits')]


def _page(url):
    """Page object matching the one registered in app.py (callable pages are matched by url_path)."""
    import app
    title, icon = next((t, i) for m, t, i in app.PAGES if m == url)
    return st.Page(lambda: None, title=title, icon=icon, url_path=url)


def _flow(method):
    """Balanced flow of the stations' recovered energy for one method (campaign mean per instance)."""
    g = data.results(ov.ENGINE)
    g = g[g.method == method][['recoverable_kwh', 'self_use_kwh', 'direct_reuse_kwh', 'import_kwh', 'export_kwh']].mean()
    rest = max(g.recoverable_kwh - g.self_use_kwh - g.direct_reuse_kwh, 0.0)
    fig = go.Figure(go.Sankey(
        node=dict(label=[f'Station discharge {g.recoverable_kwh:.1f}', f'In-station reuse {g.self_use_kwh:.1f}',
                         f'Shared-link reuse {g.direct_reuse_kwh:.1f}', f'AFE export / dump / losses {rest:.1f}'],
                  color=[ui.COLORS['source'], ui.COLORS['nominal'], ui.COLORS['direct'], ui.COLORS['warn']], pad=18),
        link=dict(source=[0, 0, 0], target=[1, 2, 3], value=[g.self_use_kwh, g.direct_reuse_kwh, rest],
                  color=['rgba(138,148,166,.45)', 'rgba(27,158,119,.45)', 'rgba(201,138,0,.35)'])))
    fig.update_layout(height=230, margin=dict(l=5, r=5, t=30, b=5), font_size=12,
                      title=dict(text=f'{ui.METHOD_LABEL.get(method, method)} — kWh/instance', font_size=13))
    return fig, g


def render():
    s = state.sel()
    st.markdown(f'**Scenario** — {state.scenario_text()}  \nKPIs below use the Run 4 default-engine campaign (n=100 paired DS06 workloads) '
                'for the cell, and the facility/finance campaigns for the selected cells and tariff rule. Change the sidebar to update them.')
    k = {x['key']: x for x in ov.kpis(s)}

    st.subheader('Test cell (per DS06 workload)')
    cols = st.columns(4)
    for col, key in zip(cols, ('net_kwh', 'peak_import_kw', 'r_match', 'violations')):
        x = k[key]
        ci = f"95 % CI [{x['lo']:.3f}, {x['hi']:.3f}]" if isinstance(x.get('lo'), float) else ''
        ui.kpi(col, x['label'], x['value'], x['unit'], x['baseline'], ' · '.join(y for y in (ci, x['scope']) if y), x['evidence'],
               fmt='{:,.0f}' if key == 'violations' else '{:,.1f}' if key == 'r_match' else '{:,.3f}')
    if s['comparator'] == 'B1':
        st.caption('B1 → P0 includes the existing in-rack/vendor reuse and the shared DC topology; the software-only increment on an '
                   'existing shared DC is B2 → P0 (FIN-B). See Research & Validation → decomposition.')

    st.subheader('Facility, AI advisory and economics')
    cols = st.columns(4)
    for col, key in zip(cols, ('md', 'eta_T1', 'eta_T2', 'finb')):
        x = k[key]
        ci = f"range [{x['lo']:,.2f}, {x['hi']:,.2f}]" if isinstance(x.get('lo'), float) else ''
        ui.kpi(col, x['label'], x['value'], x['unit'], x['baseline'], ' · '.join(y for y in (ci, x['scope']) if y), x['evidence'],
               fmt='{:,.0f}' if key == 'finb' else '{:,.1f}' if key.startswith('eta') else '{:,.2f}')
    st.caption('Billed MD is a 30-minute monthly maximum at the facility meter, not the instantaneous cell peak. FIN-B annual benefit '
               'is a site-level annual figure and is never added to per-instance kWh. AI is advisory only: it does not drive the scheduler.')

    st.subheader('Energy-flow status (recovered energy, campaign mean)')
    c1, c2 = st.columns(2)
    for col, m in ((c1, s['comparator']), (c2, 'P0')):
        fig, g = _flow(m)
        col.plotly_chart(fig, width='stretch', key=f'flow_{m}_{col is c1}')
        col.caption(f'M0 grid import {g.import_kwh:.2f} kWh, export {g.export_kwh:.2f} kWh per instance · {SIM_DATA}')
    ui.show_chip('warn', 'Resolution limitation')
    st.caption('Archived values are scored on the 15-minute campaign grid. Re-scoring the same schedules at the native 1-minute DS05 '
               'resolution (DERIVED, 50 workloads, data/derived/resolution_check.csv) lowers in-station reuse from 13.67 to 0.41 kWh per '
               'instance: most of the "in-station reuse" flow is an averaging artifact. Frozen campaign numbers are kept; see '
               'Energy Management → ladder → resolution sensitivity and known_limitations.md.')

    st.subheader('Demo shortcuts')
    cols = st.columns(len(SHORTCUTS))
    for col, (url, label) in zip(cols, SHORTCUTS):
        col.page_link(_page(url), label=label)

    st.subheader('Data readiness')
    rd = ov.readiness()
    icon = lambda s: 'ok' if s.startswith('PRESENT') else 'reject' if s == 'MISSING' else 'warn'
    st.markdown(' '.join(ui.chip(icon(r.status), f'{r.input}: {r.status}') for r in rd.itertuples()), unsafe_allow_html=True)
    with st.expander('Readiness details'):
        st.dataframe(rd, hide_index=True, width='stretch')

    md, csv = export.build(s, list(k.values()), ov.LIMITATIONS)
    c1, c2 = st.columns(2)
    c1.download_button('Export scenario report (Markdown)', md, file_name='regenate_scenario_report.md', mime='text/markdown')
    c2.download_button('Export scenario KPIs (CSV)', csv, file_name='regenate_scenario_kpis.csv', mime='text/csv')
