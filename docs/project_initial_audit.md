# Initial project audit, 30 December 2026

The folder was inspected before any project file was created or changed.

## Findings

| Area | Finding |
|---|---|
| Git | Branch `main`, one commit (`2642aff`), level with `origin/main` on GitHub. `.gitignore` had uncommitted additions for data, caches and `.venv` |
| Untracked files | `setup-dataset.md`, seven `week01_fig*.png` files in the root, `week01_package/` |
| Nested repositories | None. `setup-dataset.md` records a clone of the benchmark code into `RCAEval/`, but that folder is not here now |
| Proposal | No copy found in this folder |
| Old pilot | No pilot scripts or results found in this folder |
| Dataset | `data/raw/RCAEval`, 2,080 files, about 3.4 GB, complete (see `data/README.md`) |
| Large files | Only dataset files, already ignored by Git |
| Python | 3.14.7. No virtual environment existed |
| Supplied code | `week01_package/` holds `dataset.py`, `weekly_figures.py`, `test_dataset.py` and the Week 01 prompt |
| Tools | Git 2.55, `hf`, Docker Desktop, kubectl, WSL 2 with Ubuntu, Node.js, PowerPoint |
| Free disk space | E: 114.4 GB, C: 161.9 GB, D: 36.7 GB |

## Actions

| Action | State |
|---|---|
| Copy the supplied code to `src/`, `scripts/` and `tests/`, leaving the originals in place | Done |
| Create `.venv` and `requirements.txt` | Done |
| Ignore `/RCAEval/`, model files and secrets in Git | Done |
| Limit pytest to `tests/`, because the original copy, now in `archive/`, has the same file name | Done, `pytest.ini` |
| Put the proposal in `docs/` so that the plan can be checked against it | **Needs the student** |
| Tidy the root folder: old figures and code to `archive/`, `setup-dataset.md` and the prompt to `docs/` | Done later, at the student's request |

## Changes made to the supplied code

The feature groups, fault families, case loading and split counts were correct and are unchanged.

- `dataset.py`: added checks for runs that share recorded time, columns of another application, empty and mostly empty columns, and the gap since the previous run. Added summary tables.
- `weekly_figures.py`: figure 2 called 720 s "the proposed pilot split", but it was only the old pilot's choice, so the wording was corrected. Figure 6 now also gives the RE3 repetition counts. Figure 7 has more room for its labels.
- `test_dataset.py`: added two tests for the new checks.
