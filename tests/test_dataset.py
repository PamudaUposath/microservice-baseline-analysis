"""Run with: python -m pytest
The full-dataset test needs the data folder. Set RCAEVAL_DIR if it is not data/raw/RCAEval."""
import os
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from dataset import GROUP_A, GROUP_B, audit, fault_family, group, injection_inside, other_app, overlapping_runs

DATA = Path(os.environ.get("RCAEVAL_DIR", "data/raw/RCAEval"))


@pytest.mark.parametrize("col,expected", [
    ("recommendationservice_latency-90", "B"), ("ts-station-service_latency-90", "B"),
    ("recommendationservice_cpu", "A"), ("checkoutservice_diskio", "A"), ("frontend_load", "B"),
    ("frontend_something", "unassigned")])
def test_group(col, expected):
    assert group(col) == expected


def test_groups_do_not_overlap():
    assert not set(GROUP_A) & set(GROUP_B)


def test_unknown_fault_is_not_code_level():
    assert fault_family("f1") == "Code-level"
    assert fault_family("new_fault") == "Unknown"


def test_injection_inside():
    assert injection_inside([10, 11, 12], 11)
    assert not injection_inside([10, 11, 12], 10)
    assert not injection_inside([10, 11, 12], 99)


def test_other_app():
    assert other_app("carts_cpu", "OB") and other_app("adservice_cpu", "SS") and other_app("ts-order-service_cpu", "OB")
    assert not other_app("carts_cpu", "SS") and not other_app("istio-init_cpu", "OB") and not other_app("ts-order-service_cpu", "TT")


def test_overlapping_runs():
    a = pd.DataFrame({"case": ["x_1", "x_2", "x_3"], "scenario": "x", "dataset": "RE1-OB",
                      "start_time": [0, 90, 200], "inject_time": [50, 150, 250], "end_time": [99, 199, 300]})
    o = overlapping_runs(a)
    assert o[["earlier_case", "later_case", "shared_seconds"]].values.tolist() == [["x_1", "x_2", 10]]


def make_case(root, name, inj):
    d = root / name
    d.mkdir()
    pd.DataFrame({"time": range(100, 110), "s_cpu": range(10), "s_latency-90": range(10)}).to_parquet(d / "metrics.parquet")
    (d / "inject_time.txt").write_text(str(inj))


def test_audit_reports_bad_cases_and_continues(tmp_path):
    make_case(tmp_path, "re1ob_s_cpu_1", 105)
    make_case(tmp_path, "re1ob_s_cpu_2", 999)
    (tmp_path / "re1ob_s_cpu_3").mkdir()
    pd.DataFrame({"case": [f"re1ob_s_cpu_{i}" for i in (1, 2, 3, 4)]}).to_parquet(tmp_path / "cases.parquet")
    a, problems, _ = audit(tmp_path)
    assert list(a.normal_rows) == [5, 10]
    assert set(problems.case) == {"re1ob_s_cpu_2", "re1ob_s_cpu_3", "re1ob_s_cpu_4"}


@pytest.mark.skipif(not DATA.exists(), reason="dataset not present")
def test_all_735_cases_present():
    index = set(pd.read_parquet(DATA / "cases.parquet")["case"])
    assert len(index) == 735
    assert {p.parent.name for p in DATA.glob("*/metrics.parquet")} == index
    assert {p.parent.name for p in DATA.glob("*/inject_time.txt")} == index
