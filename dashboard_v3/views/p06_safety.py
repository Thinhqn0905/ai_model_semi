"""P06 Electrical Safety — E1 limits, screening of archived schedules, release rule, campaign evidence (kept separate)."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from core import data, replay, state, svc_safety, ui
from core.evidence import SIM_DATA, ASSUMED, REPLAY, DERIVED

CUR = 'CURRENT — sidebar workload'


def _limits():
    p = replay.elec_params()
    k = st.columns(5)
    ui.kpi(k[0], 'AFE import limit (scored)', p.P_afe_max, 'kW DC', scope='hard limit', evidence=ASSUMED, fmt='{:.0f}')
    ui.kpi(k[1], 'AFE planning margin', svc_safety.PLAN_MARGIN_AFE, 'kW DC', scope='plan only (D021)', evidence=ASSUMED, fmt='{:.0f}')
    ui.kpi(k[2], 'Shared bus throughput', p.P_bus_max, 'kW', scope='hard limit', evidence=ASSUMED, fmt='{:.0f}')
    ui.kpi(k[3], 'Net residual step', p.dP_step_max, 'kW/slot', scope='planning constraint only', evidence=ASSUMED, fmt='{:.0f}')
    ui.kpi(k[4], 'Twin bus window', '380–420', 'V · 80 A', scope='dynamic screen', evidence=ASSUMED)
    st.caption('All limits are DS06 benchmark assumptions (D007/D019), not Chroma ratings. The screen checks modelled traces; '
               '**independent electrical protection (AFE current limit, station derating, breakers) remains required and is not replaced** (D012). '
               'Engineer approval can never override a failed hard limit.')


def _case_picker():
    s = state.sel()
    opts = list(svc_safety.CASES) + [CUR]
    case = st.radio('Screening case', opts, key='p06_case', horizontal=True)
    if case == CUR:
        method = st.radio('Schedule', ['P0', s['comparator']], key='p06_method', horizontal=True,
                          format_func=lambda m: ui.METHOD_LABEL.get(m, m))
        return 'run4_v2_e1_peak_b', s['instance'], method
    return svc_safety.CASES[case]


def _case(cid, inst, method):
    row = svc_safety.archived(cid, inst, method)
    with st.spinner('Re-rendering archived schedule and running the screen (existing backend)…'):
        res, reason = svc_safety.safe_screen(cid, inst, method)
    status, head, detail = svc_safety.release(res, reason)
    ui.show_chip(status, head)
    st.caption(detail)
    c = st.columns(4)
    if row:
        ui.kpi(c[0], 'Archived violations', int(row['violations']), 'step(s)', scope=f'{cid}', evidence=REPLAY, fmt='{:d}')
        ui.kpi(c[1], 'Archived M0 peak import', row['peak_import_kw'], 'kW AC', scope='AFE saturated (=20/0.97)' if svc_safety.afe_saturated(row) else '',
               evidence=REPLAY, fmt='{:,.2f}')
        ip = row.get('initial_plan')
        ui.kpi(c[2], 'Initial / fallback plan', ip if isinstance(ip, str) else 'N/A — not recorded',
               scope='FIFO is never labelled SAFE' if isinstance(ip, str) and 'fifo' in ip else '', evidence=REPLAY)
        nr = row.get('n_replans')
        ui.kpi(c[3], 'Replans / rejected', f"{int(nr)} / {int(row.get('n_rejected', 0))}" if pd.notna(nr) else 'N/A — one-shot or FIFO', evidence=REPLAY)
    else:
        ui.kpi(c[0], 'Archived result', 'N/A — no archived row', evidence=REPLAY)
    st.caption(f'Workload {inst} · method {method} · campaign {cid}. KPIs above are the archived campaign state; the checks below are '
               're-computed now from the archived schedule with the same backend (ledger + bus twin) — nothing was re-optimised.')
    if res is None:
        return
    f = svc_safety.bus_frame(cid, inst, method)
    def observed(x):
        if x['limit_name'].startswith('AFE import'):     # screening.py reports DC-side AFE demand; M0 AC peak shown for reference
            ac = f", M0 AC peak {row['peak_import_kw']:,.2f}" if row is not None else ''
            return f"{x['observed_value']:,.2f} kW DC demand{ac}"
        return x['observed_value'] if isinstance(x['observed_value'], str) else f"{x['observed_value']:,.2f} {x['unit']}"
    rows = [dict(check=('✔ ' if x['passed'] else ('⚠ ' if x.get('advisory') else '✖ ')) + x['limit_name'],
                 limit='—' if x['limit_value'] is None else f"{x['limit_value']:g} {x['unit']}",
                 observed=observed(x),
                 result='advisory (not scored)' if x.get('advisory') else ('pass' if x['passed'] else 'FAIL'), reason=x['reason'])
            for x in res['checks']]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width='stretch',
                 column_config={'check': st.column_config.TextColumn(width='medium'), 'observed': st.column_config.TextColumn(width='medium'),
                                'reason': st.column_config.TextColumn(width='large')})
    st.caption('Step limit: the MILP enforces |Δ net residual demand| ≤ 10 kW per slot on the **recipe (planning) profiles**. Realised '
               'traces deviate from the recipe, so the observed step can exceed 10 kW; the campaign does not score it, so it is shown '
               'as advisory and never used to accept or reject. AFE limit is checked on the DC side (AFE import + shortfall vs 20 kW).')
    p = replay.elec_params()
    fig = go.Figure()
    fig.add_scatter(x=f.t_h, y=f['AFE demand (DC side)'], name='AFE demand (DC side)', line=dict(color=ui.COLORS['import_'], shape='hv'))
    fig.add_scatter(x=f.t_h, y=f['Residual DC source'], name='Residual DC source', line=dict(color=ui.COLORS['source'], shape='hv', dash='dot'))
    fig.add_scatter(x=f.t_h, y=f['Residual DC sink'], name='Residual DC sink', line=dict(color=ui.COLORS['sink'], shape='hv', dash='dot'))
    short = f[f['AFE shortfall'] > 1e-9]
    if len(short):
        fig.add_scatter(x=short.t_h, y=short['AFE demand (DC side)'], mode='markers', name='AFE shortfall slot',
                        marker=dict(color=ui.COLORS['reject'], size=12, symbol='x'))
    fig.add_hline(y=p.P_afe_max, line=dict(color=ui.COLORS['reject'], dash='dash'), annotation_text='AFE limit 20 kW')
    fig.add_hline(y=svc_safety.PLAN_MARGIN_AFE, line=dict(color=ui.COLORS['warn'], dash='dot'), annotation_text='plan margin 18 kW')
    fig.update_layout(title='Modelled DC-side power per 15-min slot (SIM_DATA_PROFILE)', xaxis_title='time (h)', yaxis_title='kW',
                      height=380, **ui.PLOT)
    st.plotly_chart(fig, width='stretch')
    tw = res['twin']
    st.caption(f"Bus twin (ASSUMED parameters, ±2 s windows around slot boundaries): V_min {tw['v_min']:.1f} V, V_max {tw['v_max']:.1f} V"
               + (f", I_peak {tw['i_peak']:.1f} A" if tw['v_min'] > 190 else ' — bus collapse in the twin, current not meaningful')
               + '. The twin returns extrema and violation events only; a continuous V(t) trace is not exported by the backend.')


def _resolution():
    st.subheader('Resolution sensitivity — DERIVED check, archived results unchanged')
    ui.show_chip('warn', "E1 compliance is demonstrated only at the campaign's 15-min resolution")
    st.caption('The archived campaign renders every schedule on 15-min slots, so power is averaged over 15 min before the E1 checks. '
               'Here the SAME archived schedules are re-rendered with the backend `render_traces` at the native DS05 1-min step, '
               'with the same ledger and E1 limits. Nothing is re-optimised; the archived 99/100 stays the archived result.')
    t = svc_safety.resolution_summary()
    if t is None:
        st.info(f'N/A — derived file {svc_safety.RES_CSV.name} not available in this package.')
    else:
        piv = t.pivot_table(index='method', columns='render resolution',
                            values=['instances_with_shortfall', 'shortfall_kwh_total', 'mean_peak_kw'])
        piv.columns = [f'{a} · {b}' for a, b in piv.columns]
        st.dataframe(piv.loc[[m for m in ('P0', 'B2', 'ORACLE') if m in piv.index]].round(2), width='stretch')
        st.caption(f'{int(t.n.max())} workloads of run4_v2_e1_peak_b (seeds 50–99), DERIVED from archived schedules. Inference: 15-min '
                   'averaging hides intra-slot peaks, so the "99/100 violation-free" claim does not hold at 1-min resolution — this '
                   'strengthens the requirement for independent hardware protection (AFE current limit, station derating). '
                   'Unmet AFE demand is not imported energy, so 1-min net-kWh values are not comparable between methods with shortfall.')
    s = state.sel()
    st.markdown(f'**Selected workload {s["instance"]}: same schedule at 15-min vs 1-min** (computed now, DERIVED)')
    rows = []
    for m in ('P0', s['comparator']):
        if m not in svc_safety.DC_METHODS:
            continue
        r = svc_safety.screen_1min(s['instance'], m)
        for res, v in (r or {}).items():
            rows.append(dict(method=m, resolution=res, **{k: round(x, 3) if isinstance(x, float) else x for k, x in v.items()}))
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True, width='stretch')
    else:
        st.info('N/A — no shared-DC schedule archived for this workload/method.')
    ui.evidence_note(DERIVED, SIM_DATA)


def _evidence():
    st.subheader('Campaign evidence — reported separately, never merged')
    a, b = st.columns(2)
    cs = svc_safety.closure_summary()
    with a:
        st.markdown(f"**D021 safety closure** (`run4_v2_safe_p0`, P0, n = {cs['n']})")
        ui.kpi(st, 'Violation-free instances', f"{cs['violation_free']} / {cs['n']}", scope='hard limits AFE 20 / bus 32, margin 18', evidence=SIM_DATA)
        st.caption(f"Residual violation: {', '.join(cs['violating']) or 'none'} — 1 AFE-shortfall slot (0.26 kWh); feasible on the recipe, "
                   'caused by true cycles deviating from it (ORACLE with true cycles has 0). Treated as a hardware-protection case. '
                   f"Initial plans: {cs['initial_plan']}. In this campaign file {', '.join(cs['unscreened']) or 'no instance'} is recorded "
                   '`fifo_unscreened`; the re-run `run4_v2_safe_chk_final` records it as `fifo_screened_ok` (see FALLBACK case).')
    with b:
        v = data.violation_summary(data.results('run4_v2_e1_peak100'))
        st.markdown('**Default engine before D021** (`run4_v2_e1_peak100`, n = 100)')
        st.dataframe(v.loc[[m for m in ('B2', 'P0', 'ORACLE', 'B1p-OPT', 'B1') if m in v.index]], width='stretch')
        st.caption('`violations` counts violating STEPS. B2 FIFO: 13 steps in 9 of 100 instances (often quoted as "13/100", which mixes units).')
    st.markdown('**AFE / bus sizing campaign** (`run4_rt3`, n = 30 per configuration) — a different question (sizing), not the safety closure')
    t = svc_safety.sizing_table()
    st.dataframe(t, hide_index=True, width='stretch', height=36 * (len(t) + 1) + 3)
    st.caption('D019: reference AFE 20 / bus 32 kW; cost-optimised candidate AFE 20 / bus 16 kW (0 violations, twin approval 1.000 on these 30). '
               'AFE 10 kW: ORACLE infeasible on 3/30. Rows without a twin run are marked "not screened".')
    ui.evidence_note(SIM_DATA, ASSUMED, REPLAY, DERIVED)


def render():
    _limits()
    st.divider()
    _case(*_case_picker())
    st.divider()
    _resolution()
    st.divider()
    _evidence()
