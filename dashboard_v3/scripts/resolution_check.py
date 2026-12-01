"""DERIVED sensitivity: re-score archived run4_v2_e1_peak_b schedules at 15-min (campaign grid) and 1-min (native DS05).
Same backend render_traces + ledger + E1 params; only dt changes. No schedule is re-optimised.
    python scripts/resolution_check.py        -> data/derived/resolution_check.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd  # noqa: E402
from core import data, paths, replay  # noqa: E402

OUT = paths.DATA / 'derived' / 'resolution_check.csv'


def main():
    from regenate.data.bench_v2 import render_traces
    from regenate.electrical.ledger import ledger
    prm, rows = replay.elec_params(), []
    for iid in sorted(data.schedules('run4_v2_e1_peak_b').instance_id.unique()):
        inst = replay.instance(iid)
        for m in ('B1', 'B1p-OPT', 'B2', 'P0', 'ORACLE'):
            plan = replay.plan_of('run4_v2_e1_peak_b', iid, m)
            if plan is None:
                continue
            for dt, lab in ((0.25, '15min'), (1 / 60, '1min')):
                L = ledger(*render_traces(inst, *plan, dt, truth=True), dt, replay.TOPOLOGY[m], prm)
                rows.append(dict(i=iid, m=m, res=lab, net=L['net_kwh'], peak=L['peak_import_kw'], self=L['self_use_kwh'],
                                 afe_steps=L['afe_violation_steps'], short=L['afe_short_kwh']))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).assign(boundary='DERIVED from SIM_DATA_PROFILE schedules; dt sensitivity only').to_csv(OUT, index=False)
    print(OUT, len(rows))


if __name__ == '__main__':
    main()
