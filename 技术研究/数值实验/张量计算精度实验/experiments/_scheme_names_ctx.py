# -*- coding: utf-8 -*-
"""Replace scheme IDs in common comparison contexts with short names."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [ROOT / "chapters" / "09_结果_3.2-3.5.md",
         ROOT / "chapters" / "10_结果_3.6-3.9.md"]
NAMES = {"3.2": "精确/定点", "3.3": "RNE/定点", "3.4": "截断/定点",
         "3.5": "精确/浮点", "3.6": "RNE/浮点", "3.7": "截断/浮点",
         "3.8": "RNE/补码", "3.9": "截断/补码"}
CTX = [" 的", " 在", " 为", " 与", " 对", " 取", " 比", " 高", " 低",
       " 基线", " 略", " 和", " 是", " 输出", " 自己", " 无参数", "（"]

for path in FILES:
    t = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
    for sid, name in NAMES.items():
        for c in CTX:
            t = t.replace(sid + c, name + c)
    t = t.replace("3.6 vs 3.7", "RNE/浮点 vs 截断/浮点")
    t = t.replace("3.8 vs 3.9", "RNE/补码 vs 截断/补码")
    path.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))
    print(path.name, "remaining IDs", sum(t.count(x) for x in NAMES))
