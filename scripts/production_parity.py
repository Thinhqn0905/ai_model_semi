from pathlib import Path
import sys
import pandas as pd
from regenate.evaluation.stats import paired_ci

SOURCE = Path('dashboard_v3/data/runs/run4_v2_e1_peak100/results.csv')
OUTPUT = Path('runs/r7_site/parity.csv')
METHODS = ['B1', 'B2', 'B1p-OPT', 'P0', 'ORACLE']
BOUNDARY = 'SIM_DATA_PROFILE'

def main():
    df = pd.read_csv(SOURCE)
    df = df[df.method.isin(METHODS)].copy()
    required = ['instance_id', 'method', 'n_jobs', 'completed_jobs', 'TT_h', 'makespan_h', 'violations']
    if df[required].isna().any().any() or df.duplicated(['instance_id', 'method']).any():
        raise ValueError('Missing required data or duplicate instance/method')
    sets = {m: set(df.loc[df.method == m, 'instance_id']) for m in METHODS}
    if any(len(s) != 100 or s != sets['B1'] for s in sets.values()):
        raise ValueError('Methods do not have the same 100 instances')
    for col in ['n_jobs', 'n_stations', 'flex', 'peak_stage', 'boundary']:
        if (df.groupby('instance_id')[col].nunique(dropna=False) != 1).any():
            raise ValueError(f'Instance mismatch: {col}')
    bad = df[df.completed_jobs != df.n_jobs]
    rows = []
    for method in METHODS:
        d = df[df.method == method]
        rows.append(dict(kind='method', method=method, baseline='', n=len(d), TT_h_mean=d.TT_h.mean(),
                         makespan_h_mean=d.makespan_h.mean(), completed_jobs_mean=d.completed_jobs.mean(),
                         violations_steps_total=d.violations.sum(), violations_instances=int((d.violations > 0).sum()),
                         incomplete_instances=int((d.completed_jobs != d.n_jobs).sum()), boundary=BOUNDARY))
    for baseline in ['B2', 'B1']:
        paired = df[df.method == 'P0'].merge(df[df.method == baseline], on='instance_id', suffixes=('_p0', '_base'), validate='one_to_one')
        for metric in ['TT_h', 'makespan_h']:
            ci = paired_ci(paired[metric + '_p0'], paired[metric + '_base'])
            rows.append(dict(kind='paired_P0_minus_baseline', method='P0', baseline=baseline, metric=metric,
                             n=ci['n'], mean_difference=ci['mean'], ci95_lo=ci['lo'], ci95_hi=ci['hi'], boundary=BOUNDARY))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUTPUT, index=False)
    print(f'{OUTPUT} | {BOUNDARY} | source={SOURCE}')
    print(pd.DataFrame(rows).to_string(index=False))
    if not bad.empty:
        print('SELF-CHECK FAIL: incomplete jobs\n' + bad[['instance_id', 'method', 'completed_jobs', 'n_jobs']].to_string(index=False))
        return 1
    print(f'SELF-CHECK PASS: completed_jobs == n_jobs for {len(df)} rows | {BOUNDARY}')
    return 0

if __name__ == '__main__':
    sys.exit(main())
