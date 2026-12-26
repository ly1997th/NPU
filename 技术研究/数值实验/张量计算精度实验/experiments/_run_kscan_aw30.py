# -*- coding: utf-8 -*-
"""Run the K-scan for 3.5 at aw=30 and store processed metrics."""
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from .extended_runner import (INPUTS, Config, kscan2_k_values, load_inputs,
                              _load_refs, compute_metrics)
from .reference import product_arrays
from .model import scheme_case

CFG = Config("3.5_aw30", "3.5", "exact", "fpacc", 0, 30)


def one(job):
    csid, fmt = job
    cx, cw, alpha, beta = load_inputs(INPUTS / csid)
    N = cx.shape[0]
    P, C = product_arrays(cx, cw, fmt)
    Pr = P.reshape(N, -1, 16)
    Cr = C.reshape(N, -1, 16)
    bits = np.zeros(N, dtype=np.uint32)
    flags = {k: np.zeros(N, dtype=np.uint8)
             for k in ("overflow", "underflow", "zero")}
    for i in range(N):
        b, fl = scheme_case(Pr[i], Cr[i], alpha[i], beta[i], fmt,
                            CFG.mode, CFG.inter, CFG.pw, CFG.aw)
        bits[i] = b
        for k in flags:
            flags[k][i] = int(fl.get(k, False))
    m = compute_metrics(bits, _load_refs(csid), flags)
    m.update(cid=CFG.cid, scheme=CFG.scheme, mode=CFG.mode,
             inter=CFG.inter, pw=CFG.pw, aw=CFG.aw, case_set=csid)
    return m


def main():
    jobs = [(f"kscan2_{d}_{f}_K{k}", f)
            for d in ("D1", "D4") for f in ("E4M3", "E5M2")
            for k in kscan2_k_values()]
    t0 = time.time()
    rows = []
    with ProcessPoolExecutor(max_workers=14) as ex:
        for m in ex.map(one, jobs):
            rows.append(m)
    rows.sort(key=lambda r: r["case_set"])
    out = Path(__file__).resolve().parents[1] / "results" / "processed" / "kscan2_aw30.json"
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2, default=float),
                   encoding="utf-8")
    print("rows", len(rows), "time", round(time.time() - t0, 1), "s", "->", out)


if __name__ == "__main__":
    main()
