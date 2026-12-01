"""ReGenATE Dashboard V3 — entrypoint. Run: streamlit run app.py   (offline simulation / replay only)."""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import streamlit as st
from core import paths, data, state, ui  # noqa: E402  (paths puts src/ on sys.path)

PAGES = [
    ('p01_control', 'Control Center', ':material/dashboard:'),
    ('p02_monitoring', 'Test Cell Monitoring', ':material/monitor_heart:'),
    ('p03_energy', 'Energy Management', ':material/bolt:'),
    ('p04_scheduling', 'Scheduling & Approval', ':material/view_timeline:'),
    ('p05_ai', 'AI Intelligence', ':material/psychology:'),
    ('p06_safety', 'Electrical Safety', ':material/health_and_safety:'),
    ('p07_economics', 'Facility & Economics', ':material/payments:'),
    ('p08_research', 'Research & Validation', ':material/science:'),
]


def _page(module, title):
    def run():
        ui.banner(state.scenario_text())
        st.title(title)
        importlib.import_module(f'views.{module}').render()
    run.__name__ = module
    return run


def sidebar():
    state.init()
    sb = st.sidebar
    sb.markdown('### ReGenATE\nIntelligent Energy Coordination for Regenerative Test Cells')
    sb.caption('Reference cell: Chroma 17020-type battery module cycling, 48 kW/cell modelled (8 stations × 6 kW; ASSUMED, not a vendor rating).')
    ids = sorted(data.results('run4_v2_e1_peak_b').instance_id.unique(), key=lambda s: int(s.rsplit('_s', 1)[1]))
    sb.selectbox('Workload (DS06 instance)', ids, key='instance', help='Seeds 50–99 of the Run 4 default-engine campaign (schedules archived).')
    sb.selectbox('Comparator (baseline)', state.COMPARATORS, key='comparator',
                 format_func=lambda m: ui.METHOD_LABEL.get(m, m), help='FIN-B default: B2 = existing shared DC with FIFO.')
    sb.radio('Cells behind one meter', state.CELLS, key='cells', horizontal=True)
    sb.radio('Tariff rule (TNB RP4 MV)', list(state.RULES), key='rule', format_func=lambda r: state.RULES[r])
    sb.radio('FX USD per MYR (ASSUMED)', ('0.21', '0.24'), key='fx', horizontal=True)
    sb.caption('Offline simulation / replay. No commands are sent to equipment.')


def main():
    st.set_page_config(page_title='ReGenATE V3', page_icon=':material/bolt:', layout='wide')
    ui.setup()
    sidebar()
    nav = st.navigation([st.Page(_page(m, t), title=t, icon=i, url_path=m, default=(k == 0)) for k, (m, t, i) in enumerate(PAGES)])
    nav.run()


if __name__ == '__main__':
    main()
