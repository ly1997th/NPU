"""TCacc (3.8/3.9) verification.

Three groups of checks:

1. ``verify_qk``      -- floor shift + corr carry-in is bit-identical to Q_k
                          (signed RNE) over a large random sweep.
2. ``verify_frac``    -- ``model.tcadd_step`` (bit model) agrees bit-for-bit with
                          ``bit_exact.tcadd_frac`` (exact rational model).
3. ``directed_cases`` -- targeted hardware corner cases: deep alignment on an
                          unnormalised seed, the d = aw+2 cap boundary, ovf carry
                          into right normalisation, corr_r ties, and negative
                          floor alignment.

Run with:  python -m experiments.tcacc_verify
"""
from __future__ import annotations

import json
import random
from fractions import Fraction
from pathlib import Path

from .bit_exact import tcadd_frac
from .model import tc_corr, tc_grs, tcadd_step

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "processed" / "tcacc_verify.json"


# ---------------------------------------------------------------------------
# 1. floor shift + corr  ==  Q_k
# ---------------------------------------------------------------------------

def q_k(x: int, k: int) -> int:
    """Signed RNE: sgn(x) * RNE(|x| / 2^k)."""
    if k <= 0:
        return x << (-k)
    mag = abs(x)
    q, r = divmod(mag, 1 << k)
    half = 1 << (k - 1)
    if r > half or (r == half and (q & 1)):
        q += 1
    return q if x > 0 else -q


def verify_qk(trials: int = 400_000, seed: int = 20261207):
    rng = random.Random(seed)
    bad = 0
    for _ in range(trials):
        L = rng.randint(1, 48)
        mag = rng.getrandbits(L) | (1 << (L - 1))
        x = mag if rng.random() < 0.5 else -mag
        k = rng.randint(0, L + 6)
        keep, grd, stk = tc_grs(x, k)
        got = keep + tc_corr(keep, grd, stk)
        want = q_k(x, k)
        if got != want:
            bad += 1
    # exhaustive small sweep, including every tie pattern
    for x in range(-4096, 4097):
        for k in range(0, 14):
            keep, grd, stk = tc_grs(x, k)
            if keep + tc_corr(keep, grd, stk) != q_k(x, k):
                bad += 1
    return dict(trials=trials, exhaustive="x in [-4096,4096], k in [0,13]",
                violations=bad)


# ---------------------------------------------------------------------------
# 2. bit model vs exact rational model
# ---------------------------------------------------------------------------

def verify_frac(trials: int = 200_000, seed: int = 20261208):
    rng = random.Random(seed)
    bad = 0
    for _ in range(trials):
        aw = rng.randint(4, 40)
        w = rng.randint(2, max(3, aw + 6))
        R = rng.getrandbits(w) | (1 << (w - 1))
        if rng.random() < 0.5:
            R = -R
        eR = rng.randint(-40, 40)
        w2 = rng.randint(1, max(2, aw + 6))
        A = rng.getrandbits(w2) | (1 << (w2 - 1))
        if rng.random() < 0.5:
            A = -A
        e = rng.randint(-40, 40)
        b1 = tcadd_step(R, eR, A, e, aw)
        b2 = tcadd_frac(R, eR, A, e, aw)
        if b1 != b2:
            bad += 1
    return dict(trials=trials, violations=bad)


# ---------------------------------------------------------------------------
# 3. directed corner cases
# ---------------------------------------------------------------------------

def _value(R, eR):
    return Fraction(R) * Fraction(2) ** eR


