"""Quantisation vs accumulation NMSE decomposition (S6)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .codec import mx_quantize
from .data import synthetic_pair
from .model import scheme_case
from .reference import exact_reference, product_arrays, ref_to_float

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "raw" / "S6_nmse"
OUT.mkdir(parents=True, exist_ok=True)


def main():
    n, k, seed = 64, 4096, 20261202
    x, w = synthetic_pair("D4", n, k, seed)
    cx, ax = mx_quantize(x, "E4M3")
    cw, aw = mx_quantize(w, "E4M3")
    P, C = product_arrays(cx, cw, "E4M3")
    Pr, Cr = P.reshape(n, -1, 16), C.reshape(n, -1, 16)
    refs = exact_reference(cx, cw, ax, aw, "E4M3")
    ref_dec = np.array([ref_to_float(S, E) for S, E in refs])
    ref_orig = np.sum(x.astype(np.float64) * w.astype(np.float64), axis=1)
    denom = np.sum(ref_orig ** 2)

    q = np.sum((ref_dec - ref_orig) ** 2) / denom
    configs = [
        ("3.2", "exact", "fixed", 0, 0),
        ("3.3_pw20", "rne", "fixed", 20, 0),
        ("3.4_pw20", "trunc", "fixed", 20, 0),
        ("3.8_pw20_aw30", "rne", "tcacc", 20, 30),
    ]
    rows = [dict(cid="quant", nmse_quant=float(q), nmse_acc=0.0, nmse_total=float(q))]
    for cid, mode, inter, pw, awd in configs:
        bits = np.zeros(n, dtype=np.uint32)
        for i in range(n):
            bits[i], _ = scheme_case(Pr[i], Cr[i], ax[i], aw[i], "E4M3", mode, inter, pw, awd)
        out, _, _ = __import__("experiments.metrics", fromlist=["fp32_bits_value"]).fp32_bits_value(bits)
        acc = np.sum((out - ref_dec) ** 2) / denom
        total = np.sum((out - ref_orig) ** 2) / denom
        rows.append(dict(cid=cid, nmse_quant=float(q), nmse_acc=float(acc),
                         nmse_total=float(total), cross=float(total - q - acc)))
    (OUT / "nmse.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
