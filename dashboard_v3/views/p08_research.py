"""P08 Research & Validation: ladder, paired CIs, decomposition, AI NO-GO, electrical campaigns, facility, provenance, limits."""
import plotly.graph_objects as go
import streamlit as st
from core import data, export, state, svc_overview as ov, ui
from core.evidence import SIM_DATA, SOURCE, MEASURED, DESCRIPTION


def _ci_bar(df, x, y, lo, hi, title, unit):
    fig = go.Figure(go.Bar(x=df[x], y=df[y], marker_color=[ui.METHOD_COLORS.get(str(m).split(' ')[0], ui.COLORS['nominal']) for m in df[x]],
                           error_y=dict(type='data', symmetric=False, array=df[hi] - df[y], arrayminus=df[y] - df[lo]),
                           hovertemplate='%{x}: %{y:.3f} ' + unit + '<extra></extra>'))
    fig.update_layout(title=title, yaxis_title=unit, height=340, **ui.PLOT)
    return fig


def render():
    s = state.sel()
    tabs = st.tabs(['Baseline ladder', 'Decomposition', 'AI ablation / NO-GO', 'Electrical campaigns', 'Facility multi-cell',
                    'Provenance', 'Limitations & export'])

    with tabs[0]:
        lad = ov.ladder()
        st.markdown(f'D022 campaign `{ov.ENGINE}`, n=100 matched DS06 workloads, paired bootstrap 95 % CI '
                    f'(10 000 resamples, seed 0). **{SIM_DATA}**.')
        c1, c2 = st.columns(2)
        c1.plotly_chart(_ci_bar(lad[lad.method != 'B1'], 'method', 'saved_vs_B1_kwh', 'ci_lo', 'ci_hi', 'Net M0 energy saved vs B1', 'kWh/instance'),
                        width='stretch')
        fig = go.Figure(go.Bar(x=lad.method, y=lad.peak_kw, marker_color=[ui.METHOD_COLORS[m] for m in lad.method]))
        fig.update_layout(title='Mean cell peak import', yaxis_title='kW', height=340, **ui.PLOT)
        c2.plotly_chart(fig, width='stretch')
        st.dataframe(lad.round(3), hide_index=True, width='stretch')
        st.caption('violation_steps counts violating slots (+ deadline misses); instances_with_violation counts workloads. '
                   'Archived Run 4 (padded binning, superseded by D022) reported 13 steps in 9 instances. ORACLE knows true durations and is not deployable.')

    with tabs[1]:
        dec = ov.decomposition()
        same = dec[dec.evidence == SIM_DATA]
        st.plotly_chart(_ci_bar(same, 'step', 'kwh', 'lo', 'hi', f'Energy saved per layer, same campaign {ov.ENGINE} (paired, kWh/instance)',
                                'kWh/instance'), width='stretch')
        st.dataframe(dec.round(3), hide_index=True, width='stretch')
        eq = ov.equal_tt_b2_p0()
        st.markdown(f"**Production parity check (B2 → P0):** {eq['n_equal']}/{eq['n']} workloads have identical tardiness; on that subset "
                    f"P0 saves {eq['p']['mean']:.3f} kWh [{eq['p']['lo']:.3f}, {eq['p']['hi']:.3f}] (all 100: see ladder).")
        st.warning('Steps within one campaign sum arithmetically, but attribution is not causal: B1p-OPT → B2 changes topology and '
                   'scheduling together, and P0 has higher mean tardiness than the one-shot/FIFO methods. B0 → B1 is SOURCE_REPORTED '
                   'from a different campaign and must not be added to the others.')

    with tabs[2]:
        st.markdown(f'**{SOURCE}** — numbers transcribed from the Run 4 final evaluation report (§4, §5, §15); the diagnostic raw '
                    'campaigns are not packaged, so they cannot be recomputed here. Positive = saves energy vs P0 (kWh/instance) '
                    'except AI-BILL (kW billed MD).')
        ab = ov.AI_ABLATION.copy()
        ab['status'] = ab.verdict.map(lambda v: ui.chip('reject' if v.startswith(('FAIL', 'NO-GO')) else 'na', v))
        st.markdown(ab.drop(columns='verdict').to_html(index=False, escape=False, float_format='{:.3f}'.format, na_rep='—'), unsafe_allow_html=True)
        st.info('Decision (D017/D019/D020): AI is retained only for ETA and engineer advisory. Scheduling is optimisation-only (P0-E1-Peak). '
                'ETA accuracy (skill 0.60 = MAE reduction vs previous cycle) does not establish downstream savings.')

    with tabs[3]:
        sc = ov.safety_closure()
        c1, c2 = st.columns(2)
        ui.kpi(c1, 'D021 safety closure: violation-free', f"{sc['violation_free']}/{sc['n']}", 'instances', 'hard limits AFE 20 / bus 32 / step 10 kW',
               f"initial plan {sc['initial_plan']}", SIM_DATA)
        siz, scr = data.sizing()
        ok = siz[(siz.afe_kw == 20) & (siz.bus_kw == 16)]
        ui.kpi(c2, 'Sizing candidate AFE 20 / bus 16 kW', f"{int(ok.solved.min())}/{int(ok.n.max())}", 'solved, all methods',
               'separate campaign run4_rt3', f"violations {int(ok.viol.sum())}", SIM_DATA)
        st.caption('The 99/100 safety closure and the 30-instance sizing study are different campaigns and are never combined.')
        if sc['initial_plan'].get('fifo_unscreened'):
            ui.show_chip('warn', 'Discrepancy: the n=100 closure file records s53 as fifo_unscreened; only the final-code recheck '
                                 '(below, 2 instances) records fifo_screened_ok. "0 unscreened fallbacks" holds for the recheck only.')
        st.markdown('**Failure / fallback cases (run4_v2_safe_chk_final)**')
        st.dataframe(sc['cases'], hide_index=True, width='stretch')
        st.caption('s62: 1 AFE-shortfall step, 0.26 kWh unmet; M0 AC peak 20.62 kW = AFE saturated at 20 kW DC (20/0.97), under every planning margin; true cycles deviate from the recipe. '
                   'Residual modelled risk -> hardware protection. s53: MILP infeasible -> FIFO screened on the recipe (ok).')
        with st.expander('Sizing campaign tables (run4_rt3)'):
            st.dataframe(siz, hide_index=True, width='stretch')
            st.dataframe(scr, hide_index=True, width='stretch')

    with tabs[4]:
        mc = ov.multicell()
        st.markdown(f'B2 → P0-E1-Peak billed-MD reduction at one MV meter, independent scheduling per cell (not centralised). '
                    f'n=70 facility-months, 10 DS07 factories, factory-clustered 95 % CI. **{SIM_DATA} + {MEASURED} DS07, unsynchronised.**')
        fig = go.Figure()
        for rule, color in (('general', ui.COLORS['sink']), ('tou', ui.COLORS['source'])):
            d = mc[mc.rule == rule]
            fig.add_trace(go.Scatter(x=d.cells, y=d.md_reduction_kw, name=rule, mode='lines+markers', line_color=color,
                                     error_y=dict(type='data', symmetric=False, array=d.ci_hi - d.md_reduction_kw, arrayminus=d.md_reduction_kw - d.ci_lo)))
        fig.update_layout(xaxis_title='cells behind one meter', yaxis_title='kW (30-min billed MD)', height=330, **ui.PLOT)
        st.plotly_chart(fig, width='stretch')
        st.dataframe(mc.round(2), hide_index=True, width='stretch')

    with tabs[5]:
        st.markdown('Evidence categories used in this app:')
        st.markdown('\n'.join(f'- **{k}** — {v}' for k, v in DESCRIPTION.items()))
        pv = ov.provenance()
        with st.expander(f'Packaged input files ({len(pv)} rows, sha256 from the handoff INPUT_MANIFEST)'):
            st.dataframe(pv, hide_index=True, width='stretch')
        with st.expander('Data readiness'):
            st.dataframe(ov.readiness(), hide_index=True, width='stretch')

    with tabs[6]:
        st.markdown('\n'.join(f'- {x}' for x in ov.LIMITATIONS))
        md, csv = export.build(s, ov.kpis(s), ov.LIMITATIONS)
        c1, c2 = st.columns(2)
        c1.download_button('Export scenario report (Markdown)', md, file_name='regenate_scenario_report.md', mime='text/markdown', key='p08_md')
        c2.download_button('Export scenario KPIs (CSV)', csv, file_name='regenate_scenario_kpis.csv', mime='text/csv', key='p08_csv')
