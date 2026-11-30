# Data dictionary (schemas read from the packaged files)

Units: kWh energy, kW power, h hours, min minutes, USD/MYR currency. Sign: import/charge positive, export/discharge reported as separate positive columns.
Timestamps: DS07 naive local Asia/Seoul, 1-min kW; DS06 instance time in h from t=0 (slot dt 0.25 h). Method IDs: B1 regen-to-AC, B1p-OPT optimised in-rack, B2 FIFO shared DC, P0 = P0-E1-Peak (rolling MILP), ORACLE = true durations.
Boundaries: see evidence_category in INPUT_MANIFEST.csv and the `boundary` column inside each file. Nulls = not recorded, never zero.

## data/runs/run3/demo/v2_test_n10_s0/decision_log.csv

| column | dtype |
|---|---|
| t_h | float64 |
| event | object |
| accepted | bool |
| reason | float64 |
| solve_s | float64 |
| validation | float64 |
| boundary | object |

## data/runs/run3/demo/v2_test_n10_s0/ledger.csv

| column | dtype |
|---|---|
| t_h | float64 |
| direct | float64 |
| self_use | float64 |
| dump | float64 |
| hvac | float64 |
| afe_short | float64 |
| afe_imp_dc | float64 |
| afe_exp_dc | float64 |
| p_import | float64 |
| p_export | float64 |
| boundary | object |

## data/runs/run3/demo/v2_test_n10_s0/schedule.csv

| column | dtype |
|---|---|
| stage | object |
| job_id | int64 |
| station | int64 |
| start_h | float64 |
| end_h | float64 |
| boundary | object |

## data/runs/run3/fin_v3_ds06.csv

| column | dtype |
|---|---|
| boundary | object |
| scenario | object |
| option | object |
| baseline | object |
| method | object |
| n | int64 |
| excluded_tt | int64 |
| alpha | float64 |
| demand_enabled | bool |
| physical_kwh | float64 |
| physical_ci_low | float64 |
| physical_ci_high | float64 |
| peak_kw | float64 |
| peak_ci_low | float64 |
| peak_ci_high | float64 |
| energy_bill_usd | float64 |
| export_credit_effect_usd | float64 |
| demand_saving_usd | float64 |
| annual_net_usd | float64 |
| annual_ci_low | float64 |
| annual_ci_high | float64 |
| capex_usd | float64 |
| opex_usd | float64 |
| missing | object |
| qualification | object |
| break_even_capex_usd | float64 |
| break_even_ci_low | float64 |
| break_even_ci_high | float64 |
| npv_usd | float64 |
| payback_years | float64 |
| set | object |
| dc_usd_kw_month | float64 |

## data/runs/run3/screen_e1.csv

| column | dtype |
|---|---|
| run | object |
| instance_id | object |
| method | object |
| afe_kw | float64 |
| link_a | float64 |
| approved | bool |
| v_min | float64 |
| v_max | float64 |
| i_peak | float64 |
| kinds | object |
| peak_sink_kw | float64 |
| peak_src_kw | float64 |
| max_step_kw | float64 |

## data/runs/run3_v2_e1_peak/results.csv

| column | dtype |
|---|---|
| instance_id | object |
| n_jobs | int64 |
| n_stations | int64 |
| flex | float64 |
| peak_stage | bool |
| use_cases | object |
| boundary | object |
| method | object |
| topology | object |
| TT_h | float64 |
| makespan_h | float64 |
| completed_jobs | int64 |
| violations | int64 |
| solve_s | float64 |
| mip_gap | float64 |
| import_kwh | float64 |
| export_kwh | float64 |
| net_kwh | float64 |
| peak_import_kw | float64 |
| direct_reuse_kwh | float64 |
| self_use_kwh | float64 |
| recoverable_kwh | float64 |
| dump_kwh | float64 |
| loss_kwh | float64 |
| status | object |
| n_replans | float64 |
| n_rejected | float64 |

