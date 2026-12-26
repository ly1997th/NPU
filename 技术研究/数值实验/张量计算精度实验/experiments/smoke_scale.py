"""End-to-end smoke test for scale_runner on a tiny synthetic case set.

Runs in a throw-away directory (SCALE_RAW / SCALE_INPUTS) so the real results
tree is untouched.
"""
from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path

_TMP = Path(tempfile.gettempdir()) / "scale_smoke_fixed"
os.environ["SCALE_RAW"] = str(_TMP / "raw")
os.environ["SCALE_INPUTS"] = str(_TMP / "inputs")

import numpy as np  # noqa: E402

import experiments.scale_runner as sr  # noqa: E402
from experiments.data import load_inputs  # noqa: E402
from experiments.model import scheme_case  # noqa: E402
from experiments.reference import product_arrays  # noqa: E402


def main():
    import shutil
    # a fixed path is required: spawned children re-import this module and must
    # resolve the same SCALE_* directories as the parent
    shutil.rmtree(_TMP, ignore_errors=True)
    _TMP.mkdir(parents=True, exist_ok=True)
    sr.CHUNK_MAX = 64          # force several case chunks
    sr.UNIT_SECONDS = 0.1      # force several config groups
    cs = sr.CaseSet("_smoke", "_smoke", "D1", "E4M3", 300, 1024, "repr")
    csid, n, k = sr.prepare_inputs(cs)
    print("prepared", csid, n, k)
    chunks = sr.case_chunks(n, k)
    groups = sr.config_groups(cs.configs, chunks[0][1] - chunks[0][0], k)
    print("chunks", chunks)
    print("groups", groups)
    assert len(chunks) > 1 and len(groups) > 1

    t0 = time.time()
    sr.run_case_set(cs, workers=4)
    print(f"first run {time.time()-t0:.1f}s")

    rdir = sr.RAW / "_smoke" / csid
    with np.load(rdir / "outputs.npz") as z:
        bits0 = z["bits"].copy()
    cfg = json.loads((rdir / "configs.json").read_text(encoding="utf-8"))
    met = json.loads((rdir / "metrics.json").read_text(encoding="utf-8"))
    with np.load(sr.INPUTS / csid / "reference.npz") as rz:
        nref = len(rz["S_ref"])
    print("bits", bits0.shape, bits0.dtype)
    print("configs", len(cfg), "metrics", len(met), "refs", nref)
    assert bits0.shape == (len(cfg), n)
    assert len(met) == len(cfg)
    assert all(m["n"] == n for m in met)

    t1 = time.time()
    sr.run_case_set(cs, workers=4)
    print(f"resume {time.time()-t1:.1f}s (expected ~0)")

    # interrupt simulation: drop metrics + one part, rerun
    (rdir / "metrics.json").unlink()
    part = sorted((rdir / "parts").glob("c_*.npz"))[0]
    part.unlink()
    t2 = time.time()
    sr.run_case_set(cs, workers=4)
    print(f"resume after losing one part {time.time()-t2:.1f}s")
    with np.load(rdir / "outputs.npz") as z2:
        bits1 = z2["bits"].copy()
    assert np.array_equal(bits0, bits1), "resumed output differs"

    cx, cw, alpha, beta = load_inputs(sr.INPUTS / csid)
    P, C = product_arrays(cx, cw, "E4M3")
    Pr, Cr = P.reshape(n, -1, 16), C.reshape(n, -1, 16)
    bad = 0
    for ci, c in enumerate(cfg):
        for i in range(n):
            b, _ = scheme_case(Pr[i], Cr[i], alpha[i], beta[i], "E4M3",
                               c["mode"], c["inter"], c["pw"], c["aw"])
            if int(b) != int(bits0[ci, i]):
                bad += 1
    print("serial cross-check mismatches:", bad)
    assert bad == 0
    print("smoke OK ->", _TMP)


if __name__ == "__main__":
    main()
