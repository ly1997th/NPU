"""Redraw remaining Chapter 8/9 analysis figures in the point-range style."""
from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from scipy.interpolate import PchipInterpolator

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
RAW = ROOT / "results" / "raw"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 9,
})

FMTS = ["E4M3", "E5M2"]
KMAP = {"D1": 4096, "D4": 4096, "DS20": 5120, "GLM40": 6144}
LABEL = {"3.2": "精确\n定点", "3.3": "RNE\n定点", "3.4": "截断\n定点",
         "3.5": "精确\n浮点", "3.6": "RNE\n浮点", "3.7": "截断\n浮点",
         "3.8": "RNE\n补码", "3.9": "截断\n补码"}
LABEL1 = {k: v.replace("\n", "/") for k, v in LABEL.items()}

COL = {"3.2": "#17BECF", "3.3": "#1F77B4", "3.4": "#FF7F0E",
       "3.5": "#2CA02C", "3.6": "#D62728", "3.7": "#9467BD",
       "3.8": "#8C564B", "3.9": "#E377C2"}
MK = {"3.2": "o", "3.3": "o", "3.4": "s", "3.5": "D",
      "3.6": "o", "3.7": "s", "3.8": "D", "3.9": "v"}
CID = {"3.2": "3.2", "3.3": "3.3_pw24", "3.4": "3.4_pw24",
       "3.5": "3.5_aw36", "3.6": "3.6_pw24_aw36", "3.7": "3.7_pw24_aw36",
       "3.8": "3.8_pw24_aw36", "3.9": "3.9_pw24_aw36"}


def load_raw(stage):
    rows = []
    for p in (RAW / stage).glob("*/metrics.json"):
        cs = p.parent.name
        for m in json.loads(p.read_text(encoding="utf-8")):
            m["case_set"] = cs
            rows.append(m)
    return pd.DataFrame(rows)


core = pd.read_csv(ROOT / "results" / "processed" / "core_metrics.csv")
KS30 = pd.DataFrame(json.loads((ROOT / "results" / "processed" / "kscan2_aw30.json").read_text(encoding="utf-8")))
core["scheme"] = core["scheme"].round(1)
dist = load_raw("dist")
ks = load_raw("kscan2")
nmse = json.loads((ROOT / "results" / "processed" / "nmse_ext.json").read_text(encoding="utf-8"))


def pr(ax, x, vals, color, off=0.0, mk="o", ms=4.2, label=None):
    vals = np.asarray(vals, dtype=float)
    vals = vals[np.isfinite(vals)]
    if not len(vals):
        return
    med, lo, hi = np.median(vals), np.min(vals), np.max(vals)
    ax.errorbar(x + off, med, yerr=[[med - lo], [hi - med]], fmt=mk,
                ms=ms, color=color, ecolor=color, elinewidth=1.0,
                capsize=2.8, capthick=1.0, label=label, zorder=3)



def fig_legend(fig, schemes, y=0.945):
    handles = [Line2D([], [], marker=MK[s], ls="", color=COL[s], ms=5.5,
                      label=LABEL1[s]) for s in schemes]
    fig.legend(handles=handles, loc="upper center", ncol=len(schemes),
               bbox_to_anchor=(0.5, y), frameon=False, fontsize=9)

def style(ax, xlabel, ylabel, logy=True, title=""):
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if logy:
        ax.set_yscale("log")
    ax.grid(True, which="major", axis="y", alpha=0.28)
    ax.grid(True, which="major", axis="x", alpha=0.12)
    ax.spines[["top", "right"]].set_visible(False)
    if title:
        ax.set_title(title, fontsize=10)


def cs_core(d, f):
    return f"core_{d}_{f}_K{KMAP[d]}"


def core_vals(scheme, pw, aw, group, metric):
    cs = [cs_core(d, f) for d in group for f in FMTS]
    q = core[(core.scheme == float(scheme)) & (core.pw == pw) &
             (core.aw == aw) & (core.case_set.isin(cs))]
    return q[metric].to_numpy(float)


def cs_dist(d, f):
    return f"dist_{d}_{f}_K4096"


def dist_vals(scheme, d, metric):
    cs = [cs_dist(d, f) for f in FMTS]
    q = dist[(dist.scheme == scheme) & (dist.cid == CID[scheme]) &
             (dist.case_set.isin(cs))]
    return q[metric].to_numpy(float)


