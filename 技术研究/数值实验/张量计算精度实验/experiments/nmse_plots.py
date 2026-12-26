"""NMSE decomposition across D4, DS20, and GLM40."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results" / "processed" / "nmse_ext.json"
OUT = ROOT / "figures" / "fig8_nmse.png"


def main():
    rows = json.loads(SRC.read_text(encoding="utf-8"))
    data = ["D4", "DS20", "GLM40"]
    q, acc_max, acc_min = [], [], []
    for d in data:
        qq = [r for r in rows if r["data"] == d and r["cid"] == "quant"][0]["nmse_quant"]
        aa = [r["nmse_acc"] for r in rows if r["data"] == d and r["cid"] != "quant"]
        q.append(qq)
        acc_max.append(max(aa))
        acc_min.append(min(aa))
    x = np.arange(len(data))
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    ax.bar(x - 0.18, q, width=0.36, label="input quantisation NMSE", color="#5b8dc9")
    ax.bar(x + 0.18, acc_max, width=0.36, label="max accumulation NMSE", color="#ff9f43")
    for i, d in enumerate(data):
        ratio = q[i] / acc_max[i]
        ax.text(i, q[i] * 1.8, f"{ratio:.1e}×", ha="center", fontsize=8)
    ax.set_xticks(x, [f"{d}/E4M3" for d in data])
    ax.set_ylabel("NMSE (log scale)")
    ax.set_yscale("log")
    ax.set_ylim(1e-17, 1e-1)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT, dpi=170)
    plt.close(fig)
    print("saved", OUT)


if __name__ == "__main__":
    main()