## data/runs/run4/fac_gen_10cells/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4/fac_gen_3cells/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4/fac_gen_5cells/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4/fac_grid/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4/fac_grid_tnb/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4/fac_grid_tnb_3cells/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4/fac_tou_10cells/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4/fac_tou_5cells/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4/fin_fac_gen_fx0.21/clustered_summary.csv

| column | dtype |
|---|---|
| option | object |
| n_cells | int64 |
| n_facilities | int64 |
| boundary | object |
| qualification | object |
| missing | object |
| annual_demand_local | float64 |
| annual_demand_local_lo | float64 |
| annual_demand_local_hi | float64 |
| annual_energy_local | float64 |
| annual_energy_local_lo | float64 |
| annual_energy_local_hi | float64 |
| annual_gross_local | float64 |
| annual_gross_local_lo | float64 |
| annual_gross_local_hi | float64 |
| annual_net_usd | float64 |
| annual_net_usd_lo | float64 |
| annual_net_usd_hi | float64 |
| npv | float64 |
| npv_lo | float64 |
| npv_hi | float64 |
| ceiling_3y | float64 |
| ceiling_3y_lo | float64 |
| ceiling_3y_hi | float64 |
| ceiling_5y | float64 |
| ceiling_5y_lo | float64 |
| ceiling_5y_hi | float64 |
| ceiling_10y_discounted | float64 |
| ceiling_10y_discounted_lo | float64 |
| ceiling_10y_discounted_hi | float64 |
| payback_status | object |
| facility_input | object |
| tariff | object |

## data/runs/run4_rt2/fac_gen_1cell_n100/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4_rt2/fac_tou_1cell_n100/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4_rt2/fac_tou_hol_1cells/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4_rt2/fac_tou_hol_5cells/facility_md.csv

| column | dtype |
|---|---|
| facility | object |
| month | object |
| method | object |
| md_window | object |
| n_cells | int64 |
| block_h | float64 |
| n_blocks | int64 |
| md_bg_kw | float64 |
| md_kw | float64 |
| md_increment_kw | float64 |
| md_time | object |
| bg_md_time | object |
| cell_kwh | float64 |
| cell_peak_kw | float64 |
| coverage | float64 |
| boundary | object |

## data/runs/run4_rt3/screen_sizing_summary.csv

| column | dtype |
|---|---|
| afe_kw | int64 |
| bus_kw | int64 |
| method | object |
| n | int64 |
| approved | float64 |
| kinds | object |

## data/runs/run4_rt3/sizing_summary.csv

| column | dtype |
|---|---|
| afe_kw | int64 |
| bus_kw | int64 |
| method | object |
| n | int64 |
| solved | int64 |
| status | object |
| net_kwh | float64 |
| peak_kw | float64 |
| TT_h | float64 |
| viol | int64 |

## data/runs/run4_v2_e1_peak100/results.csv

| column | dtype |
|---|---|
| instance_id | object |
| n_jobs | int64 |
| n_stations | int64 |
| flex | float64 |
| peak_stage | bool |
| use_cases | object |
| boundary | object |
| method | object |
| topology | object |
| TT_h | float64 |
| makespan_h | float64 |
| completed_jobs | int64 |
| violations | int64 |
| solve_s | float64 |
| mip_gap | float64 |
| import_kwh | float64 |
| export_kwh | float64 |
| net_kwh | float64 |
| peak_import_kw | float64 |
| direct_reuse_kwh | float64 |
| self_use_kwh | float64 |
| recoverable_kwh | float64 |
| dump_kwh | float64 |
| loss_kwh | float64 |
| status | object |
| n_replans | float64 |
| n_rejected | float64 |

## data/runs/run4_v2_e1_peak_b/results.csv