def k_vals(scheme, k, metric, data=("D1", "D4")):
    cs = [f"kscan2_{d}_{f}_K{k}" for d in data for f in FMTS]
    if scheme == "3.5":
        q = KS30[KS30.case_set.isin(cs)]
    else:
        q = ks[(ks.scheme == scheme) & (ks.cid == CID[scheme]) &
               (ks.case_set.isin(cs))]
    return q[metric].to_numpy(float)


# ---------------------------------------------------------------- chapter 8
def fig8_pw():
    pws = list(range(20, 29))
    schemes = ["3.3", "3.4"]
    metrics = [("rel_p99", "相对误差 P99", True),
               ("ulp_p99", "ULP p99", False),
               ("l2_relative", "全局相对 L2", True)]
    fig, axes = plt.subplots(3, 2, figsize=(10.4, 10.2))
    for col, (group, gname) in enumerate([(["D1", "D4"], "合成数据（D1、D4 合并）"),
                                          (["DS20", "GLM40"], "真实数据（DS20、GLM40 合并）")]):
        for row, (metric, ylab, logy) in enumerate(metrics):
            ax = axes[row, col]
            for j, s in enumerate(schemes):
                for pw in pws:
                    pr(ax, pw, core_vals(s, pw, 0, group, metric), COL[s],
                       off=-0.12 if j == 0 else 0.12, mk=MK[s], ms=4.0,
                       label=LABEL1[s] if pw == pws[0] else None)
            style(ax, "pw", ylab, logy=logy,
                  title=gname if row == 0 else "")
            ax.set_xticks(pws)
    fig_legend(fig, schemes)
    fig.suptitle("PW 扫描（RNE|定点 / 截断|定点）：左合成、右真实；带端帽竖线为最小–最大值",
                 fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93], w_pad=2.0, h_pad=1.8)
    fig.savefig(FIG / "fig8_pw_scan_pair.png", dpi=200)
    plt.close(fig)


def fig8_aw():
    aws = list(range(26, 45))
    metrics = [("rel_p99", "相对误差 P99", True),
               ("ulp_p99", "ULP p99", False),
               ("l2_relative", "全局相对 L2", True)]
    fig, axes = plt.subplots(3, 2, figsize=(10.4, 10.2))
    for col, (group, gname) in enumerate([(["D1", "D4"], "合成数据（D1、D4 合并）"),
                                          (["DS20", "GLM40"], "真实数据（DS20、GLM40 合并）")]):
        for row, (metric, ylab, logy) in enumerate(metrics):
            ax = axes[row, col]
            meds = []
            for aw in aws:
                vals = core_vals("3.5", 0, aw, group, metric)
                meds.append(float(np.median(vals)) if len(vals) else np.nan)
                pr(ax, aw, vals, COL["3.5"], mk=MK["3.5"], ms=4.4)
            meds = np.asarray(meds, dtype=float)
            aws_arr = np.asarray(aws, dtype=float)
            ok = np.isfinite(meds)
            if logy:
                ok &= meds > 0
            if ok.sum() >= 2:
                yv = np.log10(meds[ok]) if logy else meds[ok]
                f = PchipInterpolator(aws_arr[ok], yv)
                xx = np.linspace(aws_arr[ok].min(), aws_arr[ok].max(), 400)
                yy = f(xx)
                if logy:
                    yy = 10 ** yy
                ax.plot(xx, yy, color=COL["3.5"], lw=1.6, alpha=0.65, zorder=2.5)
            style(ax, "aw", ylab, logy=logy,
                  title=gname if row == 0 else "")
            ax.set_xticks(aws)
            ax.tick_params(axis="x", labelsize=7.5)
    fig.suptitle("AW 扫描（精确|浮点）：左合成、右真实；同色曲线为中位数拟合，竖线为最小–最大值",
                 fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93], w_pad=2.0, h_pad=1.8)
    fig.savefig(FIG / "fig8_aw_scan_pair.png", dpi=200)
    plt.close(fig)


