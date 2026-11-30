"""KPI, readiness and research tables for P01/P08/export. Every row: value, CI, unit, baseline, scope, evidence, source.
All numbers are read from allowlisted files; values missing from the package are N/A with a reason (never 0)."""
from functools import lru_cache
import numpy as np
import pandas as pd
import yaml
from core import data, paths
from core.evidence import SIM_DATA, DERIVED, ASSUMED, SOURCE, NOT_VERIFIED, MEASURED, na

ENGINE = 'run4_v2_e1_peak100'           # n=100 default-engine campaign (B1/B1p-OPT/B2/P0/ORACLE)
FAC_P0 = 'P0@v2_e1_peak'                 # P0-E1-Peak schedules placed at the facility meter (fin_facility.TARGET)
POLICY = 'P0'


def _rel(p):
    return str(p.relative_to(paths.APP)).replace('\\', '/')


def capex_known():
    """FIN-B known site CAPEX (ESTIMATE) and the names of MISSING items, from economics_v3.yaml."""
    cfg = yaml.safe_load(paths.ECON_CFG.read_text(encoding='utf-8'))['cases']['FIN-B']
    items = cfg['capex'] + cfg['opex']
    return sum(i['value'] for i in cfg['capex'] if i['value'] is not None), [i['name'] for i in items if i['value'] is None]


@lru_cache(maxsize=None)
def facility_reduction(rule, cells, base):
    """Mean billed-MD reduction (base - P0-E1-Peak), factory-clustered 95 % CI, over facility-months. None if unavailable."""
    from regenate.evaluation.stats import cluster_paired_ci
    f = data.facility_md(rule, cells)
    if f is None or base not in set(f.method):
        return None
    pv = f.pivot_table(index=['facility', 'month'], columns='method', values='md_kw').dropna(subset=[base, FAC_P0])
    c = cluster_paired_ci(pv[base].to_numpy(), pv[FAC_P0].to_numpy(), pv.index.get_level_values(0))
    return dict(mean=c['mean'], lo=c['lo'], hi=c['hi'], n=c['n'], clusters=c['n_clusters'], cluster_wins=c['cluster_wins'],
                source=_rel(paths.RUNS / paths.FACILITY[(rule, int(cells))] / 'facility_md.csv'))


def finb_row(rule, fx, cells):
    """FIN-B clustered summary row for the MV tariff of the rule, or None."""
    c = data.finance(rule, fx)
    if c is None:
        return None
    tid = 'TAR01_MY_TNB_RP4_MV_' + ('general' if rule == 'general' else 'TOU')
    r = c[(c.option == 'FIN-B') & (c.n_cells == int(cells)) & (c.tariff == tid)]
    return None if r.empty else r.iloc[0]


def eta_row(task, model):
    m = data.eta_metrics(task)
    r = m[(m.model == model) & (m.subset == 'ALL') & (m.progress == 'ALL') & (m.use_case == 'ALL')]
    return None if r.empty else r.iloc[0]


