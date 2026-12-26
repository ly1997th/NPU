# -*- coding: utf-8 -*-
"""Figures 12-4/12-5: accumulation ranking and BF16 output-error gap.

The accumulation P99 is independent of the output format, so Figure 12-4 uses
the same deep values as Chapter 11.  Figure 12-5 compares the output BF16 P99
with the same accumulation P99 on a log axis.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 9,
})

labels = ["精确/定点", "RNE/定点", "截断/定点", "精确/浮点",
          "RNE/浮点", "截断/浮点", "RNE/补码", "截断/补码"]
colors = ["#17BECF", "#1F77B4", "#FF7F0E", "#2CA02C",
          "#D62728", "#9467BD", "#8C564B", "#E377C2"]

syn_acc = [5.465e-8, 4.619e-7, 5.881e-7, 5.466e-8,
           4.619e-7, 5.881e-7, 1.390e-6, 1.510e-6]
real_acc = [5.580e-8, 5.799e-8, 5.877e-8, 5.580e-8,
            5.799e-8, 5.877e-8, 2.008e-7, 2.065e-7]
syn_out = 3.462135e-3
real_out = 3.455864e-3
syn_ratio = [6.3347e4, 7.4947e3, 5.8870e3, 6.3342e4,
             7.4947e3, 5.8870e3, 2.4918e3, 2.2936e3]
real_ratio = [6.1936e4, 5.9590e4, 5.8805e4, 6.1936e4,
              5.9590e4, 5.8805e4, 1.7213e4, 1.6734e4]


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(True, axis="y", alpha=0.25)


def _sci(v):
    e = int(np.floor(np.log10(v)))
    m = v / 10**e
    return rf"${m:.1f}\times10^{{{e}}}$"


def fig_acc():
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6), sharey=True)
    for ax, vals, title in zip(
            axes, [syn_acc, real_acc],
            ["合成数据（D1、D4 合并）", "真实数据（DS20、GLM40 合并）"]):
        x = np.arange(len(labels))
        bars = ax.bar(x, vals, color=colors, width=0.68,
                      edgecolor="white", linewidth=0.6)
        bars[-1].set_edgecolor("#111111")
        bars[-1].set_linewidth(1.5)
        ax.set_yscale("log")
        ax.set_ylim(3e-8, 3.2e-6)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=28, ha="right", fontsize=7.5)
        ax.set_ylabel("累加 P99（相对精确参考）")
        ax.set_title(title, fontsize=10)
        _style(ax)
        ax.text(0.02, 0.97,
                "柱越高 → 累加误差越大\n→ 计算精度越低",
                transform=ax.transAxes, ha="left", va="top", fontsize=8,
                color="#444444")
        ax.annotate("累加 P99 最高\n计算精度最低",
                    xy=(len(labels) - 1, vals[-1]),
                    xytext=(len(labels) - 2.3, vals[-1] * 1.9),
                    ha="center", fontsize=8,
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.0))
    fig.suptitle("八方案累加 P99", fontsize=11.5)
    fig.tight_layout(rect=[0, 0, 1, 0.92], w_pad=1.5)
    fig.savefig(FIG / "fig12_acc_p99.png", dpi=200)
    plt.close(fig)
    print("saved fig12_acc_p99.png")


def fig_gap():
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.8), sharey=True)
    for ax, acc, out, ratio, note, title in zip(
            axes, [syn_acc, real_acc], [syn_out, real_out],
            [syn_ratio, real_ratio],
            ["≈ 3–5 个数量级", "≈ 4–5 个数量级"],
            ["合成数据（D1、D4 合并）", "真实数据（DS20、GLM40 合并）"]):
        x = np.arange(len(labels))
        for xi, a in zip(x, acc):
            ax.plot([xi, xi], [a, out], color="#c8c8c8", lw=0.7,
                    ls=":", zorder=1)
        ax.axhline(out, color="#D62728", lw=2.4, ls="--", zorder=5)
        ax.scatter(x, acc, s=60, c=colors, edgecolors="white",
                   linewidths=0.6, zorder=3)
        ax.scatter([len(labels) - 1], [acc[-1]], s=120, facecolors="none",
                   edgecolors="#111111", linewidths=1.2, zorder=4)
        ax.set_yscale("log")
        ax.set_ylim(1e-8, 1e-2)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=28, ha="right", fontsize=7.5)
        ax.set_ylabel("P99（相对精确参考）")
        ax.set_title(title, fontsize=10)
        _style(ax)
        ax.text(0.02, 0.88, f"输出 BF16 量化 P99 ≈ {out:.2e}（红色虚线）",
                transform=ax.transAxes, ha="left", va="center", fontsize=8,
                color="#222222",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none",
                          alpha=0.95))
        ax.text(0.98, 0.74,
                f"P99 输出 / 累加\n{_sci(min(ratio))}–{_sci(max(ratio))}\n"
                f"{note}",
                transform=ax.transAxes, ha="right", va="top", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#cccccc",
                          lw=0.6, alpha=0.95))
        ax.annotate("累加 P99 最高",
                    xy=(len(labels) - 1, acc[-1]),
                    xytext=(len(labels) - 2.8, acc[-1] * 4.0),
                    ha="center", fontsize=8,
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.0))
    fig.suptitle("输出 BF16 量化误差与累加误差的 P99 量级对比（deep）",
                 fontsize=11.5)
    fig.tight_layout(rect=[0, 0, 1, 0.92], w_pad=1.5)
    fig.savefig(FIG / "fig12_gap.png", dpi=200)
    plt.close(fig)
    print("saved fig12_gap.png")


if __name__ == "__main__":
    fig_acc()
    fig_gap()
