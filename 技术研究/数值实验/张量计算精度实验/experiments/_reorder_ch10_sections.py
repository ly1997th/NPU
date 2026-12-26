# -*- coding: utf-8 -*-
"""Put goal + bold conclusion + figure before detailed text in 10.1-10.6."""
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "chapters" / "10_结果_3.6-3.9.md"
t = p.read_bytes().decode("utf-8").replace("\r\n", "\n")

GOALS = {
    "## 10.1 块间累加方式：fpacc vs TCacc":
        "本小节比较 `fpacc` 与 `TCacc` 两种块间累加方式，回答省去浮点编码后精度代价有多大。",
    "## 10.2 块内舍入在有限精度累加下的影响":
        "本小节固定块间方式，比较块内 RNE 与截断在有限精度累加下的差异。",
    "## 10.3 累加器位宽 AW（3.6–3.9）":
        "本小节扫描 `aw`，判断 3.6–3.9 的块间累加器何时饱和，以及 `aw` 对 3.8/3.9 是否仍是有效旋钮。",
    "## 10.4 累加顺序、特殊值与数据分布":
        "本小节检查块序、特殊值与数据分布是否改变 3.8/3.9 的误差结论。",
    "## 10.6 误差来源与理论界验证":
        "本小节用 NMSE 分解判断误差主要来自输入量化还是块间累加。",
}

FIG = ["![图 10-11]", "![图 10-12]", "![图 10-13]",
       "![图 10-16]", "![图 10-18]"]

for marker in FIG:
    i = t.index(marker)
    j = t.index("</em></p>", i) + len("</em></p>")
    # Include the source note that immediately follows 图 10-11.
    tail = t[j:]
    if marker == "![图 10-11]":
        note_start = tail.find("\n\n图 10-11 使用")
        if note_start >= 0:
            note_end = tail.find("\n", note_start + 2)
            j = j + note_end
    sec = t.rfind("## 10.", 0, i)
    bold = t.index("**核心结论：", sec)
    bold_end = t.index("\n", bold)
    block = t[i:j]
    t = t.replace(block, "", 1)
    t = t[:bold_end] + "\n\n" + block + t[bold_end:]

for heading, goal in GOALS.items():
    old = heading + "\n\n"
    assert old in t, heading
    t = t.replace(old, heading + "\n\n" + goal + "\n\n", 1)

p.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))
print("ok")
