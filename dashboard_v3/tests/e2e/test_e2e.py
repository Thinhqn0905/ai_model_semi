"""Playwright E2E on a real Streamlit server (headless Chromium).  Run: pytest -m e2e tests/e2e
Known benign console noise: Streamlit's own probing of `<page>/_stcore/health` and static resources returns 404 on
deep URLs; those messages are filtered (KNOWN_NOISE) and reported, everything else fails the test."""
import csv
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

pytestmark = pytest.mark.e2e
APP = Path(__file__).resolve().parents[2]
PAGES = ['', 'p02_monitoring', 'p03_energy', 'p04_scheduling', 'p05_ai', 'p06_safety', 'p07_economics', 'p08_research']
KNOWN_NOISE = ('_stcore/health', 'Failed to load resource: the server responded with a status of 404')
SHOTS = Path(os.environ.get('REGENATE_E2E_SHOTS', APP / 'screenshots'))


@pytest.fixture(scope='module')
def server(tmp_path_factory):
    sync = pytest.importorskip('playwright.sync_api')
    runtime = tmp_path_factory.mktemp('runtime')
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]
    env = dict(os.environ, REGENATE_V3_RUNTIME=str(runtime), PYTHONIOENCODING='utf-8')
    proc = subprocess.Popen([sys.executable, '-m', 'streamlit', 'run', 'app.py', '--server.port', str(port), '--server.headless', 'true',
                             '--browser.gatherUsageStats', 'false'], cwd=APP, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f'http://localhost:{port}'
    for _ in range(120):
        try:
            urllib.request.urlopen(url + '/_stcore/health'); break
        except OSError:
            time.sleep(0.5)
    with sync.sync_playwright() as p:
        browser = p.chromium.launch()
        yield dict(url=url, runtime=runtime, browser=browser)
        browser.close()
    proc.terminate(); proc.wait(20)


@pytest.fixture
def page(server):
    pg = server['browser'].new_page(viewport={'width': 1366, 'height': 768})
    pg.console_errors = []
    pg.on('console', lambda m: pg.console_errors.append(m.text) if m.type == 'error' else None)
    yield pg
    real = [e for e in pg.console_errors if not any(k in e for k in KNOWN_NOISE)]
    pg.close()
    assert not real, real


def settle(pg, timeout=240000):
    """Wait for the stable state: banner present and the script finished (not networkidle)."""
    pg.wait_for_selector('.rg-banner', timeout=timeout)
    pg.wait_for_timeout(400)
    pg.wait_for_selector('[data-testid="stApp"][data-test-script-state="notRunning"]', timeout=timeout)


def go(pg, server, path):
    pg.goto(f'{server["url"]}/{path}')
    settle(pg)


def no_exception(pg):
    assert pg.locator('[data-testid="stException"]').count() == 0


def card_texts(pg):
    return [c.inner_text() for c in pg.locator('.rg-card').all()]


@pytest.mark.parametrize('path', PAGES)
def test_page_loads_with_banner(page, server, path):
    go(page, server, path)
    no_exception(page)
    assert 'OFFLINE SIMULATION / REPLAY' in page.locator('.rg-banner').inner_text()
    assert page.locator('h1').count() >= 1


def _pick(pg, label, option):
    pg.locator('[data-testid="stSelectbox"]').filter(has_text=label).click()
    pg.get_by_role('option', name=option).click()
    settle(pg)


def _radio(pg, group, option):
    pg.locator('[data-testid="stRadio"]').filter(has_text=group).get_by_text(option, exact=True).click()
    settle(pg)


def test_sidebar_selection_changes_kpis(page, server):
    go(page, server, '')
    base = card_texts(page)
    _pick(page, 'Comparator', 'B1 regen-to-AC (FIFO)')
    after_comp = card_texts(page)
    assert after_comp != base and any('2.883' in t for t in after_comp)  # B1->P0, D022 n=100 re-run
    _pick(page, 'Comparator', 'B2 shared DC, FIFO')
    _radio(page, 'Cells behind one meter', '3')
    after_cells = card_texts(page)
    _radio(page, 'Tariff rule', 'MV ToU (peak-window 30-min MD)')
    after_rule = card_texts(page)
    assert base != after_cells != after_rule
    no_exception(page)


def test_p02_step_and_seek_change_timestamp(page, server):
    go(page, server, 'p02_monitoring')
    chip = page.get_by_text('t = ', exact=False).first
    t0 = chip.inner_text()
    page.get_by_role('button', name='▶|').click(); settle(page)
    t1 = page.get_by_text('t = ', exact=False).first.inner_text()
    assert t1 != t0
    box = page.locator('[data-testid="stSlider"]').first.bounding_box()      # seek: click near the right end of the track
    page.mouse.click(box['x'] + box['width'] * 0.9, box['y'] + box['height'] * 0.6); page.wait_for_timeout(1500); settle(page)
    t2 = page.get_by_text('t = ', exact=False).first.inner_text()
    assert t2 != t1
    no_exception(page)


def _screen_case(pg, case_label):
    pg.locator('[data-testid="stRadio"]').filter(has_text='Workload').get_by_text(case_label, exact=False).click(); settle(pg)
    pg.get_by_role('button', name='Run electrical screening (E1 + bus twin)').click(); settle(pg)


def _reason(pg, text):
    box = pg.get_by_label('Reason (required)')
    box.fill(text); box.press('Enter'); settle(pg)


def _audit(server):
    p = Path(server['runtime']) / 'audit_log.csv'
    return list(csv.DictReader(p.open(encoding='utf-8'))) if p.exists() else []


def test_p04_success_approve_writes_audit(page, server):
    go(page, server, 'p04_scheduling')
    _screen_case(page, 'Success: s50')
    assert page.get_by_text('SCREENED PASS').count() >= 1
    n0 = len(_audit(server))
    _reason(page, 'e2e: screened pass, schedule acceptable')
    page.get_by_role('button', name='Approve recommendation').click(); settle(page)
    assert page.get_by_text('APPROVED (simulated record)').count() >= 1
    rows = _audit(server)
    assert len(rows) > n0 and any('APPROVED' in ' '.join(r.values()) for r in rows)
    SHOTS.mkdir(parents=True, exist_ok=True)
    page.set_viewport_size({'width': 1920, 'height': 1080})
    page.screenshot(path=str(SHOTS / 'p04_scheduling_success_s50_approved_1920.png'), full_page=True)
    no_exception(page)


def test_p04_failure_blocks_approve_and_reject_keeps_prior(page, server):
    go(page, server, 'p04_scheduling')
    _screen_case(page, 'Failure: s62')
    assert page.get_by_text('SCREENED FAIL').count() >= 1
    assert page.get_by_role('button', name='Approve recommendation').is_disabled()
    _reason(page, 'e2e: AFE shortfall, reject')
    page.get_by_role('button', name='Reject').click(); settle(page)
    assert page.get_by_text('REJECTED — prior plan stays active').count() >= 1
    assert any('REJECTED' in ' '.join(r.values()) for r in _audit(server))
    page.set_viewport_size({'width': 1920, 'height': 1080})
    page.screenshot(path=str(SHOTS / 'p04_scheduling_failure_s62_rejected_1920.png'), full_page=True)
    no_exception(page)


def test_p07_large_opex_gives_no_finite_payback(page, server):
    go(page, server, 'p07_economics')
    page.get_by_role('tab', name='FIN-B economics').click(); settle(page)
    box = page.get_by_label('Support OPEX (USD/yr)')
    box.fill('50000'); box.press('Enter'); settle(page)
    assert page.get_by_text('no finite payback', exact=False).count() >= 1
    page.set_viewport_size({'width': 1920, 'height': 1080})
    page.screenshot(path=str(SHOTS / 'p07_economics_cost_sensitivity_opex50000_1920.png'), full_page=True)
    no_exception(page)
