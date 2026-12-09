"""Regenerate the numeric tables of Chapter 8 from the raw results.

Emits markdown fragments into ``results/processed/report_tables.md`` so the
report text can be updated from the actual numbers instead of by hand.

Run after all stages and analyses have finished:
  python -m experiments.report_tables
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
PROC = ROOT / "results" / "processed"
OUT = PROC / "report_tables.md"

SCHEMES = ["3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9"]
CORE_CS = ["core_D1_E4M3_K4096", "core_D1_E5M2_K4096",
           "core_D4_E4M3_K4096", "core_D4_E5M2_K4096",
           "core_DS20_E4M3_K5120", "core_DS20_E5M2_K5120",
           "core_GLM40_E4M3_K6144", "core_GLM40_E5M2_K6144"]


def rep_cid(scheme: str) -> str:
    if scheme == "3.2":
        return "3.2"
    if scheme in ("3.3", "3.4"):
        return f"{scheme}_pw24"
    if scheme == "3.5":
        return "3.5_aw36"
    return f"{scheme}_pw24_aw36"


def load_stage(stage: str) -> dict[str, dict[str, dict]]:
    """case_set -> cid -> metric row."""
    out = {}
    for p in sorted((RAW / stage).glob("*/metrics.json")):
        cs = p.parent.name
        rows = json.loads(p.read_text(encoding="utf-8"))
        out[cs] = {r["cid"]: r for r in rows}
    return out


def e(x, nd=3):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    return f"{x:.{nd}e}"


def f(x, nd=2):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    return f"{x:.{nd}f}"


def fail_total(r):
    return sum(int(r.get(k, 0)) for k in
               ("fail_nan", "fail_inf", "fail_overflow", "fail_underflow",
                "fail_sign_flip"))


def deep_cs_name(cs: str) -> str:
    return cs.replace("deep_", "core_")


def sec(title):
    return f"\n\n### {title}\n\n"


def main():
    lines: list[str] = []
    core = load_stage("core")
    awx = load_stage("aw_ext")
    deep = load_stage("deep")
    dist = load_stage("dist")
    cross = load_stage("cross_layer")
    kscan2 = load_stage("kscan2")

    # ---------------- 表 8-3 / 8-4 / 8-5 / 8-6 : from S1-D ----------------
    lines.append(sec("表 8-3 代表配置指标（取自 S1-D 深采样）"))
    lines.append("| 数据/格式 | 方案 | 配置 | P99 | P99.9 | 绝对 max | L2 | "
                 "SNR/dB | ULP p99 | 有符号均值 | 失效 |\n")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|\n")
    for cs in sorted(deep):
        label = cs.replace("deep_", "").replace("_K", " / K=")
        label = label.replace("_E4M3", " / E4M3").replace("_E5M2", " / E5M2")
        label = label.replace("_", " / ", 1)
        for s in SCHEMES:
            cid = rep_cid(s)
            r = deep[cs].get(cid)
            if r is None:
                continue
            lines.append(
                f"| {label} | {s} | {cid} | {e(r['rel_p99'])} | "
                f"{e(r['rel_p999'])} | {e(r['abs_max'])} | {e(r['l2_relative'])} | "
                f"{f(r['snr_db'], 1)} | {f(r['ulp_p99'])} | "
                f"{e(r['signed_mean'])} | {fail_total(r)} |\n")

    lines.append(sec("表 8-4 P99 矩阵（方案 × case_set，S1-D）"))
    hdr = [deep_cs_name(c).replace("core_", "") for c in sorted(deep)]
    lines.append("| 方案 | " + " | ".join(hdr) + " |\n")
    lines.append("|---" * (len(hdr) + 1) + "|\n")
    for s in SCHEMES:
        cells = []
        for cs in sorted(deep):
            r = deep[cs].get(rep_cid(s))
            cells.append(e(r["rel_p99"]) if r else "—")
        lines.append(f"| {s} | " + " | ".join(cells) + " |\n")

    lines.append(sec("表 8-5 ULP p99 矩阵（方案 × case_set，S1-D）"))
    lines.append("| 方案 | " + " | ".join(hdr) + " |\n")
    lines.append("|---" * (len(hdr) + 1) + "|\n")
    for s in SCHEMES:
        cells = []
        for cs in sorted(deep):
            r = deep[cs].get(rep_cid(s))
            cells.append(e(r["ulp_p99"]) if r else "—")
        lines.append(f"| {s} | " + " | ".join(cells) + " |\n")

    lines.append(sec("表 8-6 D4/E4M3 完整指标（S1-D）"))
    lines.append("| 方案 | 配置 | P50 | ULP median | ULP max | 正比例 | 负比例 | "
                 "NaN | Inf | 上溢 | 下溢 | 符号翻转 |\n")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n")
    d4 = deep.get("deep_D4_E4M3_K4096", {})
    for s in SCHEMES:
        cid = rep_cid(s)
        r = d4.get(cid)
        if r is None:
            continue
        lines.append(
            f"| {s} | {cid} | {e(r['rel_p50'])} | {f(r['ulp_median'], 3)} | "
            f"{f(r['ulp_max'], 3)} | {f(r['pos_ratio'], 3)} | "
            f"{f(r['neg_ratio'], 3)} | {r['fail_nan']} | {r['fail_inf']} | "
            f"{r['fail_overflow']} | {r['fail_underflow']} | "
            f"{r['fail_sign_flip']} |\n")

    # ---------------- 表 8-7 : pw scan on D4/E4M3 (S1) ----------------
    lines.append(sec("表 8-7 pw 扫描（D4/E4M3，3.6–3.9 固定 aw=36，S1）"))
    lines.append("| pw | 3.3 | 3.4 | 3.6 | 3.7 | 3.8 | 3.9 |\n")
    lines.append("|---|---|---|---|---|---|---|\n")
    cs = "core_D4_E4M3_K4096"
    for pw in range(20, 29):
        cells = []
        for s in ("3.3", "3.4"):
            cid = f"{s}_pw{pw}"
            r = core[cs].get(cid)
            cells.append(e(r["rel_p99"]) if r else "—")
        for s in ("3.6", "3.7", "3.8", "3.9"):
            cid = f"{s}_pw{pw}_aw36"
            r = core[cs].get(cid)
            cells.append(e(r["rel_p99"]) if r else "—")
        lines.append(f"| {pw} | " + " | ".join(cells) + " |\n")

    # ---------------- 表 8-8 : aw scan on D4/E4M3 ----------------
    lines.append(sec("表 8-8 aw 扫描（D4/E4M3，3.6–3.9 固定 pw=24）"))
    lines.append("| aw | 3.5 | 3.6 | 3.7 | 3.8 | 3.9 |\n|---|---|---|---|---|---|\n")
    merged = {}
    merged.update(core[cs])
    merged.update(awx.get(cs, {}))
    for aw in range(26, 45):
        cells = []
        r = merged.get(f"3.5_aw{aw}")
        cells.append(e(r["rel_p99"]) if r else "—")
        for s in ("3.6", "3.7", "3.8", "3.9"):
            r = merged.get(f"{s}_pw24_aw{aw}")
            cells.append(e(r["rel_p99"]) if r else "—")
        lines.append(f"| {aw} | " + " | ".join(cells) + " |\n")

    # ---------------- 8.7 大表 : aw scan on all core case_sets -----------
    lines.append(sec("8.7 aw 扫描大表（全部核心 case_set，pw=24）"))
    lines.append("| case_set | aw | 3.5 | 3.6 | 3.7 | 3.8 | 3.9 |\n")
    lines.append("|---|---:|---:|---:|---:|---:|---:|\n")
    for cs in CORE_CS:
        m = {}
        m.update(core.get(cs, {}))
        m.update(awx.get(cs, {}))
        for aw in (26, 27, 28, 29, 30, 33, 36, 40, 44):
            cells = []
            r = m.get(f"3.5_aw{aw}")
            cells.append(e(r["rel_p99"]) if r else "—")
            for s in ("3.6", "3.7", "3.8", "3.9"):
                r = m.get(f"{s}_pw24_aw{aw}")
                cells.append(e(r["rel_p99"]) if r else "—")
            lines.append(f"| {cs.replace('core_', '')} | {aw} | "
                         + " | ".join(cells) + " |\n")

    # ---------------- 8.8 最小 P99 表 ------------------------------------
    lines.append(sec("8.8 每个核心 case_set 中 3.6–3.9 的最小 P99 配置"))
    lines.append("| case_set | 方案 | 最优 pw | 最优 aw | P99 | ULP p99 |\n")
    lines.append("|---|---|---:|---:|---:|---:|\n")
    for cs in CORE_CS:
        m = {}
        m.update(core.get(cs, {}))
        m.update(awx.get(cs, {}))
        for s in ("3.6", "3.7", "3.8", "3.9"):
            cand = [r for cid, r in m.items() if r["scheme"] == s]
            if not cand:
                continue
            best = min(cand, key=lambda r: (r["rel_p99"], r["ulp_p99"], r["aw"]))
            lines.append(f"| {cs.replace('core_', '')} | {s} | {best['pw']} | "
                         f"{best['aw']} | {e(best['rel_p99'])} | "
                         f"{f(best['ulp_p99'], 3)} |\n")

    # ---------------- 表 8-9 : K scan ------------------------------------
    ksum = PROC / "kscan2_summary.json"
    if ksum.exists():
        ks = json.loads(ksum.read_text(encoding="utf-8"))
        lines.append(sec("表 8-9 K 扫描端点与斜率（D4/E4M3）"))
        lines.append("| 方案 | P99@1024 | P99@16384 | L2@1024 | L2@16384 | "
                     "P99 斜率 [95% CI] | L2 斜率 [95% CI] |\n")
        lines.append("|---|---:|---:|---:|---:|---:|---:|\n")
        grp = ks.get("D4_E4M3", {})
        for s in SCHEMES:
            cid = rep_cid(s)
            g = grp.get(cid)
            if not g:
                continue
            lo, hi = g["p99_slope"]["boot_lo"], g["p99_slope"]["boot_hi"]
            llo = g["l2_slope"]["lo"]
            lhi = g["l2_slope"]["hi"]
            # endpoint values from the raw metrics
            e1 = kscan2.get(f"kscan2_D4_E4M3_K1024", {}).get(cid)
            e2 = kscan2.get(f"kscan2_D4_E4M3_K16384", {}).get(cid)
            lines.append(
                f"| {s} | {e(e1['rel_p99']) if e1 else '—'} | "
                f"{e(e2['rel_p99']) if e2 else '—'} | "
                f"{e(e1['l2_relative']) if e1 else '—'} | "
                f"{e(e2['l2_relative']) if e2 else '—'} | "
                f"{g['p99_slope']['slope']:+.3f} [{lo:+.3f},{hi:+.3f}] | "
                f"{g['l2_slope']['slope']:+.3f} [{llo:+.3f},{lhi:+.3f}] |\n")

    # ---------------- 表 8-10 : D1–D5 ------------------------------------
    lines.append(sec("表 8-10 D1–D5 代表 P99（E4M3，S2）"))
    lines.append("| 方案 | D1 | D2 | D3 | D4 | D5 |\n|---|---|---|---|---|---|\n")
    for s in SCHEMES:
        cells = []
        for d in ("D1", "D2", "D3", "D4", "D5"):
            r = dist.get(f"dist_{d}_E4M3_K4096", {}).get(rep_cid(s))
            cells.append(e(r["rel_p99"]) if r else "—")
        lines.append(f"| {s} | " + " | ".join(cells) + " |\n")

    # ---------------- 表 8-11 : cross layer ------------------------------
    lines.append(sec("表 8-11 真实切片跨层（S2-L，E4M3）"))
    lines.append("| 模型/层 | 3.2 P99 | 3.3 P99（比值） | 3.4 P99（比值） | "
                 "3.5 P99 | 3.8 P99（比值） | 3.9 P99（比值） | L2 3.3/3.2 |\n")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|\n")
    for cs in sorted(cross):
        parts = cs.split("_")          # cross, layer, <model><layer>, <fmt>, K<n>
        layer = f"{parts[2]} / {parts[3]} / {parts[4].replace('K', 'K=')}"
        m = cross[cs]
        base = m.get("3.2")
        if not base:
            continue

        def cell(cid):
            r = m.get(cid)
            if not r:
                return "—"
            ratio = r["rel_p99"] / base["rel_p99"] if base["rel_p99"] else float("nan")
            return f"{e(r['rel_p99'])}（{ratio:.2f}）"

        r33 = m.get("3.3_pw24")
        l2r = (r33["l2_relative"] / base["l2_relative"]) if r33 and base["l2_relative"] else float("nan")
        lines.append(
            f"| {layer} | {e(base['rel_p99'])} | {cell('3.3_pw24')} | "
            f"{cell('3.4_pw24')} | {e(m['3.5_aw36']['rel_p99']) if '3.5_aw36' in m else '—'} | "
            f"{cell('3.8_pw24_aw36')} | {cell('3.9_pw24_aw36')} | {l2r:.2f} |\n")

    # ---------------- 表 8-12 : tail --------------------------------------
    lines.append(sec("表 8-12 尾部形状（S1-D）"))
    lines.append("| 数据/格式 | 配置 | P99 | P99.9 | max | ULP p99 |\n")
    lines.append("|---|---:|---:|---:|---:|---:|\n")
    for cs in sorted(deep):
        label = cs.replace("deep_", "").replace("_K", "/K")
        label = label.replace("_E4M3", "/E4M3").replace("_E5M2", "/E5M2")
        for cid in ("3.2", "3.3_pw24", "3.4_pw24",
                    "3.8_pw24_aw36", "3.9_pw24_aw36"):
            r = deep[cs].get(cid)
            if not r:
                continue
            lines.append(f"| {label} | {cid} | {e(r['rel_p99'])} | "
                         f"{e(r['rel_p999'])} | {e(r['rel_max'])} | "
                         f"{f(r['ulp_p99'])} |\n")

    # ---------------- 表 8-13 : NMSE --------------------------------------
    nm = PROC / "nmse_ext.json"
    if nm.exists():
        rows = json.loads(nm.read_text(encoding="utf-8"))
        lines.append(sec("表 8-13 NMSE 分解（S6）"))
        lines.append("| 数据 | 输入量化 NMSE | 累加 NMSE 范围 | 量化/累加比 | 数量级差 |\n")
        lines.append("|---|---:|---:|---:|---:|\n")
        by = {}
        for r in rows:
            by.setdefault(r["data"], []).append(r)
        for data, rs in by.items():
            q = [r for r in rs if r["cid"] == "quant"][0]["nmse_quant"]
            accs = [r["nmse_acc"] for r in rs if r["cid"] != "quant"]
            lo, hi = min(accs), max(accs)
            rlo, rhi = q / hi, q / lo
            lines.append(
                f"| {data} | {e(q)} | {e(lo)}–{e(hi)} | "
                f"{e(rlo, 2)}–{e(rhi, 2)} | "
                f"{np.log10(rlo):.1f}–{np.log10(rhi):.1f} |\n")
        lines.append("\n逐方案累加 NMSE：\n\n")
        lines.append("| 数据 | " + " | ".join(SCHEMES) + " |\n")
        lines.append("|---" * (len(SCHEMES) + 1) + "|\n")
        for data, rs in by.items():
            d = {r["cid"]: r for r in rs}
            cells = [e(d[rep_cid(s)]["nmse_acc"]) if rep_cid(s) in d else "—"
                     for s in SCHEMES]
            lines.append(f"| {data} | " + " | ".join(cells) + " |\n")

    # ---------------- 表 8-14 : paired tests ------------------------------
    da = PROC / "deep_analysis.json"
    if da.exists():
        dj = json.loads(da.read_text(encoding="utf-8"))
        lines.append(sec("表 8-14 主比较（D4/E4M3，S1-D）"))
        lines.append("| 比较 | ΔP99 [95% CI] | ΔP99.9 [95% CI] | median d | "
                     "A 更优比例 | sign p | Wilcoxon p |\n")
        lines.append("|---|---:|---:|---:|---:|---:|---:|\n")
        cs = "deep_D4_E4M3_K4096"
        for r in dj.get(cs, {}).get("primary", []):
            p99, p999 = r["p99_diff"], r["p999_diff"]
            lines.append(
                f"| {r['a']} vs {r['b']} | {p99['point']:+.3e} "
                f"[{p99['lo']:+.3e},{p99['hi']:+.3e}] | "
                f"{p999['point']:+.3e} [{p999['lo']:+.3e},{p999['hi']:+.3e}] | "
                f"{r['median_d']:.3g} | {r['frac_a_better']*100:.1f}% | "
                f"{r['sign_p']:.3e} | {r['wilcoxon_p']:.3e} |\n")

        lines.append(sec("8.13 其余 case_set 的 3.6 vs 3.8 主比较"))
        lines.append("| case_set | 3.6 P99 | 3.8 P99 | ΔP99 [95% CI] | "
                     "A 更优比例 | Wilcoxon p |\n")
        lines.append("|---|---:|---:|---:|---:|---:|\n")
        for cs in sorted(dj):
            for r in dj[cs].get("primary", []):
                if r["a"] != "3.6_pw24_aw36" or r["b"] != "3.8_pw24_aw36":
                    continue
                p99 = r["p99_diff"]
                lines.append(
                    f"| {cs.replace('deep_', '')} | {e(r['p99_a'])} | "
                    f"{e(r['p99_b'])} | {p99['point']:+.3e} "
                    f"[{p99['lo']:+.3e},{p99['hi']:+.3e}] | "
                    f"{r['frac_a_better']*100:.1f}% | {r['wilcoxon_p']:.3e} |\n")

        lines.append(sec("8.13 RNE vs 截断 与 aw=30 vs aw=44 的其余 case_set"))
        lines.append("| case_set | 比较 | ΔP99 [95% CI] | Wilcoxon p |\n")
        lines.append("|---|---|---:|---:|\n")
        for cs in sorted(dj):
            for r in dj[cs].get("primary", []) + dj[cs].get("extra", []):
                if r["a"] == "3.6_pw24_aw36" and r["b"] == "3.8_pw24_aw36":
                    continue
                p99 = r["p99_diff"]
                lines.append(
                    f"| {cs.replace('deep_', '')} | {r['a']} vs {r['b']} | "
                    f"{p99['point']:+.3e} [{p99['lo']:+.3e},{p99['hi']:+.3e}] | "
                    f"{r['wilcoxon_p']:.3e} |\n")

    # ---------------- 表 8-15 : order probe -------------------------------
    adv = PROC / "adversarial.json"
    if adv.exists():
        aj = json.loads(adv.read_text(encoding="utf-8"))
        rows = aj.get("order_probe", [])
        if rows:
            lines.append(sec("表 8-15 顺序探针"))
            lines.append("| cid | n | 位差 | P99 正序 | P99 换序 | L2 正序 | L2 换序 |\n")
            lines.append("|---|---:|---:|---:|---:|---:|---:|\n")
            for r in rows:
                lines.append(
                    f"| {r['cid']} | {r['n']} | {r['diff']} | "
                    f"{e(r['p99_asc'])} | {e(r['p99_perm'])} | "
                    f"{e(r['l2_asc'])} | {e(r['l2_perm'])} |\n")

    # ---------------- 样本数清单 ------------------------------------------
    lines.append(sec("各阶段实测样本数"))
    lines.append("| 阶段 | case_set | 配置/case_set | 样本数 | case×配置 |\n")
    lines.append("|---|---:|---:|---:|---:|\n")
    tot = 0
    for stage in ("core", "aw_ext", "deep", "dist", "cross_layer", "tail",
                  "tail_e5m2", "kscan2", "kscan"):
        d = load_stage(stage)
        if not d:
            continue
        ncs = len(d)
        ncfg = len(next(iter(d.values())))
        ns = sorted({next(iter(v.values()))["n"] for v in d.values()})
        cases = sum(len(v) * next(iter(v.values()))["n"] for v in d.values())
        tot += cases
        lines.append(f"| {stage} | {ncs} | {ncfg} | "
                     f"{'/'.join(str(x) for x in ns)} | {cases:,} |\n")
    lines.append(f"| 合计 | | | | {tot:,} |\n")

    OUT.write_text("".join(lines), encoding="utf-8")
    print("written", OUT)


if __name__ == "__main__":
    main()
