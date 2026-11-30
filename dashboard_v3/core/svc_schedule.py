"""P04 data service: Gantt frames, job windows, solver rows, live solve. Reads archived files; LIVE calls the existing backend."""
import threading
import time
import numpy as np
import pandas as pd
from core import data, replay

FLEX = 0.25                       # campaign flex (manifest): latest start = min(deadline - dur, release + flex * max_shift)
COMPARATOR_CAMPAIGN = 'run4_v2_e1_peak_b'   # FIFO / one-shot baselines (identical FIFO across campaigns)
PRE_D021 = 'run4_v2_e1_peak_b'
D021 = 'run4_v2_safe_p0'
D021_FINAL = 'run4_v2_safe_chk_final'       # final verification of s53 / s62
E1 = dict(P_afe_max=20.0, P_bus_max=32.0, dP_step_max=10.0)
PLAN = dict(P_afe_max=18.0, P_bus_max=32.0, dP_step_max=10.0)   # D021 planning margin; scoring always uses E1
SOLVE_LIMIT_S = 20.0                        # per-MILP time limit, as in the campaigns

DEMO_CASES = {
    'success': ('v2_test_n10_s50', 'Success: s50 screened pass'),
    'fail': ('v2_test_n10_s62', 'Failure: s62 AFE shortfall (DC demand > 20 kW, 0.26 kWh unmet)'),
    'fallback': ('v2_test_n10_s53', 'Fallback: s53 MILP infeasible → FIFO screened'),
}


def candidate_campaign(instance_id, engine='D021'):
    """Campaign holding the P0 candidate. D021 = frozen release engine (screened MILP start + AFE 18 kW plan margin)."""
    if engine != 'D021':
        return PRE_D021
    final = data.results(D021_FINAL)
    return D021_FINAL if instance_id in set(final.instance_id) else D021


def result_row(cid, instance_id, method):
    r = data.results(cid)
    r = r[(r.instance_id == instance_id) & (r.method == method)]
    return None if r.empty else r.iloc[0]


def jobs(instance_id):
    """Job windows (h). latest_start follows v2_campaign.milp_jobs (before its FIFO-start relaxation)."""
    inst = replay.instance(instance_id)
    j = inst['jobs'][['job_id', 'use_case', 'release_h', 'due_h', 'deadline_h', 'dur_true_h', 'dur_nom_h', 'max_shift_h']].copy()
    j['latest_start_h'] = np.minimum(j.deadline_h - j.dur_nom_h, j.release_h + FLEX * j.max_shift_h)
    return j


def gantt_frame(instance_id, comp_method, cand_cid):
    """Rows: plan in {before, after}, job_id, station, start_h, end_h, shifted (after only). None if a schedule is missing."""
    s0 = data.schedules(COMPARATOR_CAMPAIGN)
    s0 = s0[(s0.instance_id == instance_id) & (s0.method == comp_method)].assign(plan='before', method=comp_method)
    s1 = data.schedules(cand_cid)
    s1 = s1[(s1.instance_id == instance_id) & (s1.method == 'P0')].assign(plan='after')
    if s0.empty or s1.empty:
        return None
    f = pd.concat([s0, s1])[['plan', 'method', 'job_id', 'station', 'start_h', 'end_h']]
    before = s0.set_index('job_id').start_h
    f['shift_h'] = f.start_h - f.job_id.map(before)
    f['shifted'] = (f.plan == 'after') & (f.shift_h.abs() > 1e-9)
    return f.sort_values(['plan', 'job_id']).reset_index(drop=True)


def changes(frame):
    """Per-job change table before -> after."""
    b = frame[frame.plan == 'before'].set_index('job_id')
    a = frame[frame.plan == 'after'].set_index('job_id')
    out = pd.DataFrame({'station_before': b.station, 'start_before_h': b.start_h, 'station_after': a.station, 'start_after_h': a.start_h})
    out['start_shift_h'] = out.start_after_h - out.start_before_h
    out['changed'] = (out.start_shift_h.abs() > 1e-9)
    return out.reset_index()


class LiveSolve:
    """Runs v2_campaign.run_one method by method in a worker thread so the UI can show real progress and enforce a budget.
    ponytail: a timed-out thread cannot be killed; it finishes in the background and its result is discarded."""

    def __init__(self, instance_id, methods, budget_s):
        self.instance_id, self.methods, self.budget_s = instance_id, list(methods), float(budget_s)
        self.rows, self.schedules, self.done_methods, self.error = [], [], [], None
        self.t0 = None
        self._thread = threading.Thread(target=self._work, daemon=True)

    def _work(self):
        try:
            from regenate.electrical.ledger import ElecParams
            from regenate.evaluation.v2_campaign import run_one
            inst = replay.instance(self.instance_id)
            for m in self.methods:
                rows, schs = run_one(inst, None, FLEX, SOLVE_LIMIT_S, prm=ElecParams(**E1), methods=[m], peak_stage=True,
                                     plan_prm=ElecParams(**PLAN))
                self.rows += rows; self.schedules += schs; self.done_methods.append(m)
        except Exception as exc:      # invalid result / backend failure -> no release
            self.error = f'{type(exc).__name__}: {exc}'

    def start(self):
        self.t0 = time.time(); self._thread.start(); return self

    def elapsed(self):
        return time.time() - self.t0

    def running(self):
        return self._thread.is_alive()

    def timed_out(self):
        return self.running() and self.elapsed() > self.budget_s

    def status(self):
        if self.error:
            return 'invalid'
        if self.timed_out():
            return 'timeout'
        return 'running' if self.running() else 'ok'


def compare_live(live_rows, instance_id, cand_cid):
    """Live vs archived per method, with differences. Archived source: candidate campaign for P0, comparator campaign otherwise."""
    cols = ['net_kwh', 'peak_import_kw', 'TT_h', 'violations']
    out = []
    for r in live_rows:
        m = r['method']
        arch = result_row(cand_cid if m == 'P0' else COMPARATOR_CAMPAIGN, instance_id, m)
        for c in cols:
            a = None if arch is None else float(arch[c])
            out.append(dict(method=m, metric=c, live=float(r[c]), archived=a, diff=None if a is None else float(r[c]) - a))
    return pd.DataFrame(out)


def same_plan(live_schedules, instance_id, cand_cid, method='P0'):
    """True if the live plan equals the archived plan (so the archived screening applies to it)."""
    live = pd.DataFrame([s for s in live_schedules if s['method'] == method])
    arch = data.schedules(cand_cid)
    arch = arch[(arch.instance_id == instance_id) & (arch.method == method)]
    if live.empty or arch.empty:
        return False
    k = ['job_id', 'station', 'start_h']
    a = arch[k].sort_values('job_id').reset_index(drop=True).astype(float)
    b = live[k].sort_values('job_id').reset_index(drop=True).astype(float)
    return a.shape == b.shape and bool(np.allclose(a.to_numpy(), b.to_numpy()))
