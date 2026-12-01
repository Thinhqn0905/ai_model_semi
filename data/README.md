# `data/`

Only metadata is tracked here. Raw datasets, processed Parquet files and generated benchmarks stay local or on Drive, for three reasons:

- they are large;
- some have licence restrictions;
- all of them are treated as read-only inputs.

| Path | Tracked | Content |
|---|---|---|
| `manifests/dataset_registry.json` | yes | DS01–DS08: source, DOI or article/version, licence and role |
| `manifests/ds08_metadata.json` | yes | EWELD audit metadata (DS08, not used in results) |
| `tariffs/*.yaml` | yes | Energy and demand rates, ToU window and holidays for: TAR01 Malaysia TNB RP4 (MV/HV, General/ToU), TAR02 Vietnam (actual, trial), TAR03 Singapore |
| `tariffs/sources/` | yes (HTML only) | Source captures for tariff provenance. PDFs are not redistributed |
| `vendor/README.md` | yes | Vendor document references (Chroma, EA, Keysight, etc.). These figures are VENDOR_REPORTED and never ReGenATE results |
| `ds05_proc/` | no | Processed DS05 cycles and traces (`ds05_cycles.parquet`, `ds05_traces/*.parquet`), produced by `python -m regenate.data.ds05` |
| `generated/` | no | Synthetic benchmark produced by `regenate.data.generator` |
| `processed/` | no | DS02 and DS04 loader outputs |

Downloaded files are untrusted: never execute code from them. Verify checksums against the registry.
