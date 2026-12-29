# Research status

**Current week:** 01 (30 December 2026). **Next meeting:** 6 January 2027.

**Phase:** dataset auditing and preprocessing planning. No cleaning rule has been applied.

## Done

Project setup, dataset verification and audit, seven figures, slides, simulator feasibility check, clean-up plan.

## Not done

Preprocessing, baselines, detector, any detection result. Comparison of the plan with the proposal.

## Findings

- All 735 cases are readable. 410 have at least 720 s of normal data, and all have at least 360 s.
- Normal medians differ by 1.5 times or more in 55 of 192 scenarios (CPU) and 54 of 182 (P90 latency). This describes the data and is not a detection result.
- Two repetitions share 312 s of data. Four cases have columns of another application. 27 cases have no error columns.
- Details: `docs/data_quality_report.md`.

## Open questions for the supervisor

1. Split lengths
2. Detection rule
3. Evaluation window
4. Is the simulator required?
5. Is finishing by 30 April 2027 acceptable?

## Waiting for the student

- A copy of the proposal in `docs/`
- Supervisor feedback for Week 01
- Approval of clean-up actions in `docs/dataset_cleanup_plan.md`

## Next task

Week 02: write eligibility and cleaning rules, starting with the problem cases in the data quality report.
