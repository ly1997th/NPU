"""Cross-check report sample-count claims against disk, and figure freshness."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results" / "raw"
FIG = ROOT / "figures"
REPORT = ROOT / "数值计算实验报告.md"

print("=" * 72)
print("A. per-stage scale from disk")
print("=" * 72)
agg = {}
for stage_dir in sorted(RAW.iterdir()):
    if not stage_dir.is_dir() or stage_dir.name.startswith("_"):
        continue
    sets, cfgs, ns, kmin, kmax, prod = 0, 0, set(), 10**9, -1, 0
    for cs in sorted(stage_dir.iterdir()):
        mpath = cs / "metrics.json"
        if not mpath.exists():
            continue
        ms = json.loads(mpath.read_text(encoding="utf-8"))
        if not ms:
            continue
        sets += 1
        cfgs = max(cfgs, len(ms))
        n = ms[0]["n"]
        ns.add(n)
        k = int(cs.name.rsplit("K", 1)[1]) if "K" in cs.name else 0
        kmin, kmax = min(kmin, k), max(kmax, k)
        prod += n * len(ms)
    if sets:
        agg[stage_dir.name] = (sets, cfgs, sorted(ns), kmin, kmax, prod)
        print("%-12s sets=%4d cfg=%4d n=%-16s K=%d-%d case*cfg=%12d"
              % (stage_dir.name, sets, cfgs, "/".join(map(str, sorted(ns))),
                 kmin, kmax, prod))

tot_sets = sum(v[0] for v in agg.values())
tot_prod = sum(v[5] for v in agg.values())
print("-" * 72)
print("TOTAL case_sets=%d  case*config=%d" % (tot_sets, tot_prod))

print()
print("=" * 72)
print("B. figures referenced vs present")
print("=" * 72)
text = REPORT.read_text(encoding="utf-8")
refs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
missing = []
for r in refs:
    p = ROOT / r
    if not p.exists():
        missing.append(r)
print("figure refs in report:", len(refs), "unique:", len(set(refs)))
if missing:
    print("!! MISSING:", missing)
else:
    print("OK: all referenced figures exist")

print()
print("C. figure mtimes (newest 12)")
for p in sorted(FIG.glob("*"), key=lambda x: x.stat().st_mtime, reverse=True)[:12]:
    import datetime
    print("  %-40s %s" % (p.name,
          datetime.datetime.fromtimestamp(p.stat().st_mtime).isoformat(" ", "seconds")))

print()
print("D. report mtime")
import datetime
print("  ", datetime.datetime.fromtimestamp(REPORT.stat().st_mtime).isoformat(" ", "seconds"))
