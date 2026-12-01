"""P02/P03 helpers over core.replay / core.data. No physics re-implemented: everything comes from the backend ledger
or archived results. Sign convention for station power: + = charging (station is a SINK, M2a), − = discharging
(station is a SOURCE, M2b). At M0: import and export are separate positive magnitudes."""
import numpy as np
import pandas as pd
from core import data, replay

CID = 'd022_n100'          # workload campaign with archived schedules (seeds 50-99)
LADDER_CID = 'd022_n100'  # n=100 default-engine campaign for the ladder
LADDER = ['B1', 'B1p-OPT', 'B2', 'P0', 'ORACLE']
STATION_KW = 6.0                   # 25 modules x 0.24 kW (ASSUMED benchmark scaling)
TRACE_DT_H = 1 / 60


def _true_dur(inst, j):
    from regenate.evaluation.oracle_campaign import true_dur
    return true_dur(inst, j)


def jobs_frame(instance_id, method, cid=CID):
    """Executed jobs of one method: job, station, start, end, use_case (None if no schedule archived)."""
    tr = replay.traces(cid, instance_id, method)
    if tr is None:
        return None
    inst = replay.instance(instance_id)
    J = inst['jobs'].set_index('job_id')
    rows = [dict(job_id=j, station=s, start_h=tr['starts'][j], end_h=tr['starts'][j] + _true_dur(inst, j),
                 use_case=J.loc[j, 'use_case']) for j, s in tr['assign'].items()]
    return pd.DataFrame(rows).sort_values(['station', 'start_h']).reset_index(drop=True)


def station_states(instance_id, method, k, cid=CID):
    """State of each station at slot k: state, signed_kw (+charge/−discharge), job, progress, module V/T (MEASURED DS05)."""
    tr = replay.traces(cid, instance_id, method)
    inst = replay.instance(instance_id)
    jobs = jobs_frame(instance_id, method, cid)
    t = k * tr['dt_h']
    out = []
    for s in range(tr['p_in'].shape[0]):
        p_in, p_rec = float(tr['p_in'][s, k]), float(tr['p_rec'][s, k])
        act = jobs[(jobs.station == s) & (jobs.start_h <= t + 1e-9) & (jobs.end_h > t + 1e-9)]
        row = dict(station=s, signed_kw=p_in - p_rec, job_id=None, use_case=None, progress=None, module_v=None, amb_t=None)
        if act.empty:
            row['state'] = 'idle'
        else:
            j = act.iloc[0]
            row.update(job_id=int(j.job_id), use_case=j.use_case,
                       progress=float(min(1.0, (t - j.start_h) / (j.end_h - j.start_h))))
            row['state'] = 'charging' if p_in > 1e-6 and p_in >= p_rec else 'discharging' if p_rec > 1e-6 else 'rest'
            v, temp = inst['telem'][int(j.job_id)]
            i = int((t - j.start_h) / TRACE_DT_H)
            if 0 <= i < len(v):
                row['module_v'] = float(v[i]) if np.isfinite(v[i]) else None
                row['amb_t'] = float(temp[i]) if np.isfinite(temp[i]) else None
        out.append(row)
    return out


def sankey(totals, prm=None):
    """Balanced M0 energy flows (kWh) of one schedule from backend ledger totals.
    in:  grid import + DUT recovered (+ AFE shortfall, i.e. demand the AFE could not cover = violation)
    out: DUT charge + grid export + dump + HVAC + aux + conversion losses
    Returns (labels, src, tgt, values, imbalance_kwh). Zero flows are dropped, never drawn."""
    prm = prm or replay.elec_params()
    short = totals['afe_short_kwh'] / prm.eta_afe_imp
    ins = [('Grid import at M0', totals['import_kwh']), ('DUT discharge recovered (M2b)', totals['recoverable_kwh']),
           ('AFE shortfall — unmet demand (violation)', short)]
    outs = [('DUT charge (M2a)', totals['dut_in_kwh']), ('Grid export at M0', totals['export_kwh']),
            ('Dumped (chopper)', totals['dump_kwh']), ('HVAC for dumped heat', totals['hvac_kwh']),
            ('Auxiliary (M3)', totals['aux_kwh']), ('Conversion losses', totals['loss_kwh'])]
    imbalance = sum(v for _, v in ins) - sum(v for _, v in outs)
    hub = 'Cell power conversion'
    labels, src, tgt, val = [hub], [], [], []
    for name, v in ins:
        if v > 1e-6:
            labels.append(name); src.append(len(labels) - 1); tgt.append(0); val.append(v)
    for name, v in outs:
        if v > 1e-6:
            labels.append(name); src.append(0); tgt.append(len(labels) - 1); val.append(v)
    return labels, src, tgt, val, float(imbalance)


