# Reconstructed inputs

`raw/bra-rainfall-subnat-full.csv` was retrieved from the WFP/HDX Brazil rainfall
resource listed in `outputs/publication_audit/hdx_metadata_2026-10-23.json`.
The metadata declares CC BY. `rfh` is observed dekadal rainfall; `rfh_avg` is
climatology and is deliberately not used. Retain WFP/HDX attribution.

`raw/infodengue/{municipality-code}.json` are current API responses retrieved
on 23 October 2026 using `scripts/data/fetch_cases.py`. Counts are `casos`,
not estimated counts. Temperature and humidity are `tempmed` and `umidmed`.
The API's actual `data_iniSE` is retained and validated for every row.

Run `make rebuild-data` to reconstruct a candidate in `rebuilt/`. This command
does not automatically overwrite model inputs. The manifest records hashes,
coverage, missingness, and rainfall allocation assumptions. Raw downloads and
recoverable original-input archives are ignored by Git to avoid shipping the
1 GB upstream file. Static IDHM/population values retain their prior source and
require original provenance confirmation; population is not a model covariate.

Each observed dekadal rainfall total is allocated uniformly across its actual
8–11 days and aggregated to case reporting weeks. No absent observation becomes
zero. Mesquita has no usable rainfall in this source and is excluded from
rainfall-dependent complete-case models. Current-vintage API data cannot prove
historical availability or zero real-time leakage.
