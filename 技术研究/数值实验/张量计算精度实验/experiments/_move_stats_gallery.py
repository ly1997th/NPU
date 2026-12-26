# -*- coding: utf-8 -*-
from pathlib import Path

root = Path(__file__).resolve().parents[1]
p9 = root / "chapters" / "09_结果_3.2-3.5.md"
pc = root / "chapters" / "附录C_第9章补充结果.md"

t = p9.read_bytes().decode("utf-8").replace("\r\n", "\n")

# 1) Take the figure gallery and its reading guide out of 9.1.
fig_start = t.index("以下每类指标一张图")
fig_end = t.index("## 9.2 ", fig_start)
fig_block = t[fig_start:fig_end]
t = t.replace(fig_block, "", 1)

# 2) Take the statistics section out of the chapter.
stats_start = t.index("## 9.7 ")
stats_end = t.index("## 9.8 ", stats_start)
stats_block = t[stats_start:stats_end]
t = t.replace(stats_block, "", 1)

# 3) Build the new 9.7 gallery before the chapter summary.
new97 = ("## 9.7 逐指标结果图（3.2–3.5）\n\n"
         "本节汇总 3.2–3.5 的逐指标结果图。图 9-1～9-10 的配置为：3.2 无参数；"
         "3.3/3.4 取 `pw=24`；3.5 取 `aw=30`。\n\n"
         + fig_block.strip() + "\n\n")
assert "## 9.8 " in t
t = t.replace("## 9.8 ", new97 + "## 9.8 ", 1)

# 4) The chapter-level representative config no longer mentions the moved figures.
old_cfg = ("3.5 取 `aw=36`；图 9-1～9-10 单独取 3.5 的 `aw=30`。"
           "其余分析按各节标注的配置。")
assert old_cfg in t
t = t.replace(old_cfg, "3.5 取 `aw=36`。", 1)

# 5) 9.2 now points at the gallery by figure number.
old_ref = "9.1 图与表 9-2"
assert old_ref in t
t = t.replace(old_ref, "图 9-1～9-10 与表 9-2", 1)

# 6) The pairing-interval reference now points to Appendix C.4.
old_pair = "按 9.7 的配对区间"
assert old_pair in t
t = t.replace(old_pair, "按附录 C.4 的配对区间", 1)

# 7) Chapter intro pointer covers the statistics section too.
old_ptr = "逐方案 × 逐数据、PW×AW 与真实切片的完整结果见附录 C。"
assert old_ptr in t
t = t.replace(old_ptr, "逐方案 × 逐数据、PW×AW、真实切片与统计有效性的完整结果见附录 C。", 1)

p9.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))

# 8) Append C.4 to Appendix C.
pc_text = pc.read_bytes().decode("utf-8").replace("\r\n", "\n")
old_intro = "本附录给出 3.2–3.5 的逐方案结果、PW×AW 参数选择与真实切片汇总。"
assert old_intro in pc_text
pc_text = pc_text.replace(
    old_intro,
    "本附录给出 3.2–3.5 的逐方案结果、PW×AW 参数选择、真实切片与统计有效性汇总。",
    1)

c4 = stats_block.replace("## 9.7 统计有效性与外部威胁",
                         "## C.4 统计有效性与外部威胁", 1)
anchor = "---\n\n[返回总目录](../数值计算实验报告.md)"
assert anchor in pc_text
pc_text = pc_text.replace(anchor, c4.strip() + "\n\n" + anchor, 1)
pc.write_bytes(pc_text.replace("\n", "\r\n").encode("utf-8"))

print("Ch9 sections:", [l for l in t.splitlines() if l.startswith("## 9.")])
print("App C sections:", [l for l in pc_text.splitlines()
                          if l.startswith("## C.") or l.startswith("### C.")])
