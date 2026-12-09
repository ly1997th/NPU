"""Point-range plots: one figure per metric per data group.

Synthetic group merges D1 and D4; real group merges DS20 and GLM40.
Point = median over {dataset x format}; vertical range = min..max.
Individual conditions are shown as jittered markers so they never overlap.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 9,
})

METRICS = [
    ("rel_p50", "相对误差 P50", "p50", True),
    ("rel_p99", "相对误差 P99", "p99", True),
    ("rel_max", "相对误差 max", "rmax", True),
    ("abs_max", "绝对误差 max", "absmax", True),
    ("l2_relative", "全局相对 L2", "l2", True),
    ("snr_db", "SNR (dB)", "snr", False),
    ("ulp_median", "ULP median", "ulp_median", True),
    ("ulp_p99", "ULP p99", "ulp_p99", True),
    ("ulp_max", "ULP max", "ulp_max", True),
    ("signed_mean", "有符号误差均值", "signed", None),
]

CH = {
    8: dict(
        prefix="fig8",
        cids=[("3.2", "3.2"), ("3.3_pw24", "3.3"), ("3.4_pw24", "3.4"),
              ("3.5_aw36", "3.5")],
        syn=["D1", "D4"],
        real=["DS20", "GLM40"],
    ),
    9: dict(
        prefix="fig9",
        cids=[("3.6_pw24_aw36", "3.6"), ("3.7_pw24_aw36", "3.7"),
              ("3.8_pw24_aw36", "3.8"), ("3.9_pw24_aw36", "3.9")],
        syn=["D1", "D4"],
        real=["DS20", "GLM40"],
    ),
}

FMTS = ["E4M3", "E5M2"]
KMAP = {"D1": 4096, "D4": 4096, "DS20": 5120, "GLM40": 6144}
DCOL = {0: "#2F6DB5", 1: "#D97706"}
FMT_MARK = {"E4M3": "o", "E5M2": "s"}


def csid(data, fmt):
    return f"deep_{data}_{fmt}_K{KMAP[data]}"


def conditions(df, cid, datasets):
    vals = []
    for di, d in enumerate(datasets):
        for f in FMTS:
            q = df[(df.case_set == csid(d, f)) & (df.cid == cid)]
            if len(q):
                vals.append((di, d, f, float(q["metric"].iloc[0]) if False else None))
    return vals


def one_figure(df, cids, metric, title, path, datasets, group_label, logy):
    n = len(cids)
    offs = np.linspace(-0.18, 0.18, len(datasets) * len(FMTS))
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    yvals = []
    for i, (cid, label) in enumerate(cids):
        conds = []
        j = 0
        for di, d in enumerate(datasets):
            for f in FMTS:
                q = df[(df.case_set == csid(d, f)) & (df.cid == cid)]
                if not len(q):
                    continue
                v = float(q[metric].iloc[0])
                conds.append((di, d, f, v, offs[j]))
                j += 1
        if not conds:
            continue
        vs = np.array([c[3] for c in conds], dtype=float)
        vmed, vmin, vmax = float(np.median(vs)), float(np.min(vs)), float(np.max(vs))
        yvals.extend(vs.tolist())
        ax.vlines(i, vmin, vmax, color="#555555", lw=1.4, alpha=0.75, zorder=2)
        ax.plot([i], [vmed], marker="D", ms=7.5, color="#111111",
                mec="white", mew=1.1, zorder=5)
        for di, d, f, v, off in conds:
            ax.plot(i + off, v, marker=FMT_MARK[f], ms=4.6, color=DCOL[di],
                    mec="white", mew=0.5, alpha=0.95, zorder=4)
        ax.annotate(f"{vmed:.2e}", (i, vmed), xytext=(0, 10),
                    textcoords="offset points", ha="center", va="bottom",
                    fontsize=7.2, color="#111111",
                    bbox=dict(boxstyle="round,pad=0.18", fc="white",
                              ec="none", alpha=0.75))
    ax.set_xticks(range(n))
    ax.set_xticklabels([c[1] for c in cids])
    ax.set_xlim(-0.55, n - 0.45)
    if logy is True:
        ax.set_yscale("log")
    elif logy is None:
        lo = min(yvals) if yvals else -1e-12
        hi = max(yvals) if yvals else 1e-12
        span = max(abs(lo), abs(hi), 1e-15)
        ax.set_yscale("symlog", linthresh=max(span * 1e-3, 1e-15))
    ax.set_ylabel(title)
    ax.set_title(f"{title}：{group_label}")
    ax.grid(True, which="major", axis="y", alpha=0.28)
    ax.grid(True, which="major", axis="x", alpha=0.12)
    ax.spines[["top", "right"]].set_visible(False)

    from matplotlib.lines import Line2D
    handles = [Line2D([], [], marker="D", ls="", color="#111111", label="中位数"),
               Line2D([], [], color="#555555", lw=1.4, label="最小–最大范围")]
    for di, d in enumerate(datasets):
        handles.append(Line2D([], [], marker="o", ls="", color=DCOL[di], label=d))
    for f in FMTS:
        handles.append(Line2D([], [], marker=FMT_MARK[f], ls="", color="#777777",
                              label=f))
    ax.legend(handles=handles, ncol=2, fontsize=7.6, frameon=False,
              loc="upper left", bbox_to_anchor=(1.01, 1.0), borderaxespad=0.0)
    fig.tight_layout(rect=[0, 0, 0.80, 1])
    fig.savefig(FIG / path, dpi=180)
    plt.close(fig)
    print("saved", path)


def main():
    df = pd.read_csv(ROOT / "results" / "processed" / "deep_metrics.csv")
    for ch, cfg in CH.items():
        for metric, title, stem, logy in METRICS:
            one_figure(df, cfg["cids"], metric, title,
                       f"{cfg['prefix']}_{stem}_syn.png", cfg["syn"],
                       "合成数据（D1、D4）", logy)
            one_figure(df, cfg["cids"], metric, title,
                       f"{cfg['prefix']}_{stem}_real.png", cfg["real"],
                       "真实数据（DS20、GLM40）", logy)


if __name__ == "__main__":
    main()
