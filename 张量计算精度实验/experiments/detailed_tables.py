"""Build detailed Markdown tables for the rewritten Chapter 8."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .analysis import load

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
OUT = ROOT / "results" / "processed" / "ch8_tables.md"
SCHEMES = ["3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9"]
CASE_ORDER = [
    "core_D1_E4M3_K4096", "core_D1_E5M2_K4096",
    "core_D4_E4M3_K4096", "core_D4_E5M2_K4096",
    "core_DS20_E4M3_K5120", "core_DS20_E5M2_K5120",
    "core_GLM40_E4M3_K6144", "core_GLM40_E5M2_K6144",
]


def fmt(x, nd=3):
    if pd.isna(x):
        return "—"
    if x == 0:
        return "0"
    return f"{x:.{nd}e}"


def rep_row(sel, s):
    q = sel[sel.scheme == s]
    if s == "3.2":
        q = q.head(1)
    elif s in ("3.3", "3.4"):
        q = q[q.pw == 24]
    elif s == "3.5":
        q = q[q.aw == 36]
    else:
        q = q[(q.pw == 24) & (q.aw == 36)]
    return q.iloc[0] if len(q) else None


def md_table(df, cols, headers):
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for _, r in df.iterrows():
        vals = []
        for c in cols:
            v = r[c]
            if c in ("pw", "aw", "K") and not pd.isna(v):
                vals.append(str(int(v)))
            else:
                vals.append(fmt(v) if isinstance(v, (float, np.floating)) else str(v))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def main():
    df = load("core")
    parts = []

    # 1. all representative rows
    rows = []
    for cs in CASE_ORDER:
        if cs not in set(df.case_set):
            continue
        sel = df[df.case_set == cs]
        data, fmt_name = re.match(r"core_(\w+?)_(E4M3|E5M2)_", cs).groups()
        for s in SCHEMES:
            r = rep_row(sel, s)
            if r is None:
                continue
            rows.append(dict(
                data=f"{data}/{fmt_name}", scheme=s, cid=r.cid,
                p99=r.rel_p99, p999=r.get("rel_p999", np.nan),
                absmax=r.abs_max, l2=r.l2_relative, snr=r.snr_db,
                ulp=r.ulp_p99, signed=r.signed_mean,
                fail=int(r.fail_nan + r.fail_inf + r.fail_overflow +
                         r.fail_underflow + r.fail_sign_flip)))
    allrep = pd.DataFrame(rows)
    parts.append("## 每方案 × 每数据/格式（代表配置）\n")
    parts.append(md_table(allrep,
        ["data", "scheme", "cid", "p99", "p999", "absmax", "l2", "snr", "ulp", "signed", "fail"],
        ["数据/格式", "方案", "配置", "P99", "P99.9", "绝对 max", "L2", "SNR/dB", "ULP p99", "有符号均值", "失效"]))

    # 2. P99 matrix
    mat = []
    for s in SCHEMES:
        row = dict(scheme=s)
        for cs in CASE_ORDER:
            if cs not in set(df.case_set):
                continue
            r = rep_row(df[df.case_set == cs], s)
            if r is not None:
                row[cs.replace("core_", "")] = r.rel_p99
        mat.append(row)
    parts.append("\n## P99 相对误差矩阵\n")
    cols = [c for c in mat[0] if c != "scheme"]
    parts.append(md_table(pd.DataFrame(mat), ["scheme"] + cols, ["方案"] + cols))

    # 3. ULP matrix
    mat = []
    for s in SCHEMES:
        row = dict(scheme=s)
        for cs in CASE_ORDER:
            if cs not in set(df.case_set):
                continue
            r = rep_row(df[df.case_set == cs], s)
            if r is not None:
                row[cs.replace("core_", "")] = r.ulp_p99
        mat.append(row)
    parts.append("\n## ULP p99 矩阵\n")
    parts.append(md_table(pd.DataFrame(mat), ["scheme"] + cols, ["方案"] + cols))

    # 4. pw table D4 E4M3
    sel = df[df.case_set == "core_D4_E4M3_K4096"]
    pw_rows = []
    for pw in range(20, 29):
        row = dict(pw=pw)
        for s in ("3.3", "3.4", "3.6", "3.7", "3.8", "3.9"):
            q = sel[(sel.scheme == s) & (sel.pw == pw)]
            if s in ("3.6", "3.7", "3.8", "3.9"):
                q = q[q.aw == 36]
            row[s] = q.rel_p99.iloc[0] if len(q) else np.nan
        pw_rows.append(row)
    parts.append("\n## pw 扫描（D4/E4M3；3.6–3.9 固定 aw=36）P99\n")
    parts.append(md_table(pd.DataFrame(pw_rows), ["pw"] + ["3.3", "3.4", "3.6", "3.7", "3.8", "3.9"],
                          ["pw", "3.3", "3.4", "3.6", "3.7", "3.8", "3.9"]))

    # 5. aw table D4 E4M3
    aw_rows = []
    for aw in range(26, 45):
        row = dict(aw=aw)
        for s in ("3.5", "3.6", "3.7", "3.8", "3.9"):
            q = sel[(sel.scheme == s) & (sel.aw == aw)]
            if s != "3.5":
                q = q[q.pw == 24]
            row[s] = q.rel_p99.iloc[0] if len(q) else np.nan
        aw_rows.append(row)
    parts.append("\n## aw 扫描（D4/E4M3；3.6–3.9 固定 pw=24）P99\n")
    parts.append(md_table(pd.DataFrame(aw_rows), ["aw"] + ["3.5", "3.6", "3.7", "3.8", "3.9"],
                          ["aw", "3.5", "3.6", "3.7", "3.8", "3.9"]))

    # 6. distribution table
    ddf = load("dist")
    drows = []
    for s in SCHEMES:
        row = dict(scheme=s)
        for data in ("D1", "D2", "D3", "D4", "D5"):
            cs = f"dist_{data}_E4M3_K4096"
            q = ddf[(ddf.case_set == cs)]
            r = rep_row(q, s) if len(q) else None
            if r is not None:
                row[data] = r.rel_p99
        drows.append(row)
    parts.append("\n## D1–D5 分布 P99（E4M3，代表配置）\n")
    parts.append(md_table(pd.DataFrame(drows), ["scheme", "D1", "D2", "D3", "D4", "D5"],
                          ["方案", "D1", "D2", "D3", "D4", "D5"]))

    OUT.write_text("\n".join(parts), encoding="utf-8")
    print("written", OUT)


if __name__ == "__main__":
    main()
