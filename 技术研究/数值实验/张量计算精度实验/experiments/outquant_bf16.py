"""FP32 -> BF16 round-trip metrics for the eight schemes (deep stage).

BF16 is round-to-nearest-even on the top 16 bits of the FP32 word:
    bf = (u + 0x7FFF + ((u >> 16) & 1)) >> 16
The dequantised value is bf << 16 interpreted as FP32.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
OUT = ROOT / "results" / "processed" / "outquant_bf16.json"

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

STAGE = "deep"


def bf16_round(bits: np.ndarray) -> np.ndarray:
    u = np.asarray(bits, dtype=np.uint32).astype(np.uint64)
    lsb = (u >> 16) & 1
    bf = ((u + 0x7FFF + lsb) >> 16) & 0xFFFF
    return bf.astype(np.uint16)


def bf16_to_fp64(bf: np.ndarray) -> np.ndarray:
    bits = np.asarray(bf, dtype=np.uint32) << 16
    return bits.view(np.float32).astype(np.float64)


def metrics(out: np.ndarray, dq: np.ndarray, bf: np.ndarray):
    finite = np.isfinite(out) & np.isfinite(dq)
    o = out[finite]
    d = dq[finite]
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

    ad = np.abs(d)
    with np.errstate(divide="ignore", invalid="ignore"):
        expo = np.floor(np.log2(np.maximum(ad, 1e-300)))
    grid = np.where(ad > 0, np.exp2(expo - 7.0), np.exp2(-133.0))
    ulp = abs_err / grid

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
        bf16_ulp_p50=float(np.percentile(ulp, 50)),
        bf16_ulp_p99=float(np.percentile(ulp, 99)),
        bf16_ulp_max=float(ulp.max()),
        underflow_zero_frac=float(np.mean((o != 0) & (d == 0))),
        overflow_inf_frac=float(np.mean(np.isfinite(o) & ~np.isfinite(d))),
    )


def main():
    rows = []
    sdir = RAW / STAGE
    for cs in sorted(p.name for p in sdir.iterdir() if p.is_dir()):
        d = sdir / cs
        cfgs = json.loads((d / "configs.json").read_text(encoding="utf-8"))
        with np.load(d / "outputs.npz", mmap_mode="r") as z:
            bits = z["bits"]
            for name, want in DECISION.items():
                idx = next((i for i, c in enumerate(cfgs)
                            if (c["scheme"], c["pw"], c["aw"]) == want), None)
                if idx is None:
                    continue
                b = np.asarray(bits[idx], dtype=np.uint32)
                out = b.view(np.float32).astype(np.float64)
                bf = bf16_round(b)
                dq = bf16_to_fp64(bf)
                m = metrics(out, dq, bf)
                m.update(case_set=cs, stage=STAGE, scheme=name,
                         cid=cfgs[idx]["cid"], pw=want[1], aw=want[2])
                rows.append(m)
        print("[%s] %d rows" % (cs, len(rows)), flush=True)
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print("written", OUT, "rows", len(rows))


if __name__ == "__main__":
    main()
