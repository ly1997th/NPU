"""Order-sensitivity and adversarial special-value probes (S5 extension)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .data import quantized_synthetic
from .metrics import compute_metrics, fp32_bits_value
from .model import scheme_case
from .reference import _exact_case, exact_reference, product_arrays, ref_to_float

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "processed"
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


def run_bits(Pr, Cr, alpha, beta, fmt):
    out = {}
    for cid, mode, inter, pw, aw in CONFIGS:
        bits = np.zeros(len(Pr), dtype=np.uint32)
        flags = dict(overflow=0, underflow=0, zero=0)
        for i in range(len(Pr)):
            bits[i], fl = scheme_case(Pr[i], Cr[i], alpha[i], beta[i], fmt,
                                      mode, inter, pw, aw)
            for k in flags:
                flags[k] += int(fl.get(k, False))
        out[cid] = (bits, flags)
    return out


def order_probe(n=4096, k=4096, seed=20261202):
    cx, cw, alpha, beta = quantized_synthetic("D4", n, k, seed, "E4M3")
    P, C = product_arrays(cx, cw, "E4M3")
    refs = exact_reference(cx, cw, alpha, beta, "E4M3")
    rng = np.random.default_rng(seed + 1)
    ng = k // 32
    perm = np.stack([rng.permutation(ng) for _ in range(n)])
    P32, C32 = P.reshape(n, ng, 32), C.reshape(n, ng, 32)
    Pp = np.take_along_axis(P32, perm[:, :, None], axis=1).reshape(n, k)
    Cp = np.take_along_axis(C32, perm[:, :, None], axis=1).reshape(n, k)
    ap = np.take_along_axis(alpha, perm, axis=1)
    bp = np.take_along_axis(beta, perm, axis=1)
    P0, C0 = P.reshape(n, -1, 16), C.reshape(n, -1, 16)
    P1, C1 = Pp.reshape(n, -1, 16), Cp.reshape(n, -1, 16)
    rows = []
    for cid, mode, inter, pw, aw in CONFIGS:
        b0 = np.zeros(n, dtype=np.uint32)
        b1 = np.zeros(n, dtype=np.uint32)
        for i in range(n):
            b0[i], _ = scheme_case(P0[i], C0[i], alpha[i], beta[i], "E4M3",
                                   mode, inter, pw, aw)
            b1[i], _ = scheme_case(P1[i], C1[i], ap[i], bp[i], "E4M3",
                                   mode, inter, pw, aw)
        m0 = compute_metrics(b0, refs, {})
        m1 = compute_metrics(b1, refs, {})
        rows.append(dict(cid=cid, n=n, diff=int(np.sum(b0 != b1)),
                         p99_asc=m0["rel_p99"], p99_perm=m1["rel_p99"],
                         l2_asc=m0["l2_relative"], l2_perm=m1["l2_relative"]))
    (OUT / "order_probe.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return rows


def e8m0_probe(n=1024, k=4096, seed=20261202):
    cx, cw, alpha, beta = quantized_synthetic("D1", n, k, seed, "E4M3")
    alpha = alpha.copy()
    beta = beta.copy()
    alpha[:, 0::2] = 255
    beta[:, 0::2] = 255
    P, C = product_arrays(cx, cw, "E4M3")
    Pr, Cr = P.reshape(n, -1, 16), C.reshape(n, -1, 16)
    refs = exact_reference(cx, cw, alpha, beta, "E4M3")
    out = run_bits(Pr, Cr, alpha, beta, "E4M3")
    rows = []
    for cid, (bits, flags) in out.items():
        m = compute_metrics(bits, refs, {})
        rows.append(dict(cid=cid, abs_max=m["abs_max"], rel_p99=m["rel_p99"],
                         fail_nan=m["fail_nan"], fail_inf=m["fail_inf"],
                         overflow=flags["overflow"], underflow=flags["underflow"]))
    return rows


def nan_inf_probe(fmt, n=1024, k=4096, seed=20261202):
    cx, cw, alpha, beta = quantized_synthetic("D1", n, k, seed, fmt)
    cx, cw = cx.copy(), cw.copy()
    if fmt == "E4M3":
        cx[:, ::97] = 0x7F
        cw[:, ::89] = 0xFF
    else:
        cx[:, ::97] = 0x7C
        cw[:, ::89] = 0x7D
    P, C = product_arrays(cx, cw, fmt)
    Pr, Cr = P.reshape(n, -1, 16), C.reshape(n, -1, 16)
    refs = exact_reference(cx, cw, alpha, beta, fmt)
    out = run_bits(Pr, Cr, alpha, beta, fmt)
    rows = []
    for cid, (bits, flags) in out.items():
        m = compute_metrics(bits, refs, {})
        rows.append(dict(cid=cid, abs_max=m["abs_max"], rel_p99=m["rel_p99"],
                         fail_nan=m["fail_nan"], fail_inf=m["fail_inf"],
                         overflow=flags["overflow"], underflow=flags["underflow"]))
    return rows


def direct_case(seq, fmt):
    nb = len(seq)
    Pr = np.zeros((1, nb, 16), dtype=np.int64)
    Cr = np.zeros((1, nb, 16), dtype=np.int16)
    for b, (p, c) in enumerate(seq):
        Pr[0, b, 0] = p
        Cr[0, b, 0] = c
    alpha = np.full((1, nb // 2), 127, dtype=np.uint8)
    beta = np.full((1, nb // 2), 127, dtype=np.uint8)
    return Pr[0], Cr[0], alpha[0], beta[0]


def extreme_probe(kind):
    if kind == "overflow":
        seq = [(196, 200), (0, 0), (0, 0), (0, 0)]
    else:
        seq = [(1, -200), (0, 0), (0, 0), (0, 0)]
    Pr, Cr, alpha, beta = direct_case(seq, "E4M3")
    ref = _exact_case(Pr, Cr, alpha, beta, "E4M3")
    out = run_bits(np.array([Pr]), np.array([Cr]), np.array([alpha]),
                   np.array([beta]), "E4M3")
    rows = []
    for cid, (bits, flags) in out.items():
        rows.append(dict(cid=cid, bits=int(bits[0]), ref=ref,
                         overflow=flags["overflow"], underflow=flags["underflow"],
                         zero=flags["zero"]))
    return rows


def sign_flip_probe():
    seq = [(1, 50), (-1, 50), (1, -40), (0, 0)]
    Pr, Cr, alpha, beta = direct_case(seq, "E4M3")
    ref = _exact_case(Pr, Cr, alpha, beta, "E4M3")
    rows = []
    for label, s in (("asc", seq), ("rev", list(reversed(seq)))):
        P, C, a, b = direct_case(s, "E4M3")
        out = run_bits(np.array([P]), np.array([C]), np.array([a]),
                       np.array([b]), "E4M3")
        for cid, (bits, flags) in out.items():
            outv, _, _ = fp32_bits_value(bits)
            refv = ref_to_float(*ref)
            sign_flip = int(refv != 0 and (outv[0] == 0 or np.sign(outv[0]) != np.sign(refv)))
            rows.append(dict(order=label, cid=cid, bits=int(bits[0]),
                             out=float(outv[0]), ref=float(refv),
                             sign_flip=sign_flip))
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    res["order_probe"] = order_probe()
    res["e8m0_255"] = e8m0_probe()
    res["nan_inf_e4m3"] = nan_inf_probe("E4M3")
    res["nan_inf_e5m2"] = nan_inf_probe("E5M2")
    res["overflow"] = extreme_probe("overflow")
    res["underflow"] = extreme_probe("underflow")
    res["sign_flip"] = sign_flip_probe()
    (OUT / "adversarial.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: len(v) for k, v in res.items()}, ensure_ascii=False))
    print("written", OUT / "adversarial.json")


if __name__ == "__main__":
    main()
