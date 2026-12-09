"""Self-check for outquant.py: bit-exactness, boundary semantics, round trip."""
from __future__ import annotations

import numpy as np

from .outquant import (bits_to_float, block_scalar, dequant_block, float_to_bits,
                       quant_block, quant_scalar)

rng = np.random.default_rng(20261208)
fails = 0


def check(name, cond, extra=""):
    global fails
    if cond:
        print("  OK   %s %s" % (name, extra))
    else:
        fails += 1
        print("  FAIL %s %s" % (name, extra))


print("=" * 70)
print("1. vectorised vs scalar, random FP32 values")
print("=" * 70)
for trial, (lo, hi) in enumerate([(-1e3, 1e3), (-1e-6, 1e-6), (-1e30, 1e30),
                                  (-1e-30, 1e-30)]):
    v = rng.uniform(lo, hi, size=32 * 64).astype(np.float32)
    v[0] = np.float32(hi)
    b = float_to_bits(v)
    cv, sv = quant_block(b)
    cs, ss = block_scalar(b)
    check("trial %d (%g..%g)" % (trial, lo, hi),
          np.array_equal(cv, cs) and np.array_equal(sv, ss),
          "codes %s scales %s" % (np.array_equal(cv, cs), np.array_equal(sv, ss)))

print()
print("=" * 70)
print("2. special and boundary values")
print("=" * 70)
specials = [0.0, -0.0, 1.0, -1.0, 448.0, -448.0, 449.0, 512.0, 256.0,
            1e-9, -1e-9, 1.17549435e-38, 5e-45, 3.4028235e38, 1e30]
v = np.array(specials, dtype=np.float32)
v = np.concatenate([v, np.zeros(32 - len(v), dtype=np.float32)])
b = float_to_bits(v)
cv, sv = quant_block(b)
cs, ss = block_scalar(b)
check("specials vec==scalar", np.array_equal(cv, cs) and np.array_equal(sv, ss))
print("     amax=%g  Sc=%d  scale=2^%d" % (float(np.max(np.abs(v))), sv[0], int(sv[0]) - 127))
for x, c in zip(specials, cv[:len(specials)]):
    print("     %-14g -> 0x%02X" % (x, c))

print()
print("  never NaN (0x7F / 0xFF):", not np.any((cv & 0x7F) == 0x7F))
check("no NaN code produced", not np.any((cv & 0x7F) == 0x7F))

print()
print("=" * 70)
print("3. saturation and all-zero block")
print("=" * 70)
# amax/scale must land in [256, 512)
for a in [1.0, 3.0, 448.0, 500.0, 1e10, 1e-10]:
    vv = np.full(32, a, dtype=np.float32)
    c, s = quant_block(float_to_bits(vv))
    ratio = a / np.exp2(float(s[0]) - 127.0)
    check("amax/scale in [256,512) for a=%g" % a, 256.0 <= ratio < 512.0,
          "ratio=%.4f Sc=%d" % (ratio, s[0]))

vz = np.zeros(32, dtype=np.float32)
c, s = quant_block(float_to_bits(vz))
check("all-zero block -> Sc=0, codes 0", s[0] == 0 and np.all(c == 0))

print()
print("=" * 70)
print("4. saturating element -> 0x7E (never 0x7F)")
print("=" * 70)
vv = np.concatenate([np.full(31, 1.0, dtype=np.float32),
                     np.array([1e6], dtype=np.float32)])
c, s = quant_block(float_to_bits(vv))
check("huge element saturates to 0x7E", c[-1] == 0x7E, "code=0x%02X" % c[-1])

print()
print("=" * 70)
print("5. round trip: dequant(quant(x)) vs x")
print("=" * 70)
v = rng.normal(size=32 * 256).astype(np.float32)
c, s = quant_block(float_to_bits(v))
dq = dequant_block(c, s)
rel = np.abs(dq - v.astype(np.float64)) / np.maximum(np.abs(v), 1e-300)
print("     rel p50=%.3e p99=%.3e max=%.3e" % (np.quantile(rel, .5),
                                               np.quantile(rel, .99), rel.max()))
check("relative round-trip error below 2^-3 (E4M3 has 3 mantissa bits)",
      rel.max() < 0.125, "max=%.4f" % rel.max())

print()
print("=" * 70)
print("6. cross-check against torch E4M3 cast on y = x/scale")
print("=" * 70)
try:
    import torch
    v = rng.normal(size=32 * 256).astype(np.float32) * 3.0
    c, s = quant_block(float_to_bits(v))
    scale = np.exp2(s.astype(np.float64) - 127.0)
    y = v.astype(np.float64).reshape(-1, 32) / scale[:, None]
    ty = torch.from_numpy(y.astype(np.float32))
    tc = ty.to(torch.float8_e4m3fn).view(torch.uint8).numpy().reshape(-1)
    same = np.sum(tc == c)
    print("     torch E4M3 cast agreement: %d / %d" % (same, c.size))
    check("agrees with torch on >= 99%% of elements", same >= 0.99 * c.size,
          "%.2f%%" % (100.0 * same / c.size))
    if same != c.size:
        idx = np.where(tc != c)[0][:8]
        for i in idx:
            print("       x=%-14g ours=0x%02X torch=0x%02X"
                  % (v[i], c[i], tc[i]))
except ImportError:
    print("     torch unavailable, skipped")

print()
print("=" * 70)
print("FAILURES:", fails)
print("=" * 70)
