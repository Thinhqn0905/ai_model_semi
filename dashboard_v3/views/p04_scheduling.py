"""P04 Scheduling & engineer approval: Gantt before/after, solver state, replay vs live solve, simulated approval workflow."""
import json
import time
import pandas as pd
from plotly.subplots import make_subplots
import streamlit as st
from core import approval, evidence as ev, paths, screening, state, ui
from core import svc_schedule as svc

STATE_CHIP = {approval.PROPOSED: ('info', 'PROPOSED — not screened'), approval.PASS: ('ok', 'SCREENED PASS'),
              approval.FAIL: ('reject', 'SCREENED FAIL — release blocked'), approval.MISSING: ('warn', 'SCREEN MISSING — release blocked'),
              approval.APPROVED: ('ok', 'APPROVED (simulated record)'), approval.REJECTED: ('reject', 'REJECTED — prior plan stays active')}


def _case(s):
    opts = {'sidebar': (s['instance'], f'Sidebar workload ({s["instance"]})'), **svc.DEMO_CASES}
    c1, c2 = st.columns([3, 2])
    key = c1.radio('Workload', list(opts), format_func=lambda k: opts[k][1], horizontal=True, key='p04_case')
    engine = c2.radio('P0 candidate engine', ['D021', 'pre'], horizontal=True, key='p04_engine',
                      format_func=lambda e: 'D021 release engine' if e == 'D021' else 'Pre-D021 campaign (FIFO start)',
                      help='D021: rolling P0 starts from an E1-screened recipe MILP with AFE 18 kW planning margin; scoring at 20 kW.')
    return opts[key][0], engine


def _gantt(frame, jobs, comp):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
                        subplot_titles=(f'Before — {ui.METHOD_LABEL.get(comp, comp)}', 'After — P0-E1-Peak (ReGenATE)'))
    order = [f'Job {j}' for j in sorted(jobs.job_id)]
    for row, plan in ((1, 'before'), (2, 'after')):
        f = frame[frame.plan == plan]
        for shifted, name, color, line in ((False, f'{comp} plan' if plan == 'before' else 'P0 · same start', ui.COLORS['nominal'] if plan == 'before' else ui.COLORS['optimized'], 0),
                                           (True, 'P0 · shifted start', ui.COLORS['optimized'], 3)):
            g = f[f.shifted == shifted]
            if g.empty:
                continue
            fig.add_bar(row=row, col=1, orientation='h', y=[f'Job {j}' for j in g.job_id], x=g.end_h - g.start_h, base=g.start_h,
                        marker=dict(color=color, line=dict(color='#0F2233', width=line), pattern_shape='/' if shifted else ''),
                        text=[f'S{s}' for s in g.station], textposition='inside', name=name, showlegend=True, legendgroup=f'{plan}{shifted}',
                        hovertemplate='%{y}<br>station %{text}<br>start %{base:.2f} h, duration %{x:.2f} h<extra>' + plan + '</extra>')
        y = [f'Job {j}' for j in jobs.job_id]
        for col, sym, name, color in (('release_h', 'triangle-right', 'release', '#4B5563'), ('latest_start_h', 'line-ns-open', 'latest start (flex 0.25)', '#C98A00'),
                                      ('due_h', 'x-thin-open', 'due (soft)', ui.COLORS['reject'])):
            fig.add_scatter(row=row, col=1, x=jobs[col], y=y, mode='markers', name=name, showlegend=row == 1, legendgroup=col,
                            marker=dict(symbol=sym, size=11, color=color, line=dict(width=2, color=color)),
                            hovertemplate='%{y}: ' + name + ' %{x:.2f} h<extra></extra>')
    fig.update_yaxes(categoryorder='array', categoryarray=order[::-1])
    fig.update_xaxes(title_text='time from workload start (h)', row=2, col=1)
    fig.update_layout(barmode='overlay', height=620, **ui.PLOT)
    return fig


