"""K-scan figures for the 17-point, 2048-case design."""
from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw" / "kscan2"
FIG = ROOT / "figures"
SCHEMES = ["3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9"]
COLORS = dict(zip(SCHEMES, plt.cm.tab10.colors))
STYLE = {"3.2": "-", "3.3": "-", "3.4": "--", "3.5": "-",
         "3.6": "-", "3.7": "--", "3.8": ":", "3.9": "-."}


def load():
    groups = {}
    for p in sorted(RAW.glob("kscan2_*")):
        m = re.match(r"kscan2_(D\d)_(E4M3|E5M2)_K(\d+)$", p.name)
        if not m:
            continue
        data, fmt, k = m.group(1), m.group(2), int(m.group(3))
        for row in json.loads((p / "metrics.json").read_text(encoding="utf-8")):
            groups.setdefault((data, fmt, row["cid"]), []).append((k, row))
    return groups


def curve(ax, groups, data, fmt, key, label):
    for s in SCHEMES:
        cid = {"3.2": "3.2", "3.3": "3.3_pw24", "3.4": "3.4_pw24",
               "3.5": "3.5_aw36", "3.6": "3.6_pw24_aw36",
               "3.7": "3.7_pw24_aw36", "3.8": "3.8_pw24_aw36",
               "3.9": "3.9_pw24_aw36"}[s]
        pts = sorted((k, r[key]) for k, r in groups.get((data, fmt, cid), []))
        if not pts:
            continue
        ax.plot([p[0] for p in pts], [p[1] for p in pts], label=s,
                color=COLORS[s], ls=STYLE[s], lw=1.4, ms=2.5, marker="o")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("K")
    ax.set_ylabel(label)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, ncol=2)


def main():
    groups = load()
    fig, axs = plt.subplots(2, 2, figsize=(11.5, 6.8))
    curve(axs[0, 0], groups, "D4", "E4M3", "rel_p99", "P99 relative error")
    axs[0, 0].set_yscale("log")
    axs[0, 0].set_title("D4/E4M3: P99 vs K", fontsize=10)
    curve(axs[0, 1], groups, "D4", "E4M3", "l2_relative", "Relative L2")
    axs[0, 1].set_yscale("log")
    axs[0, 1].set_title("D4/E4M3: L2 vs K", fontsize=10)
    curve(axs[1, 0], groups, "D1", "E4M3", "rel_p99", "P99 relative error")
    axs[1, 0].set_yscale("log")
    axs[1, 0].set_title("D1/E4M3: P99 vs K", fontsize=10)
    curve(axs[1, 1], groups, "D1", "E4M3", "l2_relative", "Relative L2")
    axs[1, 1].set_yscale("log")
    axs[1, 1].set_title("D1/E4M3: L2 vs K", fontsize=10)
    fig.tight_layout()
    out = FIG / "fig8_k_scan2.png"
    fig.savefig(out, dpi=170)
    plt.close(fig)
    print("saved", out)


if __name__ == "__main__":
    main()
