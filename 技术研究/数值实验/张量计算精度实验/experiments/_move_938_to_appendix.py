# -*- coding: utf-8 -*-
from pathlib import Path

root = Path(__file__).resolve().parents[1]
p9 = root / "chapters" / "09_结果_3.2-3.5.md"
pc = root / "chapters" / "附录C_第9章补充结果.md"

t = p9.read_bytes().decode("utf-8").replace("\r\n", "\n")

s93 = t[t.index("## 9.3 "):t.index("## 9.4 ")]
s96 = t[t.index("## 9.6 "):t.index("## 9.7 ")]
s98 = t[t.index("## 9.8 "):t.index("## 9.9 ")]

for s in (s93, s96, s98):
    assert s in t
t = t.replace(s93, "", 1).replace(s96, "", 1).replace(s98, "", 1)

# Renumber the remaining sections.
pairs = [
    ("## 9.4 ", "## 9.3 "),
    ("## 9.5 ", "## 9.4 "),
    ("## 9.7 ", "## 9.5 "),
    ("## 9.9 ", "## 9.6 "),
    ("## 9.10 ", "## 9.7 "),
    ("## 9.11 ", "## 9.8 "),
]
for old, new in pairs:
    assert old in t, old
    t = t.replace(old, new, 1)

old_ref = "按 9.10 的配对区间"
assert old_ref in t
t = t.replace(old_ref, "按 9.7 的配对区间", 1)

old_intro = "3.6–3.9 的块间方法对比见第 10 章。"
assert old_intro in t
t = t.replace(old_intro, old_intro + "逐方案 × 逐数据、PW×AW 与真实切片的完整结果见附录 C。", 1)

p9.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))

b93 = s93.replace("## 9.3 3.2–3.5 逐方案 × 逐数据结果",
                  "## C.1 3.2–3.5 逐方案 × 逐数据结果", 1)
b96 = s96.replace("## 9.6 PW × AW 联合影响与参数选择（3.2–3.5）",
                  "## C.2 PW × AW 联合影响与参数选择（3.2–3.5）", 1)
b98 = (s98.replace("## 9.8 真实切片：跨层与目标维度（3.2–3.5）",
                   "## C.3 真实切片：跨层与目标维度（3.2–3.5）", 1)
          .replace("### 9.8.1 ", "### C.3.1 ", 1)
          .replace("### 9.8.2 ", "### C.3.2 ", 1))

app = ("# 附录 C 第 9 章补充结果\n\n"
       "本附录给出 3.2–3.5 的逐方案结果、PW×AW 参数选择与真实切片汇总。\n\n"
       + b93.strip() + "\n\n"
       + b96.strip() + "\n\n"
       + b98.strip() + "\n\n"
       "---\n\n[返回总目录](../数值计算实验报告.md)\n")
pc.write_bytes(app.replace("\n", "\r\n").encode("utf-8"))

print("Ch9 sections:", [l for l in t.splitlines() if l.startswith("## 9.")])
print("Appendix C sections:", [l for l in app.splitlines() if l.startswith("## C.") or l.startswith("### C.")])
