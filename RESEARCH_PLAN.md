# Research plan

## Part E. Roadmap

Provisional. Adjust it to actual progress and supervisor feedback.

| Week | Meeting | Main research | Evidence to show | Simulator, only if approved |
|---|---|---|---|---|
| 01 | 30 Dec | Setup and dataset audit | Audit, figures, tests | Feasibility check |
| 02 | 6 Jan | Cleaning rules, eligibility, preprocessing | Before and after summary, eligible cases | Choose application and tools |
| 03 | 13 Jan | Feature sets, splits and three baselines | Feature lists, split diagram, leakage tests | Run the application locally |
| 04 | 20 Jan | Isolation Forest, nine-condition pilot (RE2 Online Boutique, checkout service, CPU then delay) | Anomaly scores, first comparison | Generate traffic, collect metrics |
| 05 | 27 Jan | Pilot analysis, **January progress presentation** | Formal slides | First CPU fault, if feasible |
| 06 | 3 Feb | Apply feedback and freeze the method | Written experiment settings | |
| 07 | 10 Feb | RE1 experiments, eligible cases | Results tables | |
| 08 | 17 Feb | RE2 experiments | Results tables | |
| 09 | 24 Feb | RE3 experiments, repeat any failed runs | Results tables | |
| 10 | 3 Mar | Resource faults | Comparison figures | |
| 11 | 10 Mar | Network faults | Comparison figures | |
| 12 | 17 Mar | Code-level faults | Comparison figures | |
| 13 | 24 Mar | Applications and baselines compared | RQ1 and RQ2 figures | |
| 14 | 31 Mar | Sensitivity checks and statistical analysis | Intervals, effect sizes | Repeated runs |
| 15 | 7 Apr | Results and discussion chapters | Draft chapters | |
| 16 | 14 Apr | **Full report draft by 15 April** | Complete draft | |
| 17 | 21 Apr | Supervisor corrections, reproducibility check | Corrected draft | |
| 18 | 28 Apr | Final corrections, slides, viva preparation | Final version by 30 April | |

The two weeks after 15 April are contingency for corrections. If the simulator falls behind, stop it and continue the main study.

**January progress presentation** (`presentations/january_progress/`): problem and gap, method, progress since the proposal, data quality, preprocessing, feature groups, baselines, detector, preliminary nine-condition results, simulator status, limitations, remaining work and references. Include speaker notes and likely viva questions with answers. Label work as completed, ongoing or planned.

**Simulator target for January, if approved:** one existing application running locally, with real CPU, memory and latency graphs. A fault injection is a bonus. Keep its data separate from RCAEval.

Write the report a little every week, starting now with the dataset section.
