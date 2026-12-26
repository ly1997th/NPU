# -*- coding: utf-8 -*-
"""Move 11.2 to Appendix B and merge 11.3.1 into 11.3 intro."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
p11 = root / "chapters" / "11_输出量化_MXFP8.md"
pb = root / "chapters" / "附录B_输出量化明细.md"

t = p11.read_bytes().decode("utf-8").replace("\r\n", "\n")
sec = t[t.index("## 11.2 "):t.index("## 11.3 ")]
t = t.replace(sec, "", 1)

t = t.replace("## 11.3 量化前后的方案差距",
              "## 11.2 量化前后的方案差距\n\n八方案的输出往返精度完整分析见附录 B-5。", 1)
t = t.replace("### 11.3.1 量化前：FP32 输出的方案差距\n\n", "", 1)
t = t.replace("### 11.3.2 ", "### 11.2.1 ", 1)
t = t.replace("### 11.3.3 ", "### 11.2.2 ", 1)
t = t.replace("### 11.3.4 ", "### 11.2.3 ", 1)
t = t.replace("## 11.4 ", "## 11.3 ", 1)
t = t.replace("## 11.5 ", "## 11.4 ", 1)
t = t.replace("## 11.6 ", "## 11.5 ", 1)
p11.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))

b = pb.read_bytes().decode("utf-8").replace("\r\n", "\n")
body = sec.replace("## 11.2 八方案的输出往返精度",
                   "## B-5 八方案的输出往返精度（分数据组）", 1)
anchor = "---\n\n[返回总目录](../数值计算实验报告.md)"
assert anchor in b
b = b.replace(anchor, body.strip() + "\n\n" + anchor, 1)
pb.write_bytes(b.replace("\n", "\r\n").encode("utf-8"))

print("Ch11:", [l for l in t.splitlines() if l.startswith("## 11.") or l.startswith("### 11.")])
print("AppB:", [l for l in b.splitlines() if l.startswith("## B-")])