def kpis(s):
    """List of KPI dicts for the selection s (core.state.sel())."""
    r = data.results(ENGINE)
    src_r = _rel(paths.campaign_dir(ENGINE) / 'results.csv')
    base = s['comparator']
    scope = 'per DS06 workload (10 jobs, 8 stations), n=100 paired'
    out = []
    for col, label, unit in (('net_kwh', 'Cell net grid energy saved (M0)', 'kWh/instance'),
                             ('peak_import_kw', 'Cell peak import reduction (M0)', 'kW')):
        p = data.paired(r, base, POLICY, col)
        out.append(dict(key=col, label=label, unit=unit, baseline=base, scope=scope, evidence=SIM_DATA, source=src_r,
                        value=p['mean'] if p else na(f'{base} not in campaign'), lo=p and p['lo'], hi=p and p['hi'], n=p and p['n']))
    rm = data.matching_ratio(r)
    out.append(dict(key='r_match', label='Energy matching ratio P0 (direct / recoverable)', unit='%', baseline=base,
                    scope=f'{base}: {100 * rm.get(base, np.nan):.1f} % · campaign total', evidence=DERIVED, source=src_r,
                    value=100 * rm[POLICY], lo=None, hi=None, n=100))
    v = data.violation_summary(r)
    out.append(dict(key='violations', label='Modelled electrical violations P0', unit='instances / 100',
                    baseline=base, evidence=SIM_DATA, source=src_r, lo=None, hi=None, n=100,
                    value=int(v.loc[POLICY, 'instances_with_violation']),
                    scope=(f"P0 {v.loc[POLICY, 'violation_steps']} step(s); {base} {v.loc[base, 'violation_steps']} step(s) in "
                           f"{v.loc[base, 'instances_with_violation']} instance(s)")))
    fr = facility_reduction(s['rule'], s['cells'], base)
    out.append(dict(key='md', label='Monthly billed MD reduction (30-min)', unit='kW', baseline=base, evidence=f'{SIM_DATA} + {MEASURED} DS07',
                    scope=f"{s['cells']} cell(s), {s['rule']} rule, n=70 facility-months, factory-clustered CI, unsynchronised",
                    source=fr['source'] if fr else '', value=fr['mean'] if fr else na(f'{base} not simulated at facility level'),
                    lo=fr and fr['lo'], hi=fr and fr['hi'], n=fr and fr['n']))
    for task, model, label in (('T1', 'ai18_gated', 'ETA before start — AI18 MAE'), ('T2', 'rf', 'ETA while running — RF MAE')):
        e, p = eta_row(task, model), eta_row(task, 'previous')
        out.append(dict(key=f'eta_{task}', label=label, unit='min', baseline='previous cycle', evidence=NOT_VERIFIED,
                        scope=(f"previous {p.mae:.1f} min, skill {e.skill_vs_previous:.2f} (MAE reduction, not accuracy); held-out DS05 "
                               f"n={int(e.n):,}; file boundary {e.boundary}") if e is not None else '',
                        source=_rel(paths.MODELS / 'run4_eta' / f'metrics_{task}.csv'),
                        value=float(e.mae) if e is not None else na('metrics missing'), lo=None, hi=None, n=e is not None and int(e.n)))
    fb = finb_row(s['rule'], s['fx'], s['cells'])
    capex, missing = capex_known()
    if fb is None:
        out.append(dict(key='finb', label='FIN-B modelled annual benefit', unit='USD/yr', baseline='B2', evidence=ASSUMED, scope='',
                        source='', value=na('scenario not in finance results'), lo=None, hi=None, n=None))
    else:
        out.append(dict(key='finb', label='FIN-B modelled annual benefit (gross, OPEX MISSING)', unit='USD/yr', baseline='B2 (FIN-B definition)',
                        evidence=f'{DERIVED}; {ASSUMED} FX/annualisation', source=_rel(paths.RUNS / paths.FINANCE[(s["rule"], s["fx"])] / 'clustered_summary.csv'),
                        scope=(f"{s['cells']} cell(s), MV {s['rule']}, FX {s['fx']}; optimistic payback {capex / fb.annual_net_usd:.1f} y on known CAPEX "
                               f"USD {capex:,.0f}; missing: {', '.join(missing)}") if fb.annual_net_usd > 0 else 'no finite payback (benefit <= 0)',
                        value=float(fb.annual_net_usd), lo=float(fb.annual_net_usd_lo), hi=float(fb.annual_net_usd_hi), n=int(fb.n_facilities)))
    return out


