"""Final consistency check: three-way row counts, stale terms, table column counts."""
import json
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results" / "raw"
REPORT = ROOT / "数值计算实验报告.md"

# ---------------------------------------------------------------- 1. three-way
print("=" * 72)
print("1. three-way row consistency (outputs.npz / configs.json / metrics.json)")
print("=" * 72)
bad = []
nsets = 0
for stage_dir in sorted(RAW.iterdir()):
    if not stage_dir.is_dir():
        continue
    if stage_dir.name.startswith("_"):
        continue
    for cs in sorted(stage_dir.iterdir()):
        if not cs.is_dir():
            continue
        mpath = cs / "metrics.json"
        cpath = cs / "configs.json"
        opath = cs / "outputs.npz"
        if not (mpath.exists() and cpath.exists()):
            continue
        nsets += 1
        ms = json.loads(mpath.read_text(encoding="utf-8"))
        cfgs = json.loads(cpath.read_text(encoding="utf-8"))
        nm, nc = len(ms), len(cfgs)
        no = None
        if opath.exists():
            with np.load(opath, mmap_mode="r") as z:
                no = len(z["rel_err"]) if "rel_err" in z.files else None
                if no is None:
                    no = len(z[z.files[0]])
        if no is None:
            bad.append((stage_dir.name, cs.name, nm, nc, "no outputs"))
        elif not (nm == nc == no):
            bad.append((stage_dir.name, cs.name, nm, nc, no))

print(f"case_sets checked: {nsets}")
if bad:
    print(f"!! MISMATCH x{len(bad)}")
    for b in bad[:40]:
        print("   ", b)
else:
    print("OK: all metrics/configs/outputs row counts agree")

# ---------------------------------------------------------------- 2. stale terms
print()
print("=" * 72)
print("2. stale-term scan in report")
print("=" * 72)
text = REPORT.read_text(encoding="utf-8")
lines = text.splitlines()
terms = ["entry_wide", "宽入口", "R-A", "R-B", "重跑", "修复", "修订", "迭代",
         "上一版", "旧版", "本次修改", "重新运行", "order512", "inputs.npz",
         "v1", "v2", "补丁"]
for t in terms:
    hits = [i + 1 for i, ln in enumerate(lines) if t in ln]
    print(f"  {t:12s} -> {len(hits):3d} {hits[:12]}")

# ---------------------------------------------------------------- 3. tables
print()
print("=" * 72)
print("3. markdown table column consistency")
print("=" * 72)


def ncol(line):
    return line.count("|") - 1


bad_tables = []
i = 0
ntab = 0
while i < len(lines):
    if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and \
            re.match(r"^\s*\|[\s:\-\|]+\|\s*$", lines[i + 1]):
        hdr = ncol(lines[i])
        ntab += 1
        j = i + 2
        start = i + 1
        while j < len(lines) and lines[j].lstrip().startswith("|"):
            if ncol(lines[j]) != hdr:
                bad_tables.append((j + 1, lines[j][:70], ncol(lines[j]), hdr))
            j += 1
        i = j
    else:
        i += 1

print(f"tables found: {ntab}")
if bad_tables:
    print(f"!! column mismatches: {len(bad_tables)}")
    for b in bad_tables[:40]:
        print("   line %d cols=%d expected=%d :: %s" % (b[0], b[2], b[3], b[1]))
else:
    print("OK: every table row matches its header column count")

print()
print("report lines:", len(lines))
