"""Summarise K-scan metrics: slopes and knee."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

from .analysis import load

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "processed" / "kscan_summary.json"


def parse_k(cs):
    m = re.search(r"_K(\d+)$", cs)
    return int(m.group(1)) if m else None


def main():
    df = load("kscan")
    if not len(df):
        print("no kscan rows")
        return
    df["K"] = df["case_set"].map(parse_k)
    groups = {}
    for cs in sorted(df.case_set.unique()):
        m = re.match(r"kscan_(D\d)_(E4M3|E5M2)_K(\d+)$", cs)
        if not m:
            continue
        groups.setdefault((m.group(1), m.group(2)), []).append(cs)
    summary = {}
    for (data, fmt), sets in groups.items():
        rows = df[df.case_set.isin(sets)]
        for cid, q in rows.groupby("cid"):
            q = q.sort_values("K")
            k = q.K.values.astype(float)
            y = q.rel_p99.values.astype(float)
            mask = np.isfinite(y) & (y > 0)
            if mask.sum() < 3:
                continue
            slope = float(np.polyfit(np.log(k[mask]), np.log(y[mask]), 1)[0])
            summary.setdefault(cid, {})[f"{data}_{fmt}"] = dict(
                n=int(mask.sum()), slope=slope,
                k_min=float(k.min()), k_max=float(k.max()),
                p99_min=float(np.nanmin(y)), p99_max=float(np.nanmax(y)))
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("written", OUT)


if __name__ == "__main__":
    main()