def readiness():
    """Data readiness of every input the app uses: present / missing with reason and how the app degrades."""
    rows = []
    for cid in paths.CAMPAIGNS:
        d = paths.campaign_dir(cid)
        rows.append(dict(input=f'campaign {cid}', status='PRESENT' if (d / 'results.csv').exists() else 'MISSING',
                         detail='results.csv' + (' + schedules.parquet' if (d / 'schedules.parquet').exists() else ' (no schedules archived)')))
    rows += [
        dict(input='Run 4 ledger time series (timeseries.parquet)', status='NOT ARCHIVED',
             detail='re-rendered from DS05 + archived schedules by the existing ledger (core.replay); totals verified against results.csv'),
        dict(input='DS05 processed cycles/traces', status='PRESENT' if (paths.DS05 / 'ds05_cycles.parquet').exists() else 'MISSING',
             detail='local rebuild from DS5.zip; not hash-bound to the Colab copy'),
        dict(input='DS07 facility loads (Data_list.zip)', status='PRESENT' if paths.DS07_ZIP.exists() else 'MISSING', detail='1-min kW, 10 factories, Mar–Sep 2019'),
        dict(input='Facility 1-min import/export series and bills', status='NOT ARCHIVED', detail='facility_md.csv holds monthly MD and cell kWh only'),
        dict(input='TNB RP4 MV/HV tariffs', status='PRESENT' if (paths.TARIFFS / 'TAR01_MY_TNB_RP4_MV_general.yaml').exists() else 'MISSING',
             detail='VERIFIED against official PDF p.2; holiday treatment NOT documented'),
        dict(input='VN / SG tariffs', status='PRESENT (registry only)', detail='no billing campaign results for VN/SG: scenario unavailable'),
        dict(input='AI18 cycle model (cycle_models.joblib)', status='PRESENT' if (paths.MODELS / 'run3_cycle_model' / 'cycle_models.joblib').exists() else 'MISSING', detail='T1 before-start ETA'),
        dict(input='RF ETA model (eta_models.joblib)', status='PRESENT' if (paths.MODELS / 'run4_eta' / 'eta_models.joblib').exists() else 'MISSING',
             detail='129.6 MB, Drive only -> T2 shown as SAVED PREDICTION REPLAY (predictions_T2.parquet)'),
        dict(input='Thinh_Part.pptx (deck section)', status='MISSING', detail='not supplied in the handoff'),
        dict(input='Site data (synchronised station + facility metering, costs)', status='MISSING', detail='no site acceptance; all results simulation'),
    ]
    return pd.DataFrame(rows)


# ---------- P08 research tables ----------
LADDER = ('B1', 'B1p-OPT', 'B2', 'P0', 'ORACLE')


def ladder():
    r = data.results(ENGINE)
    v, rm = data.violation_summary(r), data.matching_ratio(r)
    rows = []
    for m in LADDER:
        g = r[r.method == m]
        p = data.paired(r, 'B1', m) if m != 'B1' else None
        rows.append(dict(method=m, n=len(g), net_kwh=g.net_kwh.mean(), peak_kw=g.peak_import_kw.mean(), TT_h=g.TT_h.mean(),
                         R_match_pct=100 * rm[m], violation_steps=int(v.loc[m, 'violation_steps']),
                         instances_with_violation=int(v.loc[m, 'instances_with_violation']),
                         saved_vs_B1_kwh=p['mean'] if p else np.nan, ci_lo=p['lo'] if p else np.nan, ci_hi=p['hi'] if p else np.nan))
    return pd.DataFrame(rows)


def decomposition():
    """Consecutive matched steps in ONE campaign; arithmetic sums, but attribution is not causal (see caveat)."""
    r = data.results(ENGINE)
    steps = [('B1', 'B1p-OPT', 'In-rack reuse, optimised (existing vendor capability)'),
             ('B1p-OPT', 'B2', 'Shared DC link + FIFO (topology and scheduling change together)'),
             ('B2', 'P0', 'ReGenATE software on existing shared DC (FIN-B increment)'),
             ('P0', 'ORACLE', 'Perfect-foresight headroom (not deployable)')]
    rows = [dict(layer='Hardware regeneration', step='B0 → B1', kwh=57.49, lo=55.61, hi=59.41, n=100, evidence=SOURCE,
                 source='Run4 final report §12 (campaign v2_flex025_n100, not packaged)')]
    for a, b, layer in steps:
        p = data.paired(r, a, b)
        rows.append(dict(layer=layer, step=f'{a} → {b}', kwh=p['mean'], lo=p['lo'], hi=p['hi'], n=p['n'], evidence=SIM_DATA,
                         source=_rel(paths.campaign_dir(ENGINE) / 'results.csv')))
    return pd.DataFrame(rows)


def equal_tt_b2_p0():
    """B2 -> P0 on instances where both have identical tardiness (removes the production-parity confound)."""
    r = data.results(ENGINE)
    pv = r.pivot_table(index='instance_id', columns='method', values=['TT_h', 'net_kwh'])
    eq = (pv['TT_h']['P0'] - pv['TT_h']['B2']).abs() < 1e-6
    sub = r[r.instance_id.isin(pv.index[eq])]
    return dict(n_equal=int(eq.sum()), n=len(eq), p=data.paired(sub, 'B2', 'P0'))


