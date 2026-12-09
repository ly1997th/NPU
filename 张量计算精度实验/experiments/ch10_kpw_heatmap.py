# -*- coding: utf-8 -*-
"""Figure 10-21: K x PW heatmaps for 3.6-3.9, D4/E4M3, aw=30."""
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

rows = json.loads((ROOT / "results" / "processed" / "kpw_ch10_D4E4M3_aw30.json").read_text(encoding="utf-8"))
ks = sorted({int(r["K"]) for r in rows})
pws = sorted({int(r["pw"]) for r in rows})
schemes = [("3.6", "RNE/浮点（fpacc）"), ("3.7", "截断/浮点（fpacc）"),
           ("3.8", "RNE/补码（TCacc）"), ("3.9", "截断/补码（TCacc）")]

mats = {}
for s, _ in schemes:
    M = np.full((len(ks), len(pws)), np.nan)
    for r in rows:
        if str(r["scheme"]) == s:
            M[ks.index(int(r["K"])), pws.index(int(r["pw"]))] = float(r["rel_p99"])
    mats[s] = M

vmin = min(np.nanmin(M) for M in mats.values())
vmax = max(np.nanmax(M) for M in mats.values())

fig, axes = plt.subplots(2, 2, figsize=(12.0, 9.0), sharey=True)
for ax, (s, label) in zip(axes.ravel(), schemes):
    im = ax.imshow(mats[s], origin="lower", aspect="auto", cmap="viridis",
                   norm=LogNorm(vmin=vmin, vmax=vmax), interpolation="nearest")
    ax.set_xticks(range(len(pws)))
    ax.set_xticklabels([str(p) for p in pws])
    ax.set_yticks(range(len(ks)))
    ax.set_yticklabels([str(k) for k in ks], fontsize=7)
    ax.set_xlabel("pw（固定 aw=30）")
    ax.set_title(label, fontsize=10)

fig.subplots_adjust(left=0.08, right=0.88, top=0.88, bottom=0.09,
                    wspace=0.18, hspace=0.28)
cax = fig.add_axes([0.90, 0.15, 0.018, 0.66])
cb = fig.colorbar(im, cax=cax)
cb.set_label("相对误差 P99（共享色标）")
fig.suptitle("D4/E4M3 的 K×PW 热力图（aw=30，每格 2048 样本）：四种块间方案", y=0.96)
fig.savefig(FIG / "fig10_kpw_heatmap.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print("saved fig10_kpw_heatmap.png")
