"""Progress check: count case sets whose metrics.json already has the target n."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"

TARGET = {
    "core": 8192,
    "aw_ext": 8192,
    "deep": None,          # 65536 synthetic / 32768 real
    "dist": 8192,
    "cross_layer": 16384,
    "tail": 32768,
    "tail_e5m2": 32768,
    "kscan2": 8192,
    "kscan": 512,
}
TOTAL = {"core": 8, "aw_ext": 8, "deep": 8, "dist": 10, "cross_layer": 6,
         "tail": 3, "tail_e5m2": 3, "kscan2": 68, "kscan": 484}


def main():
    grand_done = grand_tot = 0
    for stage, tgt in TARGET.items():
        d = RAW / stage
        if not d.is_dir():
            print(f"{stage:<12} (missing)")
            continue
        done = 0
        tot = 0
        for cs in sorted(d.iterdir()):
            if not cs.is_dir():
                continue
            tot += 1
            mj = cs / "metrics.json"
            if not mj.exists():
                continue
            try:
                rows = json.loads(mj.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not rows:
                continue
            n = rows[0].get("n")
            if stage == "deep":
                ok = n in (65536, 32768)
            else:
                ok = n == tgt
            if ok:
                done += 1
        grand_done += done
        grand_tot += tot
        print(f"{stage:<12} {done:>4}/{tot:<4} "
              f"(计划 {TOTAL.get(stage, tot)})")
    print(f"{'合计':<12} {grand_done:>4}/{grand_tot:<4}")


if __name__ == "__main__":
    main()
