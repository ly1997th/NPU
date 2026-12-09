"""FP32 -> MX FP8 (E4M3) quantisation, bit-level reference implementation.

Follows the specified algorithm exactly:

    Block(A):
        a = max|x| over A
        if a == 0: return (0, all-zero codes)
        Sc = clamp(floor(log2 a) + 119, 0, 254)
        return (Sc, [Quant(x, Sc) for x in A])

    Quant(x, Sc):
        S,M,E = split(x)
        if E==0 and M==0: return S<<7
        if E>0: sig=(1<<23)|M; p=23; e=E-150
        else:   sig=M;        p=msb(M); e=-149
        k = p + e + 127 - Sc
        if k > 8: return S<<7 | 0x7E                # saturate to 448
        top = (k < -6) ? k+9 : 3
        sh  = clamp(p-top, 0, 25)
        r   = sig >> sh
        if sh > 0: r += G & (St | r&1)              # RNE
        if k >= -6:                                  # normal segment
            c  = (r == 16)
            e4 = k + 7 + c;  f = r & 7
            m  = (e4>15 or (e4==15 and f>6)) ? 0x7E : (e4<<3)|f
        else:                                        # subnormal segment
            m  = (r >= 8) ? 0x08 : r
        return S<<7 | m

The bias 119 puts ``amax/scale`` into the E4M3 binade ``[256, 512)`` so the
division is a pure exponent shift.  ``sh`` is clamped to 25 rather than 24 so
the guard bit is never misread.
"""
from __future__ import annotations

import numpy as np

# ---------------------------------------------------------------------------
# scalar reference (matches the pseudo-code line for line)
# ---------------------------------------------------------------------------


def _msb(v: int) -> int:
    return v.bit_length() - 1


def quant_scalar(x_bits: int, sc: int) -> int:
    """Quantise one FP32 bit pattern under E8M0 code ``sc``; return an E4M3 code."""
    s = (x_bits >> 31) & 1
    e_field = (x_bits >> 23) & 0xFF
    m_field = x_bits & 0x7FFFFF

    if e_field == 0 and m_field == 0:
        return s << 7

    if e_field > 0:
        sig = (1 << 23) | m_field
        p = 23
        e = e_field - 150
    else:
        sig = m_field
        p = _msb(m_field)
        e = -149

    k = p + e + 127 - sc
    if k > 8:
        return (s << 7) | 0x7E

    top = (k + 9) if k < -6 else 3
    sh = p - top
    if sh < 0:
        sh = 0
    elif sh > 25:
        sh = 25

    r = sig >> sh
    if sh > 0:
        g = (sig >> (sh - 1)) & 1
        st = (sig & ((1 << (sh - 1)) - 1)) != 0
        r = r + (g & (1 if (st or (r & 1)) else 0))

    if k >= -6:
        c = 1 if r == 16 else 0
        e4 = k + 7 + c
        f = r & 7
        if e4 > 15 or (e4 == 15 and f > 6):
            m = 0x7E
        else:
            m = (e4 << 3) | f
    else:
        m = 0x08 if r >= 8 else r

    return (s << 7) | m


