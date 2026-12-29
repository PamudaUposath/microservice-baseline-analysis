"""Weekly progress figures. Numbers and titles are computed from the raw RCAEval files.

    python scripts/weekly_figures.py --week 1 --data data/raw/RCAEval

Each figure is saved as a PNG in results/figures and its data as a CSV in results/tables.
For a new week, write functions that take (root, audit) and return (figure, data, note),
then add them to WEEKS at the bottom.
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from dataset import SPLITS, audit, load_case  # noqa: E402

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, MUTED, GRID, PALE = "#191919", "#666666", "#e6e6e6", "#c9c9c9"
ORDER = ["RE1-OB", "RE1-SS", "RE1-TT", "RE2-OB", "RE2-SS", "RE2-TT", "RE3-OB", "RE3-SS", "RE3-TT"]
APP = {"OB": "Online Boutique", "SS": "Sock Shop", "TT": "Train Ticket"}
WINDOW = 360  # rows before injection used to compare repetitions; every case has at least this many
RATIO = 1.5   # reading aid for Figure 6 only, not a statistical threshold
plt.rcParams.update({"font.size": 13, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": INK, "axes.edgecolor": PALE, "axes.spines.top": False, "axes.spines.right": False})


def present(a):
    return [d for d in ORDER if d in set(a.dataset)]


def labels(ds):
    return [f"{d}  {APP[d[-2:]]}" for d in ds]


def canvas(title, sub, nrows=1, ncols=1, **kw):
    fig, ax = plt.subplots(nrows, ncols, figsize=(13.33, 7.5), **kw)
    fig.text(.04, .945, title, fontsize=21, fontweight="bold", va="center")
    fig.text(.04, .893, sub, fontsize=13.5, color=MUTED, va="center")
    return fig, ax


def stacked(ax, tab, colours):
    left = np.zeros(len(tab))
    for (name, vals), col in zip(tab.items(), colours):
        ax.barh(range(len(tab)), vals, left=left, color=col, height=.62, label=name, edgecolor="white", linewidth=2)
        for y, (v, l) in enumerate(zip(vals, left)):
            if v:
                ax.text(l + v / 2, y, f"{v:g}", ha="center", va="center", fontsize=12,
                        bbox=dict(boxstyle="round,pad=.18", fc="white", ec="none", alpha=.85))
        left += vals.to_numpy()
    rows(ax, tab.index)
    ax.set_xlabel("Cases")


def rows(ax, ds):
    ax.set_yticks(range(len(ds)), labels(ds))
    ax.invert_yaxis()
    ax.tick_params(length=0)
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncols=4, frameon=False)


def coverage(root, a):
    fam = [f for f in ("Resource", "Network", "Code-level", "Unknown") if (a.family == f).any()]
    tab = pd.crosstab(a.dataset, a.family).reindex(present(a))[fam]
    fig, ax = canvas(f"{len(a)} fault-injection cases across {a.dataset.str[-2:].nunique()} applications",
                     "Number of cases by dataset and fault family")
    fig.subplots_adjust(left=.22, right=.96, top=.80, bottom=.13)
    stacked(ax, tab, [BLUE, ORANGE, AQUA, YELLOW])
    return fig, tab, "Resource: CPU, memory, disk, socket.  Network: delay, packet loss.  Code-level: F1 to F5."


def normal_length(root, a):
    need = sum(SPLITS["pilot 720 s"])
    bins = pd.cut(a.normal_rows, [-1, 359, 479, 719, np.inf],
                  labels=["Under 360 s", "360 to 479 s", "480 to 719 s", "720 s or more"])
    tab = pd.crosstab(a.dataset, bins).reindex(present(a))
    tab = tab[[c for c in ("720 s or more", "480 to 719 s", "360 to 479 s", "Under 360 s") if c in tab and tab[c].any()]]
    fig, ax = canvas(f"{(a.normal_rows >= need).sum()} of {len(a)} cases have at least {need} s of normal data",
                     f"Normal data before injection. The old pilot split needed {need} s; the split for this study is not decided yet")
    fig.subplots_adjust(left=.22, right=.84, top=.80, bottom=.13)
    stacked(ax, tab, ["#1757ac", "#338ced", "#9dc8f7", PALE])
    ax.text(1.02, 1.02, "Normal seconds\nper case", transform=ax.transAxes, fontsize=11.5, color=MUTED)
    for y, d in enumerate(tab.index):
        v = sorted(a[a.dataset == d].normal_rows.unique())
        s = " or ".join(f"{x:,}" for x in v) if len(v) < 3 else f"{v[0]:,} to {v[-1]:,}"
        ax.text(1.02, y, s, va="center", fontsize=12.5, transform=ax.get_yaxis_transform())
    return fig, tab, ("One row per second, so rows and seconds match. Many metrics update less often than once a second, "
                      "so rows are not independent samples.")


def missing(root, a):
    kinds = {"CPU": ["cpu"], "Memory": ["mem"], "Disk I/O": ["diskio"], "Sockets": ["socket"],
             "Latency": ["latency", "latency-50", "latency-90"], "Errors": ["error"], "Request rate": ["workload", "load"]}
    g = a.groupby("dataset")
    m = {}
    for name, ks in kinds.items():
        ks = [k for k in ks if f"cells_{k}" in a]
        if ks:
            m[name] = 100 * g[[f"null_{k}" for k in ks]].sum().sum(axis=1) / g[[f"cells_{k}" for k in ks]].sum().sum(axis=1).replace(0, np.nan)
    m = pd.DataFrame(m).reindex(present(a))
    d, k = m.stack().idxmax()
    fig, ax = canvas(f"Missing values are highest in {d} {k.lower()} ({m.loc[d, k]:.0f}%)",
                     "Missing values as a percentage of recorded cells, by dataset and metric type")
    fig.subplots_adjust(left=.22, right=.96, top=.76, bottom=.09)
    cmap = LinearSegmentedColormap.from_list("b", ["#f4f9ff", "#84b9f3", "#257de0"])
    cmap.set_bad("#efefef")
    top = max(10, np.nanmax(m.to_numpy()))
    ax.pcolormesh(np.ma.masked_invalid(m.to_numpy()), cmap=cmap, vmin=0, vmax=top, edgecolors="white", linewidth=3)
    for y in range(m.shape[0]):
        for x in range(m.shape[1]):
            v = m.iat[y, x]
            s = "not recorded" if np.isnan(v) else "0" if v == 0 else "<0.1" if v < .1 else f"{v:.1f}"
            ax.text(x + .5, y + .5, s, ha="center", va="center", fontsize=10 if np.isnan(v) else 13,
                    color=MUTED if np.isnan(v) else "white" if v > .75 * top else INK)
    ax.set_yticks(np.arange(len(m)) + .5, labels(m.index))
    ax.set_xticks(np.arange(m.shape[1]) + .5, m.columns, color=INK)
    ax.xaxis.tick_top()
    ax.invert_yaxis()
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    if m.shape[1] == 7:
        ax.text(2, -.72, "Infrastructure metrics (Config A)", ha="center", color=MUTED)
        ax.text(5.5, -.72, "Service response signals (Config B)", ha="center", color=MUTED)
    return fig, m.round(3), "Computed before any imputation. Request rate combines 'workload' and 'load'."


def signals(root, a):
    svc, rep = "checkoutservice", 3
    metrics = [(f"{svc}_cpu", "CPU usage\n(infrastructure)", BLUE), (f"{svc}_latency-90", "P90 latency\n(service response)", ORANGE)]
    fig, ax = canvas("CPU usage and latency around two injected faults",
                     f"Checkout service, Online Boutique (RE2), repetition {rep} of each fault", 2, 2, sharex=True, sharey="row")
    fig.subplots_adjust(left=.10, right=.96, top=.80, bottom=.13, hspace=.16, wspace=.08)
    data = []
    for j, (f, name) in enumerate([("cpu", "CPU stress"), ("delay", "Network delay")]):
        case = f"re2ob_{svc}_{f}_{rep}"
        df, inj = load_case(root, case)
        x = (df["time"] - inj) / 60
        ax[0, j].set_title(name, fontsize=15, loc="left", pad=12)
        for i, (c, lab, col) in enumerate(metrics):
            ax[i, j].plot(x, df[c], color=col, lw=2)
            ax[i, j].axvline(0, color=INK, lw=1.2, ls="--")
            ax[i, j].grid(axis="y", color=GRID)
            ax[i, j].margins(x=.01)
            if j == 0:
                ax[i, j].set_ylabel(lab)
        ax[1, j].set_xlabel("Minutes from fault injection")
        data.append(df[["time"] + [m[0] for m in metrics]].assign(case=case, seconds_from_injection=df["time"] - inj))
    for r in ax:
        r[0].set_ylim(0, max(q.dataLim.y1 for q in r) * 1.12)
    for j in (0, 1):
        ax[0, j].text(-.2, ax[0, j].get_ylim()[1] * .93, "fault injected", ha="right", fontsize=11.5, color=MUTED)
    return fig, pd.concat(data), "Two example runs, values as recorded. This describes the data and is not a detection result."


def repetitions(root, a):
    svc = "checkoutservice"
    fig, ax = canvas("", "Checkout service P90 latency before any fault was injected, Online Boutique (RE2)", 1, 2, sharey=True)
    fig.subplots_adjust(left=.08, right=.96, top=.78, bottom=.14, wspace=.08)
    data, ratios = [], []
    for q, (f, name) in zip(ax, [("cpu", "CPU stress scenario"), ("delay", "Network delay scenario")]):
        med = []
        for r, col in zip((1, 2, 3), (BLUE, ORANGE, AQUA)):
            case = f"re2ob_{svc}_{f}_{r}"
            df, inj = load_case(root, case)
            pre = df[df["time"] < inj]
            s = pre[f"{svc}_latency-90"]
            med.append(s.median())
            q.plot((pre["time"] - inj) / 60, s, color=col, lw=2, label=f"Repetition {r} (median {s.median():.2f})")
            data.append(pd.DataFrame({"case": case, "seconds_from_injection": pre["time"] - inj, "latency_90": s}))
        ratios.append(max(med) / min(med))
        q.set_title(name, fontsize=15, loc="left", pad=12)
        q.set_xlabel("Minutes from fault injection")
        q.grid(axis="y", color=GRID)
        q.margins(x=.01)
        q.legend(frameon=False, loc="upper left")
    fig.texts[0].set_text(f"Normal latency medians differed {ratios[0]:.1f}× in one scenario and {ratios[1]:.1f}× in another")
    ax[0].set_ylim(0, max(q.dataLim.y1 for q in ax) * 1.3)
    ax[0].set_ylabel("P90 latency (as recorded)")
    return fig, pd.concat(data), "All values shown are normal data. Two example scenarios; Figure 6 covers every scenario."


def variation(root, a):
    rec = []
    for r in a.itertuples():
        df, inj = load_case(root, r.case)
        pre = df[df["time"] < inj].tail(WINDOW)
        full = len(pre) == WINDOW
        rec.append({"dataset": r.dataset, "scenario": r.scenario, **{
            k: pre[c].median() if full and c in df else np.nan
            for k, c in (("cpu", f"{r.service}_cpu"), ("latency", f"{r.service}_latency-90"))}})
    g = pd.DataFrame(rec).groupby(["dataset", "scenario"])
    t = pd.DataFrame({"repetitions": g.size()})
    for k in ("cpu", "latency"):
        s = g[k]
        t[f"{k}_ratio"] = (s.max() / s.min()).where((s.count() == g.size()) & (s.min() > 0) & (g.size() > 1))
    t = t.reset_index()
    by_suite = t.groupby(t.dataset.str[:3]).repetitions.agg(["min", "max"])
    reps = {s: f"{lo}" if lo == hi else f"{lo} to {hi}" for s, lo, hi in by_suite.itertuples()}
    fig, ax = canvas("How far normal medians differ between repetitions",
                     f"Highest ÷ lowest normal median per scenario, faulted service, last {WINDOW} s before injection. "
                     "1× = equal normal medians", 1, 2, sharey=True)
    fig.subplots_adjust(left=.22, right=.96, top=.78, bottom=.16, wspace=.08)
    rng, ds = np.random.default_rng(42), present(a)
    top, used = np.nanmax(t[["cpu_ratio", "latency_ratio"]].to_numpy()) * 1.2, []
    for q, k, name, col in ((ax[0], "cpu_ratio", "CPU usage", BLUE), (ax[1], "latency_ratio", "P90 latency", ORANGE)):
        for y, d in enumerate(ds):
            v = t.loc[t.dataset == d, k].dropna()
            q.scatter(v, y + rng.uniform(-.2, .2, len(v)), s=46, color=col, alpha=.55, ec="white", lw=.8)
            if len(v):
                q.plot([v.median()] * 2, [y - .34, y + .34], color=INK, lw=2.4)
        q.set_xscale("log")
        q.set_xlim(.93, top)
        ticks = [x for x in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if x < top]
        q.set_xticks(ticks, [f"{x}×" for x in ticks])
        q.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        n = int(t[k].notna().sum())
        used.append(n)
        q.set_title(f"{name}: {(t[k] >= RATIO).sum()} of {n} scenarios ≥ {RATIO}×", fontsize=14, loc="left", pad=12)
        q.grid(axis="x", color=GRID)
        q.tick_params(length=0)
        q.spines["left"].set_visible(False)
        q.set_xlabel("Ratio (log scale)")
    ax[0].set_yticks(range(len(ds)), labels(ds))
    ax[0].invert_yaxis()
    return fig, t, (f"Omitted (metric absent or median zero): CPU {len(t) - used[0]}, latency {len(t) - used[1]} of {len(t)} scenarios. "
                    "Black line = median. "
                    f"Repetitions: {', '.join(f'{k} {v}' for k, v in reps.items())}.")


def features(root, a):
    g = a.groupby("dataset")[["features_A", "features_B"]]
    t = g.agg(["median", "min", "max"]).reindex(present(a))
    fig, ax = canvas(f"Cases have {a.features_A.min()} to {a.features_A.max()} infrastructure and "
                     f"{a.features_B.min()} to {a.features_B.max()} response features",
                     "Median number of features per case, with the range across cases in brackets")
    fig.subplots_adjust(left=.22, right=.92, top=.80, bottom=.13)
    for off, k, name, col in ((-.2, "features_A", "Infrastructure (Config A)", BLUE), (.2, "features_B", "Service response (Config B)", ORANGE)):
        v = t[k]
        ax.barh(np.arange(len(t)) + off, v["median"], height=.36, color=col, label=name)
        for y, (m, lo, hi) in enumerate(v.itertuples(index=False)):
            ax.text(m + 2, y + off, f"{m:g}" + ("" if lo == hi else f"  ({lo} to {hi})"), va="center", fontsize=11.5)
    rows(ax, t.index)
    ax.set_xlim(0, t.xs("max", axis=1, level=1).to_numpy().max() * 1.2)  # room for the labels
    ax.set_xlabel("Features per case")
    t.columns = ["_".join(c) for c in t.columns]
    return fig, t, (f"Grouped by metric suffix. Unassigned features: {int(a.features_unassigned.sum())}. "
                    "'load' is counted as a response signal by inference, not by documentation.")


WEEKS = {1: [("fig1_dataset_coverage", coverage), ("fig2_normal_data_length", normal_length), ("fig3_missing_values", missing),
             ("fig4_fault_signals", signals), ("fig5_normal_across_repetitions", repetitions),
             ("fig6_normal_variation_all", variation), ("fig7_feature_counts", features)]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--week", type=int, default=1)
    p.add_argument("--data", required=True)
    p.add_argument("--figures", default="results/figures")
    p.add_argument("--tables", default="results/tables")
    o = p.parse_args()
    if o.week not in WEEKS:
        raise SystemExit(f"No figures defined for week {o.week} yet. Defined: {sorted(WEEKS)}")
    a, problems, _ = audit(o.data)
    if a.empty:
        raise SystemExit(f"No readable cases in {o.data}")
    print(f"{len(a)} cases read, {len(problems)} problems")
    a = a[a.injection_inside_run]
    for d in (o.figures, o.tables):
        Path(d).mkdir(parents=True, exist_ok=True)
    failed = 0
    for name, make in WEEKS[o.week]:
        name = f"week{o.week:02d}_{name}"
        try:
            fig, data, note = make(o.data, a)
        except (KeyError, FileNotFoundError, ValueError) as e:
            failed += 1
            print(f"SKIPPED {name}: {type(e).__name__}: {e}")
            continue
        fig.text(.04, .025, note, fontsize=10.5, color=MUTED)
        fig.savefig(Path(o.figures) / f"{name}.png", dpi=180, facecolor="white")
        plt.close(fig)
        data.to_csv(Path(o.tables) / f"{name}.csv", index=not isinstance(data.index, pd.RangeIndex) and data.index.name is not None)
        print("saved", name)
    if failed:
        raise SystemExit(f"{failed} figure(s) could not be made")


if __name__ == "__main__":
    main()
