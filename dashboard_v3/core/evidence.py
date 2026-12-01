"""Evidence categories (requirements §2) and how they are shown. Every KPI carries one."""
MEASURED = 'MEASURED'
SIM_DATA = 'SIM_DATA_PROFILE'
SIM_ASSUMED = 'SIM_ASSUMED_PROFILE'
SOURCE = 'SOURCE_REPORTED'
VENDOR = 'DATASHEET/VENDOR_REPORTED'
ASSUMED = 'ASSUMED'
DERIVED = 'DERIVED'
NOT_VERIFIED = 'NOT_VERIFIED'
REPLAY = 'SAVED_RESULT_REPLAY'
PRED_REPLAY = 'SAVED_PREDICTION_REPLAY'
LIVE_SOLVE = 'LIVE_SOLVE (offline demo)'
BLOCKED = 'BLOCKED'

DESCRIPTION = {
    MEASURED: 'Measured public data (DS05 battery cycles, DS07 factory loads).',
    SIM_DATA: 'Simulation driven by measured DS05 cycle shapes; station scaling, windows and limits ASSUMED.',
    SIM_ASSUMED: 'Simulation with assumed synthetic profiles.',
    SOURCE: 'Value quoted from an official source document (e.g. TNB tariff PDF).',
    VENDOR: 'Vendor or datasheet statement; not measured by the team.',
    ASSUMED: 'Assumption (annualisation, FX, cost estimate, benchmark parameter).',
    DERIVED: 'Calculated in this app from the cited inputs.',
    NOT_VERIFIED: 'Provenance or matching not verified.',
    REPLAY: 'Read from an archived campaign result; nothing was re-solved.',
    PRED_REPLAY: 'Archived model predictions replayed; not real-time inference.',
    LIVE_SOLVE: 'Existing optimizer called now on a small demo workload.',
    BLOCKED: 'Required input is missing; no value shown.',
}

NA = 'N/A'


def na(reason):
    """Explicit unavailable value: never 0, never a placeholder number."""
    return f'{NA} — {reason}'
