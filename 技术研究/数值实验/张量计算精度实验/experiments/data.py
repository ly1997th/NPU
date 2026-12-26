"""Synthetic and real-slice case generation."""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

import numpy as np

from .codec import FORMATS, fp8_to_float, mx_quantize

LLM_ROOT = Path(os.environ.get("LLM_ROOT", "<LLM_ROOT>"))


# ---------------------------------------------------------------------------
# synthetic distributions
# ---------------------------------------------------------------------------

def _d5_softmax(rng, n, k):
    i = np.arange(k, dtype=np.float64)
    logits = -np.sqrt(i)
    logits = logits[None, :] + rng.normal(scale=0.05, size=(n, k))
    logits = logits - logits.max(axis=1, keepdims=True)
    p = np.exp(logits / 0.7)
    return (p / p.sum(axis=1, keepdims=True)).astype(np.float32)


def _case_rng(seed: int, i: int):
    """Per-case generator: case i depends only on (seed, i), never on n.

    This makes the sample sequence prefix-stable, so raising n appends new cases
    instead of regenerating the old ones.
    """
    return np.random.default_rng([int(seed), int(i)])


def _one_synthetic_case(dist: str, rng, k: int):
    if dist == "D1":
        x = rng.normal(size=k)
        w = rng.normal(size=k)
    elif dist == "D2":
        x = rng.uniform(-1, 1, size=k)
        w = rng.uniform(-1, 1, size=k)
    elif dist == "D3":
        a, xmin = 1.2, 1.0
        x = xmin * rng.random(k) ** (-1.0 / a)
        w = xmin * rng.random(k) ** (-1.0 / a)
        x *= rng.choice([-1.0, 1.0], size=k)
        w *= rng.choice([-1.0, 1.0], size=k)
    elif dist == "D4":
        def mix():
            comp = rng.choice(3, size=k, p=[0.90, 0.09, 0.01])
            sd = np.array([0.05, 1.0, 3.0])
            return rng.normal(size=k) * sd[comp]
        x, w = mix(), mix()
    elif dist == "D5":
        x, w = _d5_softmax(rng, 1, k)[0], _d5_softmax(rng, 1, k)[0]
    else:
        raise ValueError(dist)
    return np.asarray(x, dtype=np.float32), np.asarray(w, dtype=np.float32)


def synthetic_pair(dist: str, n: int, k: int, seed: int, start: int = 0):
    """Cases [start, start+n) of the prefix-stable sequence for (dist, k, seed)."""
    xs = np.empty((n, k), dtype=np.float32)
    ws = np.empty((n, k), dtype=np.float32)
    for j in range(n):
        xs[j], ws[j] = _one_synthetic_case(dist, _case_rng(seed, start + j), k)
    return xs, ws


def quantized_synthetic(dist, n, k, seed, fmt, return_orig=False, start=0):
    x, w = synthetic_pair(dist, n, k, seed, start=start)
    cx, ax = mx_quantize(x, fmt)
    cw, aw = mx_quantize(w, fmt)
    if return_orig:
        return cx, cw, ax, aw, np.asarray(x, np.float32), np.asarray(w, np.float32)
    return cx, cw, ax, aw


# ---------------------------------------------------------------------------
# real assets
# ---------------------------------------------------------------------------

_MODEL_DIRS = {
    "ds": LLM_ROOT / "DeepSeek-V4.1-Flash-FP8-MatMul",
    "glm": LLM_ROOT / "GLM-5.3-FP8-MatMul",
}


@lru_cache(maxsize=4)
def _selection(model: str):
    p = LLM_ROOT / "meta" / model / "selection_fp8.json"
    return json.loads(p.read_text(encoding="utf-8"))["tensors"]


def _meta(model: str, name: str):
    for t in _selection(model):
        if t["name"] == name:
            return t
    raise KeyError(name)


def _has_tensor(model: str, name: str) -> bool:
    return any(t["name"] == name for t in _selection(model))


def _load_tensor(model: str, name: str):
    import torch
    from safetensors import safe_open

    t = _meta(model, name)
    path = _MODEL_DIRS[model] / t["shard"]
    with safe_open(str(path), framework="pt") as f:
        v = f.get_tensor(name)
    dt = str(v.dtype).lower()
    if "float8" in dt or "f8" in dt or "e8m0" in dt:
        v = v.view(torch.uint8)
    return v


