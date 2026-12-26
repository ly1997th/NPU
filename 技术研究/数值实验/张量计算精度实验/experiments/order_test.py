"""Order-sensitivity and special-value probes (S5)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .data import quantized_synthetic
from .metrics import compute_metrics
from .model import scheme_case
from .reference import exact_reference, product_arrays

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "raw" / "S5_order"
OUT.mkdir(parents=True, exist_ok=True)

CONFIGS = [
    ("3.2", "exact", "fixed", 0, 0),
    ("3.3_pw24", "rne", "fixed", 24, 0),
    ("3.4_pw24", "trunc", "fixed", 24, 0),
    ("3.5_aw36", "exact", "fpacc", 0, 36),
    ("3.6_pw24_aw36", "rne", "fpacc", 24, 36),
    ("3.7_pw24_aw36", "trunc", "fpacc", 24, 36),
    ("3.8_pw24_aw36", "rne", "tcacc", 24, 36),
    ("3.9_pw24_aw36", "trunc", "tcacc", 24, 36),
]


def main():
    n, k, seed = 4096, 4096, 20261202
    cx, cw, alpha, beta = quantized_synthetic("D4", n, k, seed, "E4M3")
    P, C = product_arrays(cx, cw, "E4M3")
    refs = exact_reference(cx, cw, alpha, beta, "E4M3")
    rng = np.random.default_rng(seed + 1)

    # permute 32-element groups per case
    ng = k // 32
    P32 = P.reshape(n, ng, 32)
    C32 = C.reshape(n, ng, 32)
    perm = np.stack([rng.permutation(ng) for _ in range(n)])
    Pp = np.take_along_axis(P32, perm[:, :, None], axis=1).reshape(n, k)
    Cp = np.take_along_axis(C32, perm[:, :, None], axis=1).reshape(n, k)
    ap = np.take_along_axis(alpha, perm, axis=1)
    bp = np.take_along_axis(beta, perm, axis=1)

    P0 = P.reshape(n, -1, 16)
    C0 = C.reshape(n, -1, 16)
    P1 = Pp.reshape(n, -1, 16)
    C1 = Cp.reshape(n, -1, 16)

    results = []
    for cid, mode, inter, pw, aw in CONFIGS:
        b0 = np.zeros(n, dtype=np.uint32)
        b1 = np.zeros(n, dtype=np.uint32)
        for i in range(n):
            b0[i], _ = scheme_case(P0[i], C0[i], alpha[i], beta[i], "E4M3", mode, inter, pw, aw)
            b1[i], _ = scheme_case(P1[i], C1[i], ap[i], bp[i], "E4M3", mode, inter, pw, aw)
        diff = int(np.sum(b0 != b1))
        m0 = compute_metrics(b0, refs, {})
        m1 = compute_metrics(b1, refs, {})
        results.append(dict(cid=cid, diff=diff, n=n,
                            rel_p99_asc=m0["rel_p99"], rel_p99_perm=m1["rel_p99"],
                            l2_asc=m0["l2_relative"], l2_perm=m1["l2_relative"]))
        print(cid, "diff", diff, "/", n, "p99", m0["rel_p99"], m1["rel_p99"], flush=True)
    (OUT / "order_metrics.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
