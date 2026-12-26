# -*- coding: utf-8 -*-
"""Figures 11-4/11-5: accumulation P99 ranking and its gap to output quantisation.

Figure 11-4 ranks the eight schemes by accumulation P99, so the highest bar is
the least accurate accumulator.  Figure 11-5 puts the output MX FP8 P99 and the
accumulation P99 on the same log axis to show the 4--6 order-of-magnitude gap.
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

# deep medians, same-reference P99
syn_acc = [5.465e-8, 4.619e-7, 5.881e-7, 5.466e-8,
           4.619e-7, 5.881e-7, 1.390e-6, 1.510e-6]
real_acc = [5.580e-8, 5.799e-8, 5.877e-8, 5.580e-8,
            5.799e-8, 5.877e-8, 2.008e-7, 2.065e-7]
syn_out = 5.7010646039e-2
real_out = 5.6215628107e-2
syn_ratio = [1.043127e6, 1.234151e5, 9.693575e4, 1.043040e6,
             1.234151e5, 9.693575e4, 4.102831e4, 3.776352e4]
real_ratio = [1.007489e6, 9.693290e5, 9.565582e5, 1.007489e6,
              9.693290e5, 9.565582e5, 2.800063e5, 2.722057e5]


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
    fig.savefig(FIG / "fig11_acc_p99.png", dpi=200)
    plt.close(fig)
    print("saved fig11_acc_p99.png")


def fig_gap():
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.8), sharey=True)
    for ax, acc, out, ratio, title in zip(
            axes, [syn_acc, real_acc], [syn_out, real_out],
            [syn_ratio, real_ratio],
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
        ax.set_ylim(1e-8, 2e-1)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=28, ha="right", fontsize=7.5)
        ax.set_ylabel("P99（相对精确参考）")
        ax.set_title(title, fontsize=10)
        _style(ax)
        ax.text(0.02, 0.88, f"输出量化 P99 ≈ {out:.2e}（红色虚线）",
                transform=ax.transAxes, ha="left", va="center", fontsize=8,
                color="#222222",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none",
                          alpha=0.95))
        ax.text(0.98, 0.74,
                f"P99 输出 / 累加\n{_sci(min(ratio))}–{_sci(max(ratio))}\n"
                f"≈ 4–6 个数量级",
                transform=ax.transAxes, ha="right", va="top", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#cccccc",
                          lw=0.6, alpha=0.95))
        ax.annotate("累加 P99 最高",
                    xy=(len(labels) - 1, acc[-1]),
                    xytext=(len(labels) - 2.8, acc[-1] * 4.0),
                    ha="center", fontsize=8,
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.0))
    fig.suptitle("输出 MX FP8 量化误差与累加误差的 P99 量级对比（deep）",
                 fontsize=11.5)
    fig.tight_layout(rect=[0, 0, 1, 0.92], w_pad=1.5)
    fig.savefig(FIG / "fig11_ratio.png", dpi=200)
    plt.close(fig)
    print("saved fig11_ratio.png")


if __name__ == "__main__":
    fig_acc()
    fig_gap()
