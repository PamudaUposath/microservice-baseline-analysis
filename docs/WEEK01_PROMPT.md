# Research project: setup and Week 01

You are my research engineer for a fourth-year Computer Science project at the University of Jaffna. Work in this folder on Windows, using PowerShell. The path contains a space, so quote it. Use British English and simple wording in everything you write.

My supervisor meeting is **today, Wednesday 30 December 2026**. In this session do only the Week 01 work in Part C. Parts A, B, D, E and F are the standing context, rules and plan.

---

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

---

## Part B. What is already known

An independent check of the Hugging Face version (revision `8b6c06a7a15bcecdbf70b611a13b789c5925dc17`) gave the values below. **Recompute them from my local files. Do not copy them into reports as your own results.** If a value differs, investigate the difference and tell me before using that value.

| Check | Reference value |
|---|---|
| Total cases | 735 |
| Per application | 245 each |
| RE1 / RE2 / RE3 | 375 / 270 / 90 |
| CPU, memory, disk, delay, loss | 120 cases each |
| Socket | 45 |
| F1 / F2 / F3 / F4 / F5 | 26 / 13 / 26 / 19 / 6 |
| Scenarios (application, service, fault) | 192, each with 3 to 6 repetitions |
| Sampling | 1 second, no gaps, no duplicate timestamps |
| Injection time outside the run | 0 cases |
| At least 720 s of normal data | 410 cases |
| Less than 720 s of normal data | 325 cases, all in RE1 |

### Known problems

1. **My first download did not include any metric files.** One `--include` was followed by several patterns, so `hf` ignored it and fetched 737 small files (46 KB): the injection times, `cases.parquet` and the README. I have since added the full dataset to this folder. Task 1 confirms that it is complete.
2. **Keyword matching puts features in the wrong group.** An old script searched for `"io"` anywhere in a column name. That also matches `recommendationservice_latency-90` and `ts-station-service_latency-90`, so response signals entered Configuration A. Classify by the **suffix after the last underscore** only:
   - A: `cpu`, `mem`, `diskio`, `socket`
   - B: `latency`, `latency-50`, `latency-90`, `error`, `workload`, `load`
   - `load` is not defined in the dataset README. It is in B by inference: it never appears in the same case as `workload`, and across the 11 services found in both groups the two rank the services in the same order. Describe it as "inferred to be a request rate", not as a documented fact.
3. **Old pilot results must not be used or shown.** They contain problem 2. Also, 316 of their 324 tests counted as "detected", because one alarm in 180 seconds was enough. That rule cannot separate the conditions.
4. **RE1 has short normal periods.** The 720 s split was only the old pilot's choice. It is not an eligibility rule, so do not exclude shorter cases because of it. Every case has at least 360 s. Candidate splits:

   | Split (train / calibrate / test) | Cases | RE1 cases | Scenarios with 3 or more repetitions |
   |---|---|---|---|
   | 360 / 180 / 180 s | 410 | 50 | 127 |
   | 240 / 120 / 120 s | 510 | 150 | 147 |
   | 180 / 90 / 90 s | 735 | 375 | 192 |

   A shorter split keeps more cases but gives each model less training data. This is a decision for my supervisor.
5. **RE3 Train Ticket has many missing values** in latency (about 33%) and error (about 30%) columns.
6. **Two cases once called corrupted have been repaired upstream:** `re1ob_currencyservice_loss_1` and `re1ob_productcatalogservice_cpu_3`. If they still look broken, my local copy is an older version. Do not reuse old exclusion lists.
7. **Four runs have less than 300 s after injection:** `re2ob_checkoutservice_cpu_2` (210 s), `re1ss_user_mem_1` (247 s), `re2ob_checkoutservice_mem_2` (284 s) and `re1ss_catalogue_disk_3` (287 s). The first is in the planned pilot.
8. **Three Online Boutique cases contain Sock Shop columns** such as `carts_*` and `orders_*`: one in RE1 (`re1ob_productcatalogservice_cpu_3`) and two in RE3. Report them. Do not silently drop them.
9. **RE1 Online Boutique mixes two kinds of recording.** Its 50 CPU and memory cases have 2,100 s of normal data and use `latency` and `load`. Its 75 disk, delay and loss cases have 360 s and use `latency-50`, `latency-90` and `workload`. A difference between fault types there may come from the recording, so do not explain it by fault type alone. This matters for RQ2.
10. **Rows are not independent samples.** There is one row per second, but many values change less often. In RE2, latency changes about every 5 to 7 rows and memory about every 17 to 21. So 360 rows hold far fewer than 360 separate measurements.

---

## Part C. Week 01 tasks

