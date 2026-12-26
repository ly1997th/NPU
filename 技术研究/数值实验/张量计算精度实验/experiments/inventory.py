"""Inventory of results/raw case sets: stage, config count, N, K, bytes."""
from __future__ import annotations

import json
import collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
INPUTS = ROOT / "results" / "inputs"


def main():
    stages = collections.defaultdict(list)
    for st in sorted(RAW.iterdir()):
        if not st.is_dir():
            continue
        for cs in sorted(st.iterdir()):
            if not cs.is_dir():
                continue
            cj = cs / "configs.json"
            if not cj.exists():
                stages[st.name].append((cs.name, None, None, None))
                continue
            ncfg = len(json.loads(cj.read_text(encoding="utf-8")))
            info = INPUTS / cs.name / "cases.json"
            if info.exists():
                d = json.loads(info.read_text(encoding="utf-8"))
                n, k = d.get("N"), d.get("K")
            else:
                n = k = None
            stages[st.name].append((cs.name, ncfg, n, k))
    for st, rows in stages.items():
        ns = sorted({r[2] for r in rows if r[2]})
        ks = sorted({r[3] for r in rows if r[3]})
        nc = sorted({r[1] for r in rows if r[1]})
        tot = sum((r[1] or 0) * (r[2] or 0) for r in rows)
        print(f"{st:<14} cs={len(rows):>4}  ncfg={nc}  N={ns}  K={ks}  "
              f"case*cfg={tot:,}")
    print()
    missing = [r[0] for st in stages.values() for r in st if r[1] is None]
    print("no configs.json:", len(missing))
    for m in missing[:40]:
        print("   ", m)


if __name__ == "__main__":
    main()
