# Slide assets (real screenshots of Dashboard V3, 1920x1080, sidebar cropped)

All images come from the running app (`scripts/shoot_v3.py`), default scenario: workload v2_test_n10_s50, P0 vs B2, 10 cells, MV General, FX 0.21.

| File | Suggested caption |
|---|---|
| slide1_control_center.png | Control Center — every KPI carries its baseline, scope, unit and evidence label. Software increment over an existing shared DC bus: 0.160 kWh/instance [0.080, 0.229] (n=100, SIM_DATA_PROFILE); billed MD 15.12 kW for 10 cells (DS07 + TNB MV General, counterfactual). Offline simulation / replay. |
| slide2_scheduling_gantt.png | Scheduling — same workload before (B2 FIFO) and after (P0-E1-Peak): eligible starts shifted inside release/latest-start windows, lexicographic tardiness → energy → peak. Engineer approval only after electrical screening passes; simulated record, no command sent. |
| slide3_safety_resolution.png | Electrical safety — honest limit of the evidence: E1 compliance is shown at the campaign's 15-min resolution (P0 1/50 workloads with AFE shortfall); re-scoring the same schedules at 1-min gives 12/50. Independent hardware protection remains required (D012). |
