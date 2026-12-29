# Data

The raw data is not stored in Git. This file is.

| Item | Value |
|---|---|
| Dataset | RCAEval, 735 fault-injection cases |
| Source | https://huggingface.co/datasets/phamquiluan/RCAEval |
| Revision | `8b6c06a7a15bcecdbf70b611a13b789c5925dc17`, confirmed: all 2,080 download records in `data/raw/RCAEval/.cache/huggingface` name it |
| Licence | MIT, stated in the dataset README |
| Local path | `data/raw/RCAEval/` |
| Checked | 30 December 2026 |

| Files | Count | Size (MB = 10^6 bytes) | Used |
|---|---|---|---|
| `metrics.parquet` | 735 | 269.3 | Yes |
| `inject_time.txt` | 735 | under 0.1 | Yes |
| `cases.parquet` | 1 | under 0.1 | Yes, as the case index |
| `logs.parquet` | 359 | 421.6 | No, out of scope |
| `traces.parquet` | 240 | 2,751.4 | No, out of scope |
| `root_cause.txt` | 8 | under 0.1 | No |
| `README.md`, `.gitattributes` | 2 | under 0.1 | README only |
| **Total** | **2,080** | **about 3,442** | |

The folder also has about 6 MB of Hugging Face download records in `.cache/`.

Never edit these files. To check them: `python src/dataset.py --data "data/raw/RCAEval"`.

To download only the files this project uses (about 270 MB):

```powershell
hf download phamquiluan/RCAEval --repo-type dataset --revision 8b6c06a7a15bcecdbf70b611a13b789c5925dc17 --include "*/metrics.parquet" --include "*/inject_time.txt" --include "cases.parquet" --include "README.md" --local-dir "data/raw/RCAEval"
```
