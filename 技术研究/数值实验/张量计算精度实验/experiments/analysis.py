"""Aggregate raw metrics into report tables."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
PROC = ROOT / "results" / "processed"
PROC.mkdir(parents=True, exist_ok=True)

SCHEMES = ["3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9"]


def load(stage):
    rows = []
    dirs = [RAW / stage]
    if stage == "core":
        dirs.append(RAW / "aw_ext")
    for d in dirs:
        for p in sorted(d.glob("*/metrics.json")):
            cs = p.parent.name
            for m in json.loads(p.read_text(encoding="utf-8")):
                m["case_set"] = cs
                rows.append(m)
    return pd.DataFrame(rows)


def representative(df, case_set):
    sel = df[df.case_set == case_set]
    picks = []
    for s in SCHEMES:
        q = sel[sel.scheme == s]
        if s == "3.2":
            q = q.head(1)
        elif s in ("3.3", "3.4"):
            q = q[q.pw == 24]
        elif s == "3.5":
            q = q[q.aw == 36]
        else:
            q = q[(q.pw == 24) & (q.aw == 36)]
        if len(q):
            picks.append(q.iloc[0])
    return pd.DataFrame(picks)


def best_per_scheme(df, case_set):
    sel = df[df.case_set == case_set]
    out = []
    for s in SCHEMES:
        q = sel[sel.scheme == s]
        if len(q):
            out.append(q.loc[q.rel_p99.idxmin()])
    return pd.DataFrame(out)


def main():
    core = load("core")
    core.to_csv(PROC / "core_metrics.csv", index=False)
    for cs in sorted(core.case_set.unique()):
        representative(core, cs).to_csv(PROC / f"overall_{cs}.csv", index=False)
        best_per_scheme(core, cs).to_csv(PROC / f"best_{cs}.csv", index=False)
    for stage in ("dist", "tail", "kscan", "deep", "kscan2", "cross_layer"):
        try:
            df = load(stage)
            df.to_csv(PROC / f"{stage}_metrics.csv", index=False)
        except Exception as e:
            print(stage, "skip", e)
    print("written", PROC)


if __name__ == "__main__":
    main()