def fig8_config():
    schemes = ["3.2", "3.3", "3.4", "3.5"]
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 4.2))
    for ax, (group, gname) in zip(axes, [(["D1", "D4"], "合成数据（D1、D4 合并）"),
                                         (["DS20", "GLM40"], "真实数据（DS20、GLM40 合并）")]):
        for i, s in enumerate(schemes):
            cfg = {"3.2": (0, 0), "3.3": (24, 0), "3.4": (24, 0),
                   "3.5": (0, 36)}[s]
            q = pd.read_csv(ROOT / "results" / "processed" / "deep_metrics.csv")
            cs = [f"deep_{d}_{f}_K{KMAP[d]}" for d in group for f in FMTS]
            vals = q[(q.cid == CID[s]) & (q.case_set.isin(cs))]["rel_p99"].to_numpy(float)
            pr(ax, i, vals, COL[s], mk=MK[s], ms=6.0)
        ax.set_xticks(range(len(schemes)))
        ax.set_xticklabels([LABEL1[s] for s in schemes])
        style(ax, "方案", "相对误差 P99", title=gname)
    fig.suptitle("推荐配置下的 P99 汇总（精确/定点、RNE/定点、截断/定点、精确/浮点）：左合成、右真实", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(FIG / "fig8_config_pair.png", dpi=200)
    plt.close(fig)


def fig8_dist():
    schemes = ["3.2", "3.3", "3.4", "3.5"]
    ds = ["D1", "D2", "D3", "D4", "D5"]
    metrics = [("rel_p99", "相对误差 P99", "symlog", 1e-8, -2e-9),
               ("ulp_p99", "ULP p99", "symlog", 0.5, -0.05),
               ("l2_relative", "全局相对 L2", "log", None, None)]
    fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.4))
    for ax, (metric, ylab, scale, linthresh, bottom) in zip(axes, metrics):
        for j, s in enumerate(schemes):
            off = (j - 1.5) * 0.08
            for i, d in enumerate(ds):
                pr(ax, i, dist_vals(s, d, metric), COL[s], off=off,
                   mk=MK[s], ms=3.8, label=LABEL1[s] if i == 0 else None)
        ax.set_xticks(range(len(ds)))
        ax.set_xticklabels(ds)
        style(ax, "合成分布", ylab, logy=(scale == "log"))
        if scale == "symlog":
            ax.set_yscale("symlog", linthresh=linthresh)
        if bottom is not None:
            ax.set_ylim(bottom=bottom)
    fig_legend(fig, schemes)
    fig.suptitle("合成分布 D1–D5 的 P99、ULP p99 与 L2（四种块内方案；每种分布合并两种格式）",
                 fontsize=11)
    fig.text(0.5, 0.02,
             "配置：精确/定点 无 pw/aw；RNE/定点、截断/定点 仅 pw=24；精确/浮点 仅 aw=36",
             ha="center", va="bottom", fontsize=8.2, color="#444444")
    fig.tight_layout(rect=[0, 0.08, 1, 0.88], w_pad=1.5)
    fig.savefig(FIG / "fig8_dist_pair.png", dpi=200)
    plt.close(fig)


def fig8_k():
    ks_ = [1024, 1280, 1408, 1664, 2048, 2432, 2944, 3456, 4096, 4864,
           5760, 6912, 8192, 9728, 11648, 13824, 16384]
    schemes = ["3.2", "3.3", "3.4", "3.5"]
    idx = list(range(len(ks_)))
    specs = [
        ("rel_p99", "相对误差 P99", True, "fig8_k_pair.png"),
        ("ulp_p99", "ULP p99", True, "fig8_k_ulp_p99.png"),
        ("l2_relative", "全局相对 L2", True, "fig8_k_l2.png"),
    ]
    for metric, ylab, logy, fname in specs:
        fig, ax = plt.subplots(figsize=(7.2, 4.4))
        for j, s in enumerate(schemes):
            off = (j - 1.5) * 0.12
            for i, k in zip(idx, ks_):
                pr(ax, i, k_vals(s, k, metric), COL[s],
                   off=off, mk=MK[s], ms=3.8,
                   label=LABEL1[s] if i == 0 else None)
        ticks = [0, 4, 8, 12, 16]
        ax.set_xticks(ticks)
        ax.set_xticklabels([str(ks_[i]) for i in ticks])
        style(ax, "K", ylab, logy=logy)
        fig_legend(fig, schemes)
        fig.suptitle("K 扫描（3.2–3.5；D1、D4 合并）", fontsize=11)
        fig.text(0.5, 0.02,
                 "配置：精确/定点 无 pw/aw；RNE/定点、截断/定点 仅 pw=24；精确/浮点 仅 aw=30",
                 ha="center", va="bottom", fontsize=8.0, color="#444444")
        fig.tight_layout(rect=[0, 0.08, 1, 0.88], w_pad=2.0)
        fig.savefig(FIG / fname, dpi=200)
        plt.close(fig)


