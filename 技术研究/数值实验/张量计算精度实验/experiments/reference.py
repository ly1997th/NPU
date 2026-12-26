"""Exact dyadic reference for a case set.

The reference is computed directly from the decoded FP8/E8M0 inputs,
independently of any of the eight schemes.  Values are stored as
(S_ref, E_ref) with value = S_ref * 2**E_ref.
"""
from __future__ import annotations

from fractions import Fraction
import numpy as np

from .codec import FORMATS, decode_codes


def product_arrays(codes_x, codes_w, fmt):
    sx, tx, Ex = decode_codes(codes_x, fmt)
    sw, tw, Ew = decode_codes(codes_w, fmt)
    P = np.where((sx ^ sw) != 0, -(tx * tw), tx * tw).astype(np.int64)
    C = (Ex.astype(np.int32) + Ew.astype(np.int32)).astype(np.int16)
    return P, C


def _exact_case(P, C, alpha, beta, fmt):
    """P,C are (nb,16) for one case; returns (S,E)."""
    mb = FORMATS[fmt]["mb"]
    ob = FORMATS[fmt]["ob"]
    off = ob + mb
    off2 = 2 * off
    nz = P != 0
    if not np.any(nz):
        return 0, 0
    dmax = 0
    parts = []
    nb = P.shape[0]
    for b in range(nb):
        a = int(alpha[b // 2]) if b // 2 < len(alpha) else 255
        bt = int(beta[b // 2]) if b // 2 < len(beta) else 255
        if a == 255 or bt == 255:
            continue
        mask = nz[b]
        if not np.any(mask):
            continue
        rowP = P[b][mask]
        rowC = C[b][mask].astype(np.int64)
        cmin = int(rowC.min())
        a_int = 0
        for p, c in zip(rowP.tolist(), rowC.tolist()):
            a_int += int(p) << (int(c) - cmin)
        h = a + bt - 254
        e = cmin - off2 + h
        d = max(-e, 0)
        if d > dmax:
            dmax = d
        parts.append((a_int, e))
    if not parts:
        return 0, 0
    S = 0
    for a_int, e in parts:
        S += a_int << (e + dmax)
    return S, -dmax


def exact_reference(codes_x, codes_w, alpha, beta, fmt):
    """Return a list of (S_ref, E_ref) for each case (row)."""
    P, C = product_arrays(codes_x, codes_w, fmt)
    N, K = P.shape
    block = 16
    if K % block != 0:
        raise ValueError("K must be a multiple of 16")
    nb = K // block
    Pr = P.reshape(N, nb, block)
    Cr = C.reshape(N, nb, block)
    out = []
    for n in range(N):
        out.append(_exact_case(Pr[n], Cr[n], alpha[n], beta[n], fmt))
    return out


def ref_to_fraction(S, E):
    if S == 0:
        return Fraction(0, 1)
    if E >= 0:
        return Fraction(S << E, 1)
    return Fraction(S, 1 << (-E))


def ref_to_float(S, E):
    try:
        return float(ref_to_fraction(S, E))
    except OverflowError:
        return float("inf") if S > 0 else float("-inf")
