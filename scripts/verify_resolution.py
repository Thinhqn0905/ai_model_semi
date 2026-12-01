"""Re-score archived schedules at three resolutions; no schedule is re-optimised."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, 'src')
import regenate.data.bench_v2 as bench
from regenate.electrical.ledger import ledger, ElecParams
from regenate.evaluation.stats import paired_ci

RUNS = Path('dashboard_v3/data/runs')
TOPO = {'B1': 'B1', 'B2': 'DC', 'B1p-OPT': 'B1p', 'P0': 'DC', 'ORACLE': 'DC'}
PRM = ElecParams(P_afe_max=20, P_bus_max=32, dP_step_max=10)
SETTINGS = (('15min_padded', .25), ('15min_conserving', .25), ('1min', 1 / 60))
COMPARISONS = [('B1', 'P0'), ('B2', 'P0'), ('B1p-OPT', 'P0'), ('B1p-OPT', 'ORACLE')]
CONSERVING_BIN = bench._bin


def old_bin(a, step):
    return np.array([a[i:i + step].mean() for i in range(0, len(a), step)])


def score(inst, sch, method, dt):
    s = sch[sch.method == method]
    assign = dict(zip(s.job_id, s.station)); starts = dict(zip(s.job_id, s.start_h))
    L = ledger(*bench.render_traces(inst, assign, starts, dt, truth=True), dt, TOPO[method], PRM)
    net_dc = L['afe_imp_dc'] + L['afe_short'] - L['afe_exp_dc'] - L['dump']
    dem_dc = L['afe_imp_dc'] + L['afe_short']
    return dict(net_kwh=L['net_kwh'], peak_kw=L['peak_import_kw'], self_use_kwh=L['self_use_kwh'],
                afe_steps=L['afe_violation_steps'], afe_short_kwh=L['afe_short_kwh'],
                max_dc_demand_kw=float(dem_dc.max()),
                max_dc_step_kw=float(np.abs(np.diff(net_dc)).max()) if TOPO[method] == 'DC' else np.nan)


def main(output):
    cyc, arrs = bench.load_proc('data/ds05_proc')
    rows = []
    for camp in ('run4_v2_e1_peak_b', 'run4_v2_safe_chk_final'):
        sch = pd.read_parquet(RUNS / camp / 'schedules.parquet')
        res = pd.read_csv(RUNS / camp / 'results.csv')
        for iid, group in sch.groupby('instance_id'):
            inst = bench.make_instance(cyc, arrs, int(iid.rsplit('_s', 1)[1]), n_jobs=10, n_stations=8, split='test')
            for method in group.method.unique():
                ref = res[(res.instance_id == iid) & (res.method == method)]
                if len(ref) != 1:
                    raise ValueError(f'Expected one archived result for {camp} {iid} {method}')
                for setting, dt in SETTINGS:
                    bench._bin = old_bin if setting == '15min_padded' else CONSERVING_BIN
                    rows.append(dict(campaign=camp, instance_id=iid, method=method, setting=setting,
                                     archived_net_kwh=ref.iloc[0].net_kwh, **score(inst, group, method, dt)))
    bench._bin = CONSERVING_BIN
    df = pd.DataFrame(rows)
    primary = df[df.campaign == 'run4_v2_e1_peak_b']
    expected = {f'v2_test_n10_s{seed}' for seed in range(50, 100)}
    for setting, _ in SETTINGS:
        for method in TOPO:
            actual = primary[(primary.setting == setting) & (primary.method == method)]
            if len(actual) != 50 or set(actual.instance_id) != expected:
                raise ValueError(f'Unexpected instance set: {setting} {method}')
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)
    padded = df[df.setting == '15min_padded']
    diff = (padded.net_kwh - padded.archived_net_kwh).abs().max()
    print(f'Archived 15min padded max absolute net difference: {diff:.12g} kWh', flush=True)
    if not np.isfinite(diff) or diff >= 1e-6:
        raise ValueError('Archived padded net reproduction failed')
    summary = []
    for (camp, setting), group in df.groupby(['campaign', 'setting']):
        for method, g in group.groupby('method'):
            summary.append(dict(campaign=camp, setting=setting, kind='method', label=method, n=len(g),
                mean_net_kwh=g.net_kwh.mean(), mean_peak_kw=g.peak_kw.mean(), mean_self_use_kwh=g.self_use_kwh.mean(),
                afe_short_instances=int((g.afe_steps > 0).sum()), afe_short_steps=int(g.afe_steps.sum()),
                max_dc_step_kw=g.max_dc_step_kw.max(),
                s62_p0_max_dc_demand_kw=g.loc[g.instance_id.str.endswith('_s62'), 'max_dc_demand_kw'].max() if method == 'P0' else np.nan))
        for metric in ('net_kwh', 'peak_kw'):
            w = group.pivot(index='instance_id', columns='method', values=metric)
            for a, b in COMPARISONS:
                if a not in w or b not in w:
                    continue
                paired = w[[a, b]].dropna()
                if len(paired):
                    ci = paired_ci(paired[a], paired[b])
                    summary.append(dict(campaign=camp, setting=setting, kind='paired_' + metric,
                                        label=a + ' -> ' + b, n=ci['n'], mean=ci['mean'], lo=ci['lo'], hi=ci['hi']))
    out = pd.DataFrame(summary)
    out.to_csv(output.parent / 'summary.csv', index=False)
    print('Wrote', output, 'and', output.parent / 'summary.csv', flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
