"""Per-stage wall-clock spans from metrics.json mtimes.

Each case_set writes metrics.json exactly once when it is assembled, so the
mtime span inside a stage directory is the wall-clock time that stage took.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"

ROWS = []


def span(pdir: Path):
    ts = []
    n = None
    for m in pdir.glob("*/metrics.json"):
        ts.append(m.stat().st_mtime)
        if n is None:
            try:
                n = json.loads(m.read_text(encoding="utf-8"))[0]["n"]
            except Exception:
                pass
    if not ts:
        return None
    ts.sort()
    return len(ts), n, ts[-1] - ts[0], ts[0]


def main():
    for stage in sorted(p.name for p in RAW.iterdir() if p.is_dir()):
        r = span(RAW / stage)
        if r is None:
            continue
        cnt, n, sec, t0 = r
        ROWS.append((stage, cnt, n, sec))
        print(f"{stage:<14} case_sets={cnt:>4}  n={n!s:>6}  "
              f"wall={sec/60:8.1f} min  ({time.strftime('%m-%d %H:%M', time.localtime(t0))})")
    tot = sum(r[3] for r in ROWS)
    print(f"\nsum of stage spans: {tot/3600:.2f} h")


if __name__ == "__main__":
    main()
