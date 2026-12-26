"""FP8/E8M0 codecs and MX block quantisation.

The code representation is the uint8 bit pattern.  Decoding returns
sign, integer significand and integer exponent as defined in Chapter 3.
"""
from __future__ import annotations

import numpy as np

# torch is only needed by mx_quantize (the FP8 cast).  It is imported lazily so
# that the numeric workers, which only decode codes, stay free of torch.
FORMATS = {
    "E4M3": dict(mb=3, ob=7, ebits=4, max_exp=15, max_finite=448.0,
                 torch_dtype="float8_e4m3fn"),
    "E5M2": dict(mb=2, ob=15, ebits=5, max_exp=30, max_finite=57344.0,
                 torch_dtype="float8_e5m2"),
}


def _torch_dtype(fmt: str):
    import torch
    return getattr(torch, FORMATS[fmt]["torch_dtype"])


def decode_codes(codes: np.ndarray, fmt: str):
    """Decode FP8 uint8 codes to (s, t, E).

    E4M3 NaN (S1111111) -> +0.
    E5M2 Inf          -> same-sign max finite.
    E5M2 NaN          -> +0.
    """
    c = np.asarray(codes, dtype=np.uint8)
    s = ((c >> 7) & 1).astype(np.int8)

    if fmt == "E4M3":
        e = ((c >> 3) & 0xF).astype(np.int16)
        m = (c & 0x7).astype(np.int64)
        nan = (e == 15) & (m == 7)
        t = np.where(e == 0, m, 8 + m).astype(np.int64)
        E = np.where(e == 0, 1, e).astype(np.int16)
        t[nan] = 0
        E[nan] = 1
        s[nan] = 0
        return s, t, E

    if fmt == "E5M2":
        e = ((c >> 2) & 0x1F).astype(np.int16)
        m = (c & 0x3).astype(np.int64)
        is_inf = (e == 31) & (m == 0)
        is_nan = (e == 31) & (m != 0)
        t = np.where(e == 0, m, 4 + m).astype(np.int64)
        E = np.where(e == 0, 1, e).astype(np.int16)
        t[is_inf] = 7
        E[is_inf] = 30
        t[is_nan] = 0
        E[is_nan] = 1
        s[is_nan] = 0
        return s, t, E

    raise ValueError(fmt)


def decode_arrays(codes_x, codes_w, fmt):
    sx, tx, Ex = decode_codes(codes_x, fmt)
    sw, tw, Ew = decode_codes(codes_w, fmt)
    return sx, tx, Ex, sw, tw, Ew


def e8m0_value(code: int) -> float:
    """E8M0 code -> value.  255 is NaN and must be handled by the caller."""
    if code == 255:
        return float("nan")
    return float(np.exp2(np.float64(code) - 127.0))


def mx_quantize(x: np.ndarray, fmt: str, block: int = 32):
    """Quantise a float32 (N,K) matrix to MX FP8.

    Returns uint8 codes (N,K) and uint8 E8M0 scales (N,K/block).
    The E8M0 scale is chosen so that |x/scale| <= the format maximum.
    All-zero blocks use scale code 0 (2^-127).
    """
    assert x.ndim == 2 and x.shape[1] % block == 0
    N, K = x.shape
    nb = K // block
    xb = x.astype(np.float32).reshape(N, nb, block)
    amax = np.max(np.abs(xb), axis=2)
    fmt_max = FORMATS[fmt]["max_finite"]

    with np.errstate(divide="ignore", invalid="ignore"):
        e = np.ceil(np.log2(np.maximum(amax, 0.0) / fmt_max)).astype(np.int64)
    e = np.where(amax == 0.0, -127, e)
    e = np.clip(e, -127, 127)
    scale = np.exp2(e.astype(np.float64))

    q = xb / scale[:, :, None]
    import torch
    tq = torch.from_numpy(q.astype(np.float32))
    tq = tq.to(_torch_dtype(fmt))
    codes = tq.view(torch.uint8).numpy().reshape(N, K)
    alpha = (e + 127).astype(np.uint8)
    return codes, alpha


def fp8_to_float(codes: np.ndarray, fmt: str) -> np.ndarray:
    """Decode FP8 codes to float32 values (special values already mapped)."""
    s, t, E = decode_codes(codes, fmt)
    mb = FORMATS[fmt]["mb"]
    ob = FORMATS[fmt]["ob"]
    off = ob + mb
    val = t.astype(np.float64) * np.exp2((E.astype(np.int64) - off).astype(np.float64))
    return np.where(s != 0, -val, val).astype(np.float32)
