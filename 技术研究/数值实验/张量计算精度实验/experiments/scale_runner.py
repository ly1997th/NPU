"""Sample-count expansion driver with chunk-level checkpointing.

Design notes
------------
* Inputs are regenerated from scratch for every case set (the generator in
  ``data.py`` is prefix-stable, so the case sequence only depends on
  ``(seed, case index)``).  They are stored as plain ``.npy`` so a worker can
  memory-map a case range instead of loading the whole case set.
* Work units are ``(case set, case chunk, config group)``.  Every unit writes a
  part file; a part file that already exists is skipped, so an interrupted run
  resumes where it stopped.
* The exact reference is computed in its own chunked pass and stored in the
  same ``reference.npz`` layout the analysis scripts already read.
* Outputs are assembled into ``outputs.npz`` / ``configs.json`` /
  ``metrics.json`` under ``results/raw/<stage>/<case set>/`` exactly as before.

Usage
-----
  python -m experiments.scale_runner --list
  python -m experiments.scale_runner --stage core --workers 12
  python -m experiments.scale_runner --all --workers 12
"""
from __future__ import annotations

import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np

from .data import (inputs_exist, load_inputs, real_row_count, save_inputs,
                   quantized_synthetic, real_pair)
from .extend_aw import new_configs as aw_ext_configs
from .extended_runner import (DATA_SPECS, decision_configs, kscan2_k_values,
                              nmse_configs)
from .metrics import compute_metrics
from .model import scheme_case
from .reference import exact_reference, product_arrays
from .runner import (all_configs, kscan_configs, representative_configs)

ROOT = Path(__file__).resolve().parents[1]
# overridable so smoke tests can run without touching the real results tree
INPUTS = Path(os.environ.get("SCALE_INPUTS") or (ROOT / "results" / "inputs"))
RAW = Path(os.environ.get("SCALE_RAW") or (ROOT / "results" / "raw"))

SEED = 20261202
FLAG_KEYS = ("overflow", "underflow", "zero")

# measured single-core cost, linear in K (bench_scale)
SEC_PER_1024 = 0.53e-3
# rows per chunk: keep chunk*K under this so product_arrays stays ~100 MB
CHUNK_ELEMS = 4_000_000
CHUNK_MIN, CHUNK_MAX = 64, 1024
# target wall time per work unit
UNIT_SECONDS = 90.0

CONFIG_SETS = {
    "all": all_configs,
    "aw_ext": aw_ext_configs,
    "decision": decision_configs,
    "repr": representative_configs,
    "kscan": kscan_configs,
    "nmse": nmse_configs,
}


def core_configs():
    """Main grid: every config with aw >= 30 (aw 26..29 live in aw_ext)."""
    return [c for c in all_configs() if c.aw == 0 or c.aw >= 30]


CONFIG_SETS["core"] = core_configs

KSCAN_K = list(range(1024, 16385, 128))


@dataclass(frozen=True)
class CaseSet:
    raw_stage: str
    inp_stage: str
    data: str
    fmt: str
    n: int
    k_syn: int
    cfg: str

    @property
    def real(self) -> bool:
        return DATA_SPECS[self.data][0] == "real"

    def real_k(self) -> int:
        if not self.real:
            return self.k_syn
        _, model, layer, target = DATA_SPECS[self.data]
        from .data import _real_source
        _, w, _, _ = _real_source(model, layer, target)
        return int(w.shape[1])

    @property
    def csid(self) -> str:
        return f"{self.inp_stage}_{self.data}_{self.fmt}_K{self.real_k()}"

    @property
    def configs(self):
        return CONFIG_SETS[self.cfg]()


