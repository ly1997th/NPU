# -*- coding: utf-8 -*-
"""K x PW grid for 3.6-3.9 on D4/E4M3, fixed aw=30, 2048 samples."""
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from .extended_runner import (INPUTS, Config, load_inputs,
                              _load_refs, compute_metrics)
from .reference import product_arrays
from .model import scheme_case

KS = [1024, 1408, 2048, 2944, 4096, 5760, 8192, 11648, 16384]
PWS = list(range(20, 28))  # aw=30 => 3.8/3.9 require pw<=27
MODES = {"3.6": ("rne", "fpacc"), "3.7": ("trunc", "fpacc"),
         "3.8": ("rne", "tcacc"), "3.9": ("trunc", "tcacc")}


def one(job):
    k, scheme = job
    csid = f"kscan2_D4_E4M3_K{k}"
    fmt = "E4M3"
    mode, inter = MODES[scheme]
    cx, cw, alpha, beta = load_inputs(INPUTS / csid)
    N = min(2048, cx.shape[0])
    cx, cw, alpha, beta = cx[:N], cw[:N], alpha[:N], beta[:N]
    P, C = product_arrays(cx, cw, fmt)
    Pr = P.reshape(N, -1, 16)
    Cr = C.reshape(N, -1, 16)
    refs = _load_refs(csid)[:N]
    rows = []
    for pw in PWS:
        cfg = Config(f"{scheme}_pw{pw}_aw30", scheme, mode, inter, pw, 30)
        bits = np.zeros(N, dtype=np.uint32)
        flags = {key: np.zeros(N, dtype=np.uint8)
                 for key in ("overflow", "underflow", "zero")}
        for i in range(N):
            b, fl = scheme_case(Pr[i], Cr[i], alpha[i], beta[i], fmt,
                                cfg.mode, cfg.inter, cfg.pw, cfg.aw)
            bits[i] = b
            for key in flags:
                flags[key][i] = int(fl.get(key, False))
        m = compute_metrics(bits, refs, flags)
        m.update(cid=cfg.cid, scheme=cfg.scheme, mode=cfg.mode,
                 inter=cfg.inter, pw=cfg.pw, aw=cfg.aw, K=k, case_set=csid)
        rows.append(m)
    return rows


def main():
    jobs = [(k, s) for k in KS for s in ("3.6", "3.7", "3.8", "3.9")]
    t0 = time.time()
    rows = []
    with ProcessPoolExecutor(max_workers=14) as ex:
        for part in ex.map(one, jobs):
            rows.extend(part)
    rows.sort(key=lambda r: (r["K"], r["scheme"], r["pw"]))
    out = Path(__file__).resolve().parents[1] / "results" / "processed" / "kpw_ch10_D4E4M3_aw30.json"
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2, default=float),
                   encoding="utf-8")
    print("rows", len(rows), "time", round(time.time() - t0, 1), "s", "->", out)


if __name__ == "__main__":
    main()
