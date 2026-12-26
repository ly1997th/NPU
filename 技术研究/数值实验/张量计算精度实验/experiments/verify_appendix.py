"""Verify the report after the appendix migration."""
import re
from pathlib import Path

REPORT = Path("数值计算实验报告.md")
lines = REPORT.read_text(encoding="utf-8").splitlines()
SEP = re.compile(r"^\s*\|[\s:\-\|]+\|\s*$")

print("=" * 72)
print("1. table column consistency")
print("=" * 72)
bad, ntab, i = [], 0, 0
while i < len(lines):
    if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and SEP.match(lines[i + 1]):
        hdr = lines[i].count("|") - 1
        ntab += 1
        j = i + 2
        while j < len(lines) and lines[j].lstrip().startswith("|"):
            if lines[j].count("|") - 1 != hdr:
                bad.append((j + 1, lines[j][:60], lines[j].count("|") - 1, hdr))
            j += 1
        i = j
    else:
        i += 1
print("tables:", ntab, "mismatches:", len(bad))
for b in bad[:20]:
    print("   line %d cols=%d want=%d :: %s" % b)

print()
print("=" * 72)
print("2. dangling captions (caption whose next non-blank line is not a table)")
print("=" * 72)
n_dang = 0
for i, ln in enumerate(lines):
    s = ln.strip()
    if re.match(r"^\*\*表 \d+-\d+\*\*$", s):
        j = i + 1
        while j < len(lines) and lines[j].strip() == "":
            j += 1
        nxt = lines[j].lstrip() if j < len(lines) else ""
        if not nxt.startswith("|"):
            n_dang += 1
            print("   DANGLING caption line %d: %s" % (i + 1, s))
print("   dangling captions:", n_dang)

print()
print("=" * 72)
print("3. appendix pointers vs appendix sections")
print("=" * 72)
ptrs = re.findall(r"附录 (A\.\d+|B)", "\n".join(lines))
secs = [ln for ln in lines if re.match(r"^## (A\.\d+|B-\d+)", ln)]
sec_ids = set()
for s in secs:
    m = re.match(r"^## (A\.\d+|B-\d+)", s)
    sec_ids.add(m.group(1))
print("   pointers:", sorted(set(ptrs)))
print("   sections:", sorted(sec_ids))
missing = [p for p in set(ptrs) if p not in sec_ids]
print("   pointers without a section:", missing if missing else "none")

print()
print("=" * 72)
print("4. section numbering around chapter 8")
print("=" * 72)
for i, ln in enumerate(lines):
    if re.match(r"^## 8\.\d+", ln) or ln.startswith("# 附录") or ln.startswith("# 参考文献"):
        print("   %5d %s" % (i + 1, ln))

print()
print("=" * 72)
print("5. body table lines per chapter-8 section (appendix excluded)")
print("=" * 72)
app = next(i for i, ln in enumerate(lines) if ln.startswith("# 附录"))
cur, cnt = None, 0
for i, ln in enumerate(lines):
    if i >= app:
        break
    if re.match(r"^## 8\.\d+", ln):
        if cur:
            print("   %-46s table-lines=%d" % (cur, cnt))
        cur, cnt = ln[3:], 0
    elif ln.lstrip().startswith("|"):
        cnt += 1
if cur:
    print("   %-46s table-lines=%d" % (cur, cnt))

print()
print("total lines:", len(lines))