| column | dtype |
|---|---|
| instance_id | object |
| n_jobs | int64 |
| n_stations | int64 |
| flex | float64 |
| peak_stage | bool |
| use_cases | object |
| boundary | object |
| method | object |
| topology | object |
| TT_h | float64 |
| makespan_h | float64 |
| completed_jobs | int64 |
| violations | int64 |
| solve_s | float64 |
| mip_gap | float64 |
| import_kwh | float64 |
| export_kwh | float64 |
| net_kwh | float64 |
| peak_import_kw | float64 |
| direct_reuse_kwh | float64 |
| self_use_kwh | float64 |
| recoverable_kwh | float64 |
| dump_kwh | float64 |
| loss_kwh | float64 |
| status | object |
| n_replans | float64 |
| n_rejected | float64 |

## data/runs/run4_v2_e1_peak_b/schedules.parquet

| column | dtype |
|---|---|
| instance_id | object |
| method | object |
| job_id | int64 |
| station | int64 |
| start_h | float64 |
| end_h | float64 |

## data/runs/run4_v2_safe_chk_final/results.csv

| column | dtype |
|---|---|
| instance_id | object |
| n_jobs | int64 |
| n_stations | int64 |
| flex | float64 |
| peak_stage | bool |
| use_cases | object |
| boundary | object |
| method | object |
| topology | object |
| TT_h | float64 |
| makespan_h | float64 |
| completed_jobs | int64 |
| violations | int64 |
| solve_s | float64 |
| mip_gap | float64 |
| import_kwh | float64 |
| export_kwh | float64 |
| net_kwh | float64 |
| peak_import_kw | float64 |
| direct_reuse_kwh | float64 |
| self_use_kwh | float64 |
| recoverable_kwh | float64 |
| dump_kwh | float64 |
| loss_kwh | float64 |
| initial_plan | object |
| n_replans | int64 |
| n_rejected | int64 |
| status | object |

## data/runs/run4_v2_safe_chk_final/schedules.parquet

| column | dtype |
|---|---|
| instance_id | object |
| method | object |
| job_id | int64 |
| station | int64 |
| start_h | float64 |
| end_h | float64 |

## data/runs/run4_v2_safe_p0/results.csv

| column | dtype |
|---|---|
| instance_id | object |
| n_jobs | int64 |
| n_stations | int64 |
| flex | float64 |
| peak_stage | bool |
| use_cases | object |
| boundary | object |
| method | object |
| topology | object |
| TT_h | float64 |
| makespan_h | float64 |
| completed_jobs | int64 |
| violations | int64 |
| solve_s | float64 |
| mip_gap | float64 |
| import_kwh | float64 |
| export_kwh | float64 |
| net_kwh | float64 |
| peak_import_kw | float64 |
| direct_reuse_kwh | float64 |
| self_use_kwh | float64 |
| recoverable_kwh | float64 |
| dump_kwh | float64 |
| loss_kwh | float64 |
| initial_plan | object |
| n_replans | int64 |
| n_rejected | int64 |
| status | object |

## data/runs/run4_v2_safe_p0/schedules.parquet

| column | dtype |
|---|---|
| instance_id | object |
| method | object |
| job_id | int64 |
| station | int64 |
| start_h | float64 |
| end_h | float64 |

## data/ds05_proc/ds05_cycles.parquet

| column | dtype |
|---|---|
| use_case | object |
| period | object |
| cycle_file | object |
| cycle_no | float64 |
| error | object |
| t0_s | float64 |
| t1_s | float64 |
| dur_h | float64 |
| e_charge_kwh | float64 |
| e_discharge_kwh | float64 |
| h_charge | float64 |
| h_discharge | float64 |
| h_rest | float64 |
| p_charge_max_w | float64 |
| p_discharge_max_w | float64 |
| v_min | float64 |
| v_max | float64 |
| i_abs_max | float64 |
| n_rows | float64 |
| median_dt_s | float64 |
| t_amb_mean_c | float64 |
| v_cell1_mean | float64 |
| v_cell2_mean | float64 |
| rte | float64 |
| provenance | object |