# ---------------------------------------------------------------- chapter 9
def fig9_inter():
    schemes = ["3.6", "3.7", "3.8", "3.9"]
    cids = {"3.6": "3.6_pw24_aw30", "3.7": "3.7_pw24_aw30",
            "3.8": "3.8_pw24_aw30", "3.9": "3.9_pw24_aw30"}
    q = pd.read_csv(ROOT / "results" / "processed" / "core_metrics.csv")
    metrics = [("rel_p99", "相对误差 P99", True),
               ("ulp_p99", "ULP p99", False),
               ("l2_relative", "全局相对 L2", True)]
    fig, axes = plt.subplots(3, 2, figsize=(10.4, 10.2))
    for col, (group, gname) in enumerate([(["D1", "D4"], "合成数据（D1、D4 合并）"),
                                          (["DS20", "GLM40"], "真实数据（DS20、GLM40 合并）")]):
        cs = [f"core_{d}_{f}_K{KMAP[d]}" for d in group for f in FMTS]
        for row, (metric, ylab, logy) in enumerate(metrics):
            ax = axes[row, col]
            for i, s in enumerate(schemes):
                vals = q[(q.cid == cids[s]) & (q.case_set.isin(cs))][metric].to_numpy(float)
                pr(ax, i, vals, COL[s], mk=MK[s], ms=6.0)
            ax.set_xticks(range(len(schemes)))
            ax.set_xticklabels([LABEL1[s] for s in schemes])
            style(ax, "方案", ylab, logy=logy,
                  title=gname if row == 0 else "")
    fig.suptitle("块间方法汇总（RNE/截断 × 浮点/补码）：左合成、右真实", fontsize=11)
    fig.text(0.5, 0.02,
             "配置：3.6–3.9 均为 pw=24、aw=30（core 8192 样本）",
             ha="center", va="bottom", fontsize=8.0, color="#444444")
    fig.tight_layout(rect=[0, 0.06, 1, 0.93], w_pad=2.0, h_pad=1.8)
    fig.savefig(FIG / "fig9_inter_pair.png", dpi=200)
    plt.close(fig)


def scan9(name, xkey, xs, schemes, fname, title):
    metrics = [("rel_p99", "相对误差 P99", True),
               ("ulp_p99", "ULP p99", False),
               ("l2_relative", "全局相对 L2", True)]
    fig, axes = plt.subplots(3, 2, figsize=(12.4 if len(xs) > 10 else 10.4, 10.2))
    for col, (group, gname) in enumerate([(["D1", "D4"], "合成数据（D1、D4 合并）"),
                                          (["DS20", "GLM40"], "真实数据（DS20、GLM40 合并）")]):
        for row, (metric, ylab, logy) in enumerate(metrics):
            ax = axes[row, col]
            for j, s in enumerate(schemes):
                off = (j - (len(schemes) - 1) / 2) * 0.15
                for x in xs:
                    if xkey == "pw":
                        vals = core_vals(s, x, 36, group, metric)
                    else:
                        vals = core_vals(s, 24, x, group, metric)
                    if len(vals) == 0:
                        continue
                    pr(ax, x, vals, COL[s], off=off,
                       mk=MK[s], ms=3.8, label=LABEL1[s] if x == xs[0] else None)
            style(ax, xkey, ylab, logy=logy,
                  title=gname if row == 0 else "")
            ax.set_xticks(xs)
            ax.set_xlim(xs[0] - 0.5, xs[-1] + 0.5)
            if len(xs) > 10:
                ax.tick_params(axis="x", labelsize=7.5)
    fig_legend(fig, schemes)
    fig.suptitle(title, fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93], w_pad=0.8, h_pad=1.2)
    fig.savefig(FIG / fname, dpi=200)
    plt.close(fig)


