"""WP-EC interface: validate a cost_model.csv (template data/wp_ec/02_cost_model.csv) and turn it into extra FIN-B costs.

The app owns presentation + this adapter; WP-EC owns cost sources and values. See docs/wp_ec_interface.md.
Double-count rule: the USD 4,220 base CAPEX (server/software/meters, economics_v3.yaml) is always included; rows marked
already_in_base_capex=true are listed but never added again, and base-CAPEX items not marked so are rejected.
"""
import io
from types import SimpleNamespace
import numpy as np
import pandas as pd

COLUMNS = ['cost_id', 'FIN_case', 'item', 'one_time_or_recurring', 'scope_fixed_or_per_cell_or_per_station', 'quantity_rule',
           'unit', 'low', 'base', 'high', 'currency', 'evidence_status', 'source', 'already_in_base_capex', 'notes']
KIND = {'one_time': 'USD', 'recurring': 'USD/yr'}
SCOPES = ('fixed', 'per_cell', 'per_station')
STATUS = ('QUOTED', 'ESTIMATE', 'ASSUMED', 'MISSING')
BASE_ITEMS = ('server', 'software', 'meters')        # what the 4,220 estimate already covers
STATIONS_PER_CELL = 8                                  # DS06 reference cell (ASSUMED)
TRUE = {'true', '1', 'yes', 'y'}
FALSE = {'false', '0', 'no', 'n', ''}


def read(src):
    """src: path, bytes or file-like. Returns DataFrame with every value as string (validated later)."""
    if isinstance(src, (bytes, bytearray)):
        src = io.BytesIO(src)
    return pd.read_csv(src, dtype=str, keep_default_na=False, encoding='utf-8-sig')


def validate(df, case='FIN-B'):
    """-> (rows DataFrame of valid rows for `case`, errors list). Any error means the file must not be used."""
    errors = []
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        return pd.DataFrame(), [f'missing columns: {missing}']
    df = df[COLUMNS].copy()
    if df.cost_id.duplicated().any():
        errors.append(f'duplicate cost_id: {sorted(df.cost_id[df.cost_id.duplicated()].unique())}')
    rows = []
    for i, r in df.iterrows():
        r = SimpleNamespace(**r.to_dict())        # .item would hit pandas Series.item()
        where = f'row {i + 2} ({r.cost_id or "no id"})'
        if r.FIN_case not in ('FIN-A', 'FIN-B', 'FIN-C'):
            errors.append(f'{where}: FIN_case must be FIN-A/FIN-B/FIN-C'); continue
        if r.FIN_case != case:
            continue
        if r.one_time_or_recurring not in KIND:
            errors.append(f'{where}: one_time_or_recurring must be one_time or recurring'); continue
        if r.scope_fixed_or_per_cell_or_per_station not in SCOPES:
            errors.append(f'{where}: scope must be one of {SCOPES}'); continue
        if r.unit != KIND[r.one_time_or_recurring]:
            errors.append(f'{where}: unit must be {KIND[r.one_time_or_recurring]} for {r.one_time_or_recurring}'); continue
        if r.currency != 'USD':
            errors.append(f'{where}: currency must be USD (convert before import; FX is an app input)'); continue
        if r.evidence_status not in STATUS:
            errors.append(f'{where}: evidence_status must be one of {STATUS}'); continue
        flag = r.already_in_base_capex.strip().lower()
        if flag not in TRUE | FALSE:
            errors.append(f'{where}: already_in_base_capex must be true/false'); continue
        in_base = flag in TRUE
        if r.evidence_status == 'MISSING':
            if any(str(getattr(r, c)).strip() for c in ('low', 'base', 'high')):
                errors.append(f'{where}: MISSING item must have empty low/base/high'); continue
            vals = (np.nan, np.nan, np.nan)
        else:
            try:
                vals = tuple(float(getattr(r, c)) for c in ('low', 'base', 'high'))
            except ValueError:
                errors.append(f'{where}: low/base/high must be numbers'); continue
            if not all(np.isfinite(vals)) or min(vals) < 0 or not vals[0] <= vals[1] <= vals[2]:
                errors.append(f'{where}: need 0 <= low <= base <= high'); continue
        if any(b in r.item.lower() for b in BASE_ITEMS) and not in_base and r.one_time_or_recurring == 'one_time':
            errors.append(f'{where}: "{r.item}" is part of the USD 4,220 base CAPEX; set already_in_base_capex=true or rename'); continue
        rows.append(dict(cost_id=r.cost_id, item=r.item, kind=r.one_time_or_recurring, scope=r.scope_fixed_or_per_cell_or_per_station,
                         low=vals[0], base=vals[1], high=vals[2], status=r.evidence_status, source=r.source, in_base=in_base))
    return pd.DataFrame(rows), errors


def quantity(scope, cells):
    return {'fixed': 1, 'per_cell': cells, 'per_station': cells * STATIONS_PER_CELL}[scope]


def extra_costs(rows, cells, level='base'):
    """Extra CAPEX/OPEX in USD on top of the base CAPEX for `cells`; MISSING items are returned, never valued as 0."""
    if rows is None or rows.empty:
        return dict(extra_capex=0.0, extra_opex=0.0, missing=[], excluded_in_base=[], counted=[])
    use = rows[~rows.in_base & (rows.status != 'MISSING')]
    q = use.scope.map(lambda s: quantity(s, cells))
    amount = use[level] * q
    return dict(extra_capex=float(amount[use.kind == 'one_time'].sum()), extra_opex=float(amount[use.kind == 'recurring'].sum()),
                missing=list(rows.item[rows.status == 'MISSING']), excluded_in_base=list(rows.item[rows.in_base]),
                counted=list(use.item))