## data/models/branchC_model_metrics.csv

| column | dtype |
|---|---|
| dataset | object |
| target | object |
| model | object |
| n_test | int64 |
| mae | float64 |
| rmse | float64 |
| nmae | float64 |
| skill_vs_prev_cycle | float64 |
| coverage80 | float64 |
| pinball | float64 |
| boundary | object |

## data/models/run3_cycle_model/cycle_metrics.csv

| column | dtype |
|---|---|
| split | object |
| target | object |
| use_case | object |
| model | object |
| n | int64 |
| mae | float64 |
| mape_median | float64 |
| skill_vs_prev | float64 |

## data/models/run3_cycle_model/cycle_pred.parquet

| column | dtype |
|---|---|
| cycle_file | object |
| use_case | object |
| split | object |
| r_dur | float64 |
| r_ech | float64 |
| r_eds | float64 |

## data/models/run3_cycle_model/cycle_pred_gated.parquet

| column | dtype |
|---|---|
| cycle_file | object |
| use_case | object |
| split | object |
| r_dur | float64 |
| r_ech | float64 |
| r_eds | float64 |

## data/models/run3_cycle_model/gates.csv

| column | dtype |
|---|---|
| target | object |
| use_case | object |
| th | float64 |
| val_mae | float64 |

## data/models/run3_cycle_model/selection.csv

| column | dtype |
|---|---|
| target | object |
| val_mae_log | float64 |
| leaves | int64 |

## data/models/run4_eta/metrics_T1.csv

| column | dtype |
|---|---|
| use_case | object |
| subset | object |
| progress | object |
| model | object |
| n | int64 |
| mae | float64 |
| rmse | float64 |
| skill_vs_previous | float64 |
| median_ape | float64 |
| pinball | float64 |
| coverage80 | float64 |
| width80 | float64 |
| predict_ms | float64 |
| boundary | object |

## data/models/run4_eta/metrics_T2.csv

| column | dtype |
|---|---|
| use_case | object |
| subset | object |
| progress | object |
| model | object |
| n | int64 |
| mae | float64 |
| rmse | float64 |
| skill_vs_previous | float64 |
| median_ape | float64 |
| pinball | float64 |
| coverage80 | float64 |
| width80 | float64 |
| predict_ms | float64 |
| boundary | object |

## data/models/run4_eta/predictions_T1.parquet

| column | dtype |
|---|---|
| cycle_file | object |
| use_case | object |
| true | float64 |
| model | object |
| q10 | float64 |
| q50 | float64 |
| q90 | float64 |

## data/models/run4_eta/predictions_T2.parquet

| column | dtype |
|---|---|
| cycle_file | object |
| use_case | object |
| true | int64 |
| elapsed_min | int64 |
| model | object |
| q10 | float64 |
| q50 | float64 |
| q90 | float64 |

## data/wp_ec/01_bom_verified.csv

| column | dtype |
|---|---|
| item_id | object |
| function | object |
| location | object |
| manufacturer | object |
| part_number | object |
| quantity_basis | object |
| quantity_by_scale | object |
| existing_status | object |
| FIN_case | object |
| AC_DC | object |
| rating | object |
| compatibility_status | object |
| price_low | object |
| price_base | object |
| price_high | object |
| currency | object |
| source_url | object |
| source_date | object |
| price_status | object |
| limitations | object |

## data/wp_ec/02_cost_model.csv

| column | dtype |
|---|---|
| cost_id | object |
| FIN_case | object |
| item | object |
| one_time_or_recurring | object |
| scope_fixed_or_per_cell_or_per_station | object |
| quantity_rule | object |
| unit | object |
| low | object |
| base | object |
| high | object |
| currency | object |
| evidence_status | object |
| source | object |
| already_in_base_capex | object |
| notes | object |

