"""Effective sample size via moving-block bootstrap on S1 per-case errors."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .bootstrap import rel_errors
from .reference import ref_to_float

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw" / "core"
OUT = ROOT / "results" / "processed" / "ess.json"
CONFIGS = ["3.3_pw24", "3.4_pw24", "3.8_pw24_aw36", "3.9_pw24_aw36"]
BLOCKS = (8, 16, 32, 64)
B = 1000


def _bootstrap_stats(e, rng, block=None):
    n = len(e)
    nblocks = int(np.ceil(n / block)) if block else None
    means, p99s = [], []
    for _ in range(B):
        if block is None:
            idx = rng.integers(0, n, n)
        else:
            starts = rng.integers(0, n - block + 1, nblocks)
            idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
        v = e[idx]
        means.append(float(np.mean(v)))
        p99s.append(float(np.percentile(v, 99)))
    return np.var(means, ddof=1), np.var(p99s, ddof=1)


def main():
    rng = np.random.default_rng(20261202)
    rows = []
    for cdir in sorted(RAW.glob("core_*")):
        cs = cdir.name
        z = np.load(cdir / "outputs.npz")
        cfg = json.loads((cdir / "configs.json").read_text(encoding="utf-8"))
        ids = [c["cid"] for c in cfg]
        rz = np.load(ROOT / "results" / "inputs" / cs / "reference.npz")
        refs = [(int(s), int(e)) for s, e in zip(rz["S_ref"], rz["E_ref"])]
        for cid in CONFIGS:
            if cid not in ids:
                continue
            e = rel_errors(z["bits"][ids.index(cid)], refs)
            n = len(e)
            var_iid_mean, var_iid_p99 = _bootstrap_stats(e, rng, None)
            row = dict(case_set=cs, cid=cid, n=n,
                       mean=float(np.mean(e)), p99=float(np.percentile(e, 99)),
                       var_iid_mean=float(var_iid_mean),
                       var_iid_p99=float(var_iid_p99))
            for L in BLOCKS:
                vm, vp = _bootstrap_stats(e, rng, L)
                row[f"ess_mean_L{L}"] = float(n * var_iid_mean / vm) if vm > 0 else float(n)
                row[f"ess_p99_L{L}"] = float(n * var_iid_p99 / vp) if vp > 0 else float(n)
            rows.append(row)
            print(cs, cid, row["ess_mean_L32"], row["ess_p99_L32"], flush=True)
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print("written", OUT)


if __name__ == "__main__":
    main()
