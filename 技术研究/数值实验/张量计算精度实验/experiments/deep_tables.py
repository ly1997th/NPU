"""Markdown tables from the deep decision-config sample."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw" / "deep"
OUT = ROOT / "results" / "processed" / "deep_tables.md"
REPS = ["3.2", "3.3_pw24", "3.4_pw24", "3.5_aw36",
        "3.6_pw24_aw36", "3.7_pw24_aw36", "3.8_pw24_aw36", "3.9_pw24_aw36"]


def f(x, nd=3):
    if x is None:
        return "—"
    if x == 0:
        return "0"
    return f"{x:.{nd}e}"


def main():
    parts = []
    for cdir in sorted(RAW.glob("deep_*")):
        p = cdir / "metrics.json"
        if not p.exists():
            continue
        cs = cdir.name
        data = cs.split("_")[1]
        fmt = cs.split("_")[2]
        ms = {m["cid"]: m for m in json.loads(p.read_text(encoding="utf-8"))}
        parts.append(f"\n### {data}/{fmt}\n")
        parts.append("| 数据/格式 | 方案 | 配置 | P99 | P99.9 | 绝对 max | L2 | SNR/dB | ULP p99 | 有符号均值 | 失效 |")
        parts.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for s in ("3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9"):
            cid = {"3.2": "3.2", "3.3": "3.3_pw24", "3.4": "3.4_pw24",
                   "3.5": "3.5_aw36", "3.6": "3.6_pw24_aw36",
                   "3.7": "3.7_pw24_aw36", "3.8": "3.8_pw24_aw36",
                   "3.9": "3.9_pw24_aw36"}[s]
            m = ms.get(cid)
            if not m:
                continue
            fail = (m["fail_nan"] + m["fail_inf"] + m["fail_overflow"]
                    + m["fail_underflow"] + m["fail_sign_flip"])
            parts.append("| {} | {} | {} | {} | {} | {} | {} | {:.1f} | {:.2f} | {} | {} |".format(
                f"{data}/{fmt}", s, cid, f(m["rel_p99"]), f(m["rel_p999"]),
                f(m["abs_max"]), f(m["l2_relative"]), m["snr_db"],
                m["ulp_p99"], f(m["signed_mean"]), fail))
    OUT.write_text("\n".join(parts), encoding="utf-8")
    print("written", OUT)


if __name__ == "__main__":
    main()
