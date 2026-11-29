# Lab review status

Reviewed 29 November 2026. This repository is prepared for technical and scientific
review; it is not certified ready for journal submission.

## Verification performed

| Check | Result |
| --- | --- |
| `make check` | Passed Python/R syntax, analysis tests, and reconstruction unit tests. |
| `make forecast-check` | Passed leakage tests for all 13 eligible models and five Python audit/stability tests. |
| `make forecast-audit` | Passed: 84 recomputed metric values, 4,612 common observations, 52 target weeks. |
| `python3 scripts/data/validate_panel.py` | Passed against local raw sources and reconstruction hashes: 67,160 panel rows. |
| Descriptive `verify_evaluation(Path.cwd())` | Passed for run `20261023T143743_64879`. |
| Forecast stability screen | Review required for S10 and S11. |

The forecast run checked was `20261023T143228_93184`. Model fitting was not repeated
for this repository cleanup. Existing tests and recorded-output audits were run
in the available local environment; a fresh-machine installation was not tested.
R dependencies emitted hardware-probe warnings during tests, which still exited
successfully.

## Scientific questions for review

1. S10 and S11 produce extreme forecasts. Preserve these results in the primary
   comparison and distinguish any post-hoc sensitivity analysis from that design.
2. Provider data are retrospective downloads, without issue-date vintages. The
   assumed 14-day reporting delay does not establish historical availability.
3. The full-year evaluation was specified after earlier 2023 results had been
   examined; it is not prospective external validation.
4. Rainfall is allocated uniformly within observed dekads. It is an approximation
   to weekly rainfall, and missing coverage excludes some municipality-weeks.
5. Confirm that every manuscript table and figure uses the intended current run.
   Existing historical figures are retained but are not all revalidated here.

## Engineering and release follow-up

- Restore and test a pinned R environment on a clean machine. The installer
  installs missing packages; recorded package versions are evidence, not a lockfile.
- The Python prototype requirements differ from the recorded analysis environment.
  Distinguish prototype dependencies from plotting and data-processing dependencies
  before promising an exact Python environment recreation.
- Several model scripts repeat data preparation and model setup. Further shared
  helper extraction should be accompanied by equivalence tests and new run manifests.
- Some historical descriptive provenance records contain absolute paths. Local
  verification succeeded, but relocation of those records needs a portability review.
- Confirm static covariate and map-boundary provenance and redistribution terms;
  choose a code license with the project owners before public release.

## Working-tree organization

The main README is the current entry point. The former long overview is retained
in `docs/historical_notes.md`, explicitly marked as historical. Existing analysis
and figure edits were preserved. A previously deleted publication-readiness file
was not restored; active documentation now links here.

Personal résumé files, course materials, and personal image directories have
been removed from the working tree. The historical output backup was sanitized
to remove personal media while preserving retained research files byte-for-byte.
Local document builds and previews (`output/` and `tmp/`) are excluded from source archives.
These exclusions do not remove already tracked content from Git history. A public
Git release needs a separate history/content review.