def build_plan() -> list[CaseSet]:
    out: list[CaseSet] = []

    def add(raw, inp, datas, fmts, n, k, cfg, ks=None):
        for d in datas:
            for f in fmts:
                for kk in (ks or [k]):
                    out.append(CaseSet(raw, inp, d, f, n, kk, cfg))

    both = ["E4M3", "E5M2"]
    core_data = ["D1", "D4", "DS20", "GLM40"]
    add("core", "core", core_data, both, 8192, 4096, "core")
    add("aw_ext", "core", core_data, both, 8192, 4096, "aw_ext")
    add("deep", "deep", core_data, both, 65536, 4096, "decision")
    add("dist", "dist", ["D1", "D2", "D3", "D4", "D5"], both, 8192, 4096, "repr")
    add("cross_layer", "cross_layer",
        ["DS10", "DS20", "DS30", "GLM22", "GLM40", "GLM59"], ["E4M3"],
        16384, 4096, "repr")
    add("tail", "tail", ["D4", "DS20", "GLM40"], ["E4M3"], 32768, 4096, "repr")
    add("tail_e5m2", "tail_e5m2", ["D4", "DS20", "GLM40"], ["E5M2"],
        32768, 4096, "repr")
    add("kscan2", "kscan2", ["D1", "D4"], both, 8192, 4096, "repr",
        ks=kscan2_k_values())
    add("kscan", "kscan", ["D1", "D4"], both, 512, 4096, "kscan", ks=KSCAN_K)
    return out


# ---------------------------------------------------------------------------
# inputs
# ---------------------------------------------------------------------------

def _gen_rows(cs: CaseSet, n: int, start: int):
    if cs.real:
        _, model, layer, target = DATA_SPECS[cs.data]
        return real_pair(model, layer, target, n, SEED, cs.fmt, start=start)
    return quantized_synthetic(cs.data, n, cs.k_syn, SEED, cs.fmt, start=start)


def effective_n(cs: CaseSet) -> int:
    """Requested n, clamped to the rows a real slice actually has."""
    if not cs.real:
        return cs.n
    _, model, layer, target = DATA_SPECS[cs.data]
    return min(cs.n, real_row_count(model, layer, target))