def _kpis(inst, comp, cid):
    b, a = svc.result_row(svc.COMPARATOR_CAMPAIGN, inst, comp), svc.result_row(cid, inst, 'P0')
    cols = st.columns(5)
    if b is None or a is None:
        st.warning(ev.na('archived result row missing for this workload'))
        return a
    scope = f'{inst}, 1 cell, M0'
    ui.kpi(cols[0], 'Tardiness after (priority 1)', a.TT_h, 'h', f'{comp}: {b.TT_h:.2f} h', scope, ev.REPLAY, '{:.2f}')
    ui.kpi(cols[1], 'Net grid energy after (priority 2)', a.net_kwh, 'kWh', f'{comp}: {b.net_kwh:.2f} kWh', scope, ev.SIM_DATA, '{:.2f}')
    ui.kpi(cols[2], 'Peak import after (priority 3)', a.peak_import_kw, 'kW', f'{comp}: {b.peak_import_kw:.2f} kW', scope, ev.SIM_DATA, '{:.2f}')
    ui.kpi(cols[3], 'Violation steps (AFE + deadline)', int(a.violations), 'steps', f'{comp}: {int(b.violations)}', 'scored on true traces', ev.REPLAY, '{:d}')
    init = a.get('initial_plan') if 'initial_plan' in a.index else None
    ui.kpi(cols[4], 'Solver', str(a.status), '', '', f'{int(a.n_replans)} replans, {int(a.n_rejected)} rejected; initial plan '
           f'{init if isinstance(init, str) else "not recorded (pre-D021 FIFO start)"}', ev.REPLAY)
    if a.peak_import_kw > b.peak_import_kw:
        st.caption(f'⚠ On this single workload P0 has a HIGHER peak than {comp}; the lexicographic order puts tardiness and energy first. '
                   'Peak claims are paired means over 100 workloads (Research & Validation), not this case.')
    return a


def _solver_table(inst, comp, cid):
    rows = []
    for src, m in ((svc.COMPARATOR_CAMPAIGN, comp), (cid, 'P0')):
        r = svc.result_row(src, inst, m)
        if r is not None:
            rows.append({'campaign': src, 'method': m, 'status': r.status if isinstance(r.status, str) else 'FIFO (no solver)',
                         'mip_gap': r.mip_gap, 'solve_s': r.solve_s, 'n_replans': r.n_replans, 'n_rejected': r.n_rejected,
                         'initial_plan': r.get('initial_plan', None), 'TT_h': r.TT_h, 'net_kwh': r.net_kwh,
                         'peak_import_kw': r.peak_import_kw, 'violations (steps)': r.violations, 'boundary': r.boundary})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


def _live(inst, comp, cid):
    st.markdown(f'Calls the existing backend `regenate.evaluation.v2_campaign.run_one` now on **{inst}** for **{comp}** and **P0** '
                f'(peak stage on, E1 20/32/10 kW scoring, AFE 18 kW planning margin, {svc.SOLVE_LIMIT_S:.0f} s per MILP). '
                'Typical P0 solve 5–100 s on this laptop class.')
    budget = st.number_input('Overall time budget (s); over budget = TIMEOUT, no release', 10, 600, 180, 10, key='p04_budget')
    store = st.session_state.setdefault('p04_live', {})
    if st.button('▶ Run live solve', key='p04_run', type='primary'):
        job = svc.LiveSolve(inst, [comp, 'P0'], budget).start()
        with st.status('Live solve running…', expanded=True) as box:
            msg = st.empty()
            while job.running() and not job.timed_out():
                msg.write(f'{job.elapsed():.0f} s elapsed · finished {len(job.done_methods)}/{len(job.methods)} methods '
                          f'({", ".join(job.done_methods) or "none yet"})')
                time.sleep(0.5)
            stat = job.status()
            box.update(label=f'Live solve {stat.upper()} after {job.elapsed():.0f} s', state='complete' if stat == 'ok' else 'error')
        store[inst] = dict(status=stat, rows=list(job.rows), schedules=list(job.schedules), error=job.error, elapsed=job.elapsed(),
                           comp=comp, cid=cid, at=time.strftime('%Y-%m-%d %H:%M:%S'))
        st.session_state.pop(f'p04_prop_LIVE_SOLVE:{cid}:{inst}', None)
    res = store.get(inst)
    if not res:
        st.info('No live solve run yet in this session for this workload. Results below the button are never pre-filled.')
        return None
    ui.show_chip('ok' if res['status'] == 'ok' else 'reject', f'{ev.LIVE_SOLVE}: {res["status"]} at {res["at"]}, {res["elapsed"]:.0f} s')
    if res['error']:
        st.error(f'Backend error → result invalid, no release: {res["error"]}')
    if res['rows']:
        st.dataframe(svc.compare_live(res['rows'], inst, res['cid']).round(4), hide_index=True, width="stretch")
        st.caption('diff = live − archived. Non-zero differences mean the live run did not reproduce the archive (solver/time limits).')
    return res