# SOURCE_REPORTED (Run4_Final_Evaluation_Report §4, §5, §15; raw diag campaigns not packaged), kWh saved vs P0 [95 % CI], n=100.
AI_ABLATION = pd.DataFrame([
    ('P1', 'learned forecast in rolling MILP', -0.018, -0.030, -0.005, 'FAIL'),
    ('P2', 'learned forecast variant', -0.019, -0.031, -0.007, 'FAIL'),
    ('P3', 'learned forecast variant', -0.024, -0.038, -0.009, 'FAIL'),
    ('P4', 'learned forecast variant', -0.026, -0.041, -0.012, 'FAIL'),
    ('P5s', 'phase-aligned recipe', -0.004, -0.010, 0.004, 'FAIL (CI includes 0)'),
    ('PQ5 gated', 'cycle-level queued-job model', -0.034, -0.052, -0.018, 'FAIL'),
    ('PQ* (perfect cycle ratios)', 'diagnostic ceiling', 0.008, -0.007, 0.022, 'n.s.'),
    ('TR_ALL / ORACLE', 'perfect information (not deployable)', 0.094, 0.077, 0.112, 'ceiling'),
    ('AI-BILL vs P0-E1-Peak', 'learned facility-load forecast, kW billed MD, 12 facility-months', -0.84, -2.70, 1.31, 'NO-GO (D020)'),
    ('Anomaly monitoring', 'synthetic x1.3 duration recall 0.01–0.29', np.nan, np.nan, np.nan, 'FAIL (advisory flag only)'),
], columns=['variant', 'description', 'saved_vs_P0', 'ci_lo', 'ci_hi', 'verdict'])


def safety_closure():
    r = data.results('run4_v2_safe_p0')
    p0 = r[r.method == 'P0']
    return dict(n=len(p0), violation_free=int((p0.violations == 0).sum()),
                initial_plan=p0.initial_plan.value_counts().to_dict() if 'initial_plan' in p0 else {},
                cases=data.results('run4_v2_safe_chk_final')[['instance_id', 'violations', 'peak_import_kw', 'initial_plan', 'n_rejected']])


def multicell():
    rows = []
    for rule in ('general', 'tou'):
        for cells in (1, 3, 5, 10):
            fr = facility_reduction(rule, cells, 'B2')
            if fr:
                rows.append(dict(rule=rule, cells=cells, md_reduction_kw=fr['mean'], ci_lo=fr['lo'], ci_hi=fr['hi'], n=fr['n'],
                                 factories_won=f"{fr['cluster_wins']}/{fr['clusters']}", source=fr['source']))
    return pd.DataFrame(rows)


def provenance():
    p = paths.APP / 'config' / 'provenance.csv'
    return pd.read_csv(p) if p.exists() else pd.DataFrame()


LIMITATIONS = [
    'Offline simulation / replay only: no factory, PLC or MES connection; approvals are simulated records.',
    'Reference cell is a Chroma 17020-type battery cycling analogue; 8 stations x 25 modules x 0.24 kW, AFE 20 kW, bus 32 kW, step 10 kW are ASSUMED, not vendor ratings.',
    'DS06 replays measured DS05 cycle shapes with assumed scaling, windows and limits (SIM_DATA_PROFILE); not semiconductor-site data.',
    'Rolling P0 mean tardiness 0.18 h vs 0.14 h for FIFO/one-shot; 91/100 instances have equal tardiness. One-shot methods know true durations.',
    'Reports quote "B2 13/100 violations": the results file counts 13 violating STEPS in 9/100 instances.',
    'Safety closure file (n=100) records s53 as fifo_unscreened; only the final-code recheck of s53/s62 records fifo_screened_ok.',
    'Residual modelled risk: s62 AFE shortfall 0.26 kWh (DC-side AFE demand above 20 kW; the reported 20.62 kW is the saturated AC import, 20/0.97) under every planning margin; needs hardware protection.',
    'Facility results add simulated cells to unsynchronised Korean DS07 loads under Malaysian TNB tariffs (geographic counterfactual).',
    'FIN-B: known CAPEX USD 4,220 is an ESTIMATE held constant for 1–10 cells; installation, requalification and annual support are MISSING, so paybacks are optimistic.',
    'FX 0.21 / 0.24 USD per MYR is ASSUMED; the deck used 1 USD = 4.06 MYR (0.246).',
    'AI is advisory (ETA) only: learned scheduling, monitoring and AI-BILL failed their gates. RF model artifact missing -> saved prediction replay.',
    'Shared-DC topology at the vendor, external access and protection are NOT_VERIFIED; no site, FPY, safety-certification or water claim.',
]
