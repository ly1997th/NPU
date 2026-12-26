"""Generate report figures from raw metrics (all schemes distinguishable)."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
FIG = ROOT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

SCHEME_ORDER = ["3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9"]
COLORS = {s: c for s, c in zip(SCHEME_ORDER, plt.cm.tab10.colors)}
STYLE = {
    "3.2": dict(color=COLORS["3.2"], marker="o", ls="-"),
    "3.3": dict(color=COLORS["3.3"], marker="o", ls="-"),
    "3.4": dict(color=COLORS["3.4"], marker="s", ls="--"),
    "3.5": dict(color=COLORS["3.5"], marker="D", ls="-"),
    "3.6": dict(color=COLORS["3.6"], marker="^", ls="--"),
    "3.7": dict(color=COLORS["3.7"], marker="v", ls="-."),
    "3.8": dict(color=COLORS["3.8"], marker="P", ls=":"),
    "3.9": dict(color=COLORS["3.9"], marker="X", ls=(0, (3, 1, 1, 1))),
}


def load_metrics(stage="core"):
    rows = []
    dirs = [RAW / stage]
    if stage == "core":
        dirs.append(RAW / "aw_ext")
    for d in dirs:
        for p in sorted(d.glob("*/metrics.json")):
            case_set = p.parent.name
            for m in json.loads(p.read_text(encoding="utf-8")):
                m["case_set"] = case_set
                rows.append(m)
    return rows


def _save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=160)
    plt.close(fig)
    print("saved", name)


def _pick(sel, scheme, pw=None, aw=None):
    if isinstance(sel, list):
        sel = pd.DataFrame(sel)
    q = sel[sel.scheme == scheme]
    if pw is not None:
        q = q[q.pw == pw]
    if aw is not None:
        q = q[q.aw == aw]
    return q


def fig_overall(rows, case_set="core_D4_E4M3_K4096"):
    sel = [m for m in rows if m["case_set"] == case_set]
    if not sel:
        return
    picks = {}
    for s in SCHEME_ORDER:
        if s == "3.2":
            q = _pick(sel, s)
        elif s in ("3.3", "3.4"):
            q = _pick(sel, s, pw=24)
        elif s == "3.5":
            q = _pick(sel, s, aw=36)
        else:
            q = _pick(sel, s, pw=24, aw=36)
        if len(q):
            picks[s] = q.iloc[0]
    ss = [s for s in SCHEME_ORDER if s in picks]
    x = np.arange(len(ss))
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
    for a, key, title in zip(ax, ["rel_p99", "abs_max", "snr_db"],
                             ["P99 relative error", "Max absolute error", "SNR (dB)"]):
        vals = [picks[s][key] for s in ss]
        a.bar(x, vals, color=[COLORS[s] for s in ss], edgecolor="k", linewidth=0.3)
        a.set_xticks(x, ss, rotation=30)
        a.set_title(title)
        if key == "rel_p99":
            a.set_yscale("log")
        a.grid(axis="y", alpha=0.3)
    _save(fig, "fig8_overall_metrics.png")


def _scan_panel(ax, sel, schemes, xkey, ykey, xlabel, ylabel, logy=False,
                pw=None, aw=None):
    for s in schemes:
        q = _pick(sel, s, pw=pw, aw=aw)
        if not len(q):
            continue
        q = q.sort_values(xkey)
        ax.plot(q[xkey], q[ykey], label=s, ms=3, lw=1.4, **STYLE[s])
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if logy:
        ax.set_yscale("log")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, ncol=1)


def fig_pw(rows, case_set="core_D4_E4M3_K4096"):
    sel = [m for m in rows if m["case_set"] == case_set]
    if not sel:
        return
    groups = [("fixed", ("3.3", "3.4"), None),
              ("fpacc", ("3.6", "3.7"), 36),
              ("TCacc", ("3.8", "3.9"), 36)]
    fig, axs = plt.subplots(2, 3, figsize=(13, 6.2), sharex=True)
    for j, (name, schemes, aw) in enumerate(groups):
        _scan_panel(axs[0, j], sel, schemes, "pw", "rel_p99", "pw",
                    "P99 relative error", logy=True, aw=aw)
        _scan_panel(axs[1, j], sel, schemes, "pw", "ulp_p99", "pw",
                    "ULP p99", logy=True, aw=aw)
        axs[0, j].set_title(name)
        base = _pick(sel, "3.2")
        if len(base):
            axs[0, j].axhline(base.iloc[0]["rel_p99"], color="k", lw=0.8, ls=":", alpha=0.6)
            axs[1, j].axhline(base.iloc[0]["ulp_p99"], color="k", lw=0.8, ls=":", alpha=0.6)
    _save(fig, "fig8_pw_scan.png")


def fig_aw(rows, case_set="core_D4_E4M3_K4096"):
    sel = [m for m in rows if m["case_set"] == case_set]
    if not sel:
        return
    groups = [("3.5", ("3.5",), None),
              ("fpacc", ("3.6", "3.7"), 24),
              ("TCacc", ("3.8", "3.9"), 24)]
    fig, axs = plt.subplots(2, 3, figsize=(13, 6.2), sharex=True)
    for j, (name, schemes, pw) in enumerate(groups):
        _scan_panel(axs[0, j], sel, schemes, "aw", "rel_p99", "aw",
                    "P99 relative error", logy=True, pw=pw)
        _scan_panel(axs[1, j], sel, schemes, "aw", "ulp_p99", "aw",
                    "ULP p99", logy=True, pw=pw)
        axs[0, j].set_title(name)
        base = _pick(sel, "3.2")
        if len(base):
            axs[0, j].axhline(base.iloc[0]["rel_p99"], color="k", lw=0.8, ls=":", alpha=0.6)
            axs[1, j].axhline(base.iloc[0]["ulp_p99"], color="k", lw=0.8, ls=":", alpha=0.6)
    _save(fig, "fig8_aw_scan.png")


def fig_ulp(rows, case_set="core_D4_E4M3_K4096"):
    sel = [m for m in rows if m["case_set"] == case_set]
    if not sel:
        return
    groups = [("fixed", ("3.3", "3.4"), None),
              ("fpacc", ("3.6", "3.7"), 36),
              ("TCacc", ("3.8", "3.9"), 36)]
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.6), sharey=True)
    for j, (name, schemes, aw) in enumerate(groups):
        _scan_panel(axs[j], sel, schemes, "pw", "ulp_p99", "pw", "ULP p99",
                    logy=True, aw=aw)
        axs[j].set_title(name)
    _save(fig, "fig8_ulp.png")


def fig_heatmaps(rows, case_set="core_D4_E4M3_K4096"):
    sel = [m for m in rows if m["case_set"] == case_set]
    if not sel:
        return
    schemes = ["3.6", "3.7", "3.8", "3.9"]
    fig, axs = plt.subplots(2, 2, figsize=(10, 7))
    for ax, s in zip(axs.ravel(), schemes):
        data = np.full((19, 9), np.nan)
        for m in sel:
            if m["scheme"] == s and m["pw"] and m["aw"]:
                data[m["aw"] - 26, m["pw"] - 20] = np.log10(max(m["rel_p99"], 1e-30))
        im = ax.imshow(data, aspect="auto", origin="lower",
                       extent=[19.5, 28.5, 25.5, 44.5])
        ax.set_title(s)
        ax.set_xlabel("pw")
        ax.set_ylabel("aw")
        fig.colorbar(im, ax=ax, label="log10 P99 rel.")
    _save(fig, "fig8_pw_aw_heatmaps.png")


def fig_distribution():
    rows = load_metrics("dist")
    if not rows:
        return
    groups = [("fixed", ("3.3", "3.4"), "pw24"),
              ("fpacc", ("3.6", "3.7"), "pw24_aw36"),
              ("TCacc", ("3.8", "3.9"), "pw24_aw36")]
    fig, axs = plt.subplots(2, 3, figsize=(13, 6.2), sharex=True, sharey="row")
    for j, (name, schemes, suffix) in enumerate(groups):
        for s in schemes:
            cid = f"{s}_{suffix}"
            xs, ys, us = [], [], []
            for m in rows:
                if m.get("scheme") != s or m.get("cid") != cid:
                    continue
                cs = m["case_set"]
                if "E4M3" not in cs:
                    continue
                xs.append(cs.split("_")[1])
                ys.append(m["rel_p99"])
                us.append(m["ulp_p99"])
            if xs:
                axs[0, j].plot(xs, ys, label=s, ms=5, lw=1.6, **STYLE[s])
                axs[1, j].plot(xs, us, label=s, ms=5, lw=1.6, **STYLE[s])
        axs[0, j].set_title(name)
        axs[0, j].set_ylabel("P99 relative error")
        axs[0, j].set_yscale("log")
        axs[1, j].set_ylabel("ULP p99")
        axs[1, j].set_yscale("log")
        axs[0, j].grid(alpha=0.3)
        axs[1, j].grid(alpha=0.3)
        axs[0, j].legend(fontsize=7)
        axs[1, j].legend(fontsize=7)
    _save(fig, "fig8_distribution.png")


def fig_kcurves(rows=None):
    rows = rows or load_metrics("kscan")
    if not rows:
        return
    sel = [m for m in rows if m["case_set"].startswith("kscan_D4_E4M3_")]
    groups = [("exact", ("3.2", "3.5")),
              ("fpacc", ("3.6", "3.7")),
              ("TCacc", ("3.8", "3.9"))]
    fig, axs = plt.subplots(2, 3, figsize=(13, 6.2), sharex=True)
    for j, (name, schemes) in enumerate(groups):
        for s in schemes:
            pts = []
            for m in sel:
                if m.get("scheme") != s:
                    continue
                try:
                    k = int(m["case_set"].rsplit("K", 1)[1])
                except Exception:
                    continue
                pts.append((k, m["rel_p99"], m["snr_db"]))
            if pts:
                pts.sort()
                axs[0, j].plot([p[0] for p in pts], [p[1] for p in pts],
                               ms=2, lw=1.2, **STYLE[s])
                axs[1, j].plot([p[0] for p in pts], [p[2] for p in pts],
                               ms=2, lw=1.2, **STYLE[s])
        axs[0, j].set_title(name)
        axs[0, j].set_ylabel("P99 relative error")
        axs[0, j].set_yscale("log")
        axs[0, j].set_xscale("log", base=2)
        axs[1, j].set_ylabel("SNR (dB)")
        axs[1, j].set_xlabel("K")
        axs[1, j].set_xscale("log", base=2)
        axs[0, j].grid(alpha=0.3)
        axs[1, j].grid(alpha=0.3)
    _save(fig, "fig8_k_curves.png")


def fig_nmse():
    p = ROOT / "results" / "raw" / "S6_nmse" / "nmse.json"
    if not p.exists():
        return
    rows = json.loads(p.read_text(encoding="utf-8"))
    cids = [r["cid"] for r in rows]
    q = [max(r["nmse_quant"], 1e-30) for r in rows]
    a = [max(r["nmse_acc"], 1e-30) for r in rows]
    x = np.arange(len(cids))
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.bar(x - 0.2, q, width=0.4, label="quantisation")
    ax.bar(x + 0.2, a, width=0.4, label="accumulation")
    ax.set_xticks(x, cids, rotation=25)
    ax.set_ylabel("NMSE")
    ax.set_yscale("log")
    ax.grid(axis="y", alpha=0.3)
    ax.legend()
    _save(fig, "fig8_nmse.png")



def fig_inter_methods(rows):
    """Bar chart: fixed vs fpacc vs TCacc at representative settings."""
    cases = [
        ("D4 / E4M3", "core_D4_E4M3_K4096"),
        ("D4 / E5M2", "core_D4_E5M2_K4096"),
        ("DS20 / E4M3", "core_DS20_E4M3_K5120"),
        ("GLM40 / E4M3", "core_GLM40_E4M3_K6144"),
    ]
    order = [("3.2", "fixed"), ("3.3", "fixed"), ("3.4", "fixed"),
             ("3.5", "fpacc"), ("3.6", "fpacc"), ("3.7", "fpacc"),
             ("3.8", "tcacc"), ("3.9", "tcacc")]
    colors = {"fixed": "tab:blue", "fpacc": "tab:orange", "tcacc": "tab:green"}
    fig, axs = plt.subplots(2, 2, figsize=(11, 6.4))
    for ax, (label, cs) in zip(axs.ravel(), cases):
        sel = [m for m in rows if m["case_set"] == cs]
        if not sel:
            continue
        xs, ys, cs_colors = [], [], []
        for i, (s, meth) in enumerate(order):
            if s in ("3.3", "3.4"):
                q = _pick(sel, s, pw=24)
            elif s == "3.5":
                q = _pick(sel, s, aw=36)
            elif s in ("3.6", "3.7", "3.8", "3.9"):
                q = _pick(sel, s, pw=24, aw=36)
            else:
                q = _pick(sel, s)
            if not len(q):
                continue
            xs.append(i)
            ys.append(q.iloc[0]["rel_p99"])
            cs_colors.append(colors[meth])
        ax.bar(xs, ys, color=cs_colors, edgecolor="k", linewidth=0.3)
        ax.set_xticks(range(len(order)), [s for s, _ in order], rotation=35)
        ax.set_yscale("log")
        ax.set_ylabel("P99 relative error")
        ax.set_title(label)
        ax.grid(axis="y", alpha=0.3)
    from matplotlib.patches import Patch
    handles = [Patch(color=c, label=m) for m, c in colors.items()]
    fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False)
    _save(fig, "fig8_inter_methods.png")


def main():
    core = load_metrics("core")
    fig_overall(core)
    fig_pw(core)
    fig_aw(core)
    fig_inter_methods(core)
    fig_ulp(core)
    fig_heatmaps(core)
    fig_distribution()
    fig_kcurves()
    fig_nmse()


if __name__ == "__main__":
    main()