def _review(inst, cid, live):
    st.subheader('Engineer review (simulated)')
    mode = st.radio('Candidate to review', ['REPLAY', 'LIVE_SOLVE'], horizontal=True, key='p04_mode',
                    format_func=lambda m: 'Archived P0 plan (replay)' if m == 'REPLAY' else 'Live-solved P0 plan')
    key = f'p04_prop_{mode}:{cid}:{inst}'
    prop = st.session_state.get(key)
    if prop is None:
        prop = st.session_state[key] = approval.Proposal(cid, inst, 'P0', mode)
    st.markdown(ui.chip(*STATE_CHIP[prop.state]) + f'&nbsp; proposal `{prop.proposal_id}`', unsafe_allow_html=True)
    if prop.state == approval.PROPOSED:
        if st.button('Run electrical screening (E1 + bus twin)', key=f'scr_{key}'):
            with st.spinner('Screening on re-rendered true traces (twin at 1 ms steps)…'):
                if mode == 'REPLAY':
                    prop.screen(screening.screen(cid, inst, 'P0'))
                elif live is None:
                    prop.screen(None, 'invalid')
                elif live['status'] != 'ok':
                    prop.screen(None, live['status'])
                elif svc.same_plan(live['schedules'], inst, cid):
                    prop.screen(screening.screen(cid, inst, 'P0'))
                    prop.screening += ' (live plan identical to archived plan; same screen applies)'
                else:
                    try:
                        live_p0 = [x for x in live['schedules'] if x['method'] == 'P0']
                        prop.result = screening.screen_plan(inst, {int(x['job_id']): int(x['station']) for x in live_p0},
                                                            {int(x['job_id']): float(x['start_h']) for x in live_p0})
                        prop.screen(prop.result)
                        prop.screening += ' (live plan differs from archive; screened on its own re-rendered traces)'
                    except Exception as exc:  # invalid live plan -> no screened candidate, no release
                        prop.screen(None, 'invalid')
                        prop.screening += f' ({exc})'
            st.rerun()
    else:
        res = getattr(prop, 'result', None) or (screening.screen(cid, inst, 'P0') if prop.state != approval.MISSING else None)
        if res:
            df = pd.DataFrame(res['checks'])
            df['observed_value'] = [f'{v:.2f}' if isinstance(v, float) else v for v in df.observed_value]
            df['result'] = [('advisory ' if a else '') + ('✔ pass' if p else '✖ fail') for p, a in zip(df.passed, df['advisory'].fillna(False) if 'advisory' in df else [False] * len(df))]
            st.dataframe(df[['limit_name', 'limit_value', 'observed_value', 'unit', 'result', 'reason']], hide_index=True, width="stretch")
        st.caption(f'Screening: {prop.screening}. Advisory rows never accept or reject. The twin uses ASSUMED parameters and is not protection.')
    reason = st.text_input('Reason (required)', key=f'reason_{key}')
    c1, c2 = st.columns(2)
    can_approve, can_reject = prop.state == approval.PASS, prop.state in approval.SCREENED
    if c1.button('Approve recommendation', key=f'ok_{key}', disabled=not can_approve, type='primary',
                 help=None if can_approve else 'Only a plan that passed screening can be approved; hard limits cannot be overridden.'):
        _act(prop.approve, reason)
    if c2.button('Reject', key=f'no_{key}', disabled=not can_reject):
        _act(prop.reject, reason)
    row = svc.result_row(cid, inst, 'P0')
    prior = row.get('initial_plan') if row is not None and 'initial_plan' in row.index else None
    if prop.released:
        st.success('Released as a simulated recommendation. No command is sent to equipment, PLC or MES.')
    else:
        st.info(f'Active plan: prior accepted, screened plan (initial plan type: {prior if isinstance(prior, str) else "not recorded"}; '
                'its schedule is not archived). Candidate is NOT released.')
    log = [r for r in approval.read_log() if r['instance'] == inst]
    if log:
        st.markdown('**Audit trail** (`runtime/audit_log.csv`)')
        st.dataframe(pd.DataFrame(log)[['timestamp_utc', 'from_state', 'to_state', 'reason', 'actor', 'mode', 'campaign', 'method', 'screening', 'boundary']],
                     hide_index=True, width="stretch")