def ladder(cid=LADDER_CID):
    """Mean per-instance M0 metrics per method + violations as steps AND instances."""
    r = data.results(cid)
    g = r[r.method.isin(LADDER)].groupby('method')
    out = g[['net_kwh', 'import_kwh', 'export_kwh', 'peak_import_kw', 'TT_h', 'direct_reuse_kwh']].mean()
    out['n'] = g.size()
    out = out.join(data.violation_summary(r)[['violation_steps', 'instances_with_violation']]).join(data.matching_ratio(r))
    no_link = [m for m in out.index if replay.TOPOLOGY.get(m) != 'DC']
    out.loc[no_link, ['direct_reuse_kwh', 'R_match']] = np.nan     # no shared link: not applicable, not zero
    return out.reindex([m for m in LADDER if m in out.index])


def first_active_slot(instance_id, method, cid=CID):
    tr = replay.traces(cid, instance_id, method)
    active = np.flatnonzero((tr['p_in'] + tr['p_rec']).sum(0) > 1e-6)
    return int(active[0]) if len(active) else 0


def paired_rows(pairs, cid=LADDER_CID, col='net_kwh'):
    r = data.results(cid)
    rows = []
    for base, m, layer in pairs:
        p = data.paired(r, base, m, col)
        rows.append(dict(step=f'{base} → {m}', layer=layer, **(p or dict(mean=np.nan, lo=np.nan, hi=np.nan, n=0, wins=0))))
    return pd.DataFrame(rows)


DECOMPOSITION = [
    ('B1', 'B1p-OPT', 'Hardware/vendor in-rack reuse + one-shot optimisation (not ReGenATE novelty)'),
    ('B1p-OPT', 'B2', 'Shared DC topology with FIFO (topology, existing infrastructure in FIN-B)'),
    ('B2', 'P0', 'ReGenATE software: rolling P0-E1-Peak on the same shared DC'),
    ('P0', 'ORACLE', 'Perfect-foresight headroom (not deployable)'),
]


def equal_tt(base, method, cid=LADDER_CID):
    """Instances where base and method have equal total tardiness, and the paired energy result on that subset."""
    r = data.results(cid)
    tt = r.pivot_table(index='instance_id', columns='method', values='TT_h', aggfunc='first')
    if base not in tt or method not in tt:
        return None
    eq = tt.index[(tt[base] - tt[method]).abs() < 1e-6]
    p = data.paired(r[r.instance_id.isin(eq)], base, method)
    return dict(n_equal=int(len(eq)), n_total=int(tt[[base, method]].dropna().shape[0]), paired=p)


# --- Resolution sensitivity (lead check, DERIVED). Same archived schedules re-rendered by the backend's render_traces at
# dt = 1/60 h (native DS05 1-min) instead of the archived 15-min scoring grid. File: data/derived/resolution_check.csv (scripts/resolution_check.py)
# columns i (instance), m (method), res (15min|1min), net, peak, self, afe_steps, short. Archived KPIs are NOT changed.
def resolution_check(cid='d022_n100'):
    from core import paths
    if cid != 'd022_n100':
        p = paths.DATA / 'derived' / 'resolution_check.csv'
        return pd.read_csv(p) if p.exists() else None
    p = paths.campaign_dir(cid) / 'rescore_1min.csv'
    if not p.exists():
        return None
    one = pd.read_csv(p).assign(res='1min')
    r = data.results(cid).rename(columns={'instance_id': 'i', 'method': 'm', 'net_kwh': 'net', 'peak_import_kw': 'peak'})
    return pd.concat([r.assign(res='15min'), one], ignore_index=True)


def resolution_summary(d):
    means = d.groupby(['m', 'res'])[['net', 'peak']].mean().unstack('res')
    rows = []
    for res in ('15min', '1min'):
        r = d[d.res == res].rename(columns={'i': 'instance_id', 'm': 'method', 'net': 'net_kwh'})
        for base in ('B1', 'B2'):
            for metric in ('net_kwh', 'peak'):
                q = data.paired(r, base, 'P0', metric)
                if q: rows.append(dict(resolution=res, step=f'{base} → P0', metric=metric, **q))
    return means, pd.DataFrame(rows)
