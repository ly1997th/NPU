# -*- coding: utf-8 -*-
"""Replace numeric scheme IDs with short names in prose of Chapters 9/10."""
import re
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

single = re.compile(r"(?<![\d._])3\.([2-9])(?![\d._eE%–\-])(?! ?(?:倍|个数量级|dB))")


def convert_prose(seg):
    for old, new in PAIRS:
        seg = seg.replace(old, new)
    return single.sub(lambda m: NAMES["3." + m.group(1)], seg)


def convert_line(line):
    parts = line.split("`")
    for i in range(0, len(parts), 2):
        parts[i] = convert_prose(parts[i])
    return "`".join(parts)


def main(apply=False):
    for path in FILES:
        text = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
        out = []
        changed = []
        fenced = False
        for i, line in enumerate(text.split("\n"), 1):
            if line.strip().startswith("```"):
                fenced = not fenced
                out.append(line)
                continue
            skip = (fenced or line.startswith("|") or line.startswith("#") or
                    line.startswith("![") or line.startswith(">") or
                    line.startswith("**表") or line.startswith("**图"))
            new = line if skip else convert_line(line)
            if new != line:
                changed.append((i, line, new))
            out.append(new)
        print(path.name, "changed lines", len(changed))
        for i, old, new in changed[:40]:
            print(f"  {i}: {old[:70]}  ->  {new[:90]}")
        if apply:
            path.write_bytes("\n".join(out).replace("\n", "\r\n").encode("utf-8"))
            print("  written")


if __name__ == "__main__":
    main("--apply" in sys.argv)
