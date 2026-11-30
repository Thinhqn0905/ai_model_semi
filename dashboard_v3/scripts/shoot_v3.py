"""Screenshots of the real app for every page at 1920x1080 and 1366x768 (+ resolution-sensitivity views).
    python scripts/shoot_v3.py [port]      (starts its own server when no port is given)
Workflow shots (success/rejection/cost sensitivity) are written by tests/e2e/test_e2e.py into the same folder."""
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

APP = Path(__file__).resolve().parents[1]
OUT = APP / 'screenshots'
PAGES = [('', 'p01_control'), ('p02_monitoring', 'p02_monitoring'), ('p03_energy', 'p03_energy'), ('p04_scheduling', 'p04_scheduling'),
         ('p05_ai', 'p05_ai'), ('p06_safety', 'p06_safety'), ('p07_economics', 'p07_economics'), ('p08_research', 'p08_research')]
SCENARIO = 'default_s50_P0vsB2_10cells_general'


def settle(pg):
    pg.wait_for_selector('.rg-banner', timeout=240000)
    pg.wait_for_timeout(500)
    pg.wait_for_selector('[data-testid="stApp"][data-test-script-state="notRunning"]', timeout=240000)
    pg.wait_for_timeout(1500)          # plotly draw


def main():
    proc = None
    if len(sys.argv) > 1:
        port = sys.argv[1]
    else:
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]
        proc = subprocess.Popen([sys.executable, '-m', 'streamlit', 'run', 'app.py', '--server.port', str(port), '--server.headless', 'true'],
                                cwd=APP, env=dict(os.environ, REGENATE_V3_RUNTIME=str(APP / 'runtime' / 'shoot')),
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(120):
            try:
                urllib.request.urlopen(f'http://localhost:{port}/_stcore/health'); break
            except OSError:
                time.sleep(0.5)
    url = f'http://localhost:{port}'
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w, h in ((1920, 1080), (1366, 768)):
            pg = b.new_page(viewport={'width': w, 'height': h})
            for path, name in PAGES:
                pg.goto(f'{url}/{path}'); settle(pg)
                pg.screenshot(path=str(OUT / f'{name}_{SCENARIO}_{w}.png'), full_page=True)
                print(name, w, 'exceptions', pg.locator('[data-testid="stException"]').count())
            if w == 1920:
                pg.goto(f'{url}/p03_energy'); settle(pg)
                pg.get_by_role('tab', name='Baseline ladder', exact=False).click(); pg.wait_for_timeout(2500)
                pg.screenshot(path=str(OUT / f'p03_energy_resolution_sensitivity_ladder_{w}.png'), full_page=True)
                pg.goto(f'{url}/p06_safety'); settle(pg)
                pg.get_by_text('Resolution sensitivity', exact=False).first.scroll_into_view_if_needed(); pg.wait_for_timeout(1000)
                pg.screenshot(path=str(OUT / f'p06_safety_resolution_sensitivity_{w}.png'), full_page=False)
            pg.close()
        b.close()
    if proc:
        proc.terminate()


if __name__ == '__main__':
    main()
