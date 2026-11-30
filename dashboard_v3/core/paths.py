"""Single source of file locations. Explicit allowlist only: nothing is discovered by scanning the disk."""
import json
import os
import sys
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get('REGENATE_V3_DATA', APP / 'data'))
RUNTIME = Path(os.environ.get('REGENATE_V3_RUNTIME', APP / 'runtime'))   # simulated audit log, exports (writable)
# Standalone release zip ships src/; inside the repo the single backend code path is ../src (no copy).
SRC = APP / 'src' if (APP / 'src').is_dir() else APP.parent / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

RUNS = DATA / 'runs'
DS05 = DATA / 'ds05_proc'
DS07_ZIP = DATA / 'ds07' / 'Data_list.zip'
TARIFFS = DATA / 'tariffs'
MODELS = DATA / 'models'
WP_EC = DATA / 'wp_ec'
ECON_CFG = DATA / 'economics_v3.yaml'
MANIFEST = APP / 'config' / 'demo_manifest.json'

# campaign id -> folder (relative to RUNS). Only these are ever read as campaigns.
CAMPAIGNS = {
    'run4_v2_e1_peak100': 'run4_v2_e1_peak100',      # n=100 B1/B2/B1p-OPT/ORACLE/P0, default engine (no schedules)
    'run4_v2_e1_peak_b': 'run4_v2_e1_peak_b',        # seeds 50-99 with schedules
    'run3_v2_e1_peak': 'run3_v2_e1_peak',            # seeds 0-49
    'run4_v2_safe_p0': 'run4_v2_safe_p0',            # D021 safety closure
    'run4_v2_safe_chk_final': 'run4_v2_safe_chk_final',  # s62 failure + s53 screened fallback
}
PIPELINE_DEMO = RUNS / 'run3' / 'demo' / 'v2_test_n10_s0'

# billed-demand campaigns per (rule, cells); rule 'general' = whole-month 30-min MD, 'tou' = peak-window 30-min MD
FACILITY = {
    ('general', 1): 'run4/fac_grid', ('general', 3): 'run4/fac_gen_3cells',
    ('general', 5): 'run4/fac_gen_5cells', ('general', 10): 'run4/fac_gen_10cells',
    ('tou', 1): 'run4/fac_grid_tnb', ('tou', 3): 'run4/fac_grid_tnb_3cells',
    ('tou', 5): 'run4/fac_tou_5cells', ('tou', 10): 'run4/fac_tou_10cells',
}
FINANCE = {(rule, fx): f'run4/fin_fac_{"gen" if rule == "general" else "tou"}_fx{fx}' for rule in ('general', 'tou') for fx in ('0.21', '0.24')}


def campaign_dir(cid):
    if cid not in CAMPAIGNS:
        raise KeyError(f'campaign {cid!r} is not in the allowlist')
    return RUNS / CAMPAIGNS[cid]


def manifest():
    return json.loads(MANIFEST.read_text(encoding='utf-8'))
