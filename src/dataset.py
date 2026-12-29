"""Shared RCAEval code: feature groups, case loading and the dataset audit.
Every other script imports from here, so there is only one version of each rule.

    python src/dataset.py --data data/raw/RCAEval --tables results/tables

Raw data is only read, never changed.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# Groups use the text after the LAST underscore. Searching the whole name is wrong:
# "io" also matches recommendat-io-nservice_latency-90.
GROUP_A = ("cpu", "mem", "diskio", "socket")
GROUP_B = ("latency", "latency-50", "latency-90", "error", "workload", "load")
# "load" is not defined in the dataset README. It is placed in B because the evidence points
# to a request rate: see load_evidence(). Treat this as an inference, not a documented fact.
FAULT_FAMILY = {"cpu": "Resource", "mem": "Resource", "disk": "Resource", "socket": "Resource",
                "delay": "Network", "loss": "Network",
                "f1": "Code-level", "f2": "Code-level", "f3": "Code-level", "f4": "Code-level", "f5": "Code-level"}
# Candidate splits in seconds: train, calibrate, test. None is final until the supervisor agrees.
SPLITS = {"pilot 720 s": (360, 180, 180), "medium 480 s": (240, 120, 120), "short 360 s": (180, 90, 90)}

# Service names that belong to one application only. Train Ticket services all start with "ts-".
APP_SERVICES = {
    "OB": {"adservice", "cartservice", "checkoutservice", "currencyservice", "emailservice", "frontend", "paymentservice",
           "productcatalogservice", "recommendationservice", "redis", "shippingservice"},
    "SS": {"carts", "carts-db", "catalogue", "catalogue-db", "front-end", "orders", "orders-db", "payment", "queue-master",
           "rabbitmq", "rabbitmq-exporter", "session-db", "shipping", "user", "user-db"}}


def suffix(col):
    return col.rsplit("_", 1)[-1]


def group(col):
    s = suffix(col)
    return "A" if s in GROUP_A else "B" if s in GROUP_B else "unassigned"


def fault_family(fault):
    return FAULT_FAMILY.get(fault, "Unknown")


def other_app(col, app):
    """True if the column belongs to a service of a different application."""
    service = col.rsplit("_", 1)[0]
    home = "TT" if service.startswith("ts-") else next((k for k, v in APP_SERVICES.items() if service in v), app)
    return home != app


def parse_case(name):
    head, service, fault, rep = name.split("_")
    return {"case": name, "dataset": f"{head[:3]}-{head[3:]}".upper(), "service": service, "fault": fault,
            "rep": int(rep), "scenario": name.rsplit("_", 1)[0], "family": fault_family(fault)}


def load_case(root, case):
    """Return (metrics sorted by time, injection time). Raises an error if a file is missing or unreadable."""
    d = Path(root) / case
    df = pd.read_parquet(d / "metrics.parquet")
    if "time" not in df:
        raise ValueError("no time column")
    return df.sort_values("time").reset_index(drop=True), int((d / "inject_time.txt").read_text().strip())


def injection_inside(times, injection):
    return bool(min(times) < injection <= max(times))


def audit(root):
    """Return (one row per readable case, problems, metric update intervals)."""
    root = Path(root)
    folders = sorted(p.name for p in root.glob("re*_*") if p.is_dir())
    problems, rows, columns, steps = [], [], {}, []
    if (root / "cases.parquet").exists():
        index = pd.read_parquet(root / "cases.parquet")["case"]
        problems += [(c, "duplicate identifier in cases.parquet") for c in index[index.duplicated()]]
        problems += [(c, "in cases.parquet but no folder") for c in sorted(set(index) - set(folders))]
        problems += [(c, "folder is not in cases.parquet") for c in sorted(set(folders) - set(index))]
    else:
        problems.append(("cases.parquet", "missing"))
    for case in folders:
        try:
            r = parse_case(case)
            df, inj = load_case(root, case)
        except Exception as e:  # record the case and continue with the others
            problems.append((case, f"cannot be read: {e}"))
            continue
        t, cols = df["time"], [c for c in df.columns if c != "time"]
        numeric = df[cols].select_dtypes("number")
        pre = df[t < inj]
        r.update(normal_rows=len(pre), post_rows=len(df) - len(pre),
                 normal_seconds=max(0, inj - int(t.min())), post_seconds=max(0, int(t.max()) - inj),
                 duplicate_times=int(t.duplicated().sum()), gaps=int((t.diff().dropna() > 1).sum()),
                 injection_inside_run=injection_inside(t, inj), missing_cells=int(df[cols].isna().sum().sum()),
                 missing_percent=round(100 * df[cols].isna().to_numpy().mean(), 2),
                 mostly_missing_columns=int((df[cols].isna().mean() > .5).sum()),
                 infinite_cells=int(np.isinf(numeric.to_numpy(float)).sum()), non_numeric_columns=len(cols) - numeric.shape[1],
                 constant_columns=int((numeric.nunique() <= 1).sum()),
                 empty_columns=int(df[cols].isna().all().sum()), empty_in_normal=int(pre[cols].isna().all().sum()),
                 other_app_columns=sum(other_app(c, r["dataset"][-2:]) for c in cols),
                 start_time=int(t.min()), inject_time=inj, end_time=int(t.max()))
        for g in ("A", "B", "unassigned"):
            r[f"features_{g}"] = sum(group(c) == g for c in cols)
        nulls = df[cols].isna().sum()
        for s in sorted({suffix(c) for c in cols}):
            here = [c for c in cols if suffix(c) == s]
            r[f"null_{s}"], r[f"cells_{s}"] = int(nulls[here].sum()), len(here) * len(df)
        if not r["injection_inside_run"]:
            problems.append((case, "injection time is outside the run"))
        moving = pre[numeric.columns].loc[:, lambda x: x.nunique() > 5]
        changes = (moving.diff().fillna(0) != 0).sum() + 1
        steps += [(r["dataset"], suffix(c), len(pre) / n) for c, n in changes.items()]
        columns[case] = set(cols)
        rows.append(r)
    a = pd.DataFrame(rows)
    if len(a):
        shared = {s: len(set.intersection(*(columns[c] for c in g.case))) for s, g in a.groupby("scenario")}
        a["features_shared_in_scenario"] = a.scenario.map(shared)
        a["seconds_since_previous_run"] = previous_run_gap(a)
    steps = pd.DataFrame(steps, columns=["dataset", "metric", "rows_per_value"])
    return a, pd.DataFrame(problems, columns=["case", "problem"]), steps


def previous_run_gap(a):
    """Seconds between the end of the previous run of the same application and the start of this one.
    Zero or less means that the two cases share recorded seconds."""
    s = a.sort_values("start_time")
    app = s.dataset.str[-2:]
    previous_end = s.groupby(app).end_time.transform(lambda x: x.cummax().shift())
    return (s.start_time - previous_end).reindex(a.index)


def overlapping_runs(a):
    """Pairs of cases of the same application that share recorded seconds, so are not independent runs."""
    out = []
    for _, g in a.groupby(a.dataset.str[-2:]):
        runs = g.sort_values("start_time").to_dict("records")
        for i, x in enumerate(runs):
            for y in runs[i + 1:]:
                if y["start_time"] > x["end_time"]:
                    break
                out.append({"earlier_case": x["case"], "later_case": y["case"], "same_scenario": x["scenario"] == y["scenario"],
                            "shared_seconds": min(x["end_time"], y["end_time"]) - y["start_time"] + 1,
                            "later_start_after_earlier_injection_s": y["start_time"] - x["inject_time"]})
    return pd.DataFrame(out, columns=["earlier_case", "later_case", "same_scenario", "shared_seconds",
                                      "later_start_after_earlier_injection_s"])


def summary(a):
    """Every headline number used in the reports, one per row."""
    size = a.groupby("scenario").size()
    features = a.features_A + a.features_B + a.features_unassigned
    uneven = (features != a.features_shared_in_scenario).groupby(a.scenario).any()
    no_error = a["cells_error"].isna() if "cells_error" in a else pd.Series(True, index=a.index)
    rows = [("cases", len(a)), ("scenarios", len(size)),
            ("fewest repetitions in a scenario", size.min()), ("most repetitions in a scenario", size.max()),
            ("cases with injection outside the run", (~a.injection_inside_run).sum()),
            ("cases with gaps in time", (a.gaps > 0).sum()), ("cases with duplicate times", (a.duplicate_times > 0).sum()),
            ("cases with infinite values", (a.infinite_cells > 0).sum()),
            ("cases with non-numeric columns", (a.non_numeric_columns > 0).sum()),
            ("fewest normal rows", a.normal_rows.min()), ("cases with under 720 normal rows", (a.normal_rows < 720).sum()),
            ("cases with under 300 rows after injection", (a.post_rows < 300).sum()),
            ("fewest rows after injection", a.post_rows.min()),
            ("unassigned features", a.features_unassigned.sum()),
            ("cases with columns of another application", (a.other_app_columns > 0).sum()),
            ("cases with no error columns", no_error.sum()),
            ("cases with empty columns", (a.empty_columns > 0).sum()),
            ("cases with over 20% of all cells missing", (a.missing_percent > 20).sum()),
            ("cases with columns empty in the normal period", (a.empty_in_normal > 0).sum()),
            ("scenarios whose repetitions have different columns", uneven.sum()),
            ("cases sharing recorded seconds with an earlier case", (a.seconds_since_previous_run <= 0).sum()),
            ("cases starting within 60 s after the previous run ended",
             a.seconds_since_previous_run.between(1, 60).sum())]
    return pd.DataFrame(rows, columns=["check", "value"])


def split_options(a):
    """Cases and scenarios (3 or more usable repetitions) that each candidate split could use."""
    out = []
    for name, parts in SPLITS.items():
        ok = a[(a.normal_rows >= sum(parts)) & a.injection_inside_run]
        r = {"split": name, "train": parts[0], "calibrate": parts[1], "test": parts[2], "cases": len(ok),
             "scenarios": int((ok.groupby("scenario").size() >= 3).sum())}
        r.update({f"cases_{s}": int(ok.dataset.str.startswith(s).sum()) for s in ("RE1", "RE2", "RE3")})
        out.append(r)
    return pd.DataFrame(out)


def load_evidence(root, a):
    """Compare 'load' with 'workload' per service in RE1-OB. They never appear in the same case."""
    med, both = {}, 0
    for case in a[a.dataset == "RE1-OB"].case:
        df, inj = load_case(root, case)
        kinds = {suffix(c) for c in df} & {"load", "workload"}
        both += kinds == {"load", "workload"}
        pre = df[df.time < inj]
        for c in df:
            if suffix(c) in kinds:
                med.setdefault(c.rsplit("_", 1)[0], {}).setdefault(suffix(c), []).append(pre[c].median())
    t = pd.DataFrame([{"service": s, **{k: np.nanmedian(v) for k, v in d.items()}}
                      for s, d in med.items() if {"load", "workload"} <= set(d)])
    t.attrs["cases_with_both"] = both
    return t


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True)
    p.add_argument("--tables", default="results/tables")
    o = p.parse_args()
    out = Path(o.tables)
    out.mkdir(parents=True, exist_ok=True)
    a, problems, steps = audit(o.data)
    if a.empty:
        raise SystemExit(f"No readable cases in {o.data}. {len(problems)} problems, first: {problems.head(3).values.tolist()}")
    a.to_csv(out / "dataset_audit.csv", index=False)
    problems.to_csv(out / "dataset_problems.csv", index=False)
    summary(a).to_csv(out / "audit_summary.csv", index=False)
    overlapping_runs(a).to_csv(out / "overlapping_runs.csv", index=False)
    a[a.other_app_columns > 0][["case", "other_app_columns"]].to_csv(out / "other_app_columns.csv", index=False)
    a.nlargest(20, "missing_percent")[["case", "missing_percent", "mostly_missing_columns", "other_app_columns"]].to_csv(
        out / "cases_most_missing.csv", index=False)
    split_options(a).to_csv(out / "split_options.csv", index=False)
    steps.groupby(["dataset", "metric"]).rows_per_value.median().unstack().round(1).to_csv(out / "metric_update_interval.csv")
    pd.crosstab([a.dataset, a.family], a.fault).to_csv(out / "cases_by_dataset_and_fault.csv")
    ev = load_evidence(o.data, a)
    ev.to_csv(out / "load_vs_workload.csv", index=False)
    print(f"{len(a)} cases read, {len(problems)} problems, {a.scenario.nunique()} scenarios")
    print(summary(a).to_string(index=False))
    print(split_options(a).to_string(index=False))
    if len(ev):
        print(f"load and workload in the same case: {ev.attrs['cases_with_both']}; "
              f"rank correlation across {len(ev)} services: {ev.load.corr(ev.workload, method='spearman'):.2f}")


if __name__ == "__main__":
    main()
