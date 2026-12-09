# -*- coding: utf-8 -*-
"""Move L2 and ULP before/after figures into 11.2.1."""
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "chapters" / "11_输出量化_MXFP8.md"
t = p.read_bytes().decode("utf-8").replace("\r\n", "\n")

def take(marker):
    i = t.index(marker)
    j = t.index("</em></p>", i) + len("</em></p>")
    return t[i:j]

l2 = take("![图 11-2]")
ulp = take("![图 11-3]")
t = t.replace(l2, "", 1)
t = t.replace(ulp, "", 1)

anchor = "</em></p>"
i = t.index("![图 11-1]")
j = t.index(anchor, i) + len(anchor)
note = ("图 11-2 与图 11-3 分别给出同一组方案的 L2 与 ULP p99：量化后组内八方案同样落在同一水平"
        "（L2 合成 3.02e-2、真实 2.95e-2；ULP p99 合成 0.498、真实 0.497）。")
insert = "\n\n" + l2 + "\n\n" + ulp + "\n\n" + note
t = t[:j] + insert + t[j:]

p.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))
print("figures", [l for l in t.splitlines() if l.startswith("![图 11")])
