"""Detailed pw-scan figure: mechanism, RNE vs truncation, and real slices."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
FIG = ROOT / "figures"

COLORS = {"3.3": "#1f77b4", "3.4": "#ff7f0e", "3.6": "#2ca02c",
          "3.7": "#d62728", "3.2": "#111111"}


def load():
    rows = []
    for d in (RAW / "core", RAW / "aw_ext"):
        for p in sorted(d.glob("*/metrics.json")):
            cs = p.parent.name
            for m in json.loads(p.read_text(encoding="utf-8")):
                m["case_set"] = cs
                rows.append(m)
    return rows


def pick(rows, cs, scheme, aw=None):
    pts = []
    for m in rows:
        if m["case_set"] != cs or m["scheme"] != scheme:
            continue
        if aw is not None and m["aw"] != aw:
            continue
        if scheme in ("3.3", "3.4") and m["aw"] != 0:
            continue
        if scheme in ("3.6", "3.7") and m["aw"] != aw:
            continue
        pts.append((m["pw"], m["rel_p99"], m["ulp_p99"]))
    return sorted(pts)


def schematic(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    x0, y0, w, h = 0.7, 3.3, 8.6, 1.1
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor="#f2f2f2", edgecolor="#333"))
    ax.add_patch(Rectangle((x0, y0), w * 5 / 8, h, facecolor="#5b8dc9",
                           edgecolor="#333"))
    ax.text(x0 + w * 2.5 / 8, y0 + h / 2, "kept pw", ha="center", va="center",
            color="white", fontsize=10)
    ax.text(x0 + w * 6.5 / 8, y0 + h / 2, "discarded", ha="center", va="center",
            fontsize=10)
    ax.text(0.7, 5.95, "Block window: E4M3, wP=8, example pw=5",
            fontsize=10, fontweight="bold")
    ax.annotate("RNE: round to nearest; > 1/2 up,\nties to even; error in [-0.5, 0.5] ulp_w",
                xy=(x0 + w * 5 / 8, y0 + h), xytext=(0.9, 4.75),
                fontsize=8.5, ha="left", va="bottom",
                arrowprops=dict(arrowstyle="->", lw=1.2, color="#1f77b4"))
    ax.annotate("Truncation: drop bits; magnitude\nbiased low; error in [0, 1) ulp_w",
                xy=(x0 + w * 6.7 / 8, y0), xytext=(0.9, 2.55),
                fontsize=8.5, ha="left", va="top",
                arrowprops=dict(arrowstyle="->", lw=1.2, color="#ff7f0e"))
    ax.text(0.7, 0.2, "RNE needs a carry path; truncation is one-sided\n"
                      "and usually worse in P99/ULP.",
            fontsize=8.5, color="#333", va="bottom")


def panel(ax, rows, cs_list, schemes, key, title, logy=True):
    for cs, label, ls in cs_list:
        for s in schemes:
            aw = 36 if s in ("3.6", "3.7") else None
            pts = pick(rows, cs, s, aw=aw)
            if not pts:
                continue
            x = [p[0] for p in pts]
            y = [p[1] if key == "p99" else p[2] for p in pts]
            ax.plot(x, y, marker="o" if s == "3.3" else "s", ms=3.2, lw=1.5,
                    ls=ls, color=COLORS[s], alpha=0.9,
                    label=f"{label} {s}{' (aw36)' if aw else ''}")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("pw")
    ax.set_ylabel("P99 relative error" if key == "p99" else "ULP p99")
    if logy:
        ax.set_yscale("log")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=6.3, ncol=2, loc="upper right", framealpha=0.9)


def main():
    rows = load()
    fig = plt.figure(figsize=(15, 8.2))
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.05],
                          width_ratios=[1.35, 1, 1],
                          hspace=0.34, wspace=0.26)
    ax0 = fig.add_subplot(gs[0, 0])
    schematic(ax0)
    ax1 = fig.add_subplot(gs[0, 1])
    panel(ax1, rows, [("core_D4_E4M3_K4096", "D4/E4M3", "-")],
          ["3.3", "3.4"], "p99", "D4/E4M3: RNE vs truncation")
    ax2 = fig.add_subplot(gs[0, 2])
    panel(ax2, rows, [("core_D4_E4M3_K4096", "D4/E4M3", "-")],
          ["3.3", "3.4"], "ulp", "D4/E4M3: ULP p99")
    ax3 = fig.add_subplot(gs[1, 0])
    panel(ax3, rows, [("core_DS20_E4M3_K5120", "DS20", "-"),
                      ("core_GLM40_E4M3_K6144", "GLM40", "--")],
          ["3.3", "3.4"], "p99", "Real slices: P99")
    ax4 = fig.add_subplot(gs[1, 1])
    panel(ax4, rows, [("core_DS20_E4M3_K5120", "DS20", "-"),
                      ("core_GLM40_E4M3_K6144", "GLM40", "--")],
          ["3.3", "3.4"], "ulp", "Real slices: ULP p99")
    ax5 = fig.add_subplot(gs[1, 2])
    panel(ax5, rows, [("core_D4_E4M3_K4096", "D4/E4M3", "-"),
                      ("core_D4_E5M2_K4096", "D4/E5M2", "--")],
          ["3.6", "3.7"], "p99", "aw=36: fpacc")
    fig.tight_layout()
    out = FIG / "fig8_pw_scan_detail.png"
    fig.savefig(out, dpi=170)
    plt.close(fig)
    print("saved", out)


if __name__ == "__main__":
    main()