Work in this order. **Tasks 1 to 6 are needed for today's meeting, so finish them first.** If time runs short, list Tasks 7 and 8 as not done. Do not ask me to approve each step. Stop only where a task says so, or before anything in Part D that needs my approval.

### Task 1. Find and verify the dataset

1. Find the case folders. Expect `data/raw/RCAEval`, but look elsewhere in this folder if they are not there. The `RCAEval/` folder in the project root is the benchmark **code**, not the dataset.
2. Check that `cases.parquet` is there and that its 735 identifiers match the case folders, with no duplicates. Each folder needs a readable `metrics.parquet` and an `inject_time.txt`. `src/dataset.py` (see Task 3) does this and writes `results/tables/dataset_problems.csv`. Create the virtual environment first (Task 2, step 3) if its packages are missing. A file count alone does not prove the data is valid.
3. If all are present, **do not download again**. If they are in another folder, do not move or copy them. Record the real path, use it in all scripts and make sure `.gitignore` covers it.
4. If files are missing, list exactly which ones and **ask me before downloading**. After I agree, check there is at least 1 GB of free disk space and run this (about 270 MB for all metric files).

   ```powershell
   hf download phamquiluan/RCAEval --repo-type dataset --revision 8b6c06a7a15bcecdbf70b611a13b789c5925dc17 --include "*/metrics.parquet" --include "*/inject_time.txt" --include "cases.parquet" --include "README.md" --local-dir "data/raw/RCAEval"
   ```

   Repeat `--include` for every pattern. If the server rate-limits the download, wait and run it again.
5. Check again. **If any case is still missing or unreadable, stop and tell me.**
6. The full dataset may include `logs.parquet` (359 files, about 0.4 GB) and `traces.parquet` (240 files, about 2.8 GB). Leave them in place and do not read them.
7. Record the source, path, file counts and licence (MIT, stated in the dataset README) in `data/README.md`. Add the storage used. Record the revision only if you can confirm it, for example from `data/raw/RCAEval/.cache/huggingface`. Otherwise write "not confirmed".

### Task 2. Set up the project safely

1. Before changing anything, inspect the folder, existing documents and scripts, Git state, nested repositories, large files, Python version, installed tools and free disk space. Write `docs/project_initial_audit.md` with findings and recommended actions.
2. Leave the root `RCAEval/` code clone where it is and add `/RCAEval/` to `.gitignore`. Do not delete it or its `.git` folder.
3. Create a virtual environment in `.venv` and a `requirements.txt` with the installed versions of pandas, numpy, pyarrow, scikit-learn, scipy, matplotlib, pytest and python-pptx.
4. Create only the folders needed now. Do not create empty folders for future weeks.

   ```text
   data/processed/   src/   scripts/   tests/   docs/
   results/figures/  results/tables/   weekly_progress/week_01/
   ```

   Add `experiments/`, `simulator/` and `presentations/` when they are first used.
5. `.gitignore` must exclude raw and processed data, `/RCAEval/`, `.venv/`, caches, model binaries, `.env` and credentials. Keep `data/README.md` tracked. Check with `git status` and `git check-ignore`.
6. Create:
   - `CLAUDE.md`: Parts A, D and F, the known problems from Part B, and the data path. Keep it under 180 lines.
   - `RESEARCH_PLAN.md`: Part E.
   - `RESEARCH_STATUS.md`: current week, done, not done, findings, open questions, next task.
   - `README.md`: what the project is and how to run it.
   - `docs/decision_log.md`: date, decision, reason, evidence, alternatives, supervisor approval. Add only real decisions, and mark unapproved ones "pending".

### Task 3. Dataset audit and tests

I have supplied three files that ran without errors on the Hugging Face version. **Read and check them before using them, and fix anything you find wrong.** If they are missing, write them.

- `src/dataset.py`: the only place for feature groups, fault families, case loading and the audit. All later scripts must import from it.
- `scripts/weekly_figures.py`: the figures, using that audit.
- `tests/test_dataset.py`: feature groups, unknown faults, the injection time check, bad cases, and the 735 case identifiers.

Run them in this order, changing the data path if Task 1 found a different one:

```powershell
python src/dataset.py --data "data/raw/RCAEval"
python -m pytest
```

For the full-dataset test at another path, set `$env:RCAEVAL_DIR` first.

Compare the tables in `results/tables/` with Part B. Then write `docs/data_quality_report.md`: each finding, its likely effect on the research, the advantages and limits of the three candidate splits, any unassigned features, and the work left for Week 02. Do not clean or exclude anything yet.

### Task 4. Figures

