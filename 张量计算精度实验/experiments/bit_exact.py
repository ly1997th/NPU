"""Independent rational-arithmetic model for a bit-exact cross-check.

This is not RTL: it is a second, deliberately different software datapath
(Fraction arithmetic instead of integer shifts) used to check the eight
schemes against the scalar golden model on the decision configs.
"""
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from .codec import FORMATS, decode_codes
from .model import scheme_case
from .reference import product_arrays
from .extended_runner import decision_configs

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "processed" / "bit_exact.json"


def rne_frac(x, p):
    from fractions import Fraction
    x = Fraction(x)
    if x == 0:
        return 0, 0, 0
    sign = -1 if x < 0 else 1
    ax = abs(x)
    e = ax.numerator.bit_length() - ax.denominator.bit_length() - (p - 1)
    two = Fraction(2)
    while ax / two ** e >= 2 ** p:
        e += 1
    while ax / two ** e < 2 ** (p - 1):
        e -= 1
    scaled = ax / two ** e
    q = scaled.numerator // scaled.denominator
    rem = scaled - q
    if rem > Fraction(1, 2) or (rem == Fraction(1, 2) and q & 1):
        q += 1
    if q == 2 ** p:
        q >>= 1
        e += 1
    return sign, q, e


def frac_pow2(e):
    from fractions import Fraction
    return Fraction(2) ** e


def encode_fp32_frac(x):
    from fractions import Fraction
    flags = dict(overflow=False, underflow=False, zero=False)
    x = Fraction(x)
    if x == 0:
        flags["zero"] = True
        return 0, flags
    sign = 1 if x < 0 else 0
    ax = abs(x)
    sg, q, e = rne_frac(ax, 24)
    biased = e + 23 + 127
    if biased > 254:
        flags["overflow"] = True
        return (sign << 31) | (0xFF << 23), flags
    if biased >= 1:
        frac = q - (1 << 23)
        return (sign << 31) | (biased << 23) | (frac & 0x7FFFFF), flags
    # subnormal: value / 2^-149
    scaled = ax * frac_pow2(149)
    qsub = scaled.numerator // scaled.denominator
    rem = scaled - qsub
    if rem > Fraction(1, 2) or (rem == Fraction(1, 2) and qsub & 1):
        qsub += 1
    if qsub == 0:
        flags["underflow"] = True
        flags["zero"] = True
        return sign << 31, flags
    if qsub >= (1 << 23):
        return (sign << 31) | (1 << 23), flags
    flags["underflow"] = True
    return (sign << 31) | int(qsub), flags


