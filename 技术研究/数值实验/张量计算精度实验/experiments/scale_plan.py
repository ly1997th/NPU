"""Cost model for sample-count expansion.

Combines the measured per-(case, config) cost from bench_scale with the actual
stage inventory on disk, and prints the single-core cost of the current plan plus
several expansion options.

Run: python -m experiments.scale_plan
"""
from __future__ import annotations

import json
import glob
import os
import collections

# seconds per (case, config); measured by bench_scale on this machine (single
# core).  Cost is linear in K: ~0.53 ms per 1024 elements.
SEC_PER_1024 = 0.53e-3


def sec_per_case_config(K):
    return SEC_PER_1024 * K / 1024.0


def inventory():
    stages = collections.defaultdict(lambda: dict(cs=0, cases=0, sec=0.0,
                                                 nsamp=set(), ncfg=set()))
    for stage_dir in sorted(glob.glob("results/raw/*")):
        stage = os.path.basename(stage_dir)
        if stage == "_pilot":
            continue
        for csdir in glob.glob(stage_dir + "/*"):
            cj = os.path.join(csdir, "configs.json")
            ip = os.path.join("results/inputs", os.path.basename(csdir), "cases.json")
            if not (os.path.exists(cj) and os.path.exists(ip)):
                continue
            ncfg = len(json.load(open(cj, encoding="utf-8")))
            d = json.load(open(ip, encoding="utf-8"))
            n, K = d.get("N"), d.get("K")
            s = stages[stage]
            s["cs"] += 1
            s["cases"] += ncfg * n
            s["sec"] += ncfg * n * sec_per_case_config(K)
            s["nsamp"].add(n)
            s["ncfg"].add(ncfg)
    return stages


def main():
    st = inventory()
    tot_cases = sum(v["cases"] for v in st.values())
    tot_sec = sum(v["sec"] for v in st.values())
    print("=== 当前各阶段（磁盘实测） ===")
    print(f"{'stage':<12}{'case_set':>9}{'配置数':>8}{'样本数':>18}"
          f"{'case×配置':>14}{'单核小时':>10}")
    for s in sorted(st, key=lambda x: -st[x]["sec"]):
        v = st[s]
        ns = "/".join(str(x) for x in sorted(v["nsamp"]))
        nc = "/".join(str(x) for x in sorted(v["ncfg"]))
        print(f"{s:<12}{v['cs']:>9}{nc:>10}{ns:>16}"
              f"{v['cases']:>14,}{v['sec']/3600:>10.2f}")
    print(f"{'合计':<12}{'':>9}{'':>10}{'':>16}{tot_cases:>14,}"
          f"{tot_sec/3600:>10.2f}")
    print()
    for par in (8, 12, 16):
        print(f"  {par} 进程并行 → 约 {tot_sec/3600/par:.2f} 小时墙钟")
    print()

    print("=== 扩容选项（相对当前的单核小时增量） ===")
    opts = [
        ("A. S1 主网格 512→2048（4×）", {"core": 4, "aw_ext": 4}),
        ("B. S1-D 深采样 16384→65536（4×）", {"deep": 4}),
        ("C. S2 分布 512→4096（8×）", {"dist": 8}),
        ("D. S2-L 跨层 4096→16384（4×）", {"cross_layer": 4}),
        ("E. S3 尾部 4096→32768（8×）", {"tail": 8, "tail_e5m2": 8}),
        ("F. S4 K 扫描 2048→8192（4×）", {"kscan2": 4}),
        ("G. S6 NMSE 4096→16384（4×）", {"nmse_ext": 4}),
    ]
    for name, mult in opts:
        inc = sum(st[k]["sec"] * (m - 1) for k, m in mult.items() if k in st)
        new = tot_sec + inc
        print(f"{name:<34} +{inc/3600:>7.2f} h  → 合计 {new/3600:>7.2f} h 单核"
              f"  ({new/3600/12:.2f} h @12 进程)")
    print()
    allm = {}
    for _, m in opts:
        allm.update(m)
    inc = sum(st[k]["sec"] * (m - 1) for k, m in allm.items() if k in st)
    new = tot_sec + inc
    print(f"{'全部执行 A–G':<34} +{inc/3600:>7.2f} h  → 合计 {new/3600:>7.2f} h 单核"
          f"  ({new/3600/12:.2f} h @12 进程)")


if __name__ == "__main__":
    main()
