"""Move the 9 large tables into an appendix, leaving cross-references in place.

A table is identified by the line index of its title/lead-in line.  The block
to move is the title line plus the contiguous markdown table that follows it.
The lead-in sentence (if any) stays in the body; only the table itself moves.
"""
from __future__ import annotations

import re
from pathlib import Path

REPORT = Path("数值计算实验报告.md")
lines = REPORT.read_text(encoding="utf-8").splitlines()

# (title-line needle, appendix id, appendix caption, keep-lead-in?)
TARGETS = [
    ("**表 3-1**", "A-1", "第 3 章符号约定与公共定义", False),
    ("**表 4-3**", "A-2", "第 4 章统一数据结构与函数分解", False),
    ("**表 4-8**", "A-3", "第 4 章测试与验收项", False),
    ("**表 8-3**", "A-4", "每方案 × 每数据的详细结果（8 个 core case_set，8192 样本）", False),
    ("**表 8-8**", "A-5", "D4/E4M3 的 aw 扫描（pw=24，8192 样本）", False),
    ("下表列出所有核心 case_set 在 `aw=26–44`", "A-6",
     "全部核心 case_set 的 aw 扫描（pw=24，代表档位）", True),
    ("下表给出每个核心 case_set 中 3.6–3.9 的最小", "A-7",
     "各核心 case_set 中 3.6–3.9 的最小 P99 配置", True),
    ("**表 8-12**", "A-8", "尾部形状：P99.9 与 P99.9/P99（deep 阶段）", False),
    ("另两个主比较在全部 8 个 case_set 上的结果", "A-9",
     "另两个主比较在全部 8 个 case_set 上的结果", True),
]

SEP = re.compile(r"^\s*\|[\s:\-\|]+\|\s*$")


def find_block(idx0: int, keep_lead: bool):
    """Return (start, end) line indices of the region to move."""
    i = idx0
    # skip the title line and any blank lines until the table header
    if not keep_lead:
        start = idx0
        i = idx0 + 1
    else:
        # lead-in sentence stays; the table starts at the next '|' header
        j = idx0 + 1
        while j < len(lines) and not lines[j].lstrip().startswith("|"):
            j += 1
        start = j
        i = j
    while i < len(lines) and not lines[i].lstrip().startswith("|"):
        i += 1
    if i >= len(lines) or not SEP.match(lines[i + 1] if i + 1 < len(lines) else ""):
        raise SystemExit("no table after line %d" % (idx0 + 1))
    end = i + 2
    while end < len(lines) and lines[end].lstrip().startswith("|"):
        end += 1
    if not keep_lead:
        start = i - 1 if lines[i - 1].strip().startswith("**表") else i
        # include the title line immediately above the header
        while start > 0 and lines[start - 1].strip() == "":
            start -= 1
        start = i
        while start - 1 >= 0 and lines[start - 1].strip() and \
                not lines[start - 1].lstrip().startswith("|"):
            start -= 1
    return start, end


moves = []
for needle, aid, caption, keep_lead in TARGETS:
    idx = next((i for i, ln in enumerate(lines) if ln.strip().startswith(needle)), None)
    if idx is None:
        raise SystemExit("not found: " + needle)
    s, e = find_block(idx, keep_lead)
    nrows = sum(1 for k in range(s, e) if lines[k].lstrip().startswith("|")) - 2
    moves.append((s, e, aid, caption, nrows, keep_lead))
    print("  %-4s lines %5d-%5d  rows=%-3d  %s" % (aid, s + 1, e, nrows, caption))

# ---------------------------------------------------------------- build appendix
appendix = ["", "# 附录 A 大表", "",
            "本附录收录正文中体量较大的表格。正文保留结论与关键数字，完整数据以本附录为准。",
            ""]
for s, e, aid, caption, nrows, keep_lead in moves:
    appendix.append("## A.%s %s" % (aid.split("-")[1], caption))
    appendix.append("")
    appendix.append("对应正文：%s" % {
        "A-1": "3.1.1", "A-2": "4.2", "A-3": "4.10", "A-4": "8.3", "A-5": "8.5",
        "A-6": "8.7", "A-7": "8.8", "A-8": "8.10.2", "A-9": "8.14",
    }[aid])
    appendix.append("")
    appendix.extend(lines[s:e])
    appendix.append("")

# ---------------------------------------------------------------- rewrite body
# replace each moved block with a one-line pointer, from the bottom up
for s, e, aid, caption, nrows, keep_lead in sorted(moves, key=lambda x: -x[0]):
    sec = {"A-1": "3.1.1", "A-2": "4.2", "A-3": "4.10", "A-4": "8.3", "A-5": "8.5",
           "A-6": "8.7", "A-7": "8.8", "A-8": "8.10.2", "A-9": "8.14"}[aid]
    ptr = ["> 完整表格见**附录 A.%s**（%s，%d 行数据）。" % (
        aid.split("-")[1], caption, nrows)]
    if not keep_lead:
        ptr = []
    lines[s:e] = ptr + ([""] if not keep_lead else [])

# ---------------------------------------------------------------- insert appendix
# place it right before the references heading
ref = next(i for i, ln in enumerate(lines) if ln.startswith("# 参考文献"))
lines[ref:ref] = appendix

REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print()
print("written", REPORT, "lines", len(lines))
