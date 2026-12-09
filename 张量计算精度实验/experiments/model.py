"""Eight MAC schemes (scalar golden and vectorised building blocks).

The scalar routines are the reference implementation.  Vectorised
routines are added for the experiment runner and must agree bit-for-bit.
"""
from __future__ import annotations

import numpy as np

from .codec import FORMATS, decode_codes


# ---------------------------------------------------------------------------
# rounding primitives
# ---------------------------------------------------------------------------

def bitlen(x: int) -> int:
    return abs(x).bit_length()


def rne_p(S: int, E: int, p: int):
    """Round S*2^E to p significant bits, ties-to-even.

    Returns (sign, mag, e) with mag in [2^(p-1), 2^p).
    """
    if S == 0:
        return 0, 0, 0
    sign = -1 if S < 0 else 1
    mag = abs(S)
    L = mag.bit_length()
    if L > p:
        k = L - p
        q, r = divmod(mag, 1 << k)
        half = 1 << (k - 1)
        if r > half or (r == half and (q & 1)):
            q += 1
        e = E + k
        if q == (1 << p):
            q >>= 1
            e += 1
    else:
        q = mag << (p - L)
        e = E - (p - L)
    return sign, q, e


def shift_rne(mag: int, d: int) -> int:
    """RNE(mag / 2^d), d may be negative (exact left shift)."""
    if d <= 0:
        return mag << (-d)
    q, r = divmod(mag, 1 << d)
    half = 1 << (d - 1)
    if r > half or (r == half and (q & 1)):
        q += 1
    return q


def shift_trunc(mag: int, d: int) -> int:
    return mag >> d if d >= 0 else mag << (-d)


# ---------------------------------------------------------------------------
# final FP32 encoder
# ---------------------------------------------------------------------------

def encode_fp32(S: int, E: int, overflow_mode: str = "inf"):
    """Encode S*2^E to FP32 bits.

    Returns (bits, flags) where flags is a dict with overflow/underflow/zero.
    """
    flags = dict(overflow=False, underflow=False, zero=False)
    if S == 0:
        flags["zero"] = True
        return 0x00000000, flags
    sign = 1 if S < 0 else 0
    mag = abs(S)
    L = mag.bit_length()
    exp_msb = E + L - 1  # floor(log2(value))

    # normal range candidate: round to 24 significant bits
    sg, q, e = rne_p(mag, E, 24)
    # rne_p returns sign +1; q in [2^23,2^24), value q*2^e
    biased = e + 23 + 127

    if biased > 254:
        flags["overflow"] = True
        if overflow_mode == "sat":
            bits = (sign << 31) | (0xFE << 23) | ((1 << 23) - 1)
        else:
            bits = (sign << 31) | (0xFF << 23)
        return bits, flags

    if biased >= 1:
        frac = q - (1 << 23)
        bits = (sign << 31) | (biased << 23) | (frac & ((1 << 23) - 1))
        return bits, flags

    # subnormal / underflow: value / 2^-149 = mag * 2^(E+149)
    shift = E + 149
    if shift >= 0:
        qsub = mag << shift
    else:
        k = -shift
        qsub, r = divmod(mag, 1 << k)
        half = 1 << (k - 1)
        if r > half or (r == half and (qsub & 1)):
            qsub += 1
    if qsub == 0:
        flags["underflow"] = True
        flags["zero"] = True
        return (sign << 31), flags
    if qsub >= (1 << 23):
        # rounded up to the smallest normal
        bits = (sign << 31) | (1 << 23)
        return bits, flags
    flags["underflow"] = True
    bits = (sign << 31) | qsub
    return bits, flags


# ---------------------------------------------------------------------------
# block construction (scalar)
# ---------------------------------------------------------------------------

