"""Build the output-quantisation comparison tables for the report.

Joins the round-trip metrics (outquant.json) with the accumulation metrics
already on disk (metrics.json) so the report can state, per scheme, how the
output-quantisation error compares with the accumulation error of the very
same outputs.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
PROC = ROOT / "results" / "processed"
OUT = PROC / "outquant_tables.md"

DECISION = {
    "3.2": ("3.2", 0, 0), "3.3": ("3.3", 24, 0), "3.4": ("3.4", 24, 0),
    "3.5": ("3.5", 0, 36), "3.6": ("3.6", 24, 36), "3.7": ("3.7", 24, 36),
    "3.8": ("3.8", 24, 36), "3.9": ("3.9", 24, 36),
}
SCHEMES = list(DECISION)

rows = json.loads((PROC / "outquant.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- acc metrics
acc = {}
for stage in ("core", "deep"):
    for cs_dir in sorted((RAW / stage).iterdir()):
        if not cs_dir.is_dir():
            continue
        ms = json.loads((cs_dir / "metrics.json").read_text(encoding="utf-8"))
        for m in ms:
            acc[(stage, cs_dir.name, m["scheme"], m["pw"], m["aw"])] = m

L = []
L.append("### 输出量化往返精度（3.2–3.9，E4M3）")
L.append("")
L.append("| 方案 | 阶段 | n | 相对 P50 | 相对 P99 | 相对 P99.9 | 相对 max | "
         "L2 相对 | SNR/dB | E4M3 ULP P99 | 精确命中 | 零码 | 饱和码 | 饱和有损 |")
L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for s in SCHEMES:
    for stage in ("core", "deep"):
        rs = [r for r in rows if r["scheme"] == s and r["stage"] == stage
              and r["block"] == 32]
        if not rs:
            continue
        g = lambda k: np.array([x[k] for x in rs], dtype=float)
        L.append("| %s | %s | %d | %.3e | %.3e | %.3e | %.3e | %.3e | %.1f | %.2f | "
                 "%.2f%% | %.4f%% | %.4f%% | %.4f%% |" % (
                     s, stage, rs[0]["n"], np.median(g("rel_p50")),
                     np.median(g("rel_p99")), np.median(g("rel_p999")),
                     np.max(g("rel_max")), np.median(g("l2_relative")),
                     np.median(g("snr_db")), np.median(g("e4m3_ulp_p99")),
                     100 * np.mean(g("exact_frac")), 100 * np.mean(g("zero_code_frac")),
                     100 * np.mean(g("sat_code_frac")), 100 * np.mean(g("sat_loss_frac"))))
L.append("")

L.append("### 输出量化误差 vs 累加误差（同批输出，deep 阶段）")
L.append("")
L.append("| 方案 | 累加 P99 | 输出量化 P99 | 比值 | 累加 L2 | 输出量化 L2 | 比值 |")
L.append("|---|---:|---:|---:|---:|---:|---:|")
for s in SCHEMES:
    rs = [r for r in rows if r["scheme"] == s and r["stage"] == "deep"
          and r["block"] == 32]
    if not rs:
        continue
    a_p99, q_p99, a_l2, q_l2 = [], [], [], []
    for r in rs:
        key = ("deep", r["case_set"], DECISION[s][0], DECISION[s][1], DECISION[s][2])
        m = acc.get(key)
        if m is None:
            continue
        a_p99.append(m["rel_p99"])
        q_p99.append(r["rel_p99"])
        a_l2.append(m["l2_relative"])
        q_l2.append(r["l2_relative"])
    if not a_p99:
        continue
    ap, qp = float(np.median(a_p99)), float(np.median(q_p99))
    al, ql = float(np.median(a_l2)), float(np.median(q_l2))
    L.append("| %s | %.3e | %.3e | %.2e | %.3e | %.3e | %.2e |" % (
        s, ap, qp, qp / ap, al, ql, ql / al))
L.append("")

L.append("### 分块对比：block=32（MX 标准）vs block=1（每输出独立尺度）")
L.append("")
L.append("| 方案 | 阶段 | P99 (b=32) | P99 (b=1) | 比值 | 饱和有损 (b=32) | 饱和有损 (b=1) |")
L.append("|---|---|---:|---:|---:|---:|---:|")
for s in SCHEMES:
    for stage in ("core", "deep"):
        a = [r for r in rows if r["scheme"] == s and r["stage"] == stage
             and r["block"] == 32]
        b = [r for r in rows if r["scheme"] == s and r["stage"] == stage
             and r["block"] == 1]
        if not a or not b:
            continue
        pa = float(np.median([x["rel_p99"] for x in a]))
        pb = float(np.median([x["rel_p99"] for x in b]))
        sa = 100 * float(np.mean([x["sat_loss_frac"] for x in a]))
        sb = 100 * float(np.mean([x["sat_loss_frac"] for x in b]))
        L.append("| %s | %s | %.3e | %.3e | %.2f | %.4f%% | %.4f%% |" % (
            s, stage, pa, pb, pa / pb, sa, sb))
L.append("")

L.append("### 分 case_set 明细（deep，block=32）")
L.append("")
L.append("| case_set | 方案 | 相对 P50 | 相对 P99 | 相对 max | 绝对 max | L2 相对 | "
         "E4M3 ULP P99 | 零码 | 饱和有损 |")
L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
for r in rows:
    if r["stage"] != "deep" or r["block"] != 32:
        continue
    L.append("| %s | %s | %.3e | %.3e | %.3e | %.3e | %.3e | %.2f | %.4f%% | %.4f%% |" % (
        r["case_set"], r["scheme"], r["rel_p50"], r["rel_p99"], r["rel_max"],
        r["abs_max"], r["l2_relative"], r["e4m3_ulp_p99"],
        100 * r["zero_code_frac"], 100 * r["sat_loss_frac"]))
L.append("")

OUT.write_text("\n".join(L), encoding="utf-8")
print("written", OUT, "lines", len(L))
