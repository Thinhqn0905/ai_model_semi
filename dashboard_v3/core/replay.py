"""Rebuild a DS06 workload and its archived schedules into per-station power traces and a ledger time series.

Uses only the existing backend (bench_v2.make_instance, render_traces, electrical.ledger); no physics is re-implemented.
Archived results.csv stays the KPI source; `verify()` checks the re-rendered ledger against it so a mismatch is visible.
"""
from functools import lru_cache
import numpy as np
import pandas as pd
from core import paths, data

TOPOLOGY = {'B0': 'B0', 'B1': 'B1', 'B1p': 'B1p', 'B1-OPT': 'B1', 'B1p-OPT': 'B1p', 'B2': 'DC', 'B3': 'DC', 'P0': 'DC',
            'ORACLE': 'DC'}


def seed_of(instance_id):
    return int(instance_id.rsplit('_s', 1)[1])


@lru_cache(maxsize=1)
def _proc():
    from regenate.data.bench_v2 import load_proc
    return load_proc(paths.DS05)


@lru_cache(maxsize=16)
def instance(instance_id):
    """DS06 instance v2_test_n10_s<seed> (10 jobs, 8 stations, test split) re-generated from packaged DS05."""
    from regenate.data.bench_v2 import make_instance
    cyc, arrs = _proc()
    inst = make_instance(cyc, arrs, seed_of(instance_id), n_jobs=10, n_stations=8, split='test')
    if inst['instance_id'] != instance_id:
        raise ValueError(f'rebuilt {inst["instance_id"]} != {instance_id}')
    return inst


def elec_params():
    """Scoring limits of the Run 4 default engine (E1): AFE 20 kW, bus 32 kW, step 10 kW (ASSUMED benchmark values)."""
    from regenate.electrical.ledger import ElecParams
    return ElecParams(P_afe_max=20.0, P_bus_max=32.0, dP_step_max=10.0)


def plan_of(cid, instance_id, method):
    s = data.schedules(cid)
    s = s[(s.instance_id == instance_id) & (s.method == method)]
    if s.empty:
        return None
    return {int(r.job_id): int(r.station) for r in s.itertuples()}, {int(r.job_id): float(r.start_h) for r in s.itertuples()}


@lru_cache(maxsize=64)
def traces(cid, instance_id, method):
    """Station-level traces on the 15-min grid. Returns dict or None when no schedule is archived.
    p_in/p_rec: (stations, slots) kW at the DUT boundary (M2a/M2b, SIM_DATA_PROFILE)."""
    from regenate.data.bench_v2 import render_traces
    plan = plan_of(cid, instance_id, method)
    if plan is None:
        return None
    inst = instance(instance_id)
    p_in, p_rec, p_aux = render_traces(inst, plan[0], plan[1], inst['dt_h'], truth=True)
    return dict(p_in=p_in, p_rec=p_rec, p_aux=p_aux, dt_h=inst['dt_h'], assign=plan[0], starts=plan[1])


@lru_cache(maxsize=64)
def ledger_series(cid, instance_id, method):
    """(DataFrame per slot, totals dict) at M0 for the method's topology; None if unavailable."""
    from regenate.electrical.ledger import ledger
    tr = traces(cid, instance_id, method)
    if tr is None:
        return None
    L = ledger(tr['p_in'], tr['p_rec'], tr['p_aux'], tr['dt_h'], TOPOLOGY.get(method, 'DC'), elec_params())
    K = tr['p_in'].shape[1]
    df = pd.DataFrame({k: L[k] for k in ('p_import', 'p_export', 'direct', 'self_use', 'dump', 'afe_short', 'afe_imp_dc', 'afe_exp_dc')})
    df.insert(0, 't_h', np.arange(K) * tr['dt_h'])
    df['source_kw'] = tr['p_rec'].sum(0)
    df['sink_kw'] = tr['p_in'].sum(0)
    totals = {k: v for k, v in L.items() if not isinstance(v, np.ndarray)}
    return df, totals


def verify(cid, instance_id, method, tol=1e-3):
    """Compare re-rendered totals with the archived row. Returns dict(ok, diffs) or None if not replayable."""
    out = ledger_series(cid, instance_id, method)
    if out is None:
        return None
    _, tot = out
    r = data.results(cid)
    row = r[(r.instance_id == instance_id) & (r.method == method)]
    if row.empty:
        return None
    row = row.iloc[0]
    diffs = {k: float(tot[k] - row[k]) for k in ('net_kwh', 'peak_import_kw', 'direct_reuse_kwh', 'recoverable_kwh')}
    return dict(ok=all(abs(v) <= tol for v in diffs.values()), diffs=diffs)