def prepare_inputs(cs: CaseSet, row_chunk: int = 1024) -> tuple[str, int, int]:
    """Generate the case set inputs in row chunks; returns (csid, N, K)."""
    csid = cs.csid
    n = effective_n(cs)
    k = cs.real_k()
    cdir = INPUTS / csid
    meta_path = cdir / "cases.json"
    if meta_path.exists() and inputs_exist(cdir):
        info = json.loads(meta_path.read_text(encoding="utf-8"))
        if (info.get("data") == cs.data and info.get("fmt") == cs.fmt
                and info.get("seed") == SEED and info.get("N") == n
                and info.get("K") == k):
            return csid, n, k

    t0 = time.time()
    cdir.mkdir(parents=True, exist_ok=True)
    # legacy inputs.npz from an earlier layout is left in place; every reader
    # now uses the .npy arrays below.
    cx = np.lib.format.open_memmap(cdir / "cx.npy", mode="w+",
                                   dtype=np.uint8, shape=(n, k))
    cw = np.lib.format.open_memmap(cdir / "cw.npy", mode="w+",
                                   dtype=np.uint8, shape=(n, k))
    alpha = np.lib.format.open_memmap(cdir / "alpha.npy", mode="w+",
                                      dtype=np.uint8, shape=(n, k // 32))
    beta = np.lib.format.open_memmap(cdir / "beta.npy", mode="w+",
                                     dtype=np.uint8, shape=(n, k // 32))
    for start in range(0, n, row_chunk):
        end = min(n, start + row_chunk)
        a, b, c, d = _gen_rows(cs, end - start, start)
        cx[start:end] = a
        cw[start:end] = b
        alpha[start:end] = c
        beta[start:end] = d
    for arr in (cx, cw, alpha, beta):
        arr.flush()
    del cx, cw, alpha, beta
    meta_path.write_text(
        json.dumps({"data": cs.data, "fmt": cs.fmt, "N": n, "K": k,
                    "seed": SEED, "stage": cs.inp_stage},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[{csid}] inputs {n}x{k} in {time.time()-t0:.1f}s", flush=True)
    return csid, n, k


# ---------------------------------------------------------------------------
# chunk plan
# ---------------------------------------------------------------------------

def case_chunks(n: int, k: int) -> list[tuple[int, int]]:
    c = max(CHUNK_MIN, min(CHUNK_MAX, CHUNK_ELEMS // max(k, 1)))
    c = min(c, n)
    return [(s, min(n, s + c)) for s in range(0, n, c)]


def config_groups(configs, chunk: int, k: int) -> list[tuple[int, int]]:
    per_cfg = chunk * SEC_PER_1024 * k / 1024.0
    g = max(1, int(UNIT_SECONDS / max(per_cfg, 1e-9)))
    g = min(g, len(configs))
    return [(lo, min(len(configs), lo + g))
            for lo in range(0, len(configs), g)]


# ---------------------------------------------------------------------------
# workers
# ---------------------------------------------------------------------------

def _atomic_savez(path: Path, **arrays):
    tmp = path.with_name(path.stem + ".tmp.npz")
    np.savez(tmp, **arrays)
    os.replace(tmp, path)


def _ref_worker(task):
    csid, fmt, start, end, outpath = task
    outpath = Path(outpath)
    if outpath.exists():
        return outpath.name
    cx, cw, alpha, beta = load_inputs(INPUTS / csid, mmap=True)
    refs = exact_reference(np.asarray(cx[start:end]), np.asarray(cw[start:end]),
                           np.asarray(alpha[start:end]),
                           np.asarray(beta[start:end]), fmt)
    _atomic_savez(outpath,
                  S=np.array([str(S) for S, _ in refs]),
                  E=np.array([E for _, E in refs], dtype=np.int64))
    return outpath.name


def _compute_worker(task):
    csid, fmt, start, end, cfgs, outpath = task
    outpath = Path(outpath)
    if outpath.exists():
        return outpath.name
    cx, cw, alpha, beta = load_inputs(INPUTS / csid, mmap=True)
    cxs = np.asarray(cx[start:end])
    cws = np.asarray(cw[start:end])
    a = np.asarray(alpha[start:end])
    b = np.asarray(beta[start:end])
    P, C = product_arrays(cxs, cws, fmt)
    Pr = P.reshape(end - start, -1, 16)
    Cr = C.reshape(end - start, -1, 16)
    ncfg = len(cfgs)
    m = end - start
    bits = np.zeros((ncfg, m), dtype=np.uint32)
    flags = {kk: np.zeros((ncfg, m), dtype=np.uint8) for kk in FLAG_KEYS}
    for ci, cfg in enumerate(cfgs):
        for i in range(m):
            bb, fl = scheme_case(Pr[i], Cr[i], a[i], b[i], fmt,
                                 cfg.mode, cfg.inter, cfg.pw, cfg.aw)
            bits[ci, i] = bb
            for kk in FLAG_KEYS:
                flags[kk][ci, i] = int(fl.get(kk, False))
    _atomic_savez(outpath, bits=bits, **flags)
    return outpath.name


# ---------------------------------------------------------------------------
# driver
# ---------------------------------------------------------------------------

def _sync_parts(pdir: Path, signature: dict) -> bool:
    """Set aside stale part files when the chunk/config plan changed.

    Stale parts are moved, never deleted, so an interrupted run never relies on
    destructive file operations.  Returns True when the directory was reset.
    """
    sig_path = pdir / "plan.json"
    norm = json.loads(json.dumps(signature))
    if sig_path.exists():
        try:
            if json.loads(sig_path.read_text(encoding="utf-8")) == norm:
                return False
        except Exception:
            pass
        stale = pdir / "_stale"
        stale.mkdir(exist_ok=True)
        for p in pdir.glob("*.npz"):
            os.replace(p, stale / p.name)
    sig_path.write_text(json.dumps(norm, ensure_ascii=False), encoding="utf-8")
    return True


def plan_case_set(cs: CaseSet):
    """Prepare inputs / part dirs and return the work description for one case_set.

    Returns None when the case_set is already complete at the target sample
    count, so a resumed run pays nothing for finished work.
    """
    csid, n, k = prepare_inputs(cs)
    configs = cs.configs
    rdir = RAW / cs.raw_stage / csid
    pdir = rdir / "parts"
    refdir = INPUTS / csid / "refparts"
    pdir.mkdir(parents=True, exist_ok=True)
    refdir.mkdir(parents=True, exist_ok=True)

    chunks = case_chunks(n, k)
    groups = config_groups(configs, chunks[0][1] - chunks[0][0], k)
    _sync_parts(pdir, {"n": n, "k": k, "ncfg": len(configs),
                       "chunks": chunks, "groups": groups})
    _sync_parts(refdir, {"n": n, "k": k, "chunks": chunks})

    done_marker = rdir / "metrics.json"
    if done_marker.exists():
        try:
            prev = json.loads(done_marker.read_text(encoding="utf-8"))
            if len(prev) == len(configs) and prev[0].get("n") == n:
                print(f"[{csid}] up to date ({n} cases)", flush=True)
                return None
        except Exception:
            pass
    # Nothing is deleted: outputs.npz / configs.json / metrics.json are
    # rewritten by assemble(), and a stale metrics.json can never be mistaken
    # for a fresh one because its per-config sample count differs from n.
    return dict(cs=cs, csid=csid, n=n, k=k, configs=configs, chunks=chunks,
                groups=groups, pdir=pdir, refdir=refdir)


def run_batch(batch, workers: int, pool=None) -> None:
    """Run a batch of case_sets with one shared submission wave.

    Submitting every unit of every case_set at once keeps the process pool
    saturated even when a single case_set only exposes one or two units (the
    K-scan stages), which is where per-case_set submission idles most workers.
    """
    if not batch:
        return
    own_pool = pool is None
    ex = ProcessPoolExecutor(max_workers=workers) if own_pool else pool
    t0 = time.time()
    try:
        ref_tasks = []
        for w in batch:
            ref_tasks += [(w["csid"], w["cs"].fmt, s, e,
                           str(w["refdir"] / f"r_{s:07d}.npz"))
                          for s, e in w["chunks"]]
        pending_ref = [t for t in ref_tasks if not Path(t[4]).exists()]
        if pending_ref:
            for f in as_completed([ex.submit(_ref_worker, t) for t in pending_ref]):
                f.result()
        print(f"[batch {len(batch)}] reference {len(pending_ref)}/"
              f"{len(ref_tasks)} chunks in {time.time()-t0:.1f}s", flush=True)

        comp_tasks = []
        for w in batch:
            for s, e in w["chunks"]:
                for lo, hi in w["groups"]:
                    comp_tasks.append((w["csid"], w["cs"].fmt, s, e,
                                       w["configs"][lo:hi],
                                       str(w["pdir"] / f"c_{s:07d}_{lo:04d}.npz")))
        pending = [t for t in comp_tasks if not Path(t[5]).exists()]
        print(f"[batch {len(batch)}] compute {len(comp_tasks)} units "
              f"({len(pending)} pending)", flush=True)
        t1 = time.time()
        if pending:
            futs = [ex.submit(_compute_worker, t) for t in pending]
            done = 0
            for f in as_completed(futs):
                f.result()
                done += 1
                if done % 50 == 0 or done == len(pending):
                    print(f"[batch {len(batch)}] {done}/{len(pending)} units "
                          f"{time.time()-t1:.1f}s", flush=True)
    finally:
        if own_pool:
            ex.shutdown()

    for w in batch:
        assemble(w["cs"], w["csid"], w["n"], w["k"], w["configs"], w["chunks"],
                 w["groups"], w["pdir"], w["refdir"])
        print(f"[{w['csid']}] total {time.time()-t0:.1f}s", flush=True)


def run_case_set(cs: CaseSet, workers: int, pool=None) -> None:
    w = plan_case_set(cs)
    if w is not None:
        run_batch([w], workers, pool=pool)


def run_stage(todo, workers: int, pool=None, wave: int = 0) -> None:
    """Run a list of case_sets in submission waves of `wave` case_sets each."""
    if wave <= 0:
        wave = max(1, workers * 2)
    planned = []
    for cs in todo:
        w = plan_case_set(cs)
        if w is not None:
            planned.append(w)
            if len(planned) >= wave:
                run_batch(planned, workers, pool=pool)
                planned = []
    if planned:
        run_batch(planned, workers, pool=pool)


def assemble(cs, csid, n, k, configs, chunks, groups, pdir, refdir):
    # reference
    S_all, E_all = [], []
    for s, e in chunks:
        with np.load(refdir / f"r_{s:07d}.npz") as z:
            S_all.append(z["S"])
            E_all.append(z["E"])
    S_ref = np.concatenate(S_all)
    E_ref = np.concatenate(E_all)
    assert len(S_ref) == n, (len(S_ref), n)
    np.savez(INPUTS / csid / "reference.npz", S_ref=S_ref, E_ref=E_ref)
    refs = [(int(s), int(e)) for s, e in zip(S_ref, E_ref)]

    bits = np.zeros((len(configs), n), dtype=np.uint32)
    flags = {kk: np.zeros((len(configs), n), dtype=np.uint8) for kk in FLAG_KEYS}
    for s, e in chunks:
        for lo, hi in groups:
            with np.load(pdir / f"c_{s:07d}_{lo:04d}.npz") as z:
                bits[lo:hi, s:e] = z["bits"]
                for kk in FLAG_KEYS:
                    flags[kk][lo:hi, s:e] = z[kk]

    metrics = []
    for i, cfg in enumerate(configs):
        m = compute_metrics(bits[i], refs, {kk: flags[kk][i] for kk in FLAG_KEYS})
        m.update(cid=cfg.cid, scheme=cfg.scheme, mode=cfg.mode, inter=cfg.inter,
                 pw=cfg.pw, aw=cfg.aw)
        metrics.append(m)

    rdir = RAW / cs.raw_stage / csid
    np.savez(rdir / "outputs.npz", bits=bits, **flags)
    (rdir / "configs.json").write_text(
        json.dumps([asdict(c) for c in configs], ensure_ascii=False, indent=2),
        encoding="utf-8")
    (rdir / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")


def cost_estimate(plan: list[CaseSet]) -> float:
    tot = 0.0
    for cs in plan:
        n = effective_n(cs)
        k = cs.real_k()
        tot += len(cs.configs) * n * SEC_PER_1024 * k / 1024.0
    return tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--wave", type=int, default=0,
                    help="case_sets submitted per wave (0 = 2 x workers)")
    args = ap.parse_args()

    plan = build_plan()
    if args.list:
        by = {}
        for cs in plan:
            by.setdefault(cs.raw_stage, []).append(cs)
        for st, rows in by.items():
            n = effective_n(rows[0])
            print(f"{st:<12} case_sets={len(rows):>4}  cfg={len(rows[0].configs):>4}"
                  f"  n={n:>6}  K={sorted({r.real_k() for r in rows})}")
        print(f"\ntotal single-core estimate: {cost_estimate(plan)/3600:.2f} h")
        print(f"at {args.workers} workers: "
              f"{cost_estimate(plan)/3600/args.workers:.2f} h wall (ideal)")
        return

    if args.all:
        todo = plan
    elif args.stage:
        todo = [cs for cs in plan if cs.raw_stage == args.stage]
        if not todo:
            raise SystemExit(f"unknown stage {args.stage}")
    else:
        raise SystemExit("give --stage or --all or --list")

    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        run_stage(todo, args.workers, pool=pool, wave=args.wave)
    print(f"ALL DONE in {(time.time()-t0)/3600:.2f} h", flush=True)


if __name__ == "__main__":
    main()
