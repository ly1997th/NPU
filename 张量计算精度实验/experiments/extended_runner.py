"""Extended experiment runner used for the final experimental design.

This module keeps the same case/reference/metric conventions as runner.py,
but adds the decision-config deep sampling, the redesigned K scan, the
E5M2 tail extension, the extended NMSE decomposition, the cross-layer
real slices, and a parallel execution path.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path

import numpy as np

from .data import (quantized_synthetic, real_pair, expert_pair, inputs_exist,
                   load_inputs, save_inputs)
from .metrics import compute_metrics
from .model import scheme_case
from .reference import exact_reference, product_arrays
from .runner import SCHEMES, Config, representative_configs

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
INPUTS = RESULTS / "inputs"
RAW = RESULTS / "raw"
MANIFESTS = RESULTS / "manifests"

DATA_SPECS = {
    "D1": ("syn", "D1"),
    "D2": ("syn", "D2"),
    "D3": ("syn", "D3"),
    "D4": ("syn", "D4"),
    "D5": ("syn", "D5"),
    "DS0": ("real", "ds", 0, "attn_in"),
    "DS10": ("real", "ds", 10, "attn_in"),
    "DS20": ("real", "ds", 20, "attn_in"),
    "DS30": ("real", "ds", 30, "attn_in"),
    "DS39": ("real", "ds", 39, "attn_in"),
    "GLM22": ("real", "glm", 22, "attn_in"),
    "GLM40": ("real", "glm", 40, "attn_in"),
    "GLM59": ("real", "glm", 59, "attn_in"),
    "GLM77": ("real", "glm", 77, "attn_in"),
}

# Full target expansion: every captured layer x {attn_in, q_lora, MLP, attn_out}
for _L in (0, 10, 20, 30, 39):
    DATA_SPECS[f"DS{_L}_q"] = ("real", "ds", _L, "q_lora")
    DATA_SPECS[f"DS{_L}_m"] = ("real", "ds", _L, "shared_in")
    DATA_SPECS[f"DS{_L}_o"] = ("real", "ds", _L, "attn_out")
for _L in (0, 1, 2, 3, 22, 40, 59, 77):
    DATA_SPECS[f"GLM{_L}"] = ("real", "glm", _L, "attn_in")
    DATA_SPECS[f"GLM{_L}_q"] = ("real", "glm", _L, "q_lora")
    DATA_SPECS[f"GLM{_L}_m"] = ("real", "glm", _L, "shared_in")
    DATA_SPECS[f"GLM{_L}_o"] = ("real", "glm", _L, "attn_out")
for _L in (3, 22, 40, 59):
    for _e in range(8):
        # expert index 3 is absent from the GLM weight subset; use index 8 instead.
        _x = 8 if _e == 3 else _e
        DATA_SPECS[f"GLMEXP{_L}_{_e}"] = ("expert", "glm", _L, _x)


def decision_configs():
    out = [Config("3.2", "3.2", "exact", "fixed", 0, 0)]
    for s in ("3.3", "3.4"):
        for pw in (20, 24, 28):
            out.append(Config(f"{s}_pw{pw}", s, SCHEMES[s][0], "fixed", pw, 0))
    for aw in (26, 30, 36, 44):
        out.append(Config(f"3.5_aw{aw}", "3.5", "exact", "fpacc", 0, aw))
    for s in ("3.6", "3.7", "3.8", "3.9"):
        out.append(Config(f"{s}_pw24_aw36", s, SCHEMES[s][0], SCHEMES[s][1], 24, 36))
    return out


def nmse_configs():
    return [
        Config("3.2", "3.2", "exact", "fixed", 0, 0),
        Config("3.3_pw24", "3.3", "rne", "fixed", 24, 0),
        Config("3.4_pw24", "3.4", "trunc", "fixed", 24, 0),
        Config("3.5_aw36", "3.5", "exact", "fpacc", 0, 36),
        Config("3.6_pw24_aw36", "3.6", "rne", "fpacc", 24, 36),
        Config("3.7_pw24_aw36", "3.7", "trunc", "fpacc", 24, 36),
        Config("3.8_pw24_aw36", "3.8", "rne", "tcacc", 24, 36),
        Config("3.9_pw24_aw36", "3.9", "trunc", "tcacc", 24, 36),
    ]


def kscan2_k_values():
    vals = []
    for i in range(17):
        k = int(round(1024 * (2 ** (i / 4))))
        k = int(round(k / 128.0) * 128)
        k = max(1024, min(16384, k))
        if not vals or vals[-1] != k:
            vals.append(k)
    return vals


def make_case(data, fmt, n, k_syn, seed):
    spec = DATA_SPECS[data]
    if spec[0] == "syn":
        return quantized_synthetic(spec[1], n, k_syn, seed, fmt)
    if spec[0] == "expert":
        _, _, layer, expert = spec
        return expert_pair(layer, expert, n, seed, fmt)
    _, model, layer, target = spec
    return real_pair(model, layer, target, n, seed, fmt)


def case_set_id(stage, data, fmt, k):
    return f"{stage}_{data}_{fmt}_K{k}"


def _real_k(data):
    spec = DATA_SPECS[data]
    if spec[0] == "expert":
        from .data import _glm_expert_source
        _, _, layer, expert = spec
        w, _ = _glm_expert_source(layer, expert)
        return int(w.shape[1])
    if spec[0] != "real":
        return None
    from .data import _real_source
    _, model, layer, target = spec
    _, w, _, _ = _real_source(model, layer, target)
    return int(w.shape[1])


def prepare_case_set(stage, data, fmt, n, k_syn, seed):
    """Generate and persist quantised inputs and exact references."""
    k = _real_k(data) or k_syn
    csid = case_set_id(stage, data, fmt, k)
    cdir = INPUTS / csid
    cdir.mkdir(parents=True, exist_ok=True)
    meta_path = cdir / "cases.json"
    if (inputs_exist(cdir) and (cdir / "reference.npz").exists()
            and meta_path.exists()):
        info = json.loads(meta_path.read_text(encoding="utf-8"))
        if (info.get("N") == n and info.get("K") == k
                and info.get("fmt") == fmt and info.get("data") == data
                and info.get("seed") == seed):
            print("reuse inputs", csid, flush=True)
            return csid, k
    t0 = time.time()
    cx, cw, alpha, beta = make_case(data, fmt, n, k_syn, seed)
    N, K = cx.shape
    assert K == k
    print(f"[{csid}] generated {N}x{K} in {time.time()-t0:.1f}s", flush=True)
    refs = []
    _chunk = 2048
    for _s in range(0, N, _chunk):
        refs.extend(exact_reference(cx[_s:_s + _chunk], cw[_s:_s + _chunk],
                                    alpha[_s:_s + _chunk],
                                    beta[_s:_s + _chunk], fmt))
    print(f"[{csid}] reference in {time.time()-t0:.1f}s", flush=True)
    save_inputs(cdir, cx, cw, alpha, beta)
    np.savez(cdir / "reference.npz",
             S_ref=np.array([str(S) for S, _ in refs]),
             E_ref=np.array([E for _, E in refs], dtype=np.int64))
    (cdir / "cases.json").write_text(
        json.dumps({"data": data, "fmt": fmt, "N": N, "K": K, "seed": seed},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    return csid, k


def _load_refs(csid):
    r = np.load(INPUTS / csid / "reference.npz")
    return [(int(s), int(e)) for s, e in zip(r["S_ref"], r["E_ref"])]


def run_case_set_parallel(stage, data, fmt, n, k_syn, seed, configs,
                          workers=8, chunk=2048, force=False):
    csid, k = prepare_case_set(stage, data, fmt, n, k_syn, seed)
    rdir = RAW / stage / csid
    rdir.mkdir(parents=True, exist_ok=True)
    if (rdir / "metrics.json").exists() and not force:
        print("skip existing", csid, flush=True)
        return csid

    cfg_groups = [configs[i::workers] for i in range(workers)]
    cfg_groups = [g for g in cfg_groups if g]
    tasks = [(csid, fmt, g, chunk, str(rdir / f"part_{i}.npz"))
             for i, g in enumerate(cfg_groups)]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=len(tasks)) as ex:
        futs = [ex.submit(_run_group_worker, t) for t in tasks]
        for f in as_completed(futs):
            f.result()
    print(f"[{csid}] workers done in {time.time()-t0:.1f}s", flush=True)

    # assemble
    bits = np.zeros((len(configs), n), dtype=np.uint32)
    flags = {k: np.zeros((len(configs), n), dtype=np.uint8)
             for k in ("overflow", "underflow", "zero")}
    index = {c.cid: i for i, c in enumerate(configs)}
    for _, _, _, _, path in tasks:
        with np.load(path) as p:
            for cid in p["cids"]:
                i = index[str(cid)]
                bits[i] = p[f"bits_{cid}"]
                for k in flags:
                    flags[k][i] = p[f"{k}_{cid}"]
        os.remove(path)
    refs = _load_refs(csid)
    metrics = []
    t1 = time.time()
    for i, cfg in enumerate(configs):
        m = compute_metrics(bits[i], refs, {k: flags[k][i] for k in flags})
        m.update(cid=cfg.cid, scheme=cfg.scheme, mode=cfg.mode, inter=cfg.inter,
                 pw=cfg.pw, aw=cfg.aw)
        metrics.append(m)
    np.savez(rdir / "outputs.npz", bits=bits, **flags)
    (rdir / "configs.json").write_text(
        json.dumps([asdict(c) for c in configs], ensure_ascii=False, indent=2),
        encoding="utf-8")
    (rdir / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[{csid}] metrics in {time.time()-t1:.1f}s; total {time.time()-t0:.1f}s",
          flush=True)
    return csid


def _run_group_worker(task):
    csid, fmt, configs, chunk, outpath = task
    cx, cw, alpha, beta = load_inputs(INPUTS / csid)
    N = cx.shape[0]
    out = {}
    for cfg in configs:
        out[f"bits_{cfg.cid}"] = np.zeros(N, dtype=np.uint32)
        for k in ("overflow", "underflow", "zero"):
            out[f"{k}_{cfg.cid}"] = np.zeros(N, dtype=np.uint8)
    for start in range(0, N, chunk):
        end = min(N, start + chunk)
        P, C = product_arrays(cx[start:end], cw[start:end], fmt)
        Pr = P.reshape(end - start, -1, 16)
        Cr = C.reshape(end - start, -1, 16)
        for cfg in configs:
            bkey = f"bits_{cfg.cid}"
            for i in range(end - start):
                b, fl = scheme_case(Pr[i], Cr[i], alpha[start + i], beta[start + i],
                                    fmt, cfg.mode, cfg.inter, cfg.pw, cfg.aw)
                out[bkey][start + i] = b
                for k in ("overflow", "underflow", "zero"):
                    out[f"{k}_{cfg.cid}"][start + i] = int(fl.get(k, False))
    out["cids"] = np.array([c.cid for c in configs])
    np.savez(outpath, **out)
    return outpath


def _run_case_set_worker(task):
    stage, data, fmt, n, k_syn, seed, configs, workers, chunk = task
    csid = run_case_set_serial(stage, data, fmt, n, k_syn, seed, configs)
    return csid


def run_case_set_serial(stage, data, fmt, n, k_syn, seed, configs):
    csid, k = prepare_case_set(stage, data, fmt, n, k_syn, seed)
    rdir = RAW / stage / csid
    rdir.mkdir(parents=True, exist_ok=True)
    if (rdir / "metrics.json").exists():
        print("skip existing", csid, flush=True)
        return csid
    z = load_inputs(INPUTS / csid)
    cx, cw, alpha, beta = z
    N = cx.shape[0]
    P, C = product_arrays(cx, cw, fmt)
    Pr = P.reshape(N, -1, 16)
    Cr = C.reshape(N, -1, 16)
    refs = _load_refs(csid)
    bits = np.zeros((len(configs), N), dtype=np.uint32)
    flags = {k: np.zeros((len(configs), N), dtype=np.uint8)
             for k in ("overflow", "underflow", "zero")}
    t0 = time.time()
    for ci, cfg in enumerate(configs):
        for i in range(N):
            b, fl = scheme_case(Pr[i], Cr[i], alpha[i], beta[i], fmt,
                                cfg.mode, cfg.inter, cfg.pw, cfg.aw)
            bits[ci, i] = b
            for k in flags:
                flags[k][ci, i] = int(fl.get(k, False))
    metrics = []
    for i, cfg in enumerate(configs):
        m = compute_metrics(bits[i], refs, {k: flags[k][i] for k in flags})
        m.update(cid=cfg.cid, scheme=cfg.scheme, mode=cfg.mode, inter=cfg.inter,
                 pw=cfg.pw, aw=cfg.aw)
        metrics.append(m)
    np.savez(rdir / "outputs.npz", bits=bits, **flags)
    (rdir / "configs.json").write_text(
        json.dumps([asdict(c) for c in configs], ensure_ascii=False, indent=2),
        encoding="utf-8")
    (rdir / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[{csid}] done in {time.time()-t0:.1f}s", flush=True)
    return csid


def run_many_parallel(stage, jobs, configs, workers=8):
    """jobs: list of (data, fmt, n, k_syn, seed)."""
    tasks = [(stage, d, f, n, k, seed, configs, workers, 2048)
             for d, f, n, k, seed in jobs]
    out = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(_run_case_set_worker, t): t for t in tasks}
        for f in as_completed(futs):
            out.append(f.result())
    return out


def write_manifest(stage, **kw):
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    kw.update(stage=stage, finished=time.strftime("%Y-%m-%d %H:%M:%S"))
    (MANIFESTS / f"{stage}_manifest.json").write_text(
        json.dumps(kw, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True,
                    choices=["deep", "kscan2", "tail_e5m2", "nmse_ext",
                             "cross_layer", "targets", "attn_out", "core_e5m2",
                             "expert_weights"])
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--seed", type=int, default=20261202)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--data", default="")
    ap.add_argument("--fmt", default="")
    ap.add_argument("--k", type=int, default=4096)
    args = ap.parse_args()

    seed = args.seed
    if args.stage == "deep":
        data = (args.data.split(",") if args.data
                else ["D1", "D4", "DS20", "GLM40"])
        fmts = (args.fmt.split(",") if args.fmt else ["E4M3", "E5M2"])
        configs = decision_configs()
        for d in data:
            for f in fmts:
                run_case_set_parallel("deep", d, f, args.n or 16384, args.k,
                                      seed, configs, workers=args.workers,
                                      force=args.force)
        write_manifest("deep", n=args.n or 16384, seed=seed, data=data,
                       fmt=fmts, configs=len(configs))
    elif args.stage == "kscan2":
        data = (args.data.split(",") if args.data else ["D1", "D4"])
        fmts = (args.fmt.split(",") if args.fmt else ["E4M3", "E5M2"])
        configs = representative_configs()
        jobs = [(d, f, args.n or 2048, k, seed)
                for d in data for f in fmts for k in kscan2_k_values()]
        run_many_parallel("kscan2", jobs, configs, workers=args.workers)
        write_manifest("kscan2", n=args.n or 2048, seed=seed, data=data,
                       fmt=fmts, k_values=kscan2_k_values(),
                       configs=len(configs))
    elif args.stage == "tail_e5m2":
        data = (args.data.split(",") if args.data
                else ["D4", "DS20", "GLM40"])
        configs = representative_configs()
        jobs = [(d, "E5M2", args.n or 4096, args.k, seed) for d in data]
        run_many_parallel("tail_e5m2", jobs, configs, workers=args.workers)
        write_manifest("tail_e5m2", n=args.n or 4096, seed=seed, data=data,
                       fmt=["E5M2"], configs=len(configs))
    elif args.stage == "nmse_ext":
        data = (args.data.split(",") if args.data else ["DS20", "GLM40"])
        configs = nmse_configs()
        jobs = [(d, "E4M3", args.n or 4096, args.k, seed) for d in data]
        run_many_parallel("nmse_ext", jobs, configs, workers=args.workers)
        write_manifest("nmse_ext", n=args.n or 4096, seed=seed, data=data,
                       fmt=["E4M3"], configs=len(configs))
    elif args.stage == "cross_layer":
        data = (args.data.split(",") if args.data
                else ["DS10", "DS30", "GLM22", "GLM59"])
        configs = representative_configs()
        jobs = [(d, "E4M3", args.n or 4096, args.k, seed) for d in data]
        run_many_parallel("cross_layer", jobs, configs, workers=args.workers)
        write_manifest("cross_layer", n=args.n or 4096, seed=seed, data=data,
                       fmt=["E4M3"], configs=len(configs))
    elif args.stage == "targets":
        layers_ds = (0, 10, 20, 30, 39)
        layers_glm = (0, 1, 2, 3, 22, 40, 59, 77)
        data = ([f"DS{L}" for L in layers_ds]
                + [f"DS{L}_q" for L in layers_ds]
                + [f"DS{L}_m" for L in layers_ds]
                + [f"GLM{L}" for L in layers_glm]
                + [f"GLM{L}_q" for L in layers_glm]
                + [f"GLM{L}_m" for L in layers_glm])
        if args.data:
            data = args.data.split(",")
        core = {"DS20", "DS20_q", "DS20_m", "GLM40", "GLM40_q", "GLM40_m"}
        configs = representative_configs()
        jobs = [(d, "E4M3", 32768 if d in core else 16384, args.k, seed)
                for d in data]
        run_many_parallel("targets", jobs, configs, workers=args.workers)
        write_manifest("targets", seed=seed, data=data, fmt=["E4M3"],
                       configs=len(configs))
    elif args.stage == "attn_out":
        layers_ds = (0, 10, 20, 30, 39)
        layers_glm = (0, 1, 2, 3, 22, 40, 59, 77)
        data = ([f"DS{L}_o" for L in layers_ds]
                + [f"GLM{L}_o" for L in layers_glm])
        if args.data:
            data = args.data.split(",")
        core = {"DS20_o", "GLM40_o"}
        configs = representative_configs()
        jobs = [(d, "E4M3", 32768 if d in core else 16384, args.k, seed)
                for d in data]
        run_many_parallel("attn_out", jobs, configs, workers=args.workers)
        write_manifest("attn_out", seed=seed, data=data, fmt=["E4M3"],
                       configs=len(configs))
    elif args.stage == "core_e5m2":
        data = ["DS20", "DS20_q", "DS20_m", "DS20_o",
                "GLM40", "GLM40_q", "GLM40_m", "GLM40_o"]
        if args.data:
            data = args.data.split(",")
        configs = representative_configs()
        jobs = [(d, "E5M2", 32768, args.k, seed) for d in data]
        run_many_parallel("core_e5m2", jobs, configs, workers=args.workers)
        write_manifest("core_e5m2", n=32768, seed=seed, data=data,
                       fmt=["E5M2"], configs=len(configs))
    elif args.stage == "expert_weights":
        data = [f"GLMEXP{L}_{e}" for L in (3, 22, 40, 59) for e in range(8)]
        if args.data:
            data = args.data.split(",")
        configs = representative_configs()
        jobs = [(d, "E4M3", args.n or 16384, args.k, seed) for d in data]
        run_many_parallel("expert_weights", jobs, configs, workers=args.workers)
        write_manifest("expert_weights", n=args.n or 16384, seed=seed,
                       data=data, fmt=["E4M3"], configs=len(configs),
                       note="X=empirical shared_in rows; W=real routed expert; "
                            "calibrated_synthetic")


if __name__ == "__main__":
    main()
