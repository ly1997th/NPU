"""Experiment runner.

Usage examples:
  python -m experiments.runner --stage core --n 512 --fmt E4M3,E5M2
  python -m experiments.runner --stage kscan --n 128
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np

from .data import (quantized_synthetic, real_pair, inputs_exist, load_inputs,
                   save_inputs)
from .metrics import compute_metrics
from .model import scheme_case
from .reference import exact_reference, product_arrays

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
INPUTS = RESULTS / "inputs"
RAW = RESULTS / "raw"
MANIFESTS = RESULTS / "manifests"

SCHEMES = {
    "3.2": ("exact", "fixed"),
    "3.3": ("rne", "fixed"),
    "3.4": ("trunc", "fixed"),
    "3.5": ("exact", "fpacc"),
    "3.6": ("rne", "fpacc"),
    "3.7": ("trunc", "fpacc"),
    "3.8": ("rne", "tcacc"),
    "3.9": ("trunc", "tcacc"),
}

PW = list(range(20, 29))
AW = list(range(26, 45))


@dataclass(frozen=True)
class Config:
    cid: str
    scheme: str
    mode: str
    inter: str
    pw: int
    aw: int


def all_configs():
    out = []
    out.append(Config("3.2", "3.2", "exact", "fixed", 0, 0))
    for s in ("3.3", "3.4"):
        for pw in PW:
            out.append(Config(f"{s}_pw{pw}", s, SCHEMES[s][0], "fixed", pw, 0))
    for aw in AW:
        out.append(Config(f"3.5_aw{aw}", "3.5", "exact", "fpacc", 0, aw))
    for s in ("3.6", "3.7", "3.8", "3.9"):
        mode, inter = SCHEMES[s]
        for pw in PW:
            for aw in AW:
                # 3.8/3.9 require aw >= pw+3 so the pw+5-bit block sum fits the
                # aw+2-bit accumulator and the entry path needs no widening.
                if s in ("3.8", "3.9") and aw < pw + 3:
                    continue
                out.append(Config(f"{s}_pw{pw}_aw{aw}", s, mode, inter, pw, aw))
    return out


def representative_configs():
    out = [Config("3.2", "3.2", "exact", "fixed", 0, 0)]
    for s in ("3.3", "3.4"):
        out.append(Config(f"{s}_pw24", s, SCHEMES[s][0], "fixed", 24, 0))
    out.append(Config("3.5_aw36", "3.5", "exact", "fpacc", 0, 36))
    for s in ("3.6", "3.7"):
        out.append(Config(f"{s}_pw24_aw36", s, SCHEMES[s][0], SCHEMES[s][1], 24, 36))
    for s in ("3.8", "3.9"):
        out.append(Config(f"{s}_pw24_aw36", s, SCHEMES[s][0], SCHEMES[s][1], 24, 36))
    return out


def kscan_configs():
    out = [Config("3.2", "3.2", "exact", "fixed", 0, 0)]
    for s in ("3.3", "3.4"):
        out.append(Config(f"{s}_pw24", s, SCHEMES[s][0], "fixed", 24, 0))
    out.append(Config("3.5_aw36", "3.5", "exact", "fpacc", 0, 36))
    for s in ("3.6", "3.7", "3.8", "3.9"):
        out.append(Config(f"{s}_pw24_aw36", s, SCHEMES[s][0], SCHEMES[s][1], 24, 36))
    return out


DATA_SPECS = {
    "D1": ("syn", "D1"),
    "D2": ("syn", "D2"),
    "D3": ("syn", "D3"),
    "D4": ("syn", "D4"),
    "D5": ("syn", "D5"),
    "DS20": ("real", "ds", 20, "attn_in"),
    "GLM40": ("real", "glm", 40, "attn_in"),
}


def make_case(data: str, fmt: str, n: int, k_syn: int, seed: int):
    spec = DATA_SPECS[data]
    if spec[0] == "syn":
        return quantized_synthetic(spec[1], n, k_syn, seed, fmt)
    _, model, layer, target = spec
    return real_pair(model, layer, target, n, seed, fmt)


def case_set_id(stage: str, data: str, fmt: str, k: int):
    return f"{stage}_{data}_{fmt}_K{k}"


def run_case_set(stage, data, fmt, n, k_syn, seed, configs, force=False):
    if data in ("DS20", "GLM40"):
        # k is taken from the real data; only used for naming
        _, model, layer, target = DATA_SPECS[data]
        from .data import _real_source
        _, w, _, _ = _real_source(model, layer, target)
        k = int(w.shape[1])
    else:
        k = k_syn
    csid = case_set_id(stage, data, fmt, k)
    cdir = INPUTS / csid
    rdir = RAW / stage / csid
    if (rdir / "outputs.npz").exists() and not force:
        print("skip existing", csid, flush=True)
        return
    cdir.mkdir(parents=True, exist_ok=True)
    rdir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    cx, cw, alpha, beta = make_case(data, fmt, n, k_syn, seed)
    N, K = cx.shape
    assert K == k
    print(f"[{csid}] generated {N}x{K} in {time.time()-t0:.1f}s", flush=True)

    P, C = product_arrays(cx, cw, fmt)
    Pr = P.reshape(N, -1, 16)
    Cr = C.reshape(N, -1, 16)
    refs = exact_reference(cx, cw, alpha, beta, fmt)
    print(f"[{csid}] reference in {time.time()-t0:.1f}s", flush=True)

    np.savez_compressed(
        cdir / "reference.npz",
        S_ref=np.array([str(S) for S, _ in refs]),
        E_ref=np.array([E for _, E in refs], dtype=np.int64),
    )
    save_inputs(cdir, cx, cw, alpha, beta)
    (cdir / "cases.json").write_text(
        json.dumps({"data": data, "fmt": fmt, "N": N, "K": K, "seed": seed},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    Cnum = len(configs)
    bits = np.zeros((Cnum, N), dtype=np.uint32)
    flags = {k: np.zeros((Cnum, N), dtype=np.uint8) for k in ("overflow", "underflow", "zero")}
    metrics = []
    t1 = time.time()
    for ci, cfg in enumerate(configs):
        for i in range(N):
            b, fl = scheme_case(
                Pr[i], Cr[i], alpha[i], beta[i], fmt,
                cfg.mode, cfg.inter, cfg.pw, cfg.aw,
            )
            bits[ci, i] = b
            for kk in flags:
                flags[kk][ci, i] = int(fl.get(kk, False))
        m = compute_metrics(bits[ci], refs, {k: flags[k][ci] for k in flags})
        m.update(cid=cfg.cid, scheme=cfg.scheme, mode=cfg.mode, inter=cfg.inter,
                 pw=cfg.pw, aw=cfg.aw)
        metrics.append(m)
        if ci % 10 == 0:
            print(f"[{csid}] {ci+1}/{Cnum} {cfg.cid} {time.time()-t1:.1f}s", flush=True)

    np.savez_compressed(rdir / "outputs.npz", bits=bits, **flags)
    (rdir / "configs.json").write_text(
        json.dumps([asdict(c) for c in configs], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (rdir / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[{csid}] done in {time.time()-t1:.1f}s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="core")
    ap.add_argument("--n", type=int, default=512)
    ap.add_argument("--seed", type=int, default=20261202)
    ap.add_argument("--k", type=int, default=4096)
    ap.add_argument("--fmt", default="E4M3,E5M2")
    ap.add_argument("--data", default="")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    stage = args.stage
    fmts = [s for s in args.fmt.split(",") if s]
    if stage == "core":
        data = args.data.split(",") if args.data else ["D1", "D4", "DS20", "GLM40"]
        cfg = all_configs()
    elif stage == "dist":
        data = args.data.split(",") if args.data else ["D1", "D2", "D3", "D4", "D5"]
        cfg = representative_configs()
    elif stage == "tail":
        data = args.data.split(",") if args.data else ["D4", "DS20", "GLM40"]
        cfg = representative_configs()
    elif stage == "kscan":
        data = args.data.split(",") if args.data else ["D1", "D4"]
        cfg = kscan_configs()
    else:
        raise SystemExit(f"unknown stage {stage}")

    INPUTS.mkdir(parents=True, exist_ok=True)
    (RAW / stage).mkdir(parents=True, exist_ok=True)
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    manifest = dict(stage=stage, n=args.n, seed=args.seed, fmt=fmts,
                    data=data, k=args.k, configs=len(cfg),
                    started=time.strftime("%Y-%m-%d %H:%M:%S"))
    (MANIFESTS / f"{stage}_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    for d in data:
        for f in fmts:
            run_case_set(stage, d, f, args.n, args.k, args.seed, cfg, args.force)


if __name__ == "__main__":
    main()