def block_list(P, C, alpha, beta, fmt, mode, pw):
    """P,C: (nb,16) for one case.  Returns list of (A, e, valid)."""
    mb = FORMATS[fmt]["mb"]
    ob = FORMATS[fmt]["ob"]
    off = ob + mb
    wP = 2 * (mb + 1)
    off_ref = 2 * off if mode == "exact" else 2 * off - (wP - pw)
    out = []
    nb = P.shape[0]
    for b in range(nb):
        a = int(alpha[b // 2]) if b // 2 < len(alpha) else 255
        bt = int(beta[b // 2]) if b // 2 < len(beta) else 255
        mask = P[b] != 0
        if a == 255 or bt == 255 or not np.any(mask):
            out.append((0, 0, False))
            continue
        if mode == "exact":
            cmin = int(C[b][mask].min())
            A = 0
            for p, c in zip(P[b][mask].tolist(), C[b][mask].tolist()):
                A += int(p) << (int(c) - cmin)
            cref = cmin
        else:
            cmax = int(C[b][mask].max())
            A = 0
            for p, c in zip(P[b][mask].tolist(), C[b][mask].tolist()):
                d = cmax - int(c) + (wP - pw)
                q = shift_rne(abs(int(p)), d) if mode == "rne" else shift_trunc(abs(int(p)), d)
                A += q if p > 0 else -q
            cref = cmax
        h = a + bt - 254
        e = cref - off_ref + h
        out.append((A, e, True))
    return out


# ---------------------------------------------------------------------------
# block-inter accumulators (scalar golden)
# ---------------------------------------------------------------------------

def fixed_accumulate(blocks):
    d = 0
    for A, e, valid in blocks:
        if valid and A != 0:
            d = max(d, -e)
    S = 0
    for A, e, valid in blocks:
        if valid and A != 0:
            S += A << (e + d)
    return S, -d


def fpacc_accumulate(blocks, aw):
    acc = None
    for A, e, valid in blocks:
        if not valid or A == 0:
            continue
        sign, mag, be = rne_p(A, e, aw + 1)
        if acc is None:
            acc = (sign, mag, be)
            continue
        sa, ma, ea = acc
        E0 = min(ea, be)
        S = ((sa * ma) << (ea - E0)) + ((sign * mag) << (be - E0))
        if S == 0:
            acc = None
            continue
        acc = rne_p(S, E0, aw + 1)
    return acc


def tc_grs(small: int, d: int):
    """Split `small` for an alignment right shift of d bits.

    The shift is a **two's-complement arithmetic right shift** (floor), and the
    discarded bits are reduced to one guard bit plus one sticky bit:

        S_keep = floor(small / 2^d)
        GRD    = bit (d-1) of small
        STK    = OR of bits [0, d-2] of small

    Conventions required by 3.8.1/3.9.1: d == 0 returns (small, 0, 0) and
    d == 1 has no sticky bit.  When d has been capped to the operand width the
    sticky bit covers every magnitude bit, so the whole operand collapses into
    the sticky and the contribution rounds to zero.
    """
    if d <= 0:
        return small, 0, 0
    keep = small >> d
    grd = (small >> (d - 1)) & 1
    stk = 1 if (small & ((1 << (d - 1)) - 1)) else 0
    return keep, grd, stk


def tc_corr(keep: int, grd: int, stk: int) -> int:
    """Carry-in that turns the floor shift into a signed RNE.

    corr = GRD & (STK | S_keep[0]); adding it to the floor-shifted value yields
    Q_k(x) = sgn(x)*RNE(|x|/2^k), i.e. round-half-to-even of the exact dyadic
    value x/2^k.  This is the only place where a negative operand is allowed to
    use an arithmetic right shift.
    """
    return grd & (stk | (keep & 1))


def tc_shift_cap(small: int, aw: int) -> int:
    """Cap for the alignment shift of `small`.

    With aw >= pw+3 the operand fits in aw+2 bits and the cap is exactly aw+2,
    as stated in 3.8.1/3.9.1.  The golden is bit-width agnostic, so an operand
    wider than aw+2 bits still needs a wider cap for the shifted-out operand to
    collapse to zero; bitlen+1 is the smallest cap with that property.
    """
    return max(aw + 2, bitlen(small) + 1)


def tcadd_step(R: int, eR: int, A: int, e: int, aw: int):
    """One TCacc step, aligning to E = max(eR, e) and shifting the *smaller*
    exponent operand to the right.

    Returns (R', eR') with R' a normalised aw+2-bit two's-complement integer
    (|R'| in [2^aw, 2^(aw+1))), or (0, 0) when the sum cancels exactly.

    Steps (3.8.1 / 3.9.1):
      1. E = max(e_b, e_R); d = min(|e_b - e_R|, aw+2); arithmetic right shift of
         the smaller-exponent operand, collecting GRD/STK.
      2. corr = GRD & (STK | S_keep[0]) enters the aw+3-bit adder as carry-in.
      3. ovf = bit[aw+2] ^ bit[aw+1] -> right shift 1 bit and e+1; otherwise a
         sign-aware CLZ left shift.
      4. corr_r = S[0] & S[1] repairs the right-normalisation shift.
    """
    if R == 0:
        # Seed: the first block enters unnormalised; no alignment, no rounding.
        # Equivalent to the circuit's S_acc == 0 special case.
        return A, e

    E = max(eR, e)
    if e < eR:
        small, large = A, R
    else:
        small, large = R, A

    d = min(abs(e - eR), tc_shift_cap(small, aw))
    keep, grd, stk = tc_grs(small, d)
    S = large + keep + tc_corr(keep, grd, stk)
    if S == 0:
        return 0, 0

    L = bitlen(S)
    if L > aw + 1:
        # ovf: right-normalise by j bits (j == 1 with aw >= pw+3, where it is
        # exactly bit[aw+2] ^ bit[aw+1] on the aw+3-bit adder) and repair the
        # shift with corr_r = S[0] & S[1].
        j = L - (aw + 1)
        keep, grd, stk = tc_grs(S, j)
        S = keep + tc_corr(keep, grd, stk)
        E += j
        if bitlen(S) > aw + 1:
            # corr_r carried into 2^(aw+1); the bit shifted out is 0, so this
            # second shift is exact.
            S >>= 1
            E += 1
    else:
        # sign-aware CLZ: exact left shift, no rounding
        k = aw + 1 - L
        S <<= k
        E -= k
    return S, E


def tcacc_accumulate(blocks, aw):
    acc = None
    for A, e, valid in blocks:
        if not valid or A == 0:
            continue
        if acc is None:
            acc = (A, e)
            continue
        R, eR = acc
        R2, e2 = tcadd_step(R, eR, A, e, aw)
        acc = None if R2 == 0 else (R2, e2)
    return acc


def scheme_case(P, C, alpha, beta, fmt, mode, inter, pw, aw, overflow_mode="inf"):
    blocks = block_list(P, C, alpha, beta, fmt, mode, pw)
    if inter == "fixed":
        S, exp2 = fixed_accumulate(blocks)
        return encode_fp32(S, exp2, overflow_mode)
    if inter == "fpacc":
        acc = fpacc_accumulate(blocks, aw)
        if acc is None:
            return 0x00000000, dict(overflow=False, underflow=False, zero=True)
        sign, mag, e = acc
        return encode_fp32(sign * mag, e, overflow_mode)
    if inter == "tcacc":
        acc = tcacc_accumulate(blocks, aw)
        if acc is None:
            return 0x00000000, dict(overflow=False, underflow=False, zero=True)
        R, eR = acc
        return encode_fp32(R, eR, overflow_mode)
    raise ValueError(inter)
