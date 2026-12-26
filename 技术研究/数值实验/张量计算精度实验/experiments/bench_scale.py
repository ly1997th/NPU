"""Throughput probe: measure per-(case, config) cost for each scheme at K.

Used to size sample-count expansion.  Run: python -m experiments.bench_scale
"""
from __future__ import annotations

import time

import numpy as np

from .data import quantized_synthetic
from .model import scheme_case
from .reference import product_arrays

PROBE = [
    ("3.2", "exact", "fixed", 0, 0),
    ("3.3_pw24", "rne", "fixed", 24, 0),
    ("3.6_pw24_aw36", "rne", "fpacc", 24, 36),
    ("3.8_pw24_aw36", "rne", "tcacc", 24, 36),
    ("3.9_pw24_aw36", "trunc", "tcacc", 24, 36),
]


def bench(data="D4", fmt="E4M3", K=4096, n=32):
    cx, cw, alpha, beta = quantized_synthetic(data, n, K, 20261207, fmt)
    P, C = product_arrays(cx, cw, fmt)
    Pr = P.reshape(n, -1, 16)
    Cr = C.reshape(n, -1, 16)
    rows = []
    for cid, mode, inter, pw, aw in PROBE:
        t0 = time.time()
        for i in range(n):
            scheme_case(Pr[i], Cr[i], alpha[i], beta[i], fmt, mode, inter, pw, aw)
        dt = time.time() - t0
        rows.append((cid, dt / n * 1e6))
    return rows


def main():
    ks = (1024, 4096, 5120, 6144, 8192, 16384)
    print(f"{'config':<16}" + "".join(f"{'K='+str(k):>11}" for k in ks)
          + "  (us / case-config)")
    base = {}
    for K in ks:
        for cid, us in bench(K=K):
            base.setdefault(cid, []).append(us)
    for cid, vals in base.items():
        print(f"{cid:<16}" + "".join(f"{v:>11.0f}" for v in vals))


if __name__ == "__main__":
    main()
