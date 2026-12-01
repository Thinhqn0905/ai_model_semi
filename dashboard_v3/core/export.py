"""Selected-scenario report (Markdown + CSV): timestamp, inputs, every KPI with unit, baseline, scope, evidence and
package-relative source. No secrets and no absolute machine paths (guarded)."""
import io
import re
from datetime import datetime, timezone
import pandas as pd

COLS = ['label', 'value', 'lo', 'hi', 'unit', 'baseline', 'scope', 'evidence', 'n', 'source']
_ABS = re.compile(r'([A-Za-z]:[\\/]|/(?:Users|home|content)/)')


def _clean(x):
    return _ABS.sub('<path>/', x) if isinstance(x, str) else x


def frame(kpis):
    return pd.DataFrame([{c: _clean(k.get(c)) for c in COLS} for k in kpis])


def build(sel, kpis, limitations=()):
    """Return (markdown, csv) strings."""
    ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    df = frame(kpis)
    fmt = lambda v: f'{v:,.3f}' if isinstance(v, (int, float)) and v == v and not isinstance(v, bool) else ('' if v is None else str(v))
    lines = ['# ReGenATE scenario report', '', f'Generated (UTC): {ts}', '',
             'Mode: OFFLINE SIMULATION / REPLAY — not a site result, not connected to any factory, PLC or MES.', '',
             '## Input parameters', ''] + [f'- {k}: {v}' for k, v in sel.items()] + [
             '', '## KPIs', '', '| ' + ' | '.join(COLS) + ' |', '|' + '---|' * len(COLS)]
    lines += ['| ' + ' | '.join(fmt(r[c]).replace('|', '/') for c in COLS) + ' |' for _, r in df.iterrows()]
    if limitations:
        lines += ['', '## Known limitations', ''] + [f'- {x}' for x in limitations]
    buf = io.StringIO()
    meta = pd.DataFrame([{'label': f'input:{k}', 'value': v} for k, v in sel.items()] + [{'label': 'generated_utc', 'value': ts}])
    pd.concat([meta, df], ignore_index=True).reindex(columns=COLS).to_csv(buf, index=False)
    return '\n'.join(lines) + '\n', buf.getvalue()
