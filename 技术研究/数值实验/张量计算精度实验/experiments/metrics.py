"""Metric computation following Chapter 6."""
from __future__ import annotations

import math
from fractions import Fraction

import numpy as np

from .reference import ref_to_float


def fp32_bits_value(bits: np.ndarray):
    """Return (values float64, is_inf, is_nan) for uint32 FP32 bits."""
    bits = np.asarray(bits, dtype=np.uint32)
    sign = ((bits >> 31) & 1).astype(np.int64)
    exp = ((bits >> 23) & 0xFF).astype(np.int64)
    frac = (bits & 0x7FFFFF).astype(np.float64)
    is_inf = (exp == 255) & (bits & 0x7FFFFF == 0)
    is_nan = (exp == 255) & (bits & 0x7FFFFF != 0)
    val = np.zeros(bits.shape, dtype=np.float64)
    normal = (exp > 0) & (exp < 255)
    val[normal] = (1.0 + frac[normal] / 2**23) * np.exp2(exp[normal] - 127)
    sub = exp == 0
    val[sub] = frac[sub] / 2**149
    val[sign == 1] *= -1.0
    val[is_inf] = np.inf
    val[is_nan] = np.nan
    return val, is_inf, is_nan


def ulp32(x: float) -> float:
    if x == 0 or not math.isfinite(x):
        return 2.0**-149
    m, e = math.frexp(abs(x))
    return 2.0 ** (e - 24)


def compute_metrics(bits, refs, flags, epsilon=1e-30, tau=1e-12):
    """refs: list of (S_ref,E_ref). flags: dict of arrays."""
    bits = np.asarray(bits, dtype=np.uint32)
    n = len(refs)
    ref = np.array([ref_to_float(S, E) for S, E in refs], dtype=np.float64)
    out, is_inf, is_nan = fp32_bits_value(bits)
    finite = np.isfinite(ref) & np.isfinite(out) & ~is_nan
    # avoid inf-out in finite metrics
    finite &= ~is_inf

    abs_err = np.abs(out - ref)
    denom = np.maximum(np.abs(ref), epsilon)
    rel = abs_err / denom
    near = np.abs(ref) < tau

    # relative percentiles exclude near-zero samples
    rmask = finite & ~near & (ref != 0)
    rvals = rel[rmask]
    if rvals.size:
        p50, p99, p999, rmax = np.percentile(rvals, [50, 99, 99.9, 100])
    else:
        p50 = p99 = p999 = rmax = float("nan")

    amask = finite
    avals = abs_err[amask]
    absmax = float(np.max(avals)) if avals.size else float("nan")
    near_abs = abs_err[finite & near]
    near_p99 = float(np.percentile(near_abs, 99)) if near_abs.size else float("nan")

    # L2 / SNR
    if finite.any():
        e = out[finite] - ref[finite]
        r = ref[finite]
        l2 = float(np.sqrt(np.sum(e * e)) / max(np.sqrt(np.sum(r * r)), 1e-300))
    else:
        l2 = float("nan")
    snr = -20.0 * math.log10(l2) if l2 and l2 > 0 and math.isfinite(l2) else float("inf")

    signed = float(np.mean(out[finite] - ref[finite])) if finite.any() else float("nan")
    pos_ratio = float(np.mean((out[finite] - ref[finite]) > 0)) if finite.any() else float("nan")
    neg_ratio = float(np.mean((out[finite] - ref[finite]) < 0)) if finite.any() else float("nan")

    ulp = np.array([ulp32(x) for x in ref[finite]])
    if ulp.size:
        uvals = abs_err[finite] / ulp
        u_med, u_p99, u_max = np.percentile(uvals, [50, 99, 100])
    else:
        u_med = u_p99 = u_max = float("nan")

    # failures
    sign_ref = np.sign(ref)
    sign_out = np.sign(out)
    sign_flip = (ref != 0) & (sign_out != sign_ref) & np.isfinite(ref)
    over = np.asarray(flags.get("overflow", np.zeros(n, bool)), dtype=bool)
    under = np.asarray(flags.get("underflow", np.zeros(n, bool)), dtype=bool)

    return dict(
        n=int(n),
        finite=int(finite.sum()),
        near_zero=int(near.sum()),
        rel_p50=float(p50), rel_p99=float(p99), rel_p999=float(p999), rel_max=float(rmax),
        abs_max=float(absmax), near_zero_abs_p99=float(near_p99),
        l2_relative=float(l2), snr_db=float(snr),
        signed_mean=signed, pos_ratio=pos_ratio, neg_ratio=neg_ratio,
        ulp_median=float(u_med), ulp_p99=float(u_p99), ulp_max=float(u_max),
        fail_nan=int(is_nan.sum()), fail_inf=int(is_inf.sum()),
        fail_overflow=int(over.sum()), fail_underflow=int(under.sum()),
        fail_sign_flip=int(sign_flip.sum()),
    )
