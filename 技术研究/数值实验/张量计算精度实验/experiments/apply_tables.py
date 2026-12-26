"""Replace the chapter-8 tables in the report with the regenerated ones.

Tables are matched by their markdown header line.  Several tables share a
header (the 8-4 / 8-5 matrices), and the report orders some tables differently
from report_tables.md, so occurrences are paired with targets per header in
document order rather than by a single forward cursor.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results" / "processed" / "report_tables.md"
REPORT = ROOT / "数值计算实验报告.md"
# Auxiliary sections that are not part of the report body.
SKIP_TITLES = ("各阶段实测样本数",)


def parse_sections(text: str):
    cur_title = None
    cur: list[str] = []
    blocks: list[list[str]] = []
    out = []
    for line in text.splitlines():
        if line.startswith("### "):
            if cur_title is not None:
                out.append((cur_title, blocks))
            cur_title, cur, blocks = line[4:].strip(), [], []
            continue
        if line.startswith("|"):
            cur.append(line)
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    if cur_title is not None:
        out.append((cur_title, blocks))
    return out


def main():
    targets: dict[str, list[tuple[str, list[str]]]] = {}
    for title, blocks in parse_sections(SRC.read_text(encoding="utf-8")):
        if any(s in title for s in SKIP_TITLES):
            continue
        for b in blocks:
            if len(b) >= 2:
                targets.setdefault(b[0], []).append((title, b))

    lines = REPORT.read_text(encoding="utf-8").splitlines()
    edits = []           # (start, end, new_lines, title)
    for header, group in targets.items():
        occ = [i for i, ln in enumerate(lines) if ln == header]
        if len(occ) != len(group):
            print(f"!! {header[:56]} -> {len(occ)} in report, "
                  f"{len(group)} generated")
            continue
        for idx, (title, block) in zip(occ, group):
            end = idx
            while end < len(lines) and lines[end].startswith("|"):
                end += 1
            edits.append((idx, end, block, title))

    for start, end, block, title in sorted(edits, reverse=True):
        lines[start:end] = block
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    for start, end, block, title in sorted(edits):
        print(f"{title:<52} {end - start:>4} -> {len(block):>4} rows")
    print(f"\nreplaced {len(edits)} tables")


if __name__ == "__main__":
    main()
