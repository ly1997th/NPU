"""Special-value and E8M0=255 probes (S5)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .codec import decode_codes, mx_quantize
from .data import synthetic_pair
from .model import scheme_case
from .reference import exact_reference, product_arrays

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "raw" / "S5_order"
OUT.mkdir(parents=True, exist_ok=True)


def main():
    res = {}
    # E4M3 NaN codes
    s, t, E = decode_codes(np.array([0x7F, 0xFF], dtype=np.uint8), "E4M3")
    res["e4m3_nan"] = dict(s=s.tolist(), t=t.tolist(), E=E.tolist())
    # E5M2 Inf / NaN
    s, t, E = decode_codes(np.array([0x7C, 0x7D, 0xFC], dtype=np.uint8), "E5M2")
    res["e5m2_special"] = dict(s=s.tolist(), t=t.tolist(), E=E.tolist())

    n, k = 256, 4096
    x, w = synthetic_pair("D1", n, k, 7)
    cx, ax = mx_quantize(x, "E4M3")
    cw, aw = mx_quantize(w, "E4M3")
    P, C = product_arrays(cx, cw, "E4M3")
    Pr, Cr = P.reshape(n, -1, 16), C.reshape(n, -1, 16)
    # force the first 32-element group to E8M0=255
    ax[:, 0] = 255
    refs = exact_reference(cx, cw, ax, aw, "E4M3")
    bits = []
    for i in range(n):
        b, _ = scheme_case(Pr[i], Cr[i], ax[i], aw[i], "E4M3", "exact", "fixed", 0, 0)
        bits.append(int(b))
    res["e8m0_255"] = dict(n=n, nonzero_outputs=int(sum(b != 0 for b in bits)))
    (OUT / "special_metrics.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