def _load_activation(model: str, layer: int, target: str):
    import torch
    from safetensors import safe_open

    path = LLM_ROOT / "activations" / model / f"layer{layer:02d}_{target}.safetensors"
    with safe_open(str(path), framework="pt") as f:
        key = list(f.keys())[0]
        x = f.get_tensor(key)
    return x.to(torch.float32).numpy()


@lru_cache(maxsize=8)
def _row_order(model: str, layer: int, target: str, seed: int, n_rows: int):
    """Fixed permutation of activation rows.

    Case i takes entry i of this permutation, so raising n appends new rows and
    never re-draws the earlier ones.  Requires n <= n_rows.
    """
    return np.random.default_rng([int(seed), 0]).permutation(n_rows)


@lru_cache(maxsize=8)
def _col_order(model: str, layer: int, target: str, seed: int, out_dim: int):
    """Fixed permutation of weight columns; case i takes entry i mod out_dim."""
    return np.random.default_rng([int(seed), 1]).permutation(out_dim)


@lru_cache(maxsize=8)
def _real_source(model: str, layer: int, target: str):
    """Load activation matrix and matching weight tensor/scale once."""
    if model == "ds":
        x = _load_activation("ds", layer, target)
        if target == "attn_in":
            wname, sname = f"layers.{layer}.attn.wkv.weight", f"layers.{layer}.attn.wkv.scale"
        elif target == "q_lora":
            wname, sname = f"layers.{layer}.attn.wq_b.weight", f"layers.{layer}.attn.wq_b.scale"
        elif target == "attn_out":
            wname, sname = f"layers.{layer}.attn.wo_b.weight", f"layers.{layer}.attn.wo_b.scale"
        else:
            wname, sname = f"layers.{layer}.ffn.shared_experts.w1.weight", f"layers.{layer}.ffn.shared_experts.w1.scale"
        w = _load_tensor("ds", wname)
        s = _load_tensor("ds", sname)
        return x, w.numpy(), s.numpy(), "ds_native"
    if model == "glm":
        x = _load_activation("glm", layer, target)
        if target == "attn_in":
            wname, sname = f"model.layers.{layer}.self_attn.q_a_proj.weight", f"model.layers.{layer}.self_attn.q_a_proj.weight_scale_inv"
        elif target == "q_lora":
            wname, sname = f"model.layers.{layer}.self_attn.q_b_proj.weight", f"model.layers.{layer}.self_attn.q_b_proj.weight_scale_inv"
        elif target == "attn_out":
            wname, sname = f"model.layers.{layer}.self_attn.o_proj.weight", f"model.layers.{layer}.self_attn.o_proj.weight_scale_inv"
        else:
            shared = f"model.layers.{layer}.mlp.shared_experts.up_proj.weight"
            if _has_tensor("glm", shared):
                wname, sname = shared, f"model.layers.{layer}.mlp.shared_experts.up_proj.weight_scale_inv"
            else:
                wname, sname = f"model.layers.{layer}.mlp.up_proj.weight", f"model.layers.{layer}.mlp.up_proj.weight_scale_inv"
        w = _load_tensor("glm", wname)
        s = _load_tensor("glm", sname)
        return x, w.numpy(), s.numpy(), "glm_native"
    raise ValueError(model)


def _glm_dequant(w_codes, scale, block=128):
    # w_codes [out,K] uint8, scale [out/128,K/128] float32
    val = fp8_to_float(w_codes, "E4M3")
    reps = np.repeat(np.repeat(scale, block, axis=0), block, axis=1)
    return val * reps[: val.shape[0], : val.shape[1]]


