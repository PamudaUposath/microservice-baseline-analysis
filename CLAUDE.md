# Project guide

Read this file, `RESEARCH_STATUS.md` and the latest folder in `weekly_progress/` before starting. The weekly plan is in `RESEARCH_PLAN.md`. Work on Windows with PowerShell; the path contains a space, so quote it. Use British English and simple wording.

The proposal of 15 October 2026 was **not found in this folder** in Week 01, so nothing here has been compared with it.

## Part A. Research context

**Title:** Impact of Monitoring Baselines on Microservice Failure Detection

**Aim:** Investigate how the selection of normal monitoring baselines influences the effectiveness of microservice failure detection using infrastructure metrics, service response signals and their combination.

**RQ1:** How does the source of normal monitoring data affect the effectiveness of microservice failure detection using infrastructure metrics, service response signals and their combination?

**RQ2:** How does the effect of baseline selection vary across microservice fault types and applications?

**Contribution:** a controlled empirical comparison. It is not a new algorithm. Combining signals and studying changing baselines are not claimed as new.

**Student:** W.L.D.P.U.D.A. Goonatilake, 2022/CSC/093. **Supervisor:** Dr. (Ms.) J. Samantha Tharani.

**Source of truth:** my proposal of 15 October 2026. If a copy is in this folder, read it first. If this prompt conflicts with it, follow the proposal and tell me.

### Design: nine conditions

| Monitoring configuration | Same-run | Other-run | Pooled-run |
|---|---|---|---|
| A: Infrastructure only | A1 | A2 | A3 |
| B: Service response only | B1 | B2 | B3 |
| C: Combined | C1 | C2 | C3 |

- **Same-run:** train on an earlier normal part of the target run. This baseline has seen the target's own history and the other two have not. Always report that difference.
- **Other-run:** train on normal data from one other repetition of the same application, service and fault.
- **Pooled-run:** train on normal data from several other repetitions. The target run is never included.
- **Detector:** scikit-learn Isolation Forest, with the same settings and the same threshold procedure in all nine conditions.
- **Primary measures:** false-positive rate on held-out normal data, fault-event detection rate, time to first detection.
- **Supporting measures:** precision, recall, F1. Always state the limits of injection-based labels.

### Dataset

RCAEval, metric tables and injection times only. Logs and traces are out of scope.

- Expected location: `data/raw/RCAEval/`, one folder per case, for example `re2ob_checkoutservice_cpu_1/`
- Source: https://huggingface.co/datasets/phamquiluan/RCAEval
- Benchmark code: https://github.com/phamquiluan/RCAEval

## Known data problems (checked in Week 01 on local files)

Full detail: `docs/data_quality_report.md`. Numbers: `results/tables/audit_summary.csv`.

- Data path: `data/raw/RCAEval`, revision `8b6c06a7a15bcecdbf70b611a13b789c5925dc17`. 735 cases, 192 scenarios. Read-only.
- **Group features by the suffix after the last underscore only.** Never search the whole column name: `"io"` also matches `recommendationservice_latency-90`. Use `group()` in `src/dataset.py`.
- `load` is "inferred to be a request rate". It is not documented.
- Old pilot results must not be used or shown (wrong features, and one alarm in 180 s counted as a detection).
- 325 cases, all in RE1, have under 720 s of normal data. Every case has at least 360 s. The split is **not decided**.
- RE1 has no disk I/O or socket metrics.
- RE1 Online Boutique mixes two recordings: CPU and memory cases (2,100 s, `latency`, `load`) and disk, delay and loss cases (360 s, `latency-50`, `latency-90`, `workload`).
- RE3 Train Ticket: 33% of latency and 30% of error values are missing.
- `re2ss_orders_disk_2` starts 409 s after the injection in `re2ss_orders_disk_1`. They share 312 s of identical data, so its first 312 "normal" seconds are not clean and the two runs are not independent.
- `re1ob_productcatalogservice_cpu_3` can be read, but its 17 `load` and 7 `error` columns are 98.5% empty.
- Four cases contain columns of another application: the case above, `re3ob_adservice_f3_2`, `re3ob_adservice_f3_3` and `re3ss_carts_f1_3`.
- 27 RE2 cases have no `error` columns. In 165 of 192 scenarios the repetitions do not all have the same columns.
- 129 cases start within 60 s of the end of the previous run, so early "normal" data may include recovery. Not yet tested.
- Four runs have under 300 s after injection: `re2ob_checkoutservice_cpu_2` (210 s, in the planned pilot), `re1ss_user_mem_1`, `re2ob_checkoutservice_mem_2`, `re1ss_catalogue_disk_3`.
- Rows are one second apart but values change less often, so rows are not independent samples.
- Do not reuse old exclusion lists. Nothing has been excluded or cleaned yet.

## Part D. Standing rules

**Integrity**
- Never invent results, figures, screenshots, citations, supervisor feedback or completed tasks.
- Report failed and unexpected results. Call pilot findings preliminary.
- Do not assume that any configuration or baseline will be best.
- If you cannot verify something, say so.

**Ask me first**
- Deleting, moving or overwriting any file you did not create
- Pushing to GitHub or publishing anything
- Installing Docker, Kubernetes or other system software
- Using paid services
- Changing the title, research questions or approved method

**Data**
- Never edit raw data files.
- Do not remove extreme values because they look unusual. Differences in normal behaviour are what this research studies.

**Experiments and data leakage (from Week 02)**
- Split in time order first, then fit any imputation or scaling on training data only. Isolation Forest does not normally need scaling.
- Never use backward fill, and never fill across a split boundary. Do not replace a missing column with zero without a documented reason.
- Keep training, calibration and test data separate. Set thresholds on calibration data only.
- Calibrate donor baselines on separate normal data from the donor runs.
- Use the same features, in the same order, across the runs being compared.
- Test all nine conditions on the same target timestamps, with equal total training sizes where possible. Rotate the target run.
- Choose donors by a fixed rule. With three repetitions there are only two possible donors, so pooled-run always uses both.
- Agree the split, threshold procedure, detection rule and time window with my supervisor, and fix them before looking at test results.
- Apply the same detection rule to held-out normal periods, and report false-alert events as well as the false-positive rate.
- Save the target run, donor runs, features, timestamps, settings, threshold and seed of every experiment.
- Measure uncertainty across independent runs, not across neighbouring seconds.
- Keep pilot results separate from final results.

**Code**
- Keep one shared implementation in `src/`. Do not copy code into weekly folders.
- Keep it simple. No deep learning, LLM detectors, databases or web applications.

## Part F. Every later week

1. **Start:** read `CLAUDE.md`, `RESEARCH_STATUS.md` and the latest weekly folder. Ask me for the supervisor's feedback if it is not recorded.
2. **Work:** do that week's roadmap row, adjusted for feedback.
3. **Evidence:** make figures and tables from that week's real outputs, using the shared scripts.
4. **Record:** create `weekly_progress/week_XX/` with `progress.md`, `findings.md`, `supervisor_feedback.md` and five to seven slides with speaker notes.
5. **Finish:** run the tests, check the numbers, update `RESEARCH_STATUS.md` and commit locally.

If there are no new results that week, show implementation evidence and open problems instead.
