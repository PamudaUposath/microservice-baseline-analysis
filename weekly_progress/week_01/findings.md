# Week 01 findings

These figures describe the data. They are **not** detection results.

**Figure 1, cases by dataset and fault family.** The dataset has 735 cases, 245 for each application, and code-level faults appear only in RE3 (90 cases). For RQ2, a difference between code-level and other faults cannot be separated from a difference between RE3 and the other suites.

**Figure 2, length of normal data.** 410 of 735 cases have at least 720 s of normal data, and the other 325 are all in RE1. For RQ1, the split length decides which cases can be studied and how much each baseline can learn.

**Figure 3, missing values.** RE3 Train Ticket has the most missing values, with 33.4% of latency and 29.9% of error cells empty, and RE1 has no disk I/O or socket metrics. For RQ1 and RQ2, a weak result for one configuration may come from missing signals and not from the baseline.

**Figure 4, signals around two faults.** In the CPU case, the median CPU value rises from 0.38 to 19.99 and median P90 latency from 0.22 to 0.45; in the delay case, latency rises from 0.22 to 4.38 and CPU only from 0.39 to 0.46. For RQ2, these two examples show why the useful signal may depend on the fault type, but two runs cannot prove it.

**Figure 5, normal latency across repetitions.** In the checkout service CPU scenario, normal P90 latency medians differ by 3.8 times (0.80 against 0.21), while in the delay scenario they are almost equal (1.0 times). For RQ1, a baseline from another run may be suitable in one scenario and unsuitable in another.

**Figure 6, variation across all scenarios.** The highest normal median is at least 1.5 times the lowest in 55 of 192 scenarios for CPU and in 54 of 182 for P90 latency. For RQ1, this shows that normal behaviour differs between repetitions in over a quarter of scenarios, so the choice of baseline could matter, although most scenarios vary less than this.

- CPU: 192 scenarios used, 0 omitted. Latency: 182 used, 10 omitted. All 10 are RE1 Online Boutique CPU and memory scenarios, which record `latency` and not `latency-90`.
- 1× means equal medians, not equal distributions. The 1.5× mark is a reading aid, not a statistical threshold.
- RE1 has more repetitions (5) than RE2 (3), which tends to increase its highest-to-lowest ratio, so suites should not be ranked by this figure.
- The largest latency ratio is 32.2× (`re2ss_orders_delay`) and the largest CPU ratio is 10.7× (`re2tt_ts-order-service_loss`).
- Figure 5 uses all 720 s and gives 3.8×. Figure 6 uses the last 360 s and gives 3.6× for the same scenario.

**Figure 7, feature counts.** Cases have 24 to 273 infrastructure features and 21 to 110 response features. For RQ1 and RQ2, the combined configuration can be dominated by infrastructure features, especially in Train Ticket.

## Sources of the figures used in the slides

Script: `scripts/weekly_figures.py --week 1 --data "data/raw/RCAEval"`.

| Slide | Figure (`results/figures/`) | Table (`results/tables/`) | Settings |
|---|---|---|---|
| 4 | `week01_fig2_normal_data_length.png` | `week01_fig2_normal_data_length.csv` | Rows before injection, groups at 360, 480 and 720 s |
| 5 | `week01_fig6_normal_variation_all.png` | `week01_fig6_normal_variation_all.csv` | Faulted service, last 360 s before injection, 1.5× mark, jitter seed 42 |

Slide 6 shows `week01_fig3_missing_values.png`: missing cells as a percentage of recorded cells, before any imputation.

Slides 3, 6, 7 and 8 use `audit_summary.csv`, `week01_fig3_missing_values.csv`, `overlapping_runs.csv`, `cases_most_missing.csv` and `other_app_columns.csv`.