def real_pair(model: str, layer: int, target: str, n: int, seed: int, fmt: str,
              return_orig: bool = False, start: int = 0):
    """Return (cx,cw,ax,aw) for cases [start, start+n) of the real slices.

    DS keeps native E4M3 codes/scales when fmt == E4M3.
    GLM is dequantised and re-quantised to MX32 (simulated).
    E5M2 is always re-quantised from the decoded/real values.
    With return_orig=True, also returns the unquantised (xs, wval).
    """
    x, w, s, kind = _real_source(model, layer, target)
    k = x.shape[-1]
    x = x.reshape(-1, k)
    out_dim = w.shape[0]
    n_rows = x.shape[0]
    if start + n > n_rows:
        raise ValueError(
            f"cases [{start},{start+n}) exceed the {n_rows} activation rows")
    rows = _row_order(model, layer, target, seed, n_rows)[start:start + n]
    cols = _col_order(model, layer, target, seed, out_dim)[
        np.arange(start, start + n) % out_dim]
    xs = x[rows]

    if kind == "ds_native" and fmt == "E4M3":
        cx, ax = mx_quantize(xs, "E4M3")
        # w: [out,K] uint8, s: [out/32,K/32] uint8 E8M0 codes
        cw = w[cols]
        beta = s[cols // 32]
        if return_orig:
            sc = beta.astype(np.float64)
            sc = np.where(sc == 255, 0.0, np.exp2(sc - 127.0))
            wval = fp8_to_float(cw, "E4M3") * np.repeat(sc, 32, axis=1)
            return cx, cw, ax, beta, xs, wval
        return cx, cw, ax, beta

    if kind == "ds_native":
        sc = s[cols // 32].astype(np.float64)
        sc = np.where(sc == 255, 0.0, np.exp2(sc - 127.0))
        wval = fp8_to_float(w[cols], "E4M3") * np.repeat(sc, 32, axis=1)
    elif kind == "glm_native":
        wval = _glm_dequant(w, s)[cols]
    else:
        raise ValueError(kind)
    cx, ax = mx_quantize(xs, fmt)
    cw, aw = mx_quantize(wval, fmt)
    if return_orig:
        return cx, cw, ax, aw, xs, wval
    return cx, cw, ax, aw


def real_row_count(model: str, layer: int, target: str) -> int:
    """Number of activation rows available for a real slice."""
    x, _, _, _ = _real_source(model, layer, target)
    return int(x.reshape(-1, x.shape[-1]).shape[0])


def _glm_expert_source(layer: int, expert: int):
    wname = f"model.layers.{layer}.mlp.experts.{expert}.up_proj.weight"
    sname = f"model.layers.{layer}.mlp.experts.{expert}.up_proj.weight_scale_inv"
    w = _load_tensor("glm", wname)
    s = _load_tensor("glm", sname)
    return w.numpy(), s.numpy()


def expert_pair(layer: int, expert: int, n: int, seed: int, fmt: str):
    """GLM real routed-expert weight paired with empirical shared_in rows.

    The X side is not a true routed-expert input (routing is unavailable), so
    cases from this path are reported as calibrated_synthetic, not real slices.
    """
    x = _load_activation("glm", layer, "shared_in")
    k = x.shape[-1]
    x = x.reshape(-1, k)
    w, s = _glm_expert_source(layer, expert)
    out_dim = w.shape[0]
    rows = _row_order("glm", layer, "shared_in", seed, x.shape[0])[:n]
    cols = _col_order("glm", layer, f"expert{expert}", seed, out_dim)[
        np.arange(n) % out_dim]
    xs = x[rows]
    wval = _glm_dequant(w, s)[cols]
    cx, ax = mx_quantize(xs, fmt)
    cw, aw = mx_quantize(wval, fmt)
    return cx, cw, ax, aw


# ---------------------------------------------------------------------------
# input persistence: plain .npy so workers can mmap-slice a case range
# ---------------------------------------------------------------------------

INPUT_ARRAYS = ("cx", "cw", "alpha", "beta")


def save_inputs(cdir: Path, cx, cw, alpha, beta):
    cdir.mkdir(parents=True, exist_ok=True)
    for name, arr in zip(INPUT_ARRAYS, (cx, cw, alpha, beta)):
        np.save(cdir / f"{name}.npy", np.ascontiguousarray(arr))


def load_inputs(cdir: Path, mmap: bool = False):
    """Return (cx, cw, alpha, beta); mmap=True keeps them memory-mapped."""
    mode = "r" if mmap else None
    return tuple(np.load(cdir / f"{n}.npy", mmap_mode=mode)
                 for n in INPUT_ARRAYS)


def inputs_exist(cdir: Path) -> bool:
    return all((cdir / f"{n}.npy").exists() for n in INPUT_ARRAYS)