def block_scalar(xs_bits, block: int = 32):
    """Quantise a flat sequence of FP32 bit patterns in blocks of 32."""
    out = np.empty(len(xs_bits), dtype=np.uint8)
    scales = np.empty(len(xs_bits) // block, dtype=np.uint8)
    for b in range(len(xs_bits) // block):
        seg = xs_bits[b * block:(b + 1) * block]
        vals = bits_to_float(seg)
        a = float(np.max(np.abs(vals)))
        if a == 0.0:
            sc = 0
            codes = np.zeros(block, dtype=np.uint8)
            for i, xb in enumerate(seg):
                codes[i] = ((int(xb) >> 31) & 1) << 7
        else:
            sc = int(np.floor(np.log2(a))) + 119
            sc = 0 if sc < 0 else (254 if sc > 254 else sc)
            codes = np.array([quant_scalar(int(xb), sc) for xb in seg],
                             dtype=np.uint8)
        scales[b] = sc
        out[b * block:(b + 1) * block] = codes
    return out, scales


# ---------------------------------------------------------------------------
# vectorised implementation (must agree with the scalar one bit for bit)
# ---------------------------------------------------------------------------


def bits_to_float(bits) -> np.ndarray:
    return np.asarray(bits, dtype=np.uint32).view(np.float32).astype(np.float64)


def float_to_bits(vals) -> np.ndarray:
    return np.asarray(vals, dtype=np.float32).view(np.uint32)


def quant_block(bits: np.ndarray, block: int = 32):
    """Vectorised Block(): FP32 bit patterns -> (E4M3 codes, E8M0 scales).

    ``bits`` is a flat uint32 array whose length is a multiple of ``block``.
    """
    bits = np.asarray(bits, dtype=np.uint32)
    nb = bits.size // block
    xb = bits.reshape(nb, block)

    s = (xb >> 31) & 1
    ef = (xb >> 23) & 0xFF
    mf = xb & 0x7FFFFF

    vals = bits_to_float(xb)
    amax = np.max(np.abs(vals), axis=1)

    with np.errstate(divide="ignore", invalid="ignore"):
        kfloor = np.floor(np.log2(np.maximum(amax, 1e-300)))
    sc = np.where(amax == 0.0, 0, kfloor + 119)
    sc = np.clip(sc, 0, 254).astype(np.int64)
    zero_block = amax == 0.0

    normal = ef > 0
    sig = np.where(normal, (1 << 23) | mf, mf).astype(np.int64)
    p = np.where(normal, 23, 0).astype(np.int64)
    sub = ~normal & (mf != 0)
    if sub.any():
        p = np.where(sub, np.floor(np.log2(np.maximum(mf, 1))).astype(np.int64), p)
    e = np.where(normal, ef.astype(np.int64) - 150, -149)

    k = p + e + 127 - sc[:, None]
    sat = k > 8

    top = np.where(k < -6, k + 9, 3)
    sh = np.clip(p - top, 0, 25)

    r = sig >> sh
    g = (sig >> np.maximum(sh - 1, 0)) & 1
    st = (sig & ((1 << np.maximum(sh - 1, 0)) - 1)) != 0
    rnd = np.where(sh > 0, g & ((st | (r & 1)).astype(np.int64)), 0)
    r = r + rnd

    nseg = k >= -6
    c = (r == 16).astype(np.int64)
    e4 = k + 7 + c
    f = r & 7
    over = (e4 > 15) | ((e4 == 15) & (f > 6))
    m_norm = np.where(over, 0x7E, (e4 << 3) | f)
    m_sub = np.where(r >= 8, 0x08, r)
    m = np.where(nseg, m_norm, m_sub).astype(np.int64)

    m = np.where(sat, 0x7E, m)
    code = ((s << 7) | m).astype(np.uint8)

    zero_elem = (ef == 0) & (mf == 0)
    code = np.where(zero_elem, (s << 7).astype(np.uint8), code)

    code = np.where(zero_block[:, None], (s << 7).astype(np.uint8), code)
    return code.reshape(-1), sc.astype(np.uint8)


def dequant_block(codes: np.ndarray, scales: np.ndarray, block: int = 32):
    """E4M3 codes + E8M0 scales -> float64 values (the round trip back to FP32)."""
    from .codec import fp8_to_float

    codes = np.asarray(codes, dtype=np.uint8)
    scales = np.asarray(scales, dtype=np.uint8)
    val = fp8_to_float(codes, "E4M3").astype(np.float64)
    sc = np.repeat(scales.astype(np.float64), block)
    scale = np.where(sc == 255, 0.0, np.exp2(sc - 127.0))
    return val * scale
