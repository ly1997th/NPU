"""One figure per metric: left = synthetic (D1+D4 merged), right = real (DS20+GLM40 merged).

Each scheme is a point-range: diamond = median, capped vertical line = min..max.
Datasets within each half are merged (no color/shape distinction).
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
    "font.size": 9.5,
    "axes.linewidth": 0.8,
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
    8: dict(prefix="fig8",
            cids=[("3.2", "3.2"), ("3.3_pw24", "3.3"),
                  ("3.4_pw24", "3.4"), ("3.5_aw30", "3.5")],
            syn=["D1", "D4"], real=["DS20", "GLM40"],
            note="配置：精确/定点 无 pw/aw；RNE/定点、截断/定点 仅 pw=24；精确/浮点 仅 aw=30"),
    9: dict(prefix="fig9", source="core", cs_prefix="core",
            cids=[("3.6_pw24_aw30", "3.6"), ("3.7_pw24_aw30", "3.7"),
                  ("3.8_pw24_aw30", "3.8"), ("3.9_pw24_aw30", "3.9")],
            syn=["D1", "D4"], real=["DS20", "GLM40"],
            note="配置：RNE/浮点、截断/浮点、RNE/补码、截断/补码 均为 pw=24、aw=30（core 8192 样本）"),
}

FMTS = ["E4M3", "E5M2"]
KMAP = {"D1": 4096, "D4": 4096, "DS20": 5120, "GLM40": 6144}
LABEL = {"3.2": "精确\n定点", "3.3": "RNE\n定点", "3.4": "截断\n定点",
         "3.5": "精确\n浮点", "3.6": "RNE\n浮点", "3.7": "截断\n浮点",
         "3.8": "RNE\n补码", "3.9": "截断\n补码"}
LABEL1 = {k: v.replace("\n", "/") for k, v in LABEL.items()}

COL = {"3.2": "#17BECF", "3.3": "#1F77B4", "3.4": "#FF7F0E",
       "3.5": "#2CA02C", "3.6": "#D62728", "3.7": "#9467BD",
       "3.8": "#8C564B", "3.9": "#E377C2"}
GRID = "#D9D9D9"


def csid(data, fmt, prefix="deep"):
    return f"{prefix}_{data}_{fmt}_K{KMAP[data]}"


def collect(df, cid, datasets, metric, prefix="deep"):
    vals = []
    for d in datasets:
        for f in FMTS:
            q = df[(df.case_set == csid(d, f, prefix)) & (df.cid == cid)]
            if len(q):
                vals.append(float(q[metric].iloc[0]))
    return np.array(vals, dtype=float)


def setup_axis(ax, cids, metric_title, logy):
    ax.set_xticks(range(len(cids)))
    ax.set_xticklabels([LABEL[c[1]] for c in cids], fontsize=8.5)
    ax.set_xlim(-0.55, len(cids) - 0.45)
    if logy is True:
        ax.set_yscale("log")
    elif logy is None:
        ax.set_yscale("symlog", linthresh=1e-12)
    ax.grid(True, which="major", axis="y", color=GRID, lw=0.7, alpha=0.9)
    ax.grid(True, which="minor", axis="y", color=GRID, lw=0.4, alpha=0.55)
    ax.grid(True, which="major", axis="x", color=GRID, lw=0.4, alpha=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="y", labelsize=9)
    ax.set_ylabel(metric_title, fontsize=10)


def panel(ax, df, cids, datasets, metric, logy, subtitle, prefix="deep"):
    for i, (cid, label) in enumerate(cids):
        vals = collect(df, cid, datasets, metric, prefix)
        if not len(vals):
            continue
        med, lo, hi = float(np.median(vals)), float(np.min(vals)), float(np.max(vals))
        yerr = np.array([[max(med - lo, 0.0)], [max(hi - med, 0.0)]])
        color = COL[label]
        ax.errorbar(i, med, yerr=yerr, fmt="D", ms=7.2, color=color,
                    ecolor=color, elinewidth=1.7, capsize=6.5,
                    capthick=1.7, markeredgecolor="white", markeredgewidth=1.1,
                    zorder=3)
    ax.set_title(subtitle, fontsize=10.5, pad=7)
    ax.margins(y=0.18)


def main():
    deep = pd.read_csv(ROOT / "results" / "processed" / "deep_metrics.csv")
    core = pd.read_csv(ROOT / "results" / "processed" / "core_metrics.csv")
    for ch, cfg in CH.items():
        df = core if cfg.get("source") == "core" else deep
        prefix = cfg.get("cs_prefix", "deep")
        for metric, title, stem, logy in METRICS:
            fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.4))
            panel(axes[0], df, cfg["cids"], cfg["syn"], metric, logy,
                  "合成数据（D1、D4 合并）", prefix)
            panel(axes[1], df, cfg["cids"], cfg["real"], metric, logy,
                  "真实数据（DS20、GLM40 合并）", prefix)
            setup_axis(axes[0], cfg["cids"], title, logy)
            setup_axis(axes[1], cfg["cids"], title, logy)
            fig.suptitle(title, fontsize=12.5, y=0.985)
            note = cfg.get("note")
            if note:
                fig.text(0.5, 0.050, note, ha="center", va="bottom",
                         fontsize=8.2, color="#444444")
            fig.text(0.5, 0.015,
                     "菱形 = 中位数；带端帽竖线 = 最小–最大值（每个方案合并 2 个数据集 × 2 种格式）",
                     ha="center", va="bottom", fontsize=8.2, color="#444444")
            fig.tight_layout(rect=[0, 0.105 if note else 0.05, 1, 0.94], w_pad=2.2)
            out = FIG / f"{cfg['prefix']}_{stem}_pair.png"
            fig.savefig(out, dpi=200)
            plt.close(fig)
            print("saved", out.name)


if __name__ == "__main__":
    main()
