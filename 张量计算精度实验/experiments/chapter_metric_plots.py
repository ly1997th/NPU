"""Generate one figure per individual metric for Chapters 8 and 9.

Data: results/processed/deep_metrics.csv (65536/32768-case deep sampling).
Each figure has four panels (D1/D4/DS20/GLM40) and two formats per panel.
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

METRICS = [
    ("rel_p50", "Relative error P50", "fig8_metric_p50.png", "fig9_metric_p50.png", True),
    ("rel_p99", "Relative error P99", "fig8_metric_p99.png", "fig9_metric_p99.png", True),
    ("rel_max", "Relative error max", "fig8_metric_rmax.png", "fig9_metric_rmax.png", True),
    ("abs_max", "Absolute error max", "fig8_metric_absmax.png", "fig9_metric_absmax.png", True),
    ("l2_relative", "Global relative L2", "fig8_metric_l2.png", "fig9_metric_l2.png", True),
    ("snr_db", "SNR (dB)", "fig8_metric_snr.png", "fig9_metric_snr.png", False),
    ("ulp_median", "ULP median", "fig8_metric_ulp_median.png", "fig9_metric_ulp_median.png", False),
    ("ulp_p99", "ULP p99", "fig8_metric_ulp_p99.png", "fig9_metric_ulp_p99.png", False),
    ("ulp_max", "ULP max", "fig8_metric_ulp_max.png", "fig9_metric_ulp_max.png", False),
    ("signed_mean", "Signed error mean", "fig8_metric_signed.png", "fig9_metric_signed.png", None),
]

CH8 = [("3.2", "3.2"), ("3.3_pw24", "3.3"), ("3.4_pw24", "3.4"), ("3.5_aw36", "3.5")]
CH9 = [("3.6_pw24_aw36", "3.6"), ("3.7_pw24_aw36", "3.7"),
       ("3.8_pw24_aw36", "3.8"), ("3.9_pw24_aw36", "3.9")]
DATA = ["D1", "D4", "DS20", "GLM40"]
FMTS = ["E4M3", "E5M2"]
COLORS = ["#4C78A8", "#F58518", "#54A24B", "#B279A2"]


def csid(data, fmt):
    k = {"D1": 4096, "D4": 4096, "DS20": 5120, "GLM40": 6144}[data]
    return f"deep_{data}_{fmt}_K{k}"


def plot_one(df, cids, metric, title, path, logy):
    fig, axes = plt.subplots(1, 4, figsize=(13.5, 3.2), sharey=False)
    w = 0.36
    x = np.arange(2)
    for ax, data in zip(axes, DATA):
        for j, (cid, label) in enumerate(cids):
            row = []
            for fmt in FMTS:
                q = df[(df.case_set == csid(data, fmt)) & (df.cid == cid)]
                row.append(float(q[metric].iloc[0]) if len(q) else np.nan)
            ax.bar(x + (j - 1.5) * w, row, width=w, color=COLORS[j],
                   edgecolor="black", linewidth=0.3, label=label)
        ax.set_xticks(x)
        ax.set_xticklabels(FMTS)
        ax.set_title(data, fontsize=10)
        if logy is True:
            ax.set_yscale("log")
        elif logy is None:
            ax.set_yscale("symlog", linthresh=1e-12)
        ax.grid(axis="y", alpha=0.3, which="both")
        ax.tick_params(axis="y", labelsize=8)
    axes[0].set_ylabel(title, fontsize=9)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False,
               bbox_to_anchor=(0.5, 1.02), fontsize=9)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(FIG / path, dpi=150)
    plt.close(fig)
    print("saved", path)


def main():
    df = pd.read_csv(ROOT / "results" / "processed" / "deep_metrics.csv")
    for metric, title, p8, p9, logy in METRICS:
        plot_one(df, CH8, metric, title, p8, logy)
        plot_one(df, CH9, metric, title, p9, logy)


if __name__ == "__main__":
    main()
