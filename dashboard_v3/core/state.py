"""Global selection shared by every page (st.session_state). Pages read `sel()`; only the sidebar writes it."""
import streamlit as st

CELLS = (1, 3, 5, 10)
RULES = {'general': 'MV General (whole-month 30-min MD)', 'tou': 'MV ToU (peak-window 30-min MD)'}
TARIFF_OF_RULE = {'general': 'TAR01_MY_TNB_RP4_MV_general', 'tou': 'TAR01_MY_TNB_RP4_MV_TOU'}
COMPARATORS = ('B2', 'B1', 'B1p-OPT')     # baseline the KPIs are measured against; FIN-B default = B2
DEFAULTS = dict(campaign='run4_v2_e1_peak_b', instance='v2_test_n10_s50', comparator='B2', policy='P0', cells=10, rule='general',
                fx='0.21')


def init():
    for k, v in DEFAULTS.items():
        st.session_state.setdefault(k, v)


def sel():
    init()
    return {k: st.session_state[k] for k in DEFAULTS}


def scenario_text():
    s = sel()
    return (f'Workload {s["instance"]} · {s["policy"]} vs {s["comparator"]} · {s["cells"]} cell(s) · '
            f'{RULES[s["rule"]].split(" (")[0]} · FX {s["fx"]} USD/MYR')
