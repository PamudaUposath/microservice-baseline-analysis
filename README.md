# microservice-baseline-analysis

Empirical investigation of the impact of monitoring baselines on microservice failure detection using RCAEval and Isolation Forest.

A fourth-year Computer Science research project at the University of Jaffna. It compares three sources of normal training data (same run, one other run, several pooled runs) across three sets of signals (infrastructure, service response, both). This gives nine conditions, all with the same detector.

**State:** Week 01, dataset audit. There are no detection results yet. See `RESEARCH_STATUS.md`.

## Run it (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# download the data: see data/README.md
python src/dataset.py --data "data/raw/RCAEval"
python -m pytest
python scripts/weekly_figures.py --week 1 --data "data/raw/RCAEval"
python scripts/build_week01_slides.py
```

The audit and the figures each take about one minute.

## Folders

| Path | Contents |
|---|---|
| `src/dataset.py` | Feature groups, case loading and audit. Every script imports from here |
| `scripts/` | Figures and slides |
| `tests/` | Tests |
| `results/` | Generated figures and tables |
| `docs/` | Data quality report, decisions, plans |
| `weekly_progress/` | Slides, findings and progress for each week |
| `archive/` | Old copies of figures and code. Local only, not in Git |
| `data/` | Dataset notes. The data itself is not in Git |
