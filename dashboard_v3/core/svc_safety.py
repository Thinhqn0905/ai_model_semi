"""P06 helpers: named demo cases, archived campaign state, release rule and slot-level E1 traces.

Screening itself lives in core/screening.py (shared). Release rule: a recommendation is released for engineer review only
when a screening result exists AND every hard check passed. Missing/invalid screening -> NO RELEASE. Engineer approval can
never override a failed hard limit. FIFO is never labelled safe.
"""
from functools import lru_cache
import numpy as np
import pandas as pd
from core import data, paths, replay, screening

CASES = {
    'PASS — s50 P0 (default workload)': ('run4_v2_e1_peak_b', 'v2_test_n10_s50', 'P0'),
    'FAIL — s62 P0 (residual AFE shortfall)': ('run4_v2_safe_chk_final', 'v2_test_n10_s62', 'P0'),
    'FALLBACK — s53 P0 (MILP infeasible → screened FIFO start)': ('run4_v2_safe_chk_final', 'v2_test_n10_s53', 'P0'),
}
DC_METHODS = ('B2', 'B3', 'P0', 'ORACLE')
PLAN_MARGIN_AFE = 18.0


def archived(cid, instance_id, method):
    r = data.results(cid)
    row = r[(r.instance_id == instance_id) & (r.method == method)]
    return None if row.empty else row.iloc[0].to_dict()


def safe_screen(cid, instance_id, method):
    """screening.screen with failures turned into an explicit missing result (never an exception, never 'pass')."""
    if method not in DC_METHODS:
        return None, f'{method} is not a shared-DC schedule; the DC bus screen does not apply'
    try:
        res = screening.screen(cid, instance_id, method)
    except Exception as exc:
        return None, f'screening failed: {type(exc).__name__}: {exc}'
    return (res, None) if res is not None else (None, 'no archived schedule for this workload/method')


def release(res, reason=None):
    """(status, headline, detail) for the release recommendation."""
    if res is None:
        return 'reject', 'NO RELEASE — screening missing or invalid', reason or 'no screening result'
    failed = [c['limit_name'] for c in res['checks'] if not c['passed'] and not c.get('advisory')]
    if failed:
        return 'reject', 'NO RELEASE — hard limit violated', ('failed: ' + ', '.join(failed) +
                                                             '. Keep the prior accepted plan; hardware protection must cover this case.')
    return 'ok', 'Screened recommendation — may go to engineer review (simulated)', \
        'All hard checks passed on the modelled traces. This is not protection qualification.'


def bus_frame(cid, instance_id, method):
    """Slot-level DC-side quantities (kW) used by the E1 checks; None if not replayable."""
    out = replay.ledger_series(cid, instance_id, method)
    tr = replay.traces(cid, instance_id, method)
    if out is None or tr is None:
        return None
    df, _ = out
    prm = replay.elec_params()
    sink_res, src_res = screening._residuals(tr, prm)
    return pd.DataFrame({'t_h': df.t_h, 'AFE demand (DC side)': df.afe_imp_dc + df.afe_short, 'AFE delivered': df.afe_imp_dc,
                         'AFE shortfall': df.afe_short, 'Residual DC sink': sink_res, 'Residual DC source': src_res,
                         'M0 AC import': df.p_import})


def closure_summary():
    """D021 safety closure campaign (n=100) — reported on its own, never merged with sizing approval."""
    r = data.results('run4_v2_safe_p0')
    r = r[r.method == 'P0']
    return dict(n=len(r), violation_free=int((r.violations == 0).sum()),
                initial_plan=r.initial_plan.value_counts().to_dict(),
                violating=r.loc[r.violations > 0, 'instance_id'].tolist(),
                unscreened=r.loc[r.initial_plan == 'fifo_unscreened', 'instance_id'].tolist())


def sizing_table():
    s, sc = data.sizing()
    m = s.merge(sc[['afe_kw', 'bus_kw', 'method', 'approved', 'kinds']], on=['afe_kw', 'bus_kw', 'method'], how='left')
    m['twin approval'] = m.approved.map(lambda v: 'not screened' if pd.isna(v) else f'{v:.3f}')
    return m[['afe_kw', 'bus_kw', 'method', 'n', 'solved', 'viol', 'peak_kw', 'twin approval', 'kinds']]


RES_CSV = paths.campaign_dir('d022_n100') / 'rescore_1min.csv'


def resolution_summary():
    if not RES_CSV.exists(): return None
    d = pd.read_csv(RES_CSV)
    one = d.groupby('m').agg(n=('i', 'nunique'), instances_with_shortfall=('short', lambda s: int((s > 1e-9).sum())), shortfall_kwh_total=('short', 'sum'), mean_peak_kw=('peak', 'mean')).reset_index().rename(columns={'m': 'method'})
    one['render resolution'] = '1min'
    r = data.results('d022_n100')
    fifteen = r.groupby('method').agg(n=('instance_id', 'nunique'), instances_with_shortfall=('violations', lambda s: int((s > 0).sum())), mean_peak_kw=('peak_import_kw', 'mean')).reset_index()
    fifteen['render resolution'] = '15min'
    return pd.concat([one, fifteen], ignore_index=True)


@lru_cache(maxsize=32)
def screen_1min(instance_id, method, cid='d022_n100'):
    """Same archived schedule re-rendered at the native DS05 1-min step (backend render_traces + ledger, E1 params).
    Returns {15min: {...}, 1min: {...}} or None when no schedule is archived."""
    from regenate.data.bench_v2 import render_traces
    from regenate.electrical.ledger import ledger
    plan = replay.plan_of(cid, instance_id, method)
    if plan is None:
        return None
    inst, prm, out = replay.instance(instance_id), replay.elec_params(), {}
    for label, dt in (('15 min (campaign)', inst['dt_h']), ('1 min (native DS05)', inst['trace_dt_h'])):
        L = ledger(*render_traces(inst, plan[0], plan[1], dt, truth=True), dt, replay.TOPOLOGY.get(method, 'DC'), prm)
        out[label] = dict(afe_shortfall_slots=L['afe_violation_steps'], shortfall_kwh=L['afe_short_kwh'],
                          max_afe_demand_dc_kw=float((L['afe_imp_dc'] + L['afe_short']).max(initial=0)), peak_import_kw=L['peak_import_kw'])
    return out


def afe_saturated(row, prm=None):
    """True when the archived M0 peak equals the AFE DC cap / eta_afe_imp (AFE saturated)."""
    prm = prm or replay.elec_params()
    return bool(row and np.isclose(row['peak_import_kw'], prm.P_afe_max / prm.eta_afe_imp, atol=1e-3))
