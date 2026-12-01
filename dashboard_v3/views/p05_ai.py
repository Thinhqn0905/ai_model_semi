"""P05 AI Intelligence — advisory ETA only. T1 AI18 (before start), T2 RF (while running)."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from core import svc_ai, ui
from core.evidence import MEASURED, PRED_REPLAY, DERIVED

MODEL_LABEL = {'previous': 'Previous cycle (baseline)', 'ai18_gated': 'AI18 gated LightGBM', 'rf': 'Random Forest',
               'quantile_lightgbm_cqr': 'Quantile LightGBM + CQR (P10–P90)', 'quantile_lightgbm': 'Quantile LightGBM',
               'median5': 'Median of last 5', 'ewma': 'EWMA', 'ridge': 'Ridge', 'xgboost': 'XGBoost', 'lightgbm': 'LightGBM (raw)'}


def _fmt_h(m):
    return f'{m / 60:,.2f} h ({m:,.0f} min)'


def _header():
    ui.show_chip('info', 'AI is ADVISORY ONLY — forecasts are shown to engineers and never enter automatic scheduling (D017/D019)')
    st.caption('Scheduling decisions come from the P0-E1-Peak MILP (no ML). AI scheduling, anomaly monitoring and AI-BILL were '
               'evaluated and are NO-GO; their evidence is on [Research & Validation](/p08_research).')


def _t1():
    d, mode, note = svc_ai.t1_predictions()
    mae = svc_ai.t1_mae(d)
    c1, c2 = st.columns([3, 2])
    c1.markdown(ui.chip('ok' if mode == svc_ai.LIVE_T1 else 'warn', mode), unsafe_allow_html=True)
    c1.caption(note + f' Reproduced on {mae["n"]:,} held-out cycles: previous-cycle MAE {mae["previous"]:.1f} min → '
                      f'AI18 {mae["ai18"]:.1f} min (Run 4 report: 290.7 → 116.5).')
    c2.caption('Decision time: before the cycle starts. Inputs use only earlier cycles of the same module (lags, '
               'rolling median/std) and the gap since the previous cycle ended — no information from the predicted cycle.')
    uc = st.selectbox('Use case (module)', sorted(d.use_case.unique()), key='p05_t1_uc')
    sub = d[d.use_case == uc]
    cyc = st.selectbox('Held-out cycle', sub.cycle_file.tolist(), key='p05_t1_cycle',
                       index=int(np.argmax(np.abs(sub.ai18_min - sub.prev_min).to_numpy())) if len(sub) else 0,
                       help='Default: the cycle where AI18 departs most from the recipe (previous cycle).')
    r = sub[sub.cycle_file == cyc].iloc[0]
    st.markdown('**Inputs available at decision time** (MEASURED DS05 history of this module)')
    st.dataframe(pd.DataFrame([
        ('Previous cycle duration (lag 1)', _fmt_h(r.prev_min)), ('Lag 2 duration', _fmt_h(r.dur_lag2_min)),
        ('Lag 3 duration', _fmt_h(r.dur_lag3_min)), ('Median of last 5 durations', _fmt_h(r.dur_med5_min)),
        ('Std of last 5 log-durations', 'N/A — fewer than 2 prior cycles' if pd.isna(r.dur_std5_log) else f'{r.dur_std5_log:.3f}'),
        ('Gap since previous cycle ended', 'N/A — not recorded' if pd.isna(r.gap_h) else
         f'{r.gap_h:,.2f} h' + (' (negative: cycle clocks differ; NOT_VERIFIED)' if r.gap_h < 0 else '')),
        ('Ambient temperature, previous cycle', 'N/A — not recorded' if pd.isna(r.t_amb_mean_c_lag1) else f'{r.t_amb_mean_c_lag1:.1f} °C'),
    ], columns=['input', 'value']), hide_index=True, width='stretch')
    th = r.gate_th
    gate = ('gate OFF for this use case → AI18 returns the recipe' if pd.isna(th) else
            f'model log-ratio {r.log_ratio:+.3f}; gate threshold {th:g} → ' + ('model applied' if r.gate_open else 'recipe kept'))
    revealed = st.toggle('Replay to cycle completion (reveal held-out actual)', key=f'p05_t1_reveal_{cyc}')
    k = st.columns(4)
    ui.kpi(k[0], 'AI18 predicted duration', r.ai18_min / 60, 'h', scope='point forecast, no interval', evidence=mode, fmt='{:,.2f}')
    ui.kpi(k[1], 'Previous-cycle baseline', r.prev_min / 60, 'h', scope='recipe used by P0', evidence=MEASURED, fmt='{:,.2f}')
    ui.kpi(k[2], 'Actual duration', r.actual_min / 60 if revealed else 'N/A — running', 'h' if revealed else '',
           evidence=MEASURED, fmt='{:,.2f}')
    ui.kpi(k[3], 'AI18 error / baseline error', f'{abs(r.ai18_min - r.actual_min) / 60:,.2f} / {abs(r.prev_min - r.actual_min) / 60:,.2f}'
           if revealed else 'N/A — running', 'h' if revealed else '', evidence=DERIVED)
    st.caption('Gate: ' + gate + '. AI18 is a point model: no prediction interval is shown for it.')
    fig = go.Figure()
    fig.add_scatter(x=sub.actual_min / 60, y=sub.prev_min / 60, mode='markers', name='Previous cycle', marker=dict(color=ui.COLORS['nominal'], size=6))
    fig.add_scatter(x=sub.actual_min / 60, y=sub.ai18_min / 60, mode='markers', name='AI18', marker=dict(color=ui.COLORS['optimized'], size=6))
    fig.add_scatter(x=[r.actual_min / 60] if revealed else [], y=[r.ai18_min / 60] if revealed else [], mode='markers',
                    name='selected cycle', marker=dict(color=ui.COLORS['reject'], size=14, symbol='circle-open', line=dict(width=2)))
    vals = pd.concat([sub.actual_min, sub.ai18_min, sub.prev_min]) / 60
    lo, hi = float(vals[vals > 0].min()), float(vals.max())
    fig.add_scatter(x=[lo, hi], y=[lo, hi], mode='lines', name='perfect', line=dict(dash='dot', color='#9CA3AF'))
    fig.update_layout(title=f'{uc}: predicted vs actual duration, held-out cycles (n={len(sub)}, log axes)', xaxis_title='actual duration (h)',
                      yaxis_title='predicted duration (h)', xaxis_type='log', yaxis_type='log', height=380, **ui.PLOT)
    st.plotly_chart(fig, width='stretch')


def _t2():
    mode, note = svc_ai.t2_mode()
    ui.show_chip('warn', mode)
    st.caption(note + ' ' + svc_ai.T2_DECISION + '. Actual completion is revealed only after the cycle has ended in the replay.')
    cycles = svc_ai.t2_cycles()
    default = svc_ai.t2_default()
    cyc = st.selectbox('Held-out running cycle', cycles, key='p05_t2_cycle', index=cycles.index(default) if default in cycles else 0,
                       help='Default: first cycle with the median number of decision points (not chosen by error).')
    w, uc = svc_ai.t2_cycle(cyc)
    times = w.elapsed_min.tolist()
    now = st.select_slider('Replay decision time (min since cycle start)', options=times, key=f'p05_t2_t_{cyc}', value=times[0])
    end = float(w.actual_end_min.iloc[0])
    ended = st.toggle('Advance replay to cycle end', key=f'p05_t2_end_{cyc}')
    row = w[w.elapsed_min == now].iloc[0]
    seen = w[w.elapsed_min <= now]
    k = st.columns(4)
    ui.kpi(k[0], 'RF predicted remaining', row.rf, 'min', scope=f'at minute {now}', evidence=PRED_REPLAY, fmt='{:,.0f}')
    ui.kpi(k[1], 'RF ETA (since start)', now + row.rf, 'min', scope=f'progress {now / (now + row.rf):.0%} (est.)', evidence=PRED_REPLAY, fmt='{:,.0f}')
    ui.kpi(k[2], 'Previous-cycle baseline remaining', row.previous, 'min', evidence=PRED_REPLAY, fmt='{:,.0f}')
    ui.kpi(k[3], 'Actual remaining', row.true_remaining if ended else 'N/A — running', 'min' if ended else '',
           evidence=MEASURED, fmt='{:,.0f}')
    st.caption(f'Use case {uc}. Interval band = Quantile LightGBM + CQR only (P10–P90 at this decision: '
               f'{row.cqr_q10:,.0f}–{row.cqr_q90:,.0f} min); RF is a point model and has no interval. '
               + (f'Errors at minute {now}: RF {abs(row.rf - row.true_remaining):,.0f} min, previous {abs(row.previous - row.true_remaining):,.0f} min.'
                  if ended else ''))
    fig = go.Figure()
    fig.add_scatter(x=seen.elapsed_min, y=seen.elapsed_min + seen.cqr_q90, mode='lines', line=dict(width=0), showlegend=False, hoverinfo='skip')
    fig.add_scatter(x=seen.elapsed_min, y=seen.elapsed_min + seen.cqr_q10, mode='lines', line=dict(width=0), fill='tonexty',
                    fillcolor='rgba(47,111,179,0.15)', name='QLGBM+CQR P10–P90')
    fig.add_scatter(x=seen.elapsed_min, y=seen.elapsed_min + seen.rf, mode='lines+markers', name='RF ETA', line=dict(color=ui.COLORS['optimized']))
    fig.add_scatter(x=seen.elapsed_min, y=seen.elapsed_min + seen.previous, mode='lines+markers', name='Previous-cycle ETA',
                    line=dict(color=ui.COLORS['nominal'], dash='dash'))
    fig.add_vline(x=now, line=dict(color='#374151', dash='dot'), annotation_text='now')
    xmax = float(max((seen.elapsed_min + seen[['rf', 'previous', 'cqr_q90']].max(axis=1)).max(), end if ended else 0)) * 1.05
    if ended:
        fig.add_hline(y=end, line=dict(color=ui.COLORS['reject'], dash='dot'), annotation_text=f'actual end {end:,.0f} min')
    fig.update_layout(title='Predicted completion time at each decision point', xaxis_title='decision time (min since start)',
                      yaxis_title='predicted end (min since start)', xaxis_range=[0, xmax], yaxis_range=[0, xmax], height=380, **ui.PLOT)
    st.plotly_chart(fig, width='stretch')


def _benchmark():
    st.markdown('**Skill 0.60 means the mean absolute error is 60 % lower than the previous-cycle baseline '
                '(skill = 1 − MAE_model / MAE_previous). It is not a classification accuracy.**')
    for task, title, models in [('T1', 'T1 — total duration before start (n = 2,210 held-out cycles)',
                                 ['previous', 'median5', 'ewma', 'quantile_lightgbm_cqr', 'ai18_gated', 'rf', 'lightgbm']),
                                ('T2', 'T2 — remaining duration while running (n = 24,141 decision points)',
                                 ['previous', 'ridge', 'quantile_lightgbm_cqr', 'lightgbm', 'xgboost', 'rf'])]:
        m = svc_ai.metrics(task, models)
        m = m[m.progress == 'ALL'] if 'progress' in m else m
        m = m.assign(model=m.model.map(lambda x: MODEL_LABEL.get(x, x)), selected=m.model == ('ai18_gated' if task == 'T1' else 'rf'))
        m['coverage80'] = [f'{c:.3f}' if 'Quantile' in n else 'N/A — point model' for n, c in zip(m.model, m.coverage80)]
        st.markdown(f'**{title}** — MEASURED DS05 held-out data, archived metrics (`metrics_{task}.csv`)')
        fig = go.Figure(go.Bar(x=m.mae, y=m.model, orientation='h', marker_color=[ui.COLORS['optimized'] if s else ui.COLORS['nominal'] for s in m.selected],
                               text=[f'{v:,.1f}' for v in m.mae], textposition='outside'))
        fig.update_layout(xaxis_title='MAE (min)', height=300, **ui.PLOT)
        st.plotly_chart(fig, width='stretch')
        st.dataframe(m[['model', 'n', 'mae', 'rmse', 'skill_vs_previous', 'coverage80', 'predict_ms']].round(3), hide_index=True, width='stretch')
    p = svc_ai.metrics('T2', ['previous', 'rf'])
    p = p[p.progress != 'ALL'].pivot_table(index='progress', columns='model', values='mae')
    st.markdown('**T2 by cycle progress** — RF gains most early in the cycle; near the end (75–100 %) skill drops to 0.11.')
    st.dataframe(p.rename(columns=MODEL_LABEL).round(1), width='stretch')
    ui.evidence_note(MEASURED, PRED_REPLAY)


def render():
    _header()
    t1, t2, b = st.tabs(['T1 · AI18 before start', 'T2 · RF while running', 'Benchmark (held-out)'])
    with t1:
        _t1()
    with t2:
        _t2()
    with b:
        _benchmark()
