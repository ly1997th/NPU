"""Extended quantisation vs accumulation NMSE decomposition (E4M3).

The decomposition is accumulated over row chunks so that a large n does not
require materialising the whole case set at once.  The accumulated sums are
identical to the single-shot computation.
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from .data import quantized_synthetic, real_pair
from .metrics import fp32_bits_value
from .model import scheme_case
from .reference import exact_reference, product_arrays, ref_to_float
from .extended_runner import nmse_configs

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "processed" / "nmse_ext.json"
RAW = ROOT / "results" / "raw" / "nmse_ext"

ROW_CHUNK = 512
SEED = 20261202


def _gen(data, model, layer, n, k, start):
    if data in ("D1", "D2", "D3", "D4", "D5"):
        return quantized_synthetic(data, n, k, SEED, "E4M3",
                                   return_orig=True, start=start)
    return real_pair(model, layer, "attn_in", n, SEED, "E4M3",
                     return_orig=True, start=start)


def _run_one(task):
    data, model, layer, n, k = task
    fmt = "E4M3"
    cfgs = nmse_configs()
    acc = {c.cid: 0.0 for c in cfgs}
    tot = {c.cid: 0.0 for c in cfgs}
    d_quant = 0.0
    denom = 0.0
    for start in range(0, n, ROW_CHUNK):
        m = min(ROW_CHUNK, n - start)
        cx, cw, alpha, beta, xs, wval = _gen(data, model, layer, m, k, start)
        P, C = product_arrays(cx, cw, fmt)
        Pr, Cr = P.reshape(m, -1, 16), C.reshape(m, -1, 16)
        refs = exact_reference(cx, cw, alpha, beta, fmt)
        ref_dec = np.array([ref_to_float(S, E) for S, E in refs],
                           dtype=np.float64)
        ref_orig = np.sum(xs.astype(np.float64) * wval.astype(np.float64),
                          axis=1)
        denom += float(np.sum(ref_orig ** 2))
        d_quant += float(np.sum((ref_dec - ref_orig) ** 2))
        for cfg in cfgs:
            bits = np.zeros(m, dtype=np.uint32)
            for i in range(m):
                bits[i], _ = scheme_case(Pr[i], Cr[i], alpha[i], beta[i], fmt,
                                         cfg.mode, cfg.inter, cfg.pw, cfg.aw)
            out, _, _ = fp32_bits_value(bits)
            acc[cfg.cid] += float(np.sum((out - ref_dec) ** 2))
            tot[cfg.cid] += float(np.sum((out - ref_orig) ** 2))
        print(data, start + m, "/", n, flush=True)

    q = d_quant / denom
    rows = [dict(data=data, cid="quant", nmse_quant=q, nmse_acc=0.0,
                 nmse_total=q, cross=0.0, n=n)]
    for cfg in cfgs:
        a = acc[cfg.cid] / denom
        t = tot[cfg.cid] / denom
        rows.append(dict(data=data, cid=cfg.cid, scheme=cfg.scheme,
                         nmse_quant=q, nmse_acc=a, nmse_total=t,
                         cross=float(t - q - a), n=n))
        print(data, cfg.cid, a, t, flush=True)
    return rows


def main():
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 16384
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    RAW.mkdir(parents=True, exist_ok=True)
    tasks = [("D4", None, None, n, 4096),
             ("DS20", "ds", 20, n, 5120),
             ("GLM40", "glm", 40, n, 6144)]
    only = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] else None
    if only:
        tasks = [t for t in tasks if t[0] in only]
    old = []
    if OUT.exists():
        old = json.loads(OUT.read_text(encoding="utf-8"))
    done = {t[0] for t in tasks}
    rows = [r for r in old if r["data"] not in done]
    with ProcessPoolExecutor(max_workers=min(workers, len(tasks))) as ex:
        for part in ex.map(_run_one, tasks):
            rows.extend(part)
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print("written", OUT)


if __name__ == "__main__":
    main()
