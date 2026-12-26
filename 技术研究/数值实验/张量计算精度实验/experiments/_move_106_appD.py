# -*- coding: utf-8 -*-
"""Move section 10.6 to Appendix D as D.4 and renumber."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
p10 = root / "chapters" / "10_结果_3.6-3.9.md"
pd = root / "chapters" / "附录D_第10章补充结果.md"

t = p10.read_bytes().decode("utf-8").replace("\r\n", "\n")
sec = t[t.index("## 10.6 "):t.index("## 10.7 ")]
t = t.replace(sec, "", 1)

t = t.replace("## 10.7 ", "## 10.6 ", 1)
t = t.replace("## 10.8 ", "## 10.7 ", 1)
p10.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))

d = pd.read_bytes().decode("utf-8").replace("\r\n", "\n")
old_intro = "本附录给出第 10 章的 PW×AW 参数选择、真实切片与统计有效性补充结果。"
new_intro = "本附录给出第 10 章的 PW×AW 参数选择、真实切片、误差来源/NMSE 与统计有效性补充结果。"
assert old_intro in d
d = d.replace(old_intro, new_intro, 1)

d4 = sec.replace("## 10.6 误差来源与理论界验证",
                 "## D.4 误差来源与理论界验证", 1)
d4 = d4.replace("本小节用 NMSE", "本节用 NMSE", 1)
anchor = "---\n\n[返回总目录](../数值计算实验报告.md)"
assert anchor in d
d = d.replace(anchor, d4.strip() + "\n\n" + anchor, 1)
pd.write_bytes(d.replace("\n", "\r\n").encode("utf-8"))

print("Ch10:", [l for l in t.splitlines() if l.startswith("## 10.")])
print("AppD:", [l for l in d.splitlines() if l.startswith("## D.") or l.startswith("### D.")])
