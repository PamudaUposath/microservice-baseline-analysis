# Decision log

| Date | Decision | Reason | Evidence | Alternatives | Supervisor approval |
|---|---|---|---|---|---|
| 30 Dec 2026 | Group features by the suffix after the last underscore | Searching the whole name puts some latency columns in the infrastructure group | `tests/test_dataset.py`; 0 unassigned features in `results/tables/audit_summary.csv` | Keyword search (wrong) | Pending |
| 30 Dec 2026 | Place `load` in the service response group, as "inferred to be a request rate" | It never appears with `workload` in one case, and both rank 11 services in the same order | `results/tables/load_vs_workload.csv` | Leave `load` out | Pending |
| 30 Dec 2026 | Do not use old pilot results | Wrong feature groups, and one alarm in 180 s counted as a detection | Reported by the student; the pilot files are not in this folder | None | Pending |

Not decided yet: split lengths, detection rule, evaluation window, treatment of the problem cases, simulator.
