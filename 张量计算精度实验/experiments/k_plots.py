"""One K-scan figure per scheme (D4/E4M3)."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .plots import load_metrics

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"

CIDS = {
    "3.2": "3.2", "3.3": "3.3_pw24", "3.4": "3.4_pw24",
    "3.5": "3.5_aw36", "3.6": "3.6_pw24_aw36", "3.7": "3.7_pw24_aw36",
    "3.8": "3.8_pw24_aw36", "3.9": "3.9_pw24_aw36",
}


def main():
    rows = load_metrics("kscan")
    for scheme, cid in CIDS.items():
        pts = []
        for m in rows:
            if m.get("cid") != cid:
                continue
            cs = m["case_set"]
            if not cs.startswith("kscan_D4_E4M3_"):
                continue
            k = int(cs.rsplit("K", 1)[1])
            pts.append((k, m["rel_p99"], m["snr_db"]))
        if not pts:
            continue
        pts.sort()
        ks = [p[0] for p in pts]
        fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.2))
        ax[0].plot(ks, [p[1] for p in pts], marker="o", ms=2, lw=1.2, color="tab:blue")
        ax[0].set_xscale("log", base=2)
        ax[0].set_yscale("log")
        ax[0].set_xlabel("K")
        ax[0].set_ylabel("P99 relative error")
        ax[0].grid(alpha=0.3)
        ax[1].plot(ks, [p[2] for p in pts], marker="s", ms=2, lw=1.2, color="tab:orange")
        ax[1].set_xscale("log", base=2)
        ax[1].set_xlabel("K")
        ax[1].set_ylabel("SNR (dB)")
        ax[1].grid(alpha=0.3)
        fig.suptitle(f"Scheme {scheme} (D4 / E4M3)", fontsize=9)
        fig.tight_layout()
        name = "fig8_k_" + scheme.replace(".", "_") + ".png"
        fig.savefig(FIG / name, dpi=160)
        plt.close(fig)
        print("saved", name)


if __name__ == "__main__":
    main()
