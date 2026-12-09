# -*- coding: utf-8 -*-
"""Wrap scheme short names in English square brackets in body text."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [ROOT / "chapters" / "09_结果_3.2-3.5.md",
         ROOT / "chapters" / "10_结果_3.6-3.9.md"]
NAMES = ["精确/定点", "RNE/定点", "截断/定点", "精确/浮点",
         "RNE/浮点", "截断/浮点", "RNE/补码", "截断/补码"]
PAT = re.compile("|".join(re.escape(n) for n in NAMES))


def wrap(seg):
    return PAT.sub(lambda m: m.group(0) if (m.start() > 0 and seg[m.start() - 1] == "["
                                            and m.end() < len(seg) and seg[m.end()] == "]")
                   else "[" + m.group(0) + "]", seg)


def process(line):
    parts = line.split("`")
    for i in range(0, len(parts), 2):
        parts[i] = wrap(parts[i])
    return "`".join(parts)


for path in FILES:
    t = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
    out, changed = [], 0
    fenced = False
    for line in t.split("\n"):
        if line.strip().startswith("```"):
            fenced = not fenced
            out.append(line)
            continue
        skip = (fenced or line.startswith("|") or line.startswith("#") or
                line.startswith("!["))
        new = line if skip else process(line)
        if new != line:
            changed += 1
        out.append(new)
    path.write_bytes("\n".join(out).replace("\n", "\r\n").encode("utf-8"))
    print(path.name, "changed lines", changed)
