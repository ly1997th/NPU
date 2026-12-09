# -*- coding: utf-8 -*-
"""Figure 9-18: K x PW heatmaps for 3.3 (RNE) and 3.4 (trunc), D4/E4M3."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 9,
})

rows = json.loads((ROOT / "results" / "processed" / "kpw_D4E4M3.json").read_text(encoding="utf-8"))
ks = sorted({int(r["K"]) for r in rows})
pws = list(range(20, 29))
schemes = [("3.3", "3.3 RNE/定点"), ("3.4", "3.4 截断/定点")]

mats = {}
for s, _ in schemes:
    M = np.full((len(ks), len(pws)), np.nan)
    for r in rows:
        if str(r["scheme"]) == s and int(r["pw"]) in pws:
            M[ks.index(int(r["K"])), pws.index(int(r["pw"]))] = float(r["rel_p99"])
    mats[s] = M

vmin = min(np.nanmin(M) for M in mats.values())
vmax = max(np.nanmax(M) for M in mats.values())

fig, axes = plt.subplots(1, 2, figsize=(11.0, 5.4), sharey=True)
for ax, (s, label) in zip(axes, schemes):
    im = ax.imshow(mats[s], origin="lower", aspect="auto", cmap="viridis",
                   norm=LogNorm(vmin=vmin, vmax=vmax), interpolation="nearest")
    ax.set_xticks(range(len(pws)))
    ax.set_xticklabels([str(p) for p in pws])
    ax.set_yticks(range(len(ks)))
    ax.set_yticklabels([str(k) for k in ks], fontsize=6.5)
    ax.set_xlabel("pw")
    ax.set_title(label, fontsize=10.5)
axes[0].set_ylabel("K")
fig.subplots_adjust(left=0.09, right=0.85, top=0.82, bottom=0.12, wspace=0.20)
cax = fig.add_axes([0.875, 0.15, 0.018, 0.65])
cb = fig.colorbar(im, cax=cax)
cb.set_label("相对误差 P99（共享色标）")
fig.suptitle("D4/E4M3 的 K×PW 热力图：RNE/定点 与 截断/定点", fontsize=11.5, y=0.96)
fig.savefig(FIG / "fig9_kpw_heatmap.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print("saved fig9_kpw_heatmap.png")
