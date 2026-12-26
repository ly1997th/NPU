"""Cross-layer consistency for DS and GLM attention-input slices."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "results" / "processed"
OUT = PROC / "cross_layer.json"

LAYERS = [
    ("DS0", "ds", 0), ("DS10", "ds", 10), ("DS20", "ds", 20),
    ("DS30", "ds", 30), ("DS39", "ds", 39),
    ("GLM22", "glm", 22), ("GLM40", "glm", 40), ("GLM59", "glm", 59),
    ("GLM77", "glm", 77),
]
REPS = ["3.2", "3.3_pw24", "3.4_pw24", "3.5_aw36",
        "3.6_pw24_aw36", "3.7_pw24_aw36", "3.8_pw24_aw36", "3.9_pw24_aw36"]


def load_all():
    rows = []
    for p in (ROOT / "results" / "raw" / "cross_layer").glob("*/metrics.json"):
        cs = p.parent.name
        data = cs.split("_")[2]
        for m in json.loads(p.read_text(encoding="utf-8")):
            m["case_set"] = cs
            m["data"] = data
            rows.append(m)
    return pd.DataFrame(rows)


def pick(df, data, scheme):
    q = df[df.data == data]
    if scheme == "3.2":
        q = q[q.cid == "3.2"]
    elif scheme in ("3.3", "3.4"):
        q = q[(q.scheme == scheme) & (q.pw == 24)]
    elif scheme == "3.5":
        q = q[(q.scheme == scheme) & (q.aw == 36)]
    else:
        q = q[(q.scheme == scheme) & (q.pw == 24) & (q.aw == 36)]
    return q.iloc[0] if len(q) else None


def main():
    df = load_all()
    out = {}
    for data, model, layer in LAYERS:
        if data not in set(df.data):
            continue
        base = pick(df, data, "3.2")
        rows = {}
        for s in ("3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9"):
            r = pick(df, data, s)
            if r is None:
                continue
            rows[s] = dict(
                cid=r.cid, p99=float(r.rel_p99), p999=float(r.rel_p999),
                abs_max=float(r.abs_max), l2=float(r.l2_relative),
                ulp_p99=float(r.ulp_p99),
                p99_ratio=float(r.rel_p99 / base.rel_p99) if base.rel_p99 else None,
                l2_ratio=float(r.l2_relative / base.l2_relative) if base.l2_relative else None,
            )
        out[data] = dict(model=model, layer=layer, schemes=rows)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print(json.dumps({d: {s: v["p99"] for s, v in x["schemes"].items()}
                      for d, x in out.items()}, ensure_ascii=False, indent=2))
    print("written", OUT)


if __name__ == "__main__":
    main()
