"""Shared presentation: theme, offline banner, KPI cards with evidence, status chips (text + icon, never colour alone)."""
import html
import streamlit as st
from core.evidence import DESCRIPTION

# palette: source (discharge/regen) vs sink (charge), nominal vs optimized, warning/reject
COLORS = dict(source='#E07B39', sink='#2F6FB3', nominal='#8A94A6', optimized='#1B9E77', direct='#1B9E77',
              import_='#2F6FB3', export='#E07B39', warn='#C98A00', reject='#C0392B', ok='#1B7F4C', na='#6B7280')
METHOD_COLORS = {'B0': '#4B5563', 'B1': '#8A94A6', 'B1p': '#A3A3A3', 'B1p-OPT': '#6B7280', 'B2': '#E0A458', 'B3': '#B07AA1',
                 'P0': '#1B9E77', 'ORACLE': '#2F6FB3'}
METHOD_LABEL = {'B1': 'B1 regen-to-AC (FIFO)', 'B1p-OPT': 'B1p-OPT in-rack reuse, optimised', 'B2': 'B2 shared DC, FIFO',
                'P0': 'P0-E1-Peak (ReGenATE)', 'ORACLE': 'ORACLE (perfect foresight, not deployable)', 'B3': 'B3 shared DC static'}
PLOT = dict(template='plotly_white', margin=dict(l=10, r=10, t=40, b=10), legend=dict(orientation='h', y=-0.2))

CSS = """
<style>
.block-container {padding-top: 2.6rem; max-width: 1500px;}
.rg-banner {background:#0F2233; color:#fff; padding:6px 14px; border-radius:6px; font-size:0.85rem; margin-bottom:8px;
  display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap}
.rg-banner b {color:#FFC857}
.rg-card {border:1px solid #D9DEE5; border-radius:8px; padding:10px 12px; background:#FFFFFF; height:100%}
.rg-card .lbl {font-size:0.78rem; color:#4B5563; text-transform:uppercase; letter-spacing:.03em}
.rg-card .val {font-size:1.55rem; font-weight:650; color:#0F2233; line-height:1.25}
.rg-card .unit {font-size:0.85rem; color:#4B5563; font-weight:400}
.rg-card .meta {font-size:0.74rem; color:#6B7280; margin-top:4px}
.rg-ev {display:inline-block; font-size:0.68rem; padding:1px 6px; border-radius:10px; background:#EEF2F7; color:#374151;
  border:1px solid #D9DEE5; margin-top:4px}
.rg-chip {display:inline-block; padding:2px 10px; border-radius:12px; font-size:0.82rem; font-weight:600; color:#fff}
</style>
"""

ICON = {'ok': '✔', 'warn': '⚠', 'reject': '✖', 'na': '○', 'info': 'ℹ'}


def setup():
    st.markdown(CSS, unsafe_allow_html=True)


def banner(scenario_text=''):
    st.markdown(f'<div class="rg-banner"><span><b>OFFLINE SIMULATION / REPLAY</b> — not connected to any factory, PLC or MES. '
                f'Approvals are simulated records only.</span><span>{html.escape(scenario_text)}</span></div>',
                unsafe_allow_html=True)


def kpi(col, label, value, unit='', baseline='', scope='', evidence='', fmt='{:,.3f}'):
    """value may be a number or an explicit 'N/A — reason' string."""
    v = fmt.format(value) if isinstance(value, (int, float)) and value == value else html.escape(str(value))
    meta = ' · '.join(x for x in (f'vs {baseline}' if baseline else '', scope) if x)
    col.markdown(f'<div class="rg-card"><div class="lbl">{html.escape(label)}</div><div class="val">{v} '
                 f'<span class="unit">{html.escape(unit)}</span></div><div class="meta">{html.escape(meta)}</div>'
                 f'<span class="rg-ev" title="{html.escape(DESCRIPTION.get(evidence, ""))}">{html.escape(evidence)}</span></div>',
                 unsafe_allow_html=True)


def chip(status, text):
    """status in ok|warn|reject|na|info; renders icon + text so it never relies on colour only."""
    color = COLORS.get(status, COLORS['na'])
    return f'<span class="rg-chip" style="background:{color}">{ICON.get(status, "")} {html.escape(text)}</span>'


def show_chip(status, text):
    st.markdown(chip(status, text), unsafe_allow_html=True)


def evidence_note(*items):
    st.caption(' · '.join(f'**{e}**: {DESCRIPTION.get(e, "")}' for e in items))
