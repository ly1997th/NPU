"""Output quantisation round trip with saturation / underflow accounting.

Adds to ``outquant_run.py``:
  * how often the block-maximum element itself saturates (bias 119 puts
    ``amax/scale`` into ``[256,512)`` while the E4M3 maximum is 448, so any
    block whose ``amax/scale`` exceeds 448 clips its own largest element),
  * how often an element underflows to a zero code,
  * a ``block=1`` control that gives every output its own E8M0 scale, which
    isolates the cost of sharing one scale across 32 outputs from the cost of
    the E4M3 format itself.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from .metrics import fp32_bits_value
from .outquant import dequant_block, float_to_bits, quant_block

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
OUT = ROOT / "results" / "processed" / "outquant.json"

TAU = 1e-12
EPS = 1e-30

DECISION = {
    "3.2": ("3.2", 0, 0),
    "3.3": ("3.3", 24, 0),
    "3.4": ("3.4", 24, 0),
    "3.5": ("3.5", 0, 36),
    "3.6": ("3.6", 24, 36),
    "3.7": ("3.7", 24, 36),
    "3.8": ("3.8", 24, 36),
    "3.9": ("3.9", 24, 36),
}


def _roundtrip(bits: np.ndarray, block: int):
    shp = bits.shape
    flat = np.ascontiguousarray(bits).reshape(-1)
    rem = flat.size % block
    pad = 0 if rem == 0 else block - rem
    if pad:
        flat = np.concatenate([flat, np.zeros(pad, dtype=np.uint32)])
    codes, scales = quant_block(flat, block)
    dq = dequant_block(codes, scales, block)
    n = flat.size - pad
    return (dq[:n].reshape(shp), codes[:n].reshape(shp),
            np.repeat(scales, block)[:n].reshape(shp))


def _metrics(out: np.ndarray, dq: np.ndarray, codes: np.ndarray,
             scales: np.ndarray, block: int):
    finite = np.isfinite(out) & np.isfinite(dq)
    if not finite.any():
        return None
    o = out[finite]
    d = dq[finite]
    c = codes[finite]
    s = scales[finite]

    abs_err = np.abs(d - o)
    near = np.abs(o) < TAU
    rmask = ~near & (o != 0)
    if rmask.any():
        rel = abs_err[rmask] / np.maximum(np.abs(o[rmask]), EPS)
        p50, p99, p999, rmax = (float(x) for x in
                                np.percentile(rel, [50, 99, 99.9, 100]))
    else:
        p50 = p99 = p999 = rmax = float("nan")

    e = d - o
    denom = max(float(np.sqrt(np.sum(o * o))), 1e-300)
    l2 = float(np.sqrt(np.sum(e * e)) / denom)
    snr = float(-20.0 * np.log10(l2)) if l2 > 0 else float("inf")

    # event accounting -----------------------------------------------------
    nz = (c & 0x7F) != 0
    zero_code = ~nz & (o != 0)            # output was non-zero, code is zero
    sat_code = (c & 0x7F) == 0x7E         # landed on the saturation code
    scale = np.where(s.astype(np.float64) == 255, 0.0,
                     np.exp2(s.astype(np.float64) - 127.0))
    # a saturated code only loses information when the true value exceeds it
    sat_loss = sat_code & (np.abs(o) > np.abs(d) * (1 + 1e-9))

    # ULP on the E4M3 grid at that element: spacing is 2^(e4-7-3) for a normal
    # value with unbiased exponent floor(log2|d|); the subnormal grid is 2^-9.
    ad = np.abs(d)
    with np.errstate(divide="ignore", invalid="ignore"):
        expo = np.floor(np.log2(np.maximum(ad, 1e-300)))
    grid = np.where(ad > 0, np.exp2(expo - 3.0), np.exp2(-9.0))
    ulpv = abs_err / grid

    return dict(
        n=int(out.size),
        finite=int(finite.sum()),
        near_zero=int(near.sum()),
        rel_p50=p50, rel_p99=p99, rel_p999=p999, rel_max=rmax,
        abs_max=float(abs_err.max()),
        l2_relative=l2, snr_db=snr,
        signed_mean=float(np.mean(e)),
        pos_ratio=float(np.mean(e > 0)), neg_ratio=float(np.mean(e < 0)),
        exact_frac=float(np.mean(abs_err == 0)),
        e4m3_ulp_p50=float(np.percentile(ulpv, 50)),
        e4m3_ulp_p99=float(np.percentile(ulpv, 99)),
        e4m3_ulp_max=float(ulpv.max()),
        zero_code_frac=float(np.mean(zero_code)),
        sat_code_frac=float(np.mean(sat_code)),
        sat_loss_frac=float(np.mean(sat_loss)),
        scale_min=float(np.min(scale)),
        scale_max=float(np.max(scale)),
        n_blocks=int(out.size // block),
    )


def run_case_set(stage: str, cs: str, schemes=tuple(DECISION)):
    d = RAW / stage / cs
    cfgs = json.loads((d / "configs.json").read_text(encoding="utf-8"))
    rows = []
    with np.load(d / "outputs.npz", mmap_mode="r") as z:
        bits = z["bits"]
        for name in schemes:
            want = DECISION[name]
            idx = next((i for i, c in enumerate(cfgs)
                        if (c["scheme"], c["pw"], c["aw"]) == want), None)
            if idx is None:
                continue
            b = np.asarray(bits[idx], dtype=np.uint32)
            out, _, _ = fp32_bits_value(b)
            for block in (32, 1):
                dq, codes, scales = _roundtrip(b, block)
                m = _metrics(out, dq, codes, scales, block)
                if m is None:
                    continue
                m.update(case_set=cs, stage=stage, scheme=name,
                         cid=cfgs[idx]["cid"], pw=want[1], aw=want[2],
                         block=block)
                rows.append(m)
    return rows


def main():
    stages = sys.argv[1].split(",") if len(sys.argv) > 1 else ["core", "deep"]
    rows = []
    for stage in stages:
        sdir = RAW / stage
        if not sdir.is_dir():
            continue
        for cs in sorted(p.name for p in sdir.iterdir() if p.is_dir()):
            r = run_case_set(stage, cs)
            rows.extend(r)
            print("[%s/%s] %d rows" % (stage, cs, len(r)), flush=True)
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print("written", OUT, "rows", len(rows))


if __name__ == "__main__":
    main()
