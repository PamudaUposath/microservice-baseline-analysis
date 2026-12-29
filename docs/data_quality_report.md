# Data quality report, Week 01

Source: RCAEval, revision `8b6c06a7`, local copy. Every number comes from `src/dataset.py` and is stored in `results/tables/`. Nothing has been cleaned or excluded.

## 1. Result

All 735 cases are present and readable, and match `cases.parquet`. There are no gaps in time, duplicate times, infinite values or non-numeric columns. The injection time is inside every run. However, several cases need a decision before they are used as normal baselines.

## 2. Comparison with the reference values

| Check | Reference | Local files | Same |
|---|---|---|---|
| Cases; per application | 735; 245 | 735; 245 | Yes |
| RE1 / RE2 / RE3 | 375 / 270 / 90 | 375 / 270 / 90 | Yes |
| CPU, memory, disk, delay, loss | 120 each | 120 each | Yes |
| Socket | 45 | 45 | Yes |
| F1 / F2 / F3 / F4 / F5 | 26 / 13 / 26 / 19 / 6 | 26 / 13 / 26 / 19 / 6 | Yes |
| Scenarios; repetitions | 192; 3 to 6 | 192; 3 to 6 | Yes |
| Under 720 s of normal data | 325, all RE1 | 325, all RE1 | Yes |
| Under 300 s after injection | 4 cases | The same 4 cases | Yes |
| Split options | 410 / 510 / 735 cases | 410 / 510 / 735 cases | Yes |
| Cases with columns of another application | 3 | **4** | **No** |
| `re1ob_productcatalogservice_cpu_3` | Repaired upstream | **Readable, but 40.76% of its cells are empty** | **No** |

The two differences are not caused by an old download, because the local revision is the reference revision.

The run lengths after injection (210, 247, 284 and 287) count rows, and include the injection second.

## 3. Findings not in the reference list

### 3.1 Two repetitions share recorded data

`re2ss_orders_disk_2` starts 409 s after the fault was injected in `re2ss_orders_disk_1`. The two cases share 312 s, and all compared values in that period are equal.

- The first 312 of the 720 "normal" seconds of repetition 2 were recorded after the fault in repetition 1. They may show recovery and not normal behaviour.
- The two repetitions are not fully independent, so one should not simply be used as a donor baseline for the other.
- It is the only such pair. The last 360 s before injection are not affected, so figure 6 is not affected.

### 3.2 One "repaired" case is still mostly empty in two signals

In `re1ob_productcatalogservice_cpu_3`, 24 columns (17 `load`, 7 `error`) are 98.5% empty. CPU, memory and latency are present. It can support Configuration A, but its Configuration B is much weaker than in its sister runs. The other repaired case, `re1ob_currencyservice_loss_1`, has no missing values.

### 3.3 A fourth case has columns of another application

| Case | Foreign columns |
|---|---|
| `re1ob_productcatalogservice_cpu_3` | 7 |
| `re3ob_adservice_f3_2` | 30 |
| `re3ob_adservice_f3_3` | 30 |
| `re3ss_carts_f1_3` (new) | 22 |

In all four cases over 20% of cells are empty. The foreign columns also explain most of the missing RE3 Online Boutique memory values in figure 3: 8.8% with the two cases and 0.7% without them.

### 3.4 Some response signals are absent

27 RE2 cases have no `error` columns at all (Online Boutique 3, Sock Shop 23, Train Ticket 1). The dataset README does not explain this. It could mean that no errors were seen, but that is not confirmed, so the columns must not be filled with zero without a reason.

### 3.5 Columns differ between repetitions

In 165 of 192 scenarios the repetitions do not all have the same columns. Also, 186 cases have at least one column with no value in the normal period, and 79 have a column that is empty for the whole run. A model cannot learn from these columns.

### 3.6 Many runs follow each other closely

129 cases start within 60 s of the end of the previous run of the same application. Their early "normal" data may include recovery from the previous fault. This is a possibility and has not been tested.

## 4. Likely effect on the research

| Finding | Effect |
|---|---|
| Short normal periods in RE1 | A long split removes most of RE1, which reduces the evidence for RQ1 and RQ2 |
| Shared time (3.1) and close runs (3.6) | A baseline may contain fault or recovery data. This is a direct threat to RQ1 |
| Different columns between repetitions | Other-run and pooled-run need the same features, so the common columns must be used |
| Missing latency (33%) and errors (30%) in RE3 Train Ticket | Configuration B is weaker there, so a poor result may come from the recording |
| No disk I/O or socket metrics in RE1 | Configuration A cannot see disk activity directly in RE1, so RE1 and RE2 disk results are not directly comparable |
| Two recordings in RE1 Online Boutique | A difference between fault types may come from the recording (RQ2) |
| Cases with no error columns | Configuration B differs between cases |
| Slow updates: in RE2, latency changes about every 5 to 7 rows and memory about every 17 to 21 | Rows are not independent. Uncertainty must be measured across runs |
| Runs with a short period after injection | The evaluation window cannot be longer than 210 s if every case must have a full window |

## 5. Split options

| Split (train / calibrate / test) | Cases | RE1 / RE2 / RE3 | Scenarios with 3 or more repetitions |
|---|---|---|---|
| 360 / 180 / 180 s | 410 | 50 / 270 / 90 | 127 |
| 240 / 120 / 120 s | 510 | 150 / 270 / 90 | 147 |
| 180 / 90 / 90 s | 735 | 375 / 270 / 90 | 192 |

- **720 s:** the most training data and the longest normal test. It loses 325 cases, and RE1 keeps only Online Boutique CPU and memory cases. It would use the affected seconds in 3.1.
- **480 s:** keeps 100 more cases, all RE1 Train Ticket. All of RE1 Sock Shop is still lost.
- **360 s:** keeps every case and scenario. The model sees 180 s, which is only about 9 to 11 memory updates in RE2. A 90 s test gives a coarse false-positive rate.

A mixed choice is possible, such as 360 s for the main study and 720 s as a sensitivity check. The supervisor should decide.

## 6. Feature groups

Every column has a group: there are 0 unassigned features. `load` is in the service response group by inference only. It never appears in a case with `workload`, and the rank correlation between the two across 11 services is 1.00.

## 7. Work for Week 02

1. Write eligibility rules for the problem cases, with reasons.
2. Choose common features per scenario, and a rule for columns that are empty in the normal period.
3. Choose an imputation rule that uses training data only, with no backward fill.
4. Test whether early normal data differs from later normal data in the 129 close runs.
5. Decide how to treat `re2ss_orders_disk_1` and `re2ss_orders_disk_2`.