## data/wp_ec/03_economics_results.csv

| column | dtype |
|---|---|
| scenario_id | object |
| FIN_case | object |
| baseline | object |
| policy | object |
| cell_count | object |
| tariff | object |
| fx | object |
| annual_bill_saving_usd | object |
| annual_incremental_opex_usd | object |
| annual_net_usd | object |
| capex_usd | object |
| payback_years | object |
| npv10_usd | object |
| capex_ceiling_3y | object |
| capex_ceiling_5y | object |
| extra_cost_headroom_3y | object |
| extra_cost_headroom_5y | object |
| benefit_range | object |
| coverage | object |
| assumptions | object |
| decision | object |

## data/wp_ec/04_sensitivity.csv

| column | dtype |
|---|---|
| scenario_id | object |
| parameters_changed | object |
| inputs | object |
| outputs | object |
| decision | object |

## data/wp_ec/05_fmea.csv

| column | dtype |
|---|---|
| failure_mode | object |
| cause | object |
| effect | object |
| S | object |
| O | object |
| D | object |
| RPN | object |
| rationale | object |
| current_safeguard | object |
| proposed_mitigation | object |
| evidence | object |
| verification_status | object |
| owner | object |
| site_requirement | object |

## data/wp_ec/monthly_results.csv

| column | dtype |
|---|---|
| factory_id | object |
| month | object |
| cell_count | object |
| tariff_id | object |
| baseline_id | object |
| policy_id | object |
| campaign_id | object |
| baseline_md_kw | object |
| proposed_md_kw | object |
| baseline_bill_myr | object |
| proposed_bill_myr | object |
| baseline_import_kwh | object |
| proposed_import_kwh | object |
| baseline_export_kwh | object |
| proposed_export_kwh | object |
| coverage | object |
| evidence_category | object |

## data/ds05_proc/ds05_traces/*.parquet

t_s (s from cycle start), p_charge_w, p_discharge_w (W per module), v (V), i (A), use_case, period, cycle_file, v_cell1, v_cell2, t_amb_c (deg C). Station power = module x 25 (ASSUMED scaling).

Other fin_fac_* folders share the schema of fin_fac_gen_fx0.21 (clustered_summary, facility_summary, monthly, sensitivities).

## data/derived/resolution_check.csv  (DERIVED, scripts/resolution_check.py)

Archived run4_v2_e1_peak_b schedules (seeds 50-99) re-scored with the backend ledger at two time steps; no re-optimisation.

| column | dtype | meaning |
|---|---|---|
| i | object | instance_id |
| m | object | method (B1, B1p-OPT, B2, P0, ORACLE) |
| res | object | `15min` (campaign scoring grid) or `1min` (native DS05 trace) |
| net | float64 | net M0 kWh (import - export) |
| peak | float64 | peak M0 AC import kW |
| self | float64 | in-station (in-rack) reuse kWh |
| afe_steps | int64 | steps with AFE shortfall (DC demand > 20 kW) |
| short | float64 | AFE shortfall kWh (unmet DC demand) |
| boundary | object | evidence label |

## runtime/audit_log.csv  (written by the app; simulated records only)

| column | meaning |
|---|---|
| timestamp_utc | ISO-8601 UTC time of the transition |
| proposal_id | `<mode>:<campaign>:<instance>:<method>` |
| campaign, instance, method | candidate identity |
| mode | REPLAY or LIVE_SOLVE |
| from_state, to_state | PROPOSED, SCREENED_PASS, SCREENED_FAIL, SCREEN_MISSING, APPROVED, REJECTED |
| screening | screening summary at the time of the transition |
| reason | engineer reason (required for approve/reject) |
| actor | system or engineer |
| boundary | `OFFLINE SIMULATION - no command sent` |

## WP-EC cost_model.csv (optional upload on P07)

Schema and validation rules: docs/wp_ec_interface.md.
