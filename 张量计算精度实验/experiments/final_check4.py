"""Spot-check order probe, adversarial, ESS, NMSE, cross-layer claims."""
import json
from pathlib import Path

P = Path("results/processed")

print("=== order probe (claims: 3.8 2432/4096, 3.9 2445/4096; P99 2.623e-06/2.685e-06 "
      "-> 2.952e-06/3.002e-06; L2 6.693e-08/7.782e-08 -> 6.503e-08/7.630e-08) ===")
d = json.loads((P / "order_probe.json").read_text(encoding="utf-8"))
print("type", type(d).__name__)
if isinstance(d, list):
    for r in d:
        print("  ", json.dumps(r, ensure_ascii=False))
else:
    print("  keys", list(d.keys()))
    print(json.dumps(d, ensure_ascii=False)[:2500])

print()
print("=== ESS (claims: median 8374 range 6967-9220 block32; P99 median 8001 range 6402-13063) ===")
d = json.loads((P / "ess.json").read_text(encoding="utf-8"))
print("type", type(d).__name__)
print(json.dumps(d, ensure_ascii=False)[:2500])

print()
print("=== NMSE ext (claims: quant 1.404e-03/1.954e-04/7.825e-04; acc 6.281e-16-6.366e-15; "
      "ratio 2.21e11-2.24e12) ===")
d = json.loads((P / "nmse_ext.json").read_text(encoding="utf-8"))
for r in d:
    print("  %-14s %-8s n=%-6s quant=%.4e acc=%.4e total=%.4e ratio=%.3e"
          % (r["data"], r["cid"], r["n"], r["nmse_quant"], r["nmse_acc"],
             r["nmse_total"], r["nmse_quant"] / r["nmse_acc"] if r["nmse_acc"] else 0))