def block_values(cx, cw, alpha, beta, fmt, mode, pw, pairs=False):
    from fractions import Fraction
    m = FORMATS[fmt]
    mb, ob = m["mb"], m["ob"]
    off = mb + ob
    wP = 2 * (mb + 1)
    sx, tx, Ex = decode_codes(np.asarray(cx, np.uint8), fmt)
    sw, tw, Ew = decode_codes(np.asarray(cw, np.uint8), fmt)
    P = np.where((sx ^ sw) != 0, -(tx * tw), tx * tw).astype(np.int64)
    C = Ex.astype(np.int32) + Ew.astype(np.int32)
    Pr, Cr = P.reshape(-1, 16), C.reshape(-1, 16)
    values = []
    for b in range(Pr.shape[0]):
        a = int(alpha[b // 2]) if b // 2 < len(alpha) else 255
        bt = int(beta[b // 2]) if b // 2 < len(beta) else 255
        mask = Pr[b] != 0
        if a == 255 or bt == 255 or not np.any(mask):
            values.append(None if pairs else Fraction(0))
            continue
        if mode == "exact":
            cmin = int(Cr[b][mask].min())
            A = 0
            for p, c in zip(Pr[b][mask].tolist(), Cr[b][mask].tolist()):
                A += int(p) << (int(c) - cmin)
            e = cmin - 2 * off + (a + bt - 254)
        else:
            cmax = int(Cr[b][mask].max())
            A = 0
            for p, c in zip(Pr[b][mask].tolist(), Cr[b][mask].tolist()):
                d = cmax - int(c) + (wP - pw)
                mag = abs(int(p))
                if mode == "rne" and d > 0:
                    q, rem = divmod(mag, 1 << d)
                    half = 1 << (d - 1)
                    if rem > half or (rem == half and q & 1):
                        q += 1
                elif mode == "rne":
                    q = mag << (-d)
                else:
                    q = mag >> d if d >= 0 else mag << -d
                A += q if p > 0 else -q
            e = cmax - (2 * off - (wP - pw)) + (a + bt - 254)
        values.append((A, e) if pairs else Fraction(A) * frac_pow2(e))
    return values


def _round_half_even(x):
    """RNE of an exact Fraction to an integer (independent of the bit model)."""
    from fractions import Fraction
    q = x.numerator // x.denominator
    rem = x - q
    if rem > Fraction(1, 2) or (rem == Fraction(1, 2) and q & 1):
        q += 1
    return q


def tcadd_frac(R, eR, A, e, aw):
    """TCacc step expressed with exact rational arithmetic.

    Deliberately different from model.tcadd_step: instead of floor-shifting and
    OR-ing a sticky bit it divides by 2^d as a Fraction and rounds half-to-even
    on the exact remainder.  Both must agree bit-for-bit.
    """
    from fractions import Fraction
    if R == 0:
        return A, e
    E = max(eR, e)
    small, large = (A, R) if e < eR else (R, A)
    cap = max(aw + 2, abs(small).bit_length() + 1)
    d = min(abs(e - eR), cap)
    S = large + _round_half_even(Fraction(small, 1) / Fraction(2) ** d)
    if S == 0:
        return 0, 0
    L = abs(S).bit_length()
    if L > aw + 1:
        j = L - (aw + 1)
        S = _round_half_even(Fraction(S, 1) / Fraction(2) ** j)
        E += j
        if abs(S) > (1 << (aw + 1)) - 1:
            S >>= 1
            E += 1
    else:
        k = aw + 1 - L
        S <<= k
        E -= k
    return S, E


def scheme_case_frac(cx, cw, alpha, beta, fmt, mode, inter, pw, aw):
    from fractions import Fraction
    if inter == "tcacc":
        pairs = block_values(cx, cw, alpha, beta, fmt, mode, pw, pairs=True)
        acc = None
        for item in pairs:
            if item is None:
                continue
            A, e = item
            if A == 0:
                continue
            if acc is None:
                acc = (A, e)
                continue
            R, eR = acc
            R2, e2 = tcadd_frac(R, eR, A, e, aw)
            acc = None if R2 == 0 else (R2, e2)
        acc = (Fraction(0) if acc is None
               else Fraction(acc[0], 1) * frac_pow2(acc[1]))
        return encode_fp32_frac(acc)

    vals = block_values(cx, cw, alpha, beta, fmt, mode, pw)
    if inter == "fixed":
        acc = sum(vals, Fraction(0))
    elif inter == "fpacc":
        acc = Fraction(0)
        for v in vals:
            if v == 0:
                continue
            s, q, e = rne_frac(v, aw + 1)
            vr = s * q * frac_pow2(e)
            acc += vr
            if acc != 0:
                s, q, e = rne_frac(acc, aw + 1)
                acc = s * q * frac_pow2(e)
    else:
        raise ValueError(inter)
    return encode_fp32_frac(acc)


def _worker(task):
    csid, data, fmt, start, end = task
    from .data import load_inputs
    cx, cw, alpha, beta = load_inputs(ROOT / "results" / "inputs" / csid)
    cx, cw = cx[start:end], cw[start:end]
    alpha, beta = alpha[start:end], beta[start:end]
    n = end - start
    P, C = product_arrays(cx, cw, fmt)
    Pr, Cr = P.reshape(n, -1, 16), C.reshape(n, -1, 16)
    mismatch = {}
    for cfg in decision_configs():
        bad = 0
        for i in range(n):
            b1, _ = scheme_case_frac(cx[i], cw[i], alpha[i], beta[i], fmt,
                                     cfg.mode, cfg.inter, cfg.pw, cfg.aw)
            b0, _ = scheme_case(Pr[i], Cr[i], alpha[i], beta[i], fmt,
                                cfg.mode, cfg.inter, cfg.pw, cfg.aw)
            if int(b0) != int(b1):
                bad += 1
        mismatch[cfg.cid] = bad
        print(csid, start, cfg.cid, bad, "/", n, flush=True)
    return csid, start, mismatch


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=4096)
    ap.add_argument("--chunk", type=int, default=256)
    ap.add_argument("--workers", type=int, default=12)
    args = ap.parse_args()

    targets = [("core_D1_E4M3_K4096", "D1", "E4M3"),
               ("core_D4_E4M3_K4096", "D4", "E4M3")]
    tasks = []
    for csid, data, fmt in targets:
        for s in range(0, args.n, args.chunk):
            tasks.append((csid, data, fmt, s, min(args.n, s + args.chunk)))

    out = {}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for csid, start, mm in ex.map(_worker, tasks):
            agg = out.setdefault(csid, {})
            for cid, bad in mm.items():
                agg[cid] = agg.get(cid, 0) + bad
    total = sum(sum(v.values()) for v in out.values())
    OUT.write_text(json.dumps({"n_per_case_set": args.n, "mismatch": out,
                              "total_mismatch": total,
                              "total_comparisons": args.n * len(targets)
                              * len(decision_configs())},
                             ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print("written", OUT, "total mismatch", total)


if __name__ == "__main__":
    main()
