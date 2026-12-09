"""Extend the core scan with aw=26..29 (separate aw_ext stage)."""
from __future__ import annotations

import json
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np

from .analysis import load  # noqa: F401  (kept for symmetry)
from .data import load_inputs
from .metrics import compute_metrics
from .model import scheme_case
from .reference import product_arrays, ref_to_float
from .runner import Config

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "results" / "inputs"
RAW = ROOT / "results" / "raw" / "aw_ext"

PW = list(range(20, 29))
AW_NEW = list(range(26, 30))


def new_configs():
    out = []
    for aw in AW_NEW:
        out.append(Config(f"3.5_aw{aw}", "3.5", "exact", "fpacc", 0, aw))
    for s, mode, inter in [
        ("3.6", "rne", "fpacc"),
        ("3.7", "trunc", "fpacc"),
        ("3.8", "rne", "tcacc"),
        ("3.9", "trunc", "tcacc"),
    ]:
        for pw in PW:
            for aw in AW_NEW:
                if s in ("3.8", "3.9") and aw < pw + 3:
                    continue
                out.append(Config(f"{s}_pw{pw}_aw{aw}", s, mode, inter, pw, aw))
    return out


def main():
    cfgs = new_configs()
    print("new configs", len(cfgs), flush=True)
    for cdir in sorted(INPUTS.glob("core_*")):
        cs = cdir.name
        outdir = RAW / cs
        if (outdir / "outputs.npz").exists():
            print("skip", cs, flush=True)
            continue
        outdir.mkdir(parents=True, exist_ok=True)
        z = load_inputs(cdir)
        cx, cw, alpha, beta = z
        rz = np.load(cdir / "reference.npz")
        refs = [(int(s), int(e)) for s, e in zip(rz["S_ref"], rz["E_ref"])]
        N, K = cx.shape
        fmt = "E4M3" if "_E4M3_" in cs else "E5M2"
        P, C = product_arrays(cx, cw, fmt)
        Pr, Cr = P.reshape(N, -1, 16), C.reshape(N, -1, 16)
        t0 = time.time()
        bits = np.zeros((len(cfgs), N), dtype=np.uint32)
        flags = {k: np.zeros((len(cfgs), N), dtype=np.uint8)
                 for k in ("overflow", "underflow", "zero")}
        metrics = []
        for ci, cfg in enumerate(cfgs):
            for i in range(N):
                b, fl = scheme_case(Pr[i], Cr[i], alpha[i], beta[i], fmt,
                                    cfg.mode, cfg.inter, cfg.pw, cfg.aw)
                bits[ci, i] = b
                for kk in flags:
                    flags[kk][ci, i] = int(fl.get(kk, False))
            m = compute_metrics(bits[ci], refs, {k: flags[k][ci] for k in flags})
            m.update(cid=cfg.cid, scheme=cfg.scheme, mode=cfg.mode, inter=cfg.inter,
                     pw=cfg.pw, aw=cfg.aw)
            metrics.append(m)
            if ci % 20 == 0:
                print(f"[{cs}] {ci+1}/{len(cfgs)} {cfg.cid} {time.time()-t0:.1f}s", flush=True)
        np.savez_compressed(outdir / "outputs.npz", bits=bits, **flags)
        (outdir / "configs.json").write_text(
            json.dumps([asdict(c) for c in cfgs], ensure_ascii=False, indent=2),
            encoding="utf-8")
        (outdir / "metrics.json").write_text(
            json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[{cs}] done in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