def fig9_pw_aw30():
    pws = list(range(20, 29))
    schemes = ["3.6", "3.7", "3.8", "3.9"]
    metrics = [("rel_p99", "相对误差 P99", True),
               ("ulp_p99", "ULP p99", False),
               ("l2_relative", "全局相对 L2", True)]
    fig, axes = plt.subplots(3, 2, figsize=(10.4, 10.2))
    for col, (group, gname) in enumerate([(["D1", "D4"], "合成数据（D1、D4 合并）"),
                                          (["DS20", "GLM40"], "真实数据（DS20、GLM40 合并）")]):
        for row, (metric, ylab, logy) in enumerate(metrics):
            ax = axes[row, col]
            for j, s in enumerate(schemes):
                for pw in pws:
                    vals = core_vals(s, pw, 30, group, metric)
                    if len(vals) == 0:
                        continue
                    pr(ax, pw, vals, COL[s], off=(j - 1.5) * 0.09,
                       mk=MK[s], ms=3.6, label=LABEL1[s] if pw == pws[0] else None)
            style(ax, "pw（固定 aw=30）", ylab, logy=logy,
                  title=gname if row == 0 else "")
            ax.set_xticks(pws)
    fig_legend(fig, schemes)
    fig.suptitle("AW=30 时块内舍入方式与 PW 的关系：左合成、右真实；"
                 "RNE/截断 × 浮点/补码，带端帽竖线为最小–最大值", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.92], w_pad=2.0, h_pad=1.8)
    fig.savefig(FIG / "fig9_pw_aw30_pair.png", dpi=200)
    plt.close(fig)
    print("saved fig9_pw_aw30_pair.png")


def fig9_heat():
    pws = sorted(core.pw.unique())
    pws = [p for p in pws if 20 <= p <= 28]
    aws = [26, 28, 30, 33, 36, 40, 44]
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.2))
    for ax, (group, gname) in zip(axes, [(["D1", "D4"], "合成数据（D1、D4 合并）"),
                                         (["DS20", "GLM40"], "真实数据（DS20、GLM40 合并）")]):
        mat = np.full((len(aws), len(pws)), np.nan)
        for i, aw in enumerate(aws):
            for j, pw in enumerate(pws):
                a = core_vals("3.8", pw, aw, group, "rel_p99")
                b = core_vals("3.6", pw, aw, group, "rel_p99")
                if len(a) and len(b):
                    mat[i, j] = np.median(a) / np.median(b)
        im = ax.imshow(mat, origin="lower", aspect="auto", cmap="viridis",
                       vmin=0.8, vmax=6.5)
        ax.set_xticks(range(len(pws)))
        ax.set_xticklabels(pws)
        ax.set_yticks(range(len(aws)))
        ax.set_yticklabels(aws)
        ax.set_xlabel("pw")
        ax.set_ylabel("aw")
        ax.set_title(gname, fontsize=10)
        for i in range(len(aws)):
            for j in range(len(pws)):
                if np.isfinite(mat[i, j]):
                    ax.text(j, i, f"{mat[i, j]:.2f}", ha="center", va="center",
                            fontsize=6.5, color="white" if mat[i, j] < 2.2 else "black")
    cb = fig.colorbar(im, ax=axes, shrink=0.92, pad=0.02)
    cb.set_label("P99(RNE/补码) / P99(RNE/浮点)")
    fig.suptitle("PW×AW 的 RNE|补码 / RNE|浮点 P99 比值：左合成、右真实", fontsize=11)
    fig.savefig(FIG / "fig9_heat_ratio_pair.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig9_dist():
    schemes = ["3.6", "3.7", "3.8", "3.9"]
    ds = ["D1", "D2", "D3", "D4", "D5"]
    metrics = [("rel_p99", "相对误差 P99", "symlog", 1e-8, -2e-9),
               ("ulp_p99", "ULP p99", "symlog", 0.5, -0.05),
               ("l2_relative", "全局相对 L2", "log", None, None)]
    fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.4))
    for ax, (metric, ylab, scale, linthresh, bottom) in zip(axes, metrics):
        for j, s in enumerate(schemes):
            off = (j - 1.5) * 0.08
            for i, d in enumerate(ds):
                pr(ax, i, dist_vals(s, d, metric), COL[s], off=off,
                   mk=MK[s], ms=3.8, label=LABEL1[s] if i == 0 else None)
        ax.set_xticks(range(len(ds)))
        ax.set_xticklabels(ds)
        style(ax, "合成分布", ylab, logy=(scale == "log"))
        if scale == "symlog":
            ax.set_yscale("symlog", linthresh=linthresh)
        if bottom is not None:
            ax.set_ylim(bottom=bottom)
    fig_legend(fig, schemes)
    fig.suptitle("合成分布 D1–D5 的 P99、ULP p99 与 L2（RNE/截断 × 浮点/补码；合并两种格式）",
                 fontsize=11)
    fig.text(0.5, 0.02,
             "配置：3.6–3.9 均为 pw=24、aw=36（dist 数据；core 无 D2/D3/D5 的 aw=30 网格）",
             ha="center", va="bottom", fontsize=8.0, color="#444444")
    fig.tight_layout(rect=[0, 0.08, 1, 0.88], w_pad=1.5)
    fig.savefig(FIG / "fig9_dist_pair.png", dpi=200)
    plt.close(fig)


