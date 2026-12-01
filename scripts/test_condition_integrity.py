"""Test-condition integrity proxy for FPY (SIM_DATA_PROFILE; FPY itself is TO_BE_VALIDATED, never computed here).
  PYTHONPATH=src python scripts/test_condition_integrity.py [--proc data/ds05_proc] [--max_inst N]
Check 1 (recipe invariance): every job in every method keeps its measured trace length (= true duration on the grid), runs once on
  one station, starts at/after release, finishes by its deadline, and stations never overlap. The scheduler only moves start/station.
Check 2 (bus conditions): assumed-parameter DC bus twin (bus_twin.check_plan, 380-420 V window, 20 kW AFE, 80 A link) on the
  per-station residual DC source/sink of B2 and P0 (same definition as screen_v2), at the planning grid (15 min).
Outputs runs/r7_fpy/recipe_check.csv, runs/r7_fpy/bus_check.csv and prints a summary.
"""
import argparse, re, sys
from pathlib import Path
import numpy as np
import pandas as pd
from regenate.data.bench_v2 import load_proc, make_instance
from regenate.electrical.ledger import ElecParams
from regenate.evaluation.oracle_campaign import true_dur
from regenate.simulation.bus_twin import check_plan, TwinParams
from regenate.simulation.screen_v2 import residuals

SCHED = Path('runs/r7_d022_n100/schedules.parquet')
OUT = Path('runs/r7_fpy')
TOL = 1e-6


def recipe_rows(inst, s):
    jobs = inst['jobs'].set_index('job_id')
    rows = []
    for meth, g in s.groupby('method'):
        bad = []
        if sorted(g.job_id) != sorted(jobs.index):
            bad.append('job set')
        for r in g.itertuples():
            if abs((r.end_h - r.start_h) - true_dur(inst, r.job_id)) > TOL:
                bad.append(f'dur j{r.job_id}')
            if r.start_h < jobs.loc[r.job_id, 'release_h'] - TOL:
                bad.append(f'early j{r.job_id}')
            if r.end_h > jobs.loc[r.job_id, 'deadline_h'] + TOL:
                bad.append(f'deadline j{r.job_id}')
            if r.station not in jobs.loc[r.job_id, 'eligible_stations']:
                bad.append(f'station j{r.job_id}')
        for st, q in g.sort_values('start_h').groupby('station'):
            if (q.start_h.values[1:] < q.end_h.values[:-1] - TOL).any():
                bad.append(f'overlap st{st}')
        rows.append(dict(instance_id=inst['instance_id'], method=meth, n_jobs=len(g), ok=not bad, issues='|'.join(bad)))
    return rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--proc', default='data/ds05_proc'); ap.add_argument('--max_inst', type=int)
    a = ap.parse_args()
    cyc, arrs = load_proc(a.proc); prm = ElecParams(); tp = TwinParams()
    sch = pd.read_parquet(SCHED)
    ids = sorted(sch.instance_id.unique(), key=lambda x: int(x.rsplit('s', 1)[1]))[:a.max_inst]
    rec, bus = [], []
    for iid in ids:
        _, split, n, seed = re.match(r'v2_(\w+)_n(\d+)_s(\d+)', iid).group(0, 1, 2, 3)
        inst = make_instance(cyc, arrs, int(seed), n_jobs=int(n), n_stations=8, split=split)
        g = sch[sch.instance_id == iid]
        rec += recipe_rows(inst, g)
        for meth in ['B2', 'P0']:
            src, sink = residuals(inst, g[g.method == meth], prm)
            r = check_plan(src, sink, inst['dt_h'] * 3600, tp)
            bus.append(dict(instance_id=iid, method=meth, approved=r['approved'], v_min=r['v_min'], v_max=r['v_max'],
                            i_peak_a=r['i_peak'], kinds='|'.join(sorted({v[1] for v in r['violations']}))))
    OUT.mkdir(parents=True, exist_ok=True)
    rec, bus = pd.DataFrame(rec), pd.DataFrame(bus)
    rec.to_csv(OUT / 'recipe_check.csv', index=False); bus.to_csv(OUT / 'bus_check.csv', index=False)
    print('Check 1 recipe invariance (SIM_DATA_PROFILE):')
    print(rec.groupby('method').agg(n=('ok', 'size'), ok=('ok', 'sum')).to_string())
    if not rec.ok.all():
        print(rec[~rec.ok].to_string(index=False))
    print('\nCheck 2 DC bus twin, 15-min grid (twin parameters ASSUMED):')
    print(bus.groupby('method').agg(n=('approved', 'size'), approved=('approved', 'sum'), v_min=('v_min', 'min'),
                                    v_max=('v_max', 'max'), i_peak_a=('i_peak_a', 'max')).round(2).to_string())
    print(bus[bus.kinds != ''].groupby(['method', 'kinds']).size().to_string())
    # self-check: duration invariance must hold by construction; a failure means the schedule data or the code is wrong
    return 0 if rec.ok.all() else 1


if __name__ == '__main__':
    sys.exit(main())
