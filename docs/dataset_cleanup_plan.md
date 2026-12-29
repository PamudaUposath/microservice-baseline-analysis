# Clean-up plan

**Nothing has been deleted.** Every action here needs the student's approval.

| Group | Path | Files | Size | Reason | Lost if removed |
|---|---|---|---|---|---|
| Required | `data/raw/RCAEval/*/metrics.parquet` | 735 | 269.3 MB | All analysis | The study cannot run |
| Required | `data/raw/RCAEval/*/inject_time.txt` | 735 | under 0.1 MB | Separates normal and fault periods | The study cannot run |
| Required | `data/raw/RCAEval/cases.parquet` | 1 | under 0.1 MB | Case index | The completeness check |
| Useful for reproducibility | `data/raw/RCAEval/README.md`, `.gitattributes` | 2 | under 0.1 MB | Licence and description | Local proof of source and licence |
| Useful for reproducibility | `data/raw/RCAEval/.cache/` | 2,083 | about 6 MB | Records the dataset revision | Proof of the revision |
| Useful for reproducibility | `setup-dataset.md` | 1 | under 0.1 MB | Record of the download | The download history |
| Not needed now | `data/raw/RCAEval/*/traces.parquet` | 240 | 2,751.4 MB | Traces are out of scope | Trace analysis, until downloaded again |
| Not needed now | `data/raw/RCAEval/*/logs.parquet` | 359 | 421.6 MB | Logs are out of scope | Log analysis, until downloaded again |
| Not needed now | `data/raw/RCAEval/*/root_cause.txt` | 8 | under 0.1 MB | Not used | Extra notes on 8 RE3 cases |
| Generated | `.venv/` | many | about 543 MB | Made from `requirements.txt` | Nothing, can be made again |
| Generated | `results/` | 24 | about 2 MB | Made by the scripts | Nothing, can be made again |
| Needs checking | `week01_fig1` to `week01_fig7` PNG files in the root | 7 | about 1.6 MB | Older versions of the figures. Figure 6 shows the same data in another font | The earlier versions |
| Needs checking | `week01_package/` | 4 | under 0.1 MB | Original prompt and code, since copied and improved | The original prompt, unless kept elsewhere |

## Suggestions

1. Keep logs and traces for now. There is 114.4 GB free, so the 3.2 GB is not a problem.
2. Move the seven root PNG files out of the project, or delete them, to avoid using an old version by mistake.
3. Keep `WEEK01_PROMPT.md`. The code in `week01_package/` can go once the new versions are accepted.
