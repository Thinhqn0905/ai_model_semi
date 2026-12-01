"""P02 Test Cell Monitoring: 8-station replay of one archived schedule. Replay only; no sensor data is written."""
import html
import plotly.graph_objects as go
import streamlit as st
from core import replay, state, ui, svc_energy as se
from core.evidence import SIM_DATA, MEASURED, REPLAY, na

STATE_STYLE = {'charging': ('sink', '▼', 'Charging (sink)'), 'discharging': ('source', '▲', 'Discharging (source)'),
               'rest': ('warn', '‖', 'Rest (in test, 0 kW)'), 'idle': ('na', '○', 'Idle (no job)')}
METERS = [('M0', 'AC boundary of the cell: import/export kW', 'available', SIM_DATA),
          ('M1', 'Shared DC link V/I', 'modeled', 'bus twin, ASSUMED parameters'),
          ('M2a', 'DUT input per station (charge power)', 'available', SIM_DATA),
          ('M2b', 'DUT output per station (recovered power)', 'available', SIM_DATA),
          ('M3', 'Thermal / auxiliary loads', 'unavailable', 'DS06 has no auxiliary data'),
          ('M4', 'MES/ATE interface (recipe, start/end events)', 'unavailable', 'proposed interface, not connected')]
SPEEDS = {'1×': 1, '2×': 2, '4×': 4}


def _card(r, k_label):
    kind, icon, text = STATE_STYLE[r['state']]
    color = ui.COLORS[kind]
    job = f"job {r['job_id']} · {html.escape(str(r['use_case']))}" if r['job_id'] is not None else 'no job'
    prog = f"{r['progress']:.0%}" if r['progress'] is not None else '—'
    v = f"{r['module_v']:.2f} V" if r['module_v'] is not None else 'N/A'
    t = f"{r['amb_t']:.1f} °C" if r['amb_t'] is not None else 'N/A'
    bar = int(100 * (r['progress'] or 0))
    return (f'<div class="rg-card" style="border-left:5px solid {color}">'
            f'<div class="lbl">Station S{r["station"] + 1} · 6 kW modeled</div>'
            f'<div style="font-weight:600;color:{color}">{icon} {text}</div>'
            f'<div class="val">{r["signed_kw"]:+.2f} <span class="unit">kW</span></div>'
            f'<div class="meta">{job} · progress {prog}</div>'
            f'<div style="background:#EEF2F7;height:5px;border-radius:3px"><div style="width:{bar}%;height:5px;background:{color};border-radius:3px"></div></div>'
            f'<div class="meta">module V {v} · ambient {t} <span title="DS05 measured single-module telemetry">(MEASURED)</span> · current N/A</div>'
            f'</div>')


def _station_fig(tr, k):
    signed = tr['p_in'] - tr['p_rec']
    x = [i * tr['dt_h'] for i in range(signed.shape[1])]
    fig = go.Figure(go.Heatmap(z=signed, x=x, y=[f'S{s + 1}' for s in range(signed.shape[0])], zmid=0,
                               colorscale=[[0, ui.COLORS['source']], [0.5, '#F5F7FA'], [1, ui.COLORS['sink']]],
                               colorbar=dict(title='kW<br>+charge<br>−discharge'), hovertemplate='%{y} t=%{x:.2f} h: %{z:.2f} kW<extra></extra>'))
    fig.add_vline(x=k * tr['dt_h'], line=dict(color='#0F2233', width=2))
    fig.update_layout(height=290, title='Station power at the DUT boundary (M2a − M2b)', xaxis_title='h', **ui.PLOT)
    return fig


def _m0_fig(df, k):
    fig = go.Figure()
    fig.add_scatter(x=df.t_h, y=df.p_import, name='AC import (M0)', line=dict(color=ui.COLORS['import_'], shape='hv'))
    fig.add_scatter(x=df.t_h, y=-df.p_export, name='AC export (M0, shown −)', line=dict(color=ui.COLORS['export'], shape='hv'))
    fig.add_scatter(x=df.t_h, y=df.direct, name='Shared-link direct reuse', line=dict(color=ui.COLORS['direct'], dash='dash', shape='hv'))
    fig.add_hline(y=20, line=dict(color=ui.COLORS['reject'], dash='dot'), annotation_text='AFE 20 kW')
    fig.add_vline(x=k * (df.t_h.iloc[1] - df.t_h.iloc[0]), line=dict(color='#0F2233', width=2))
    fig.update_layout(height=290, title='Cell boundary M0 (kW)', xaxis_title='h', hovermode='x unified', **ui.PLOT)
    return fig


