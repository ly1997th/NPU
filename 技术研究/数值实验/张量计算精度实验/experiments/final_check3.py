"""Spot-check report numeric claims against disk."""
import json
from pathlib import Path

RAW = Path("results/raw")


def load(stage, cs):
    return json.loads((RAW / stage / cs / "metrics.json").read_text(encoding="utf-8"))


def pick(ms, scheme, pw, aw):
    for m in ms:
        if m["scheme"] == scheme and m["pw"] == pw and m["aw"] == aw:
            return m
    return None


print("=== claim: core n=8192 3.2 P99 = 5.58e-08 / 5.62e-08 / 5.33e-08 / 5.31e-08 "
      "/ 5.46e-08 / 5.73e-08 / 5.49e-08 / 5.68e-08 (table 8-2) ===")
for cs in ["core_D1_E4M3_K4096", "core_D1_E5M2_K4096", "core_D4_E4M3_K4096",
           "core_D4_E5M2_K4096", "core_DS20_E4M3_K5120", "core_DS20_E5M2_K5120",
           "core_GLM40_E4M3_K6144", "core_GLM40_E5M2_K6144"]:
    ms = load("core", cs)
    m = pick(ms, "3.2", 0, 0)
    print("  %-24s n=%d p99=%.3e" % (cs, m["n"], m["rel_p99"]))

print()
print("=== claim: deep D4/E4M3 3.8 P99 2.78e-06, 3.6 1.67e-06; ULP max "
      "3.3/3.6=4468, 3.4/3.7=12104, 3.8=12800, 3.9=29184 ===")
ms = load("deep", "deep_D4_E4M3_K4096")
for m in ms:
    print("  %-5s pw=%-3d aw=%-3d p99=%.4e ulpmax=%-8.0f absmax=%.4e"
          % (m["scheme"], m["pw"], m["aw"], m["rel_p99"], m["ulp_max"], m["abs_max"]))

print()
print("=== claim: 3.8/3.9 vs 3.6/3.7 P99 ratio 1.53 - 6.59 ===")
for cs in ["deep_D1_E4M3_K4096", "deep_D1_E5M2_K4096", "deep_D4_E4M3_K4096",
           "deep_D4_E5M2_K4096", "deep_DS20_E4M3_K5120", "deep_DS20_E5M2_K5120",
           "deep_GLM40_E4M3_K6144", "deep_GLM40_E5M2_K6144"]:
    ms = load("deep", cs)
    d = {(m["scheme"], m["pw"], m["aw"]): m for m in ms}
    g = d[("3.6", 24, 36)]["rel_p99"]
    h = d[("3.7", 24, 36)]["rel_p99"]
    a = d[("3.8", 24, 36)]["rel_p99"]
    b = d[("3.9", 24, 36)]["rel_p99"]
    print("  %-24s 3.8/3.6=%.2f 3.9/3.7=%.2f" % (cs, a / g, b / h))

print()
print("=== claim: P99 512 -> 8192 -> 65536 for D4/E4M3 3.3 pw24 = 1.00e-06/1.58e-06/1.67e-06 ===")
ms = load("core", "core_D4_E4M3_K4096")
m = pick(ms, "3.3", 24, 0)
print("  core  n=%d 3.3 pw24 p99=%.4e" % (m["n"], m["rel_p99"]))
ms = load("deep", "deep_D4_E4M3_K4096")
m = pick(ms, "3.3", 24, 0)
print("  deep  n=%d 3.3 pw24 p99=%.4e" % (m["n"], m["rel_p99"]))
