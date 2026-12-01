# `configs/`

| File | Used by | Content |
|---|---|---|
| `bench_v1.yaml` | `regenate.data.generator` | Synthetic benchmark for Run 1–2: instance counts, scenarios S1–S3, recipes, assumed power levels |
| `elec_grounded.yaml` | `regenate.electrical.grounded` | Converter efficiencies derived from DS03 datasheets, used as `ElecParams` overrides |
| `economics_v1.yaml`, `economics_v3.yaml` | `regenate.economics` | Cost model, tariff selection, FX, CAPEX items and annualisation assumptions |

Values are **assumptions** unless the file cites a source. Changing a value changes the evidence boundary of every result derived from it.
