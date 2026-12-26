# -*- coding: utf-8 -*-
"""Reorganize chapter 10 following the chapter 9 pattern."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
p10 = root / "chapters" / "10_结果_3.6-3.9.md"
pd = root / "chapters" / "附录D_第10章补充结果.md"

t = p10.read_bytes().decode("utf-8").replace("\r\n", "\n")

sec101 = t[t.index("## 10.1 "):t.index("## 10.2 ")]
sec105 = t[t.index("## 10.5 "):t.index("## 10.6 ")]
sec107 = t[t.index("## 10.7 "):t.index("## 10.8 ")]
sec1010 = t[t.index("## 10.10 "):t.index("## 10.11 ")]

fig_block = sec101[sec101.index("![图 10-1]"):]
lines = fig_block.split("\n")
for i, l in enumerate(lines):
    if l.startswith('<p align="center"><em>图 10-'):
        lines[i] = (l[:-len("</em></p>")]
                    + "配置：3.2 无 pw/aw；3.6–3.9 均为 pw=24、aw=36。</em></p>")
fig_block = "\n".join(lines).strip()

for s in (sec101, sec105, sec107, sec1010):
    assert s in t
    t = t.replace(s, "", 1)

mapping = [
    ("## 10.2 ", "## 10.1 "),
    ("## 10.3 ", "## 10.2 "),
    ("## 10.4 ", "## 10.3 "),
    ("## 10.6 ", "## 10.4 "),
    ("## 10.8 ", "## 10.5 "),
    ("## 10.9 ", "## 10.6 "),
    ("## 10.11 ", "## 10.8 "),
]
for old, new in mapping:
    assert old in t, old
    t = t.replace(old, new, 1)

gallery = (
    "## 10.7 逐指标结果图（3.6–3.9）\n\n"
    "本小节把 3.6–3.9 的十项指标并列展示，检查块间方法与块内舍入的排序是否随指标口径变化。\n\n"
    "**核心结论：3.8/3.9 在 P99/ULP 尾部高于 3.6/3.7；L2/SNR 与有符号均值的方案差异更小；D4 是最坏数据，真实切片接近基线。**\n\n"
    "图 10-1～10-10 的配置为：3.2 无参数；3.6/3.7/3.8/3.9 均取 `pw=24`、`aw=36`。\n\n"
    + fig_block + "\n\n"
    "**图 10-1～10-10 的读法。** 每张图左半为合成数据（D1、D4 合并），右半为真实数据（DS20、GLM40 合并）；菱形为合并条件（数据集 × E4M3/E5M2）的中位数，带端帽竖线为最小–最大值。同一方案在所有图中使用同一颜色：3.2 青、3.3 蓝、3.4 橙、3.5 绿、3.6 红、3.7 紫、3.8 棕、3.9 粉。\n\n"
    "**逐 case 误差（图 10-1～10-4）。** P50/P99/rel max/abs max 描述单个 case 的误差分布。3.8/3.9 的 P99 在 8/8 个 case_set 上高于 3.6/3.7：合成端高约 1.5–4 倍，真实端高 3.65–7.74 倍；rel max/abs max 由离群样本与输出量级主导，需与 P99 成对阅读。\n\n"
    "**全局指标（图 10-5、10-6）。** L2/SNR 衡量整批输出的误差能量；3.8/3.9 的 L2 略高，但差距远小于 P99，真实端 L2 比为 1.00–1.01；SNR 与 L2 反向。\n\n"
    "**ULP 指标（图 10-7～10-9）。** ULP median/p99 显示 3.8/3.9 的误差网格更粗；ULP p99 在 D4 上达 33/38，真实端为 1–4；ULP max 由极小的参考值放大（截断/补码最高 29184），必须与 p99 分开读。\n\n"
    "**有符号均值（图 10-10）。** 有符号误差均值接近 0，正负比例约 0.5，无系统性偏置。\n\n"
)
assert "## 10.8 " in t
t = t.replace("## 10.8 ", gallery + "## 10.8 ", 1)

item = ("7. **3.6/3.7 与 3.3/3.4 等价，3.8/3.9 自成一组**：在 `pw=24, aw=36` 下 3.6/3.7 与 "
        "3.3/3.4 的聚合指标相同；3.8/3.9 的 P99/ULP p99 在 8/8 个 case_set 上更高；D4 与 D2 的 "
        "P99 相差约 28 倍（$1.67\\times10^{-6}$ 对 $5.78\\times10^{-8}$）。")
anchor = "\n\n---\n\n[返回总目录](../数值计算实验报告.md)"
assert anchor in t
t = t.replace(anchor, "\n" + item + anchor, 1)

p10.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))

d1 = sec105.replace("## 10.5 窗口位宽 PW 与 PW×AW 参数选择（3.6–3.9）",
                    "## D.1 窗口位宽 PW 与 PW×AW 参数选择（3.6–3.9）", 1)
d2 = (sec107.replace("## 10.7 真实切片：跨层与目标维度（3.6–3.9）",
                     "## D.2 真实切片：跨层与目标维度（3.6–3.9）", 1)
           .replace("### 10.7.1 ", "### D.2.1 ", 1)
           .replace("### 10.7.2 ", "### D.2.2 ", 1))
d3 = sec1010.replace("## 10.10 统计显著性与有效性（方法对比）",
                     "## D.3 统计显著性与有效性（方法对比）", 1)
app = ("# 附录 D 第 10 章补充结果\n\n"
       "本附录给出第 10 章的 PW×AW 参数选择、真实切片与统计有效性补充结果。\n\n"
       + d1.strip() + "\n\n" + d2.strip() + "\n\n" + d3.strip()
       + "\n\n---\n\n[返回总目录](../数值计算实验报告.md)\n")
pd.write_bytes(app.replace("\n", "\r\n").encode("utf-8"))

print("Ch10 sections:", [l for l in t.splitlines() if l.startswith("## 10.")])
print("App D sections:", [l for l in app.splitlines()
                          if l.startswith("## D.") or l.startswith("### D.")])
