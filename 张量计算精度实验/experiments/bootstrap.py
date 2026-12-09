"""Bootstrap confidence intervals for representative P99 differences."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .metrics import fp32_bits_value
from .reference import ref_to_float

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "results" / "raw" / "core" / "core_D4_E4M3_K4096"
OUT = ROOT / "results" / "processed" / "bootstrap.json"


def rel_errors(bits, refs, tau=1e-12, eps=1e-30):
    ref = np.array([ref_to_float(S, E) for S, E in refs])
    out, _, _ = fp32_bits_value(bits)
    mask = np.isfinite(ref) & np.isfinite(out) & (np.abs(ref) >= tau)
    return np.abs(out[mask] - ref[mask]) / np.maximum(np.abs(ref[mask]), eps)


def main():
    z = np.load(CASE / "outputs.npz")
    cfg = json.loads((CASE / "configs.json").read_text(encoding="utf-8"))
    ids = [c["cid"] for c in cfg]
    rz = np.load(ROOT / "results" / "inputs" / "core_D4_E4M3_K4096" / "reference.npz")
    refs = [(int(s), int(e)) for s, e in zip(rz["S_ref"], rz["E_ref"])]
    picks = ["3.2", "3.3_pw24", "3.4_pw24", "3.8_pw24_aw36"]
    errs = {cid: rel_errors(z["bits"][ids.index(cid)], refs) for cid in picks}

    rng = np.random.default_rng(20261202)
    n = len(errs["3.2"])
    res = {}
    for cid, e in errs.items():
        vals = []
        for _ in range(1000):
            idx = rng.integers(0, n, n)
            vals.append(np.percentile(e[idx], 99))
        res[cid] = dict(p99=float(np.percentile(e, 99)),
                        ci_lo=float(np.percentile(vals, 2.5)),
                        ci_hi=float(np.percentile(vals, 97.5)))
    # paired difference 3.3 - 3.4
    d = errs["3.3_pw24"] - errs["3.4_pw24"]
    vals = []
    for _ in range(1000):
        idx = rng.integers(0, n, n)
        vals.append(np.percentile(errs["3.3_pw24"][idx], 99) -
                    np.percentile(errs["3.4_pw24"][idx], 99))
    res["diff_3.3_minus_3.4"] = dict(
        point=float(np.percentile(errs["3.3_pw24"], 99) - np.percentile(errs["3.4_pw24"], 99)),
        ci_lo=float(np.percentile(vals, 2.5)), ci_hi=float(np.percentile(vals, 97.5)))
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
