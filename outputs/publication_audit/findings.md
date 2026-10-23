> **Follow-up correction:** The rainfall and calendar fixes described below have now been implemented. Raw API records for all 92 municipalities, the observed rainfall download, and reconstruction hashes are retained in `data_sources/`. Corrected-data model fits are in progress; see `outputs/corrected_analysis/STATUS.json`. This audit below records the original findings, not the current implementation status.

# Publication source audit — 23 October 2026

**Status: source-data problems require resolution before submission.** The numerical
forecast audit passes for the supplied panel; that does not validate the meaning
or calendar alignment of its inputs. No model inputs or fitted results were
replaced during this audit.

## Located and verified locally

The nearby `/Users/ethanmassey/VS_Code_Test/fixing-data-files/` directory contains
source tables and repair/merge/cleaning scripts. Its complete panel is byte-for-byte
identical to this repository's 76,544-row panel. All six source columns match all
76,544 panel rows, allowing the documented conversion of zero temperature/humidity
to missing values. See `local_source_comparison.json`. The comparison script is
`scripts/analysis/audit_local_source_tables.py`; it reads the nearby folder without
modifying it. This establishes the relationship to those tables, not proof that
the currently saved repair script generated every historical row.

## 1. Rainfall variable: critical

`fixing-data-files/api_calls_to_csv.py:199–202` constructs precipitation from
`rfh_avg / 10`. The provider's Brazil dataset metadata defines `rfh_avg` as the
long-term average and `rfh` as the dekadal rainfall total. These are different
quantities. The script explicitly repairs only 2018 weeks 30–37 and 2025 weeks
43–52; the original full-history construction script was not found in the
searched VS_Code_Test project tree.

The existing panel also has identical rainfall values for every one of 4,784
municipality-week pairs between 2017 and 2023, and for all 4,784 pairs between
2013 and 2019. Those pairs share the same non-leap calendar layout. This is strong
evidence of a repeated climatological pattern, rather than independent realized
rainfall observations. The exact full-history transformation remains unverified.
Do not describe the current variable as measured weekly rainfall without resolving
this. A rainfall-biology interpretation and the selected rainfall lag are provisional.

The repair routine additionally expands every dekad into exactly ten days and
mixes calendar year with ISO week number (`api_calls_to_csv.py:220–225`). End-of-month
dekads do not all have ten days. A reconstructed weekly quantity needs correct
interval boundaries, explicit treatment of missing observations, and a stated
aggregation/disaggregation method. Prefer actual daily rainfall aggregated to the
case reporting intervals when possible; dividing a dekadal total is an assumption.

Source: [WFP/HDX Brazil metadata API](https://data.humdata.org/api/3/action/package_show?id=bra-rainfall-subnational).
The retrieved metadata is saved alongside this report.

## 2. Case/rainfall calendar alignment: confirmed mismatch in code

The repair script requests InfoDengue epidemiological year/week and discards
`data_iniSE`, then assigns rainfall by ISO week number. The merge script joins
only municipality/year/week. Model scripts reinterpret these keys as ISO Mondays.

Direct API records for Rio de Janeiro returned:

| Epidemiological key | API start date | Current model date |
|---|---|---|
| 202301 | 2023-01-01 (Sunday) | 2023-01-02 (Monday) |
| 202302 | 2023-01-08 (Sunday) | 2023-01-09 (Monday) |

A label change alone does not realign rainfall. Retain actual source interval
start/end dates and aggregate climate to those same intervals before making lagged
features. Reassess all year boundaries using the provider calendar.

Sources: [InfoDengue API documentation](https://info.dengue.mat.br/services/api/doc)
and the two-record API response saved as `infodengue_sample_2026-10-23.json`.

## 3. Missingness and historical availability

The repair script converts an empty API response into zero cases, temperature and
humidity. It also replaces missing `rfh_avg` with zero. The weather cleaner later
changes zero temperature/humidity to missing, but case/rainfall zeros remain.
Missing API records must be distinguished from observed zero incidence/rainfall;
their actual frequency in the supplied panel cannot be recovered from these
flattened files alone.

No historical issue-date snapshots were found in the located source folder. The
14-day reporting delay remains an analysis assumption. Current HDX metadata
specifies preliminary and final product schedules, not a universal 14-day delay.
Infodengue describes reporting delays and retrospective updates. The current API
response is evidence about the calendar, not a recreation of what was known in 2023.

Source: [InfoDengue methods](https://info.dengue.mat.br/informacoes/).

## 4. Provenance and licensing: partly resolved

- The current HDX Brazil metadata declares Creative Commons Attribution (CC BY).
  Record attribution and the exact dataset/version used in the rebuilt panel.
- The named transportation repository declares CC0-1.0 and links its data archive
  at https://doi.org/10.5061/dryad.bzkh189j5. This identifies an upstream source and
  declared license, but does not establish an exact-version match for each local
  Parquet file or historical availability of its static network.
- The nearby RJ.json is identical to the local map, but neither copy establishes
  the original map provider or redistribution terms. This remains unresolved.
- IDHM/population source tables match the panel, but their original retrieval
  records and precise source versions remain unverified.
- No project-level LICENSE or CITATION file was found in the analysis repository.
  Historical access dates in references.bib are not verified by this audit.

Source: [transportation repository README](https://github.com/andrezaleite/reproducibility_transportation_hubs-early_warning_surveillance_systems).

## 5. Code and results

The current forecast audit was rerun successfully: 13 models, one benchmark, 52
weeks, 4,661 common observations, and 84 independently recomputed result values.
That confirms the exported calculations match the current inputs. It does not
resolve the rainfall/calendar problems above. No expensive model refit or clean
machine environment reconstruction was performed during this source audit.

## Required next sequence

1. Recover or reconstruct rainfall from the intended observational variable and
   actual date intervals; retain raw files, download dates and version metadata.
2. Rebuild the panel on the documented case-week intervals, preserving missingness.
3. Validate the new input panel against raw records, then rerun lag selection,
   full-data fits, and full-year forecasting. Do not just rename the current dates.
4. Only then finalize numerical manuscript edits, citations, licenses and release.

The current S9 ranking is reproducible for the old panel, but must not be promised
to survive a corrected rainfall/calendar reconstruction.
