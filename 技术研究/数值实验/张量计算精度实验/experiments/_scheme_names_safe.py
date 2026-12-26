# -*- coding: utf-8 -*-
"""Conservative replacement of scheme IDs in comparison prose."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [ROOT / "chapters" / "09_结果_3.2-3.5.md",
         ROOT / "chapters" / "10_结果_3.6-3.9.md"]
NAMES = {"3.2": "精确/定点", "3.3": "RNE/定点", "3.4": "截断/定点",
         "3.5": "精确/浮点", "3.6": "RNE/浮点", "3.7": "截断/浮点",
         "3.8": "RNE/补码", "3.9": "截断/补码"}
PAIRS = [("3.2/3.5", "精确/定点、精确/浮点"),
         ("3.3/3.4", "RNE/定点、截断/定点"),
         ("3.6/3.7", "RNE/浮点、截断/浮点"),
         ("3.8/3.9", "RNE/补码、截断/补码")]
CTX = [" 的", " 为", " 在", " 与", " 比", " 高", " 低", " 基线", " 略",
       " 和", " 是", " 对应", " 取", " 仅"]


def conv(seg):
    for old, new in PAIRS:
        seg = seg.replace(old, new)
    for sid, name in NAMES.items():
        for c in CTX:
            seg = seg.replace(sid + c, name + c)
    return seg


def conv_line(line):
    parts = line.split("`")
    for i in range(0, len(parts), 2):
        parts[i] = conv(parts[i])
    return "`".join(parts)


for path in FILES:
    text = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
    out, changed = [], []
    fenced = False
    for i, line in enumerate(text.split("\n"), 1):
        if line.strip().startswith("```"):
            fenced = not fenced
            out.append(line)
            continue
        skip = (fenced or line.startswith("|") or line.startswith("#") or
                line.startswith("![") or line.startswith(">") or
                line.startswith("**表") or line.startswith("**图"))
        new = line if skip else conv_line(line)
        if new != line:
            changed.append((i, line, new))
        out.append(new)
    print(path.name, "changed", len(changed))
    for i, old, new in changed[:25]:
        print(f"  {i}: {old[:80]}")
        print(f"     -> {new[:100]}")
    if "--apply" in sys.argv:
        path.write_bytes("\n".join(out).replace("\n", "\r\n").encode("utf-8"))
        print("  written")