def _act(fn, reason):
    try:
        fn(reason); st.rerun()
    except approval.ApprovalError as exc:
        st.error(str(exc))


def _legacy():
    with st.expander('Legacy: Run 3 pipeline demo s0 (pre-D021, NOT the safe default)'):
        p = paths.PIPELINE_DEMO / 'summary.json'
        if not p.exists():
            st.info(ev.na('legacy demo not packaged')); return
        s = json.loads(p.read_text(encoding='utf-8'))
        st.warning(f'Boundary: {s.get("boundary")}. Started from an UNSCREENED FIFO plan (before the D021 safety closure); '
                   f'{s["approvals"]} approvals / {s["rejections"]} rejections. Shown for history only.')
        st.dataframe(pd.DataFrame(s['comparisons']), hide_index=True, width="stretch")


def render():
    s = state.sel()
    inst, engine = _case(s)
    comp = s['comparator']
    cid = svc.candidate_campaign(inst, engine)
    st.caption(f'Comparator {comp} from `{svc.COMPARATOR_CAMPAIGN}` · P0 candidate from `{cid}` · same workload {inst}, same ledger, '
               'true DS05 cycle traces (SIM_DATA_PROFILE).')
    _kpis(inst, comp, cid)
    st.markdown('**Objective hierarchy (lexicographic):** 1 total tardiness → 2 net M0 grid energy → 3 peak import. '
                '**E1 hard limits:** AFE import 20 kW · shared bus 32 kW · net residual step 10 kW/slot (ASSUMED benchmark values). '
                'Decision = start time and station within the allowed window; recipes, speed, durations and protection are fixed.')
    frame = svc.gantt_frame(inst, comp, cid)
    jobs = svc.jobs(inst)
    if frame is None:
        st.warning(ev.na(f'no archived schedule for {comp} or P0 on {inst}'))
    else:
        st.plotly_chart(_gantt(frame, jobs, comp), width="stretch")
        st.caption('Bars = realised execution on true durations. S# = station. Hatched = start shifted vs the comparator. '
                   'Frozen running jobs are not archived per replan step (rolling log not saved): NOT shown.')
        ch = svc.changes(frame).merge(jobs[['job_id', 'release_h', 'latest_start_h', 'due_h']], on='job_id')
        with st.expander(f'Job changes ({int(ch.changed.sum())} of {len(ch)} starts shifted)'):
            st.dataframe(ch.round(2), hide_index=True, width="stretch")
    st.subheader('Optimization run')
    t1, t2 = st.tabs([f'Replay archived ({ev.REPLAY})', f'Live solve ({ev.LIVE_SOLVE})'])
    with t1:
        st.caption('Archived campaign rows. Nothing is re-solved here.')
        _solver_table(inst, comp, cid)
    with t2:
        live = _live(inst, comp, cid)
    _review(inst, cid, (st.session_state.get('p04_live') or {}).get(inst))
    _legacy()