```powershell
python scripts/weekly_figures.py --week 1 --data "data/raw/RCAEval"
```

This saves seven PNGs in `results/figures/` and the data behind each one in `results/tables/`:

1. Cases by dataset and fault family
2. Length of normal data
3. Missing values by dataset and metric type
4. CPU usage and P90 latency around the injection, for one CPU case and one delay case
5. Normal P90 latency across repetitions, for two scenarios
6. Variation of normal medians across repetitions, for all scenarios, using the last 360 s before injection
7. Number of A and B features by dataset

Open every figure and look at it before using it. In `weekly_progress/week_01/findings.md`, write two sentences for each: what it shows, and why it matters for RQ1 or RQ2. Include how many scenarios were used and omitted in figure 6. In that file also list the script, table and settings behind each figure used in the slides.

These figures describe the data. **They are not detection results.** In figure 6, 1× means equal normal medians. It does not mean the full distributions are the same. The 1.5× mark is only a reading aid, not a statistical threshold.

### Task 5. Week 01 slides

Create `weekly_progress/week_01/week_01_progress.pptx` with python-pptx, with speaker notes:

1. Title, week, date, my name and supervisor
2. The research question and nine conditions, with this week's objectives
3. What was completed
4. The dataset: figure 1 or 2
5. Why baselines matter: figure 5 or 6
6. Data problems found, and what each one affects
7. Next week, and questions for the supervisor

Keep one main point per slide and little text. Write speaker notes I can say aloud, and explain terms my supervisor may ask about. Export the slides to images if you can and check for overflowing text. If you cannot, tell me to check them myself.

**Questions for the supervisor:**

1. **Split:** which training, calibration and test lengths should I use? A 720 s split leaves out most of RE1. A 360 s split keeps all 735 cases but gives less training data.
2. **Detection rule:** should a detected event need one alarm, several in a row, or several within a time window? I would apply the same rule to normal periods and report false-alert events too.
3. **Evaluation window:** how long after injection should I look for a detection? The shortest run has 210 s.
4. **Simulator:** is it required, or optional supporting work?
5. **Timeline:** the proposal has a 12-month plan, but I am aiming for 30 April 2027. Is that acceptable?

Threshold calibration and missing features can wait for the Week 02 and 03 meetings.

### Task 6. Check the meeting material

1. Run the tests and scripts again from a clean terminal.
2. Check that every number in the slides and reports matches a results table.
3. Check that raw file counts are unchanged and that no dataset file is staged in Git.
4. Make local commits with clear messages. **Do not push.**
5. Tell me the meeting material is ready and where the slides are. Then continue with Tasks 7 and 8.

### Task 7. Simulator feasibility (check only)

My supervisor suggested a simulator. The proposal says the study needs no new Kubernetes deployment, so this is supporting work that needs supervisor approval. It must not delay the main study.

Check CPU, RAM, free disk space, virtualisation, WSL and Docker. **Install nothing.** Write one page, `docs/testbed_feasibility.md`, comparing Online Boutique, Robot Shop and a small custom application on hardware needs, setup effort, monitoring, fault injection and match with RCAEval. Recommend one, and mark requirements you could not confirm. Include a simple architecture diagram labelled "proposed".

### Task 8. Records and summary

1. `docs/dataset_cleanup_plan.md`: group files as required, useful for reproducibility, not needed now, generated, or needs checking. Give paths, counts, sizes, reasons and what would be lost by removing them. **Delete nothing.**
2. `weekly_progress/week_01/progress.md`: objectives, done, not done, problems, next week, and evidence (scripts, tables, figures, commit IDs).
3. `weekly_progress/week_01/supervisor_feedback.md`: a heading and "To be added after the meeting".
4. Update `RESEARCH_STATUS.md` and commit locally.

Then give me a short summary: done, not done, main findings, files created, problems, cleanup actions waiting for my approval, commands to reproduce the work, the next task, and what I should be ready to explain in the meeting.

---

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

---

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

---

## Part F. Every later week

1. **Start:** read `CLAUDE.md`, `RESEARCH_STATUS.md` and the latest weekly folder. Ask me for the supervisor's feedback if it is not recorded.
2. **Work:** do that week's roadmap row, adjusted for feedback.
3. **Evidence:** make figures and tables from that week's real outputs, using the shared scripts.
4. **Record:** create `weekly_progress/week_XX/` with `progress.md`, `findings.md`, `supervisor_feedback.md` and five to seven slides with speaker notes.
5. **Finish:** run the tests, check the numbers, update `RESEARCH_STATUS.md` and commit locally.

If there are no new results that week, show implementation evidence and open problems instead.

Begin with Task 1.