def directed_cases():
    rows = []

    def add(name, aw, steps, note):
        acc = None
        for A, e in steps:
            if acc is None:
                acc = (A, e)
                continue
            R, eR = acc
            R2, e2 = tcadd_step(R, eR, A, e, aw)
            acc = None if R2 == 0 else (R2, e2)
        exact = sum((Fraction(A) * Fraction(2) ** e for A, e in steps), Fraction(0))
        got = Fraction(0) if acc is None else _value(*acc)
        if acc is not None:
            norm_ok = (1 << aw) <= abs(acc[0]) < (1 << (aw + 1))
        else:
            norm_ok = True
        rows.append(dict(case=name, aw=aw, steps=[list(s) for s in steps],
                         acc=None if acc is None else list(acc),
                         value=str(got), exact=str(exact),
                         rel_err=float(abs(got - exact) / abs(exact))
                         if exact != 0 else 0.0,
                         normalised=norm_ok, note=note))

    # (1) deep alignment against an unnormalised seed
    add("deep_align_unnormalised_seed", 8, [(3, 0), (1, -30)],
        "seed R=3 is unnormalised; d is capped at aw+2=10, operand collapses "
        "into sticky, contribution 0, CLZ left-normalises the result")
    add("deep_align_unnormalised_seed_neg", 8, [(3, 0), (-1, -30)],
        "negative operand under the same cap: keep=-1, GRD=1, STK=1 -> corr=1, "
        "contribution 0")

    # (2) d = aw+2 cap boundary
    add("cap_boundary_d_eq_aw_plus_2", 8, [(300, 0), (1, -10)],
        "d = aw+2 exactly; GRD = bit9 of 1 = 0 -> contribution 0")
    add("cap_boundary_d_gt_aw_plus_2", 8, [(300, 0), (1, -11)],
        "d = aw+3 clamped to aw+2; identical result to d = aw+2")
    add("just_below_cap_tie", 8, [(300, 0), (256, -9)],
        "d = aw+1; GRD=1, STK=0, S_keep even -> corr=0, exact tie rounds to even")
    add("just_below_cap_above_tie", 8, [(300, 0), (257, -9)],
        "d = aw+1; GRD=1, STK=1 -> corr=1, rounds up")

    # (3) ovf carry into right normalisation
    add("ovf_right_normalise_exact", 8, [(500, 0), (500, 0)],
        "sum 1000 overflows the aw+2-bit range -> right shift 1, e+1, S[0]=0 "
        "so corr_r = 0")
    add("ovf_right_normalise_tie", 8, [(501, 0), (500, 0)],
        "sum 1001: S[0]=1, S[1]=0 -> corr_r = 0, tie rounds to even")
    add("ovf_right_normalise_round_up", 8, [(503, 0), (500, 0)],
        "sum 1003: S[0]=1, S[1]=1 -> corr_r = 1, rounds up")
    add("ovf_right_normalise_negative", 8, [(-500, 0), (-500, 0)],
        "negative overflow, right shift with corr_r")

    # (4) corr_r tie variants on the alignment side
    add("align_tie_even", 8, [(300, 0), (256, -9)],
        "alignment tie resolved to even by S_keep[0]")
    add("align_tie_odd", 8, [(301, 0), (256, -9)],
        "same tie but S_keep[0]=1 -> corr=1")

    # (5) negative floor alignment
    add("negative_floor_align_tie", 8, [(300, 0), (-5, -1)],
        "keep=floor(-5/2)=-3, GRD=1, STK=0, S_keep[0]=1 -> corr=1; "
        "equals Q_1(-5) = -2, not floor(-3)")
    add("negative_floor_align_sticky", 8, [(300, 0), (-7, -2)],
        "keep=-2, GRD=bit1(-7)=0 -> corr=0; equals Q_2(-7) = -2")
    add("negative_floor_align_round", 8, [(300, 0), (-13, -3)],
        "keep=-2, GRD=1, STK=1 -> corr=1; equals Q_3(-13) = -2")

    # (6) exact cancellation and re-seeding
    add("exact_cancel", 8, [(300, 0), (-300, 0)],
        "sum is exactly zero -> accumulator returns to the seed state")

    return rows


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    res = dict(
        qk=verify_qk(),
        frac=verify_frac(),
        directed=directed_cases(),
    )
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Q_k equivalence :", res["qk"])
    print("bit vs Fraction :", res["frac"])
    bad = [r for r in res["directed"] if not r["normalised"]]
    print("directed cases  :", len(res["directed"]), "not normalised:", len(bad))
    for r in res["directed"]:
        print(f"  {r['case']:<38} acc={r['acc']} rel={r['rel_err']:.3e}")
    print("written", OUT)


if __name__ == "__main__":
    main()