def fig9_k():
    ks_ = [1024, 1280, 1408, 1664, 2048, 2432, 2944, 3456, 4096, 4864,
           5760, 6912, 8192, 9728, 11648, 13824, 16384]
    schemes = ["3.6", "3.7", "3.8", "3.9"]
    idx = list(range(len(ks_)))
    specs = [("rel_p99", "相对误差 P99", "fig9_k_p99.png"),
             ("ulp_p99", "ULP p99", "fig9_k_ulp_p99.png"),
             ("l2_relative", "全局相对 L2", "fig9_k_l2.png")]
    for metric, ylab, fname in specs:
        fig, ax = plt.subplots(figsize=(6.8, 4.4))
        for j, s in enumerate(schemes):
            off = (j - 1.5) * 0.12
            for i, k in zip(idx, ks_):
                pr(ax, i, k_vals(s, k, metric), COL[s],
                   off=off, mk=MK[s], ms=3.6,
                   label=LABEL1[s] if i == 0 else None)
        ticks = [0, 4, 8, 12, 16]
        ax.set_xticks(ticks)
        ax.set_xticklabels([str(ks_[i]) for i in ticks])
        style(ax, "K", ylab, logy=True)
        fig_legend(fig, schemes)
        fig.suptitle(f"K 扫描 {ylab}（3.6–3.9；D1、D4 合并）", fontsize=11)
        fig.text(0.5, 0.02,
                 "配置：3.6–3.9 均为 pw=24、aw=36（kscan2 数据）",
                 ha="center", va="bottom", fontsize=8.0, color="#444444")
        fig.tight_layout(rect=[0, 0.08, 1, 0.88])
        fig.savefig(FIG / fname, dpi=200)
        plt.close(fig)


def fig9_nmse():
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.2))
    groups = [(["D4"], "合成数据（D4）"), (["DS20", "GLM40"], "真实数据（DS20、GLM40 合并）")]
    for ax, (ds, gname) in zip(axes, groups):
        quant = []
        acc = []
        for d in ds:
            q = [r["nmse_quant"] for r in nmse if r["data"] == d and r["cid"] == "quant"]
            a = [r["nmse_acc"] for r in nmse if r["data"] == d and r["cid"] != "quant"]
            quant += q
            acc += a
        for i, (vals, label, color) in enumerate([(quant, "输入量化", "#5B7FA6"),
                                                  (acc, "累加误差", "#D97706")]):
            vals = np.asarray(vals, float)
            med, lo, hi = np.median(vals), np.min(vals), np.max(vals)
            ax.bar(i, med, width=0.55, color=color, alpha=0.85, edgecolor="white")
            ax.errorbar(i, med, yerr=[[med - lo], [hi - med]], fmt="none",
                        ecolor="#333333", elinewidth=1.1, capsize=5, capthick=1.1)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["输入量化", "累加误差"])
        ax.set_yscale("log")
        style(ax, "", "NMSE", logy=False, title=gname)
    fig.suptitle("NMSE 分解：左合成（D4）、右真实（DS20/GLM40 合并）；误差棒为最小–最大值",
                 fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.92], w_pad=2.0)
    fig.savefig(FIG / "fig9_nmse_pair.png", dpi=200)
    plt.close(fig)


def main():
    fig8_pw()
    fig8_aw()
    fig8_config()
    fig8_dist()
    fig8_k()
    fig9_inter()
    scan9("aw", "aw", list(range(26, 45)), ["3.6", "3.7", "3.8", "3.9"],
          "fig9_aw_scan_pair.png", "AW 扫描（3.6–3.9；pw=24）：左合成、右真实")
    scan9("pw", "pw", [20, 22, 24, 26, 28], ["3.6", "3.8"],
          "fig9_pw_scan_pair.png", "PW 扫描（RNE/浮点 / RNE/补码）：左合成、右真实")
    fig9_heat()
    fig9_dist()
    fig9_k()
    fig9_nmse()
    print("remaining figures done")


if __name__ == "__main__":
    main()