def render():
    s = state.sel()
    inst_id = s['instance']
    c1, c2 = st.columns([2, 3])
    method = c1.radio('Schedule replayed', (s['policy'], s['comparator']), horizontal=True, key='p02_method',
                      format_func=lambda m: ui.METHOD_LABEL.get(m, m))
    tr = replay.traces(se.CID, inst_id, method)
    if tr is None:
        st.warning(na(f'no archived schedule for {method} on {inst_id}'))
        return
    df, tot = replay.ledger_series(se.CID, inst_id, method)
    K = tr['p_in'].shape[1]
    st.session_state.setdefault('p02_k', 0)
    st.session_state.setdefault('p02_play', False)
    if st.session_state.get('p02_key') != (inst_id, method):         # new workload: rewind, stop
        st.session_state.update(p02_k=se.first_active_slot(inst_id, method), p02_play=False, p02_key=(inst_id, method))
    st.session_state.p02_k = min(st.session_state.p02_k, K - 1)
    c2.caption(f'{ui.METHOD_LABEL.get(method, method)} on {inst_id}: archived schedule (campaign {se.CID}) re-rendered on measured '
               f'DS05 cycles. **Replay** — {K} slots × 15 min. Telemetry is not recorded.')

    with st.expander('Measurement points (M0–M4)', expanded=False):
        st.markdown(' '.join(ui.chip({'available': 'ok', 'modeled': 'warn', 'unavailable': 'na'}[a], f'{m}: {a}') for m, _, a, _ in METERS),
                    unsafe_allow_html=True)
        st.table([{'point': m, 'location': d, 'status': a, 'source': e} for m, d, a, e in METERS])

    def _set(k):
        st.session_state.p02_k = max(0, min(K - 1, k))

    def _toggle():
        st.session_state.p02_play = not st.session_state.p02_play
        if st.session_state.p02_play and st.session_state.p02_k >= K - 1:
            st.session_state.p02_k = 0

    # Play/pause and speed live outside the fragment: changing them reruns the app so the fragment timer is rebuilt.
    p = st.columns([1.4, 1.4, 9])
    p[0].button('⏸ Pause' if st.session_state.p02_play else '▶ Play', key='p02_toggle', on_click=_toggle, width='stretch')
    p[1].selectbox('Speed', list(SPEEDS), key='p02_speed', label_visibility='collapsed')

    @st.fragment(run_every=1.0 if st.session_state.p02_play else None)
    def live():
        if st.session_state.p02_play:
            _set(st.session_state.p02_k + SPEEDS[st.session_state.p02_speed])
            if st.session_state.p02_k >= K - 1:
                st.session_state.p02_play = False      # stops at the end; timer ends on the next full rerun
        k = st.session_state.p02_k
        b = st.columns([1, 1, 1, 10])
        b[0].button('⏮', help='Rewind', key='p02_rw', on_click=_set, args=(0,), width='stretch')
        b[1].button('◀', help='Step back one slot', key='p02_back', on_click=_set, args=(k - 1,), width='stretch')
        b[2].button('▶|', help='Step forward one slot', key='p02_fwd', on_click=_set, args=(k + 1,), width='stretch')
        b[3].slider('Seek (slot)', 0, K - 1, key='p02_k', label_visibility='collapsed', format='slot %d')
        t = k * tr['dt_h']
        row = df.iloc[k]
        ui.show_chip('info', f't = {t:.2f} h  (slot {k + 1}/{K})  ·  {"PLAYING" if st.session_state.p02_play else "PAUSED"}')
        cols = st.columns(4)
        ui.kpi(cols[0], 'AC import now (M0)', float(row.p_import), 'kW', '', f'peak {tot["peak_import_kw"]:.2f} kW', SIM_DATA)
        ui.kpi(cols[1], 'AC export now (M0)', float(row.p_export), 'kW', '', 'returned to grid', SIM_DATA)
        ui.kpi(cols[2], 'Direct reuse now', float(row.direct) if replay.TOPOLOGY.get(method) == 'DC' else na('no shared link'),
               'kW', '', 'station → station', SIM_DATA)
        ui.kpi(cols[3], 'Cell load', f'{row.sink_kw:.1f} / 48', 'kW', '', 'sink at DUT vs modeled capacity', SIM_DATA, fmt='{}')
        states = se.station_states(inst_id, method, k)
        st.markdown(' '.join(ui.chip(STATE_STYLE[x][0], f'{STATE_STYLE[x][2]}: '
                                     f'{sum(r["state"] == x for r in states)}') for x in STATE_STYLE),
                    unsafe_allow_html=True)
        for r0 in (0, 4):
            cc = st.columns(4)
            for c, r in zip(cc, states[r0:r0 + 4]):
                c.markdown(_card(r, k), unsafe_allow_html=True)
        g = st.columns(2)
        g[0].plotly_chart(_station_fig(tr, k), width='stretch', key=f'p02_st_{k}')
        g[1].plotly_chart(_m0_fig(df, k), width='stretch', key=f'p02_m0_{k}')

    live()
    st.caption('Sign: + = station charging (sink, M2a), − = discharging (source, M2b). Module V / ambient T: MEASURED DS05 '
               'single-module telemetry of the replayed cycle (not station-level). Current, M1 bus V/I, M3 and M4 are not recorded '
               'for this workload; M1 is available only as a modeled bus-twin screen (Electrical Safety page).')
    ui.evidence_note(SIM_DATA, MEASURED, REPLAY)
