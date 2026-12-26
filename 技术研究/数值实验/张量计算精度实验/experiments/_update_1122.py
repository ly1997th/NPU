# -*- coding: utf-8 -*-
"""11.2.2: use figure, move table 11-3 to Appendix B; delete 11.2.3."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
p11 = root / "chapters" / "11_输出量化_MXFP8.md"
pb = root / "chapters" / "附录B_输出量化明细.md"

t = p11.read_bytes().decode("utf-8").replace("\r\n", "\n")
i = t.index("**表 11-3")
j = t.index("合成数据的比值为", i)
table = t[i:j].strip()
t = t[:i] + t[j:]

bold = "**核心结论：输出量化误差比累加误差高 4–6 个数量级，是结果存储环节的主导误差。**"
k = t.index(bold) + len(bold)
fig = ("\n\n![图 11-4](../figures/fig11_ratio.png)\n\n"
       "<p align=\"center\"><em>图 11-4 输出 MX FP8 量化误差与累加误差的 P99 比值（deep）："
       "左合成、右真实；纵轴为对数；八个方案的比值在 $3.78\\times10^{4}$–$1.04\\times10^{6}$（合成）"
       "与 $2.72\\times10^{5}$–$1.01\\times10^{6}$（真实）。</em></p>\n\n"
       "> 表 11-3 的完整数值见**附录 B-6**。")
t = t[:k] + fig + t[k:]

# delete 11.2.3
a = t.index("### 11.2.3 ")
b = t.index("## 11.3 ", a)
t = t[:a] + t[b:]
p11.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))

btext = pb.read_bytes().decode("utf-8").replace("\r\n", "\n")
anchor = "---\n\n[返回总目录](../数值计算实验报告.md)"
block = "## B-6 量化前后的 P99 与比值（分数据组）\n\n" + table + "\n\n"
assert anchor in btext
btext = btext.replace(anchor, block + anchor, 1)
pb.write_bytes(btext.replace("\n", "\r\n").encode("utf-8"))

print("Ch11 heads", [l for l in t.splitlines() if l.startswith("### 11.2")])
print("AppB heads", [l for l in btext.splitlines() if l.startswith("## B-")])
