"""Chapter 12: FP32 -> BF16 output round trip, synthetic vs real."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 9,
})

LABEL = {"3.2": "精确\n定点", "3.3": "RNE\n定点", "3.4": "截断\n定点",
         "3.5": "精确\n浮点", "3.6": "RNE\n浮点", "3.7": "截断\n浮点",
         "3.8": "RNE\n补码", "3.9": "截断\n补码"}
COL = {"3.2": "#17BECF", "3.3": "#1F77B4", "3.4": "#FF7F0E",
       "3.5": "#2CA02C", "3.6": "#D62728", "3.7": "#9467BD",
       "3.8": "#8C564B", "3.9": "#E377C2"}
SCHEMES = ["3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9"]
CID = {"3.2": "3.2", "3.3": "3.3_pw24", "3.4": "3.4_pw24",
       "3.5": "3.5_aw36", "3.6": "3.6_pw24_aw36", "3.7": "3.7_pw24_aw36",
       "3.8": "3.8_pw24_aw36", "3.9": "3.9_pw24_aw36"}
KMAP = {"D1": 4096, "D4": 4096, "DS20": 5120, "GLM40": 6144}

deep = pd.read_csv(ROOT / "results" / "processed" / "deep_metrics.csv")
bf = pd.DataFrame(json.loads((ROOT / "results" / "processed" / "outquant_bf16.json").read_text(encoding="utf-8")))
bf["group"] = np.where(bf.case_set.str.contains("D1|D4"), "syn", "real")


def before(s, group, metric):
    data = ["D1", "D4"] if group == "syn" else ["DS20", "GLM40"]
    cs = [f"deep_{d}_{f}_K{KMAP[d]}" for d in data for f in ("E4M3", "E5M2")]
    q = deep[(deep.cid == CID[s]) & deep.case_set.isin(cs)]
    return q[metric].to_numpy(float)


def after(s, group, metric):
    q = bf[(bf.scheme == s) & (bf.group == group)]
    return q[metric].to_numpy(float)


def one(metric_before, metric_after, ylab, fname, logy, note):
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.3))
    groups = [("syn", "合成数据（D1、D4 合并）"),
              ("real", "真实数据（DS20、GLM40 合并）")]
    for ax, (g, gname) in zip(axes, groups):
        for i, s in enumerate(SCHEMES):
            b = before(s, g, metric_before)
            if metric_before == "ulp_p99":
                b = b / 65536.0
            a = after(s, g, metric_after)
            med, lo, hi = np.median(b), np.min(b), np.max(b)
            ax.errorbar(i - 0.13, med, yerr=[[med - lo], [hi - med]],
                        fmt="o", ms=4.8, color=COL[s], ecolor=COL[s],
                        elinewidth=0.9, capsize=2.6, capthick=0.9, zorder=3)
            ax.plot(i + 0.13, np.median(a), marker="s", ms=5.0, color=COL[s],
                    mec="white", mew=0.8, zorder=3)
        ax.set_xticks(range(len(SCHEMES)))
        ax.set_xticklabels([LABEL[s] for s in SCHEMES], fontsize=7.2)
        ax.set_xlim(-0.6, len(SCHEMES) - 0.4)
        if logy:
            ax.set_yscale("log")
        ax.set_xlabel("方案")
        ax.set_ylabel(ylab)
        ax.set_title(gname, fontsize=10)
        ax.grid(True, which="major", axis="y", alpha=0.28)
        ax.grid(True, which="major", axis="x", alpha=0.10)
        ax.spines[["top", "right"]].set_visible(False)
    handles = [Line2D([], [], marker="o", ls="", color="#444444",
                      label="FP32 输出（量化前，点范围）"),
               Line2D([], [], marker="s", ls="", color="#444444",
                      label="输出 BF16 量化（组内八方案相同）")]
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, 0.945), fontsize=8.5)
    fig.suptitle(f"{ylab}：量化前 vs 输出 BF16 量化（{note}）", fontsize=11, y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.90], w_pad=2.2)
    fig.savefig(FIG / fname, dpi=200)
    plt.close(fig)
    print("saved", fname)


one("rel_p99", "rel_p99", "相对误差 P99", "fig12_p99_before_after.png",
    True, "BF16 输出，RNE")
one("l2_relative", "l2_relative", "全局相对 L2", "fig12_l2_before_after.png",
    True, "BF16 输出，RNE")
one("ulp_p99", "bf16_ulp_p99", "BF16 ULP p99", "fig12_ulp_before_after.png",
    True, "BF16 输出，RNE；量化前按 BF16 格点换算")
