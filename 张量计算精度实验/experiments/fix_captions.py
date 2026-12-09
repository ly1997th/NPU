"""Replace the leftover table captions with appendix pointers."""
from pathlib import Path

REPORT = Path("数值计算实验报告.md")
lines = REPORT.read_text(encoding="utf-8").splitlines()

# caption needle -> (appendix id, caption, rows)
FIX = {
    "**表 3-1**": ("A.1", "第 3 章符号约定与公共定义", 28),
    "**表 4-3**": ("A.2", "第 4 章统一数据结构与函数分解", 15),
    "**表 4-8**": ("A.3", "第 4 章测试与验收项", 16),
    "**表 8-3**": ("A.4", "每方案 × 每数据的详细结果（8 个 core case_set，8192 样本）", 64),
    "**表 8-8**": ("A.5", "D4/E4M3 的 aw 扫描（pw=24，8192 样本）", 19),
    "**表 8-12**": ("A.8", "尾部形状：P99.9 与 P99.9/P99（deep 阶段）", 40),
}

n = 0
for i, ln in enumerate(lines):
    s = ln.strip()
    if s in FIX:
        aid, cap, rows = FIX[s]
        lines[i] = "> 完整表格见**附录 %s**（%s，%d 行数据）。" % (aid, cap, rows)
        # drop the blank lines that followed the removed caption
        j = i + 1
        while j < len(lines) and lines[j].strip() == "":
            j += 1
        # keep exactly one blank line after the pointer
        lines[i + 1:j] = [""]
        n += 1

REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("replaced", n, "captions; lines", len(lines))
