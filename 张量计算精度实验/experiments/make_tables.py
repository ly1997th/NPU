"""Emit Markdown tables for Chapter 8 from processed metrics."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .analysis import load, representative

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "processed" / "tables.md"


def fmt(x, nd=3):
    if pd.isna(x):
        return "—"
    if x == 0:
        return "0"
    return f"{x:.{nd}e}"


def table(df, cols, headers):
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for _, r in df.iterrows():
        vals = []
        for c in cols:
            v = r[c]
            if isinstance(v, float):
                vals.append(fmt(v))
            else:
                vals.append(str(v))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def main():
    df = load("core")
    parts = []
    for cs in ["core_D1_E4M3_K4096", "core_D4_E4M3_K4096", "core_D4_E5M2_K4096",
               "core_DS20_E4M3_K5120", "core_GLM40_E4M3_K6144",
               "core_GLM40_E5M2_K6144"]:
        if cs not in set(df.case_set):
            continue
        rep = representative(df, cs)
        parts.append(f"\n### {cs}\n")
        parts.append(table(rep,
                           ["scheme", "cid", "rel_p99", "abs_max", "l2_relative",
                            "snr_db", "ulp_p99", "signed_mean"],
                           ["方案", "配置", "P99 相对", "绝对 max", "L2 相对",
                            "SNR/dB", "ULP p99", "有符号均值"]))
    OUT.write_text("\n".join(parts), encoding="utf-8")
    print("written", OUT)


if __name__ == "__main__":
    main()
