"""Paired comparisons and tail intervals on the decision-config deep sample."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import stats

from .metrics import fp32_bits_value
from .reference import ref_to_float

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw" / "deep"
OUT = ROOT / "results" / "processed" / "deep_analysis.json"
B = 1000
TAU = 1e-12
EPS = 1e-30

PRIMARY = [
    ("3.3_pw24", "3.4_pw24", "RNE vs truncation at pw=24"),
    ("3.5_aw30", "3.5_aw44", "aw=30 vs aw=44"),
    ("3.6_pw24_aw36", "3.8_pw24_aw36", "fpacc vs TCacc"),
]
EXTRA = [
    ("3.3_pw20", "3.4_pw20", "RNE vs truncation at pw=20"),
    ("3.3_pw28", "3.4_pw28", "RNE vs truncation at pw=28"),
]
EXPLORATORY = ["3.2", "3.3_pw24", "3.4_pw24", "3.5_aw36",
               "3.6_pw24_aw36", "3.7_pw24_aw36", "3.8_pw24_aw36",
               "3.9_pw24_aw36"]


def case_errors(bits, refs):
    ref = np.array([ref_to_float(S, E) for S, E in refs], dtype=np.float64)
    out, is_inf, is_nan = fp32_bits_value(bits)
    finite = np.isfinite(ref) & np.isfinite(out) & ~is_nan & ~is_inf
    abs_err = np.where(finite, np.abs(out - ref), np.nan)
    rel = np.full(len(ref), np.nan)
    mask = finite & (np.abs(ref) >= TAU)
    rel[mask] = abs_err[mask] / np.maximum(np.abs(ref[mask]), EPS)
    return abs_err, rel, finite


def paired_bootstrap(a, b, rng, qs=(99.0, 99.9)):
    n = len(a)
    vals = {q: np.empty(B) for q in qs}
    for k in range(B):
        idx = rng.integers(0, n, n)
        for q in qs:
            vals[q][k] = np.nanpercentile(a[idx], q) - np.nanpercentile(b[idx], q)
    out = {}
    for q in qs:
        point = float(np.nanpercentile(a, q) - np.nanpercentile(b, q))
        out[q] = dict(point=point, lo=float(np.percentile(vals[q], 2.5)),
                      hi=float(np.percentile(vals[q], 97.5)))
    return out


def bh(pvals, alpha=0.05):
    p = np.asarray(pvals, dtype=float)
    order = np.argsort(p)
    m = len(p)
    q = np.empty(m)
    prev = 1.0
    for rank in range(m - 1, -1, -1):
        i = order[rank]
        prev = min(prev, p[i] * m / (rank + 1))
        q[i] = prev
    return q


def _wilcoxon_p(d):
    """Wilcoxon signed-rank p-value with an explicit degenerate branch.

    When every paired difference is exactly zero the statistic is 0/0 and scipy
    returns NaN; the honest reading is "no evidence of a difference", i.e. p=1.
    """
    nz = d[d != 0]
    if len(nz) == 0:
        return 1.0
    try:
        p = float(stats.wilcoxon(d, zero_method="wilcox").pvalue)
    except ValueError:
        return 1.0
    return p if np.isfinite(p) else 1.0


def main():
    rng = np.random.default_rng(20261202)
    out = {}
    for cdir in sorted(RAW.glob("deep_*")):
        cs = cdir.name
        if not (cdir / "outputs.npz").exists():
            print("skip missing", cs, flush=True)
            continue
        z = np.load(cdir / "outputs.npz")
        cfg = json.loads((cdir / "configs.json").read_text(encoding="utf-8"))
        ids = [c["cid"] for c in cfg]
        rz = np.load(ROOT / "results" / "inputs" / cs / "reference.npz")
        refs = [(int(s), int(e)) for s, e in zip(rz["S_ref"], rz["E_ref"])]
        if z["bits"].shape[1] != len(refs):
            print("skip incomplete", cs, z["bits"].shape, len(refs), flush=True)
            continue
        errs = {cid: case_errors(z["bits"][ids.index(cid)], refs)
                for cid in set(sum(([a, b] for a, b, _ in PRIMARY + EXTRA), []))
                | set(EXPLORATORY)}

        def compare(a, b, label):
            ae, re, _ = errs[a]
            be, bre, _ = errs[b]
            d = ae - be
            valid = d[np.isfinite(d)]
            n = len(valid)
            nz = valid[valid != 0]
            sign_p = (stats.binomtest(int(np.sum(nz < 0)), len(nz), 0.5).pvalue
                      if len(nz) else 1.0)
            wil_p = _wilcoxon_p(valid)
            boot = paired_bootstrap(re, bre, rng)
            p99, p999 = boot[99.0], boot[99.9]
            return dict(
                case_set=cs, a=a, b=b, label=label, n=n,
                median_d=float(np.median(valid)),
                mean_d=float(np.mean(valid)),
                frac_a_better=float(np.mean(valid < 0)),
                sign_p=float(sign_p), wilcoxon_p=float(wil_p),
                p99_a=float(np.nanpercentile(re, 99)),
                p99_b=float(np.nanpercentile(bre, 99)),
                p99_diff=p99,
                p999_a=float(np.nanpercentile(re, 99.9)),
                p999_b=float(np.nanpercentile(bre, 99.9)),
                p999_diff=p999,
            )

        rows = [compare(*pair) for pair in PRIMARY]
        extra_rows = [compare(*pair) for pair in EXTRA]
        # exploratory: all pairs among the eight schemes at representative points
        pvals, pairs = [], []
        for i in range(len(EXPLORATORY)):
            for j in range(i + 1, len(EXPLORATORY)):
                a, b = EXPLORATORY[i], EXPLORATORY[j]
                d = errs[a][0] - errs[b][0]
                d = d[np.isfinite(d)]
                p = _wilcoxon_p(d)
                pvals.append(p)
                pairs.append((a, b, float(p)))
        qvals = bh(pvals)
        expl = [dict(a=a, b=b, p=p, q=float(q))
                for (a, b, p), q in zip(pairs, qvals)]
        out[cs] = dict(primary=rows, extra=extra_rows, exploratory=expl,
                       n_expl=len(expl),
                       n_expl_sig=int(sum(q < 0.05 for q in qvals)))
        print(cs, "primary",
              [(r["a"], r["b"], r["p99_diff"]["point"]) for r in rows],
              "extra", [(r["a"], r["b"], r["wilcoxon_p"]) for r in extra_rows],
              "expl sig", out[cs]["n_expl_sig"], "/", len(expl), flush=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print("written", OUT)


if __name__ == "__main__":
    main()
