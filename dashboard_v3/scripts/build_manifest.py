"""Write input_manifest.csv for every file under data/ (sha256), mapping each to its handoff source row in ../../INPUT_MANIFEST.csv.
    python scripts/build_manifest.py      (run from the handoff tree; in a release copy the source map is read from config/source_map.csv)"""
import csv, hashlib
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
SRC = {  # data/ prefix -> handoff prefix
    'data/runs/': '03_app/runs/', 'data/tariffs/': '03_app/data/tariffs/', 'data/models/run3_cycle_model/': '05_models/run3_cycle_model/',
    'data/models/run4_eta/': '05_models/run4_eta/', 'data/ds07/': '04_demo_data/ds07/', 'data/ds05_proc/': '04_demo_data/ds05_proc/',
    'data/models/branchC_model_metrics.csv': '04_demo_data/research_archive/ai_ds05_branchC/model_metrics.csv',
    'data/wp_ec/': '06_tariffs_finance/wp_ec_interface_templates/', 'data/economics_v3.yaml': '06_tariffs_finance/configs/economics_v3.yaml'}


def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return 'sha256:' + h.hexdigest()


def main():
    handoff = APP.parents[1] / 'INPUT_MANIFEST.csv'
    src_rows = {r['relative_path']: r for r in csv.DictReader(handoff.open(encoding='utf-8'))} if handoff.exists() else {}
    out = []
    for p in sorted((APP / 'data').rglob('*')):
        if not p.is_file():
            continue
        rel = p.relative_to(APP).as_posix()
        src = next((v + rel[len(k):] if k.endswith('/') else v for k, v in SRC.items() if rel.startswith(k)), None)
        s = src_rows.get(src, {})
        h = sha(p)
        note = 'DERIVED by scripts/resolution_check.py from archived schedules' if rel.startswith('data/derived/') else s.get('notes', '')
        if s.get('checksum') and s['checksum'] != h:
            note = f'CHECKSUM DIFFERS from handoff source; {note}'
        out.append(dict(relative_path=rel, purpose=s.get('purpose', 'derived sensitivity' if 'derived' in rel else ''),
                        source_path=('handoff:' + src) if src else 'generated in dashboard_v3', campaign_id=s.get('campaign_id', ''),
                        evidence_category=s.get('evidence_category', 'DERIVED' if 'derived' in rel else ''), checksum=h,
                        availability='INCLUDED', notes=note))
    out.append(dict(relative_path='data/models/run4_eta/eta_models.joblib', purpose='RF T2 model (129.6 MB)', source_path='Drive ai_runs/run4/eta/',
                    campaign_id='run4/eta', evidence_category='MODEL', checksum='', availability='MISSING',
                    notes='above connector limit; T2 runs as SAVED_PREDICTION_REPLAY'))
    with (APP / 'input_manifest.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(out[0])); w.writeheader(); w.writerows(out)
    print(len(out), 'rows;', sum('DIFFERS' in r['notes'] for r in out), 'checksum mismatches;', sum(r['source_path'].startswith('handoff') and not r['purpose'] for r in out), 'unmatched')


if __name__ == '__main__':
    main()
