"""Per-stage scale table: case_set count, configs, samples, K, case x config total.

Reads the realised metrics.json / configs.json on disk (not the plan), so the
numbers in the report are the ones actually produced.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"

STAGES = ["core", "aw_ext", "deep", "dist", "cross_layer", "tail", "tail_e5m2",
          "kscan2", "kscan"]


def main():
    grand = 0
    print(f"{'stage':<13}{'sets':>5}{'cfg':>5}{'n':>8}{'K range':>16}"
          f"{'case x cfg':>14}")
    for st in STAGES:
        p = RAW / st
        if not p.is_dir():
            continue
        sets = 0
        cfgs = set()
        ns = set()
        ks = set()
        total = 0
        for d in sorted(p.iterdir()):
            mj = d / "metrics.json"
            cj = d / "configs.json"
            if not (mj.exists() and cj.exists()):
                continue
            m = json.loads(mj.read_text(encoding="utf-8"))
            c = json.loads(cj.read_text(encoding="utf-8"))
            sets += 1
            cfgs.add(len(c))
            ns.add(m[0]["n"])
            ks.add(int(d.name.rsplit("_K", 1)[1]))
            total += len(c) * m[0]["n"]
        grand += total
        krange = f"{min(ks)}-{max(ks)}" if len(ks) > 1 else f"{min(ks)}"
        print(f"{st:<13}{sets:>5}{sorted(cfgs)[0]:>5}"
              f"{'/'.join(str(x) for x in sorted(ns)):>8}{krange:>16}{total:>14,}")
    print(f"\ngrand total case x config: {grand:,}")


if __name__ == "__main__":
    main()
