"""List case-set directory names per stage, and the kscan K values."""
from __future__ import annotations

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"


def main():
    for st in sorted(RAW.iterdir()):
        if not st.is_dir() or st.name == "_pilot":
            continue
        names = sorted(p.name for p in st.iterdir() if p.is_dir())
        if len(names) > 20:
            print(f"--- {st.name}  ({len(names)})")
            print("   first:", names[:4])
            print("   last :", names[-4:])
            ks = sorted({int(re.search(r"_K(\d+)$", n).group(1)) for n in names})
            print(f"   distinct K = {len(ks)}: {ks[:5]} ... {ks[-5:]}")
            print("   step set:", sorted({b - a for a, b in zip(ks, ks[1:])}))
        else:
            print(f"--- {st.name}  ({len(names)})")
            for n in names:
                print("   ", n)


if __name__ == "__main__":
    main()
