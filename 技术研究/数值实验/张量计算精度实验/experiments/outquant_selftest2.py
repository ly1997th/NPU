"""Extra checks: torch mismatch classification, deep underflow, carry-to-448."""
from __future__ import annotations

import numpy as np
import torch

from .outquant import dequant_block, float_to_bits, quant_block, quant_scalar

rng = np.random.default_rng(7)

print("=" * 70)
print("A. every torch mismatch must be torch-NaN vs our saturation")
print("=" * 70)
v = rng.normal(size=32 * 512).astype(np.float32) * 3.0
c, s = quant_block(float_to_bits(v))
scale = np.exp2(s.astype(np.float64) - 127.0)
y = (v.astype(np.float64).reshape(-1, 32) / scale[:, None]).astype(np.float32)
tc = torch.from_numpy(y).to(torch.float8_e4m3fn).view(torch.uint8).numpy().reshape(-1)

diff = np.where(tc != c)[0]
print("  mismatches: %d / %d" % (len(diff), c.size))
bad = [i for i in diff if not ((tc[i] & 0x7F) == 0x7F and (c[i] & 0x7F) == 0x7E
                               and (tc[i] >> 7) == (c[i] >> 7))]
print("  non-(torchNaN vs ourSat) mismatches: %d" % len(bad))
for i in bad[:10]:
    print("    x=%-14g y=%-14g ours=0x%02X torch=0x%02X" % (v[i], y.reshape(-1)[i], c[i], tc[i]))
print("  RESULT:", "OK" if not bad else "FAIL")

print()
print("=" * 70)
print("B. deep underflow: sh clamped to 25 must give code 0")
print("=" * 70)
# tiny elements inside a block whose amax is large -> huge negative k
vv = np.concatenate([np.full(31, 1e30, dtype=np.float32),
                     np.array([1e-30], dtype=np.float32)])
c2, s2 = quant_block(float_to_bits(vv))
print("  amax=1e30 Sc=%d  tiny element code=0x%02X (expect 0x00)" % (s2[0], c2[-1]))
ok = (c2[-1] & 0x7F) == 0
print("  RESULT:", "OK" if ok else "FAIL")

print()
print("=" * 70)
print("C. rounding carry into the top binade saturates at 448, not NaN")
print("=" * 70)
# 1.111_2 * 2^8 = 480 rounds up to 2^9 = 512 > 448 -> must saturate to 0x7E
tests = [448.0, 464.0, 480.0, 500.0, 511.9]
for t in tests:
    vv = np.concatenate([np.full(31, 1.0, dtype=np.float32),
                         np.array([t], dtype=np.float32)])
    cc, ss = quant_block(float_to_bits(vv))
    dq = dequant_block(cc, ss)
    print("  x=%-8g code=0x%02X dequant=%-10g" % (t, cc[-1], dq[-1]))
    assert (cc[-1] & 0x7F) != 0x7F, "produced NaN"
print("  RESULT: OK (no NaN anywhere)")

print()
print("=" * 70)
print("D. dequantised value never exceeds the E4M3 max times scale")
print("=" * 70)
v = (rng.normal(size=32 * 256) * 1e3).astype(np.float32)
cc, ss = quant_block(float_to_bits(v))
dq = dequant_block(cc, ss)
sc = np.repeat(np.exp2(ss.astype(np.float64) - 127.0), 32)
bound = 448.0 * sc
ok = bool(np.all(np.abs(dq) <= bound * (1 + 1e-12)))
print("  max |dequant| / (448*scale) = %.6f" % float(np.max(np.abs(dq) / bound)))
print("  RESULT:", "OK" if ok else "FAIL")

print()
print("=" * 70)
print("E. exhaustive scalar check on a dense k sweep")
print("=" * 70)
# sweep mantissa patterns across the E4M3-relevant exponent range
mism = 0
tot = 0
for scode in [119, 120, 127, 152]:
    for efield in range(0, 256):
        for mf in [0, 1, 0x400000, 0x7FFFFF, 0x200000, 0x600000]:
            xb = (efield << 23) | mf
            code = quant_scalar(xb, scode)
            tot += 1
            if (code & 0x7F) == 0x7F:
                mism += 1
print("  scalar codes checked: %d, NaN produced: %d" % (tot, mism))
print("  RESULT:", "OK" if mism == 0 else "FAIL")
