# Week 01 progress, 30 December 2026

## Objectives

Verify the dataset, set up the project, find data problems, and prepare the first supervisor meeting.

## Done

- Dataset verified: 735 of 735 cases readable, revision confirmed, no new download needed
- Virtual environment, Git rules, project guide, plan and decision log
- Supplied audit code checked and extended; 13 tests pass
- Seven figures and their tables; data quality report
- Eight slides with speaker notes (one more than the usual limit, for the proposed cleaning actions), exported to images and checked for overflowing text
- Simulator feasibility check (nothing installed) and clean-up plan (nothing deleted)

## Not done

- The plan was not compared with the proposal, because no copy is in this folder
- Cleaning rules are proposed in slide 7 but none has been applied
- No preprocessing, baselines or detection. These are planned for later weeks

## Problems

- `re2ss_orders_disk_1` and `re2ss_orders_disk_2` share 312 s of data
- `re1ob_productcatalogservice_cpu_3` is readable but its `load` and `error` columns are 98.5% empty
- A fourth case (`re3ss_carts_f1_3`) has columns of another application
- 129 cases start within 60 s of the previous run; the effect is not tested

## Next week (meeting 6 January 2027)

Cleaning and eligibility rules, common features, missing-value rules, and a test of early normal data in close runs.

## Evidence

| Evidence | Place |
|---|---|
| Scripts | `src/dataset.py`, `scripts/weekly_figures.py`, `scripts/build_week01_slides.py`, `tests/test_dataset.py` |
| Main tables | `results/tables/audit_summary.csv`, `dataset_audit.csv`, `split_options.csv`, `overlapping_runs.csv` |
| Figures | `results/figures/week01_fig1` to `week01_fig7` |
| Commits | `6b2a07b` code, `d84251b` results, `46a7dbd` documents and slides |
