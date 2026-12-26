"""Aggregate the expanded real-slice batches.

Stages: targets (attn_in/q_lora/MLP), attn_out, core_e5m2, expert_weights.
Outputs results/processed/target_expansion.json and .csv.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
PROC = ROOT / "results" / "processed"

STAGES = ["targets", "attn_out", "core_e5m2", "expert_weights"]
REPS = ["3.2", "3.3_pw24", "3.4_pw24", "3.5_aw36",
        "3.6_pw24_aw36", "3.7_pw24_aw36", "3.8_pw24_aw36", "3.9_pw24_aw36"]

CS_RE = re.compile(
    r"^(?P<stage>.+?)_(?P<data>DS\d+(?:_[qmo])?|GLM\d+(?:_[qmo])?|GLMEXP\d+_\d+)"
    r"_(?P<fmt>E[45]M[23])_K(?P<k>\d+)$")

TARGET = {None: "attn_in", "q": "q_lora", "m": "mlp", "o": "attn_out"}


def parse_data(data):
    m = re.match(r"DS(\d+)(?:_([qmo]))?$", data)
    if m:
        return "ds", int(m.group(1)), TARGET[m.group(2)]
    m = re.match(r"GLM(\d+)(?:_([qmo]))?$", data)
    if m:
        return "glm", int(m.group(1)), TARGET[m.group(2)]
    m = re.match(r"GLMEXP(\d+)_(\d+)$", data)
    if m:
        return "glm", int(m.group(1)), f"expert{m.group(2)}"
    raise ValueError(data)


def pick(rows, scheme):
    out = [r for r in rows if r["cid"] == scheme]
    if not out:
        out = [r for r in rows if r["scheme"] == scheme
               and r.get("pw") == 24 and r.get("aw") == 36]
    return out[0] if out else None


def load():
    recs = []
    for stage in STAGES:
        for p in (RAW / stage).glob("*/metrics.json"):
            m = CS_RE.match(p.parent.name)
            if not m:
                continue
            model, layer, target = parse_data(m.group("data"))
            rows = json.loads(p.read_text(encoding="utf-8"))
            for cfg in REPS:
                r = pick(rows, cfg)
                if r is None:
                    continue
                recs.append(dict(
                    stage=stage, case_set=p.parent.name, model=model,
                    layer=layer, target=target, fmt=m.group("fmt"),
                    k=int(m.group("k")), cid=r["cid"], scheme=r["scheme"],
                    rel_p50=r["rel_p50"], rel_p99=r["rel_p99"],
                    rel_p999=r["rel_p999"], rel_max=r["rel_max"],
                    abs_max=r["abs_max"], l2=r["l2_relative"],
                    snr_db=r["snr_db"], ulp_median=r["ulp_median"],
                    ulp_p99=r["ulp_p99"], ulp_max=r["ulp_max"],
                    signed_mean=r["signed_mean"],
                    fail=sum(r.get(f"fail_{x}", 0) for x in
                             ("nan", "inf", "overflow", "underflow", "sign_flip")),
                ))
    return pd.DataFrame(recs)


def main():
    df = load()
    df.to_csv(PROC / "target_expansion_metrics.csv", index=False,
              encoding="utf-8-sig")
    out = {}
    for (stage, model, layer, target, fmt), g in df.groupby(
            ["stage", "model", "layer", "target", "fmt"]):
        base = g[g.cid == "3.2"]
        b = float(base.rel_p99.iloc[0]) if len(base) else None
        sch = {}
        for _, r in g.iterrows():
            sch[r.cid] = dict(
                p99=float(r.rel_p99), l2=float(r.l2),
                ulp_p99=float(r.ulp_p99),
                p99_ratio=(float(r.rel_p99) / b) if b else None,
            )
        key = f"{stage}|{model}|{layer}|{target}|{fmt}"
        out[key] = dict(model=model, layer=layer, target=target, fmt=fmt,
                        k=int(g.k.iloc[0]), schemes=sch)
    (PROC / "target_expansion.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    print("rows", len(df), "slices", len(out))
    print("written", PROC / "target_expansion.json")


if __name__ == "__main__":
    main()
