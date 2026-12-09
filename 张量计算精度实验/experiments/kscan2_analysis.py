"""Slopes and intervals for the redesigned K scan (17 K values, 2048 cases)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw" / "kscan2"
OUT = ROOT / "results" / "processed" / "kscan2_summary.json"
B = 2000


def parse(cs):
    m = re.match(r"kscan2_(D\d)_(E4M3|E5M2)_K(\d+)$", cs)
    return m.group(1), m.group(2), int(m.group(3))


def fit(x, y):
    lr = stats.linregress(x, y)
    return dict(slope=float(lr.slope), intercept=float(lr.intercept),
                r=float(lr.rvalue), p=float(lr.pvalue),
                lo=float(lr.slope - 1.96 * lr.stderr),
                hi=float(lr.slope + 1.96 * lr.stderr))


def main():
    rng = np.random.default_rng(20261202)
    groups = {}
    for cdir in sorted(RAW.glob("kscan2_*")):
        data, fmt, k = parse(cdir.name)
        m = json.loads((cdir / "metrics.json").read_text(encoding="utf-8"))
        for row in m:
            groups.setdefault((data, fmt, row["cid"]), []).append((k, row))
    out = {}
    for (data, fmt, cid), rows in groups.items():
        rows.sort()
        k = np.array([r[0] for r in rows], dtype=float)
        lk = np.log(k)
        p99 = np.array([r[1]["rel_p99"] for r in rows], dtype=float)
        l2 = np.array([r[1]["l2_relative"] for r in rows], dtype=float)
        mp = np.isfinite(p99) & (p99 > 0)
        ml = np.isfinite(l2) & (l2 > 0)
        pfit = fit(lk[mp], np.log(p99[mp]))
        lfit = fit(lk[ml], np.log(l2[ml]))
        # residual bootstrap CI for the P99 slope
        pred = pfit["intercept"] + pfit["slope"] * lk[mp]
        resid = np.log(p99[mp]) - pred
        bs = []
        for _ in range(B):
            y = pred + rng.choice(resid, size=len(resid), replace=True)
            bs.append(np.polyfit(lk[mp], y, 1)[0])
        pfit["boot_lo"] = float(np.percentile(bs, 2.5))
        pfit["boot_hi"] = float(np.percentile(bs, 97.5))
        out.setdefault(f"{data}_{fmt}", {})[cid] = dict(
            k_min=int(k.min()), k_max=int(k.max()), n=len(k),
            p99_min=float(np.nanmin(p99)), p99_max=float(np.nanmax(p99)),
            p99_slope=pfit, l2_slope=lfit)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print("written", OUT)


if __name__ == "__main__":
    main()
