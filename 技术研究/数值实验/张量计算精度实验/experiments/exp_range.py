"""统计块指数 e_b 与累加器指数 e_R 的实际取值范围。

用于判断「8 bit 无符号指数、bias 127」的可表示区间 [-127, 128] 在本轮
自然数据上是否被突破，从而确定饱和钳位是否会被触发。
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from experiments.codec import FORMATS
from experiments.data import inputs_exist, load_inputs
from experiments.model import block_list, fpacc_accumulate, tcacc_accumulate
from experiments.runner import product_arrays

ROOT = Path(__file__).resolve().parent.parent
INPUTS = ROOT / "results" / "inputs"

LO, HI = -127, 128          # 8 bit 无符号 + bias 127


def scan(csid, n_cases, pw, aw):
    d = INPUTS / csid
    if not inputs_exist(d):
        return None
    meta = json.loads((d / "cases.json").read_text(encoding="utf-8"))
    fmt = meta["fmt"]
    cx, cw, alpha, beta = load_inputs(d)
    P, C = product_arrays(cx, cw, fmt)
    Pr = P.reshape(cx.shape[0], -1, 16)
    Cr = C.reshape(cx.shape[0], -1, 16)

    n = min(n_cases, cx.shape[0])
    stat = {
        "eb_min": 0, "eb_max": 0,
        "eR_min": 0, "eR_max": 0,
        "eb_out": 0, "eR_out": 0,
        "n_blocks": 0, "n_steps": 0,
    }
    first = True
    for i in range(n):
        for mode in ("exact", "rne", "trunc"):
            blocks = block_list(Pr[i], Cr[i], alpha[i], beta[i], fmt, mode, pw)
            for A, e, valid in blocks:
                if not valid or A == 0:
                    continue
                stat["n_blocks"] += 1
                if first:
                    stat["eb_min"] = stat["eb_max"] = e
                    first = False
                stat["eb_min"] = min(stat["eb_min"], e)
                stat["eb_max"] = max(stat["eb_max"], e)
                if e < LO or e > HI:
                    stat["eb_out"] += 1

        # 累加器指数轨迹（fpacc 与 tcacc 各走一遍）
        for inter, mode in (("fpacc", "exact"), ("fpacc", "rne"), ("tcacc", "rne"), ("tcacc", "trunc")):
            blocks = block_list(Pr[i], Cr[i], alpha[i], beta[i], fmt, mode, pw)
            trace = _trace(inter, blocks, aw)
            for eR in trace:
                stat["n_steps"] += 1
                stat["eR_min"] = min(stat["eR_min"], eR) if stat["n_steps"] > 1 else eR
                stat["eR_max"] = max(stat["eR_max"], eR) if stat["n_steps"] > 1 else eR
                if eR < LO or eR > HI:
                    stat["eR_out"] += 1
    stat["n_cases"] = n
    stat["fmt"] = fmt
    return stat


def _trace(inter, blocks, aw):
    """重放累加过程，返回每步的 e_R。"""
    out = []
    if inter == "fpacc":
        R, eR = 0, None
        for A, e, valid in blocks:
            if not valid or A == 0:
                continue
            if R == 0:
                R, eR = _fp_norm(A, e, aw)
                out.append(eR)
                continue
            E = max(e, eR)
            small, large = (A, R) if e < eR else (R, A)
            d = eR - e if e < eR else e - eR
            s = _shift_rne_mag(abs(small), d)
            s = s if small > 0 else -s
            S = large + s
            if S == 0:
                R, eR = 0, None
                continue
            L = abs(S).bit_length()
            if L > aw + 1:
                j = L - (aw + 1)
                S = _shift_rne_mag(abs(S), j) * (1 if S > 0 else -1)
                E += j
            else:
                k = aw + 1 - L
                S <<= k
                E -= k
            R, eR = S, E
            out.append(eR)
    else:
        acc = None
        for A, e, valid in blocks:
            if not valid or A == 0:
                continue
            if acc is None:
                acc = (A, e)
                out.append(e)
                continue
            R, eR = acc
            from experiments.model import tcadd_step
            R2, e2 = tcadd_step(R, eR, A, e, aw)
            if R2 == 0:
                acc = None
                continue
            acc = (R2, e2)
            out.append(e2)
    return out


def _fp_norm(A, e, aw):
    L = abs(A).bit_length()
    if L > aw + 1:
        j = L - (aw + 1)
        A = _shift_rne_mag(abs(A), j) * (1 if A > 0 else -1)
        e += j
    else:
        k = aw + 1 - L
        A <<= k
        e -= k
    return A, e


def _shift_rne_mag(mag, d):
    if d <= 0:
        return mag
    q = mag >> d
    grd = (mag >> (d - 1)) & 1
    stk = 1 if (mag & ((1 << (d - 1)) - 1)) else 0
    return q + (grd & (stk | (q & 1)))


def _scan_task(task):
    csid, n, pw, aw = task
    return csid, scan(csid, n, pw, aw)


def main():
    import argparse
    from concurrent.futures import ProcessPoolExecutor
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2048)
    ap.add_argument("--workers", type=int, default=12)
    args = ap.parse_args()

    targets = [
        ("core_D1_E4M3_K4096", args.n), ("core_D1_E5M2_K4096", args.n),
        ("core_D4_E4M3_K4096", args.n), ("core_D4_E5M2_K4096", args.n),
        ("core_DS20_E4M3_K5120", args.n), ("core_DS20_E5M2_K5120", args.n),
        ("core_GLM40_E4M3_K6144", args.n), ("core_GLM40_E5M2_K6144", args.n),
        ("cross_layer_DS10_E4M3_K5120", args.n),
        ("cross_layer_DS30_E4M3_K5120", args.n),
        ("cross_layer_GLM22_E4M3_K6144", args.n),
        ("cross_layer_GLM59_E4M3_K6144", args.n),
    ]
    pw, aw = 24, 36
    agg = {"eb_min": 0, "eb_max": 0, "eR_min": 0, "eR_max": 0,
           "eb_out": 0, "eR_out": 0, "n_blocks": 0, "n_steps": 0, "n_cases": 0}
    rows = []
    tasks = [(csid, n, pw, aw) for csid, n in targets]
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(_scan_task, tasks))
    for csid, s in results:
        if s is None:
            print("MISSING", csid)
            continue
        rows.append((csid, s))
        agg["eb_out"] += s["eb_out"]
        agg["eR_out"] += s["eR_out"]
        agg["n_blocks"] += s["n_blocks"]
        agg["n_steps"] += s["n_steps"]
        agg["n_cases"] += s["n_cases"]
        agg["eb_min"] = min(agg["eb_min"], s["eb_min"]) if agg["n_cases"] > s["n_cases"] else s["eb_min"]
        agg["eb_max"] = max(agg["eb_max"], s["eb_max"]) if agg["n_cases"] > s["n_cases"] else s["eb_max"]
        agg["eR_min"] = min(agg["eR_min"], s["eR_min"]) if agg["n_cases"] > s["n_cases"] else s["eR_min"]
        agg["eR_max"] = max(agg["eR_max"], s["eR_max"]) if agg["n_cases"] > s["n_cases"] else s["eR_max"]

    print(f"{'case_set':<34} {'fmt':<5} {'e_b range':<18} {'e_R range':<18} "
          f"{'e_b out':>8} {'e_R out':>8}")
    for csid, s in rows:
        print(f"{csid:<34} {s['fmt']:<5} [{s['eb_min']:>5},{s['eb_max']:>5}]   "
              f"[{s['eR_min']:>5},{s['eR_max']:>5}]   {s['eb_out']:>8} {s['eR_out']:>8}")
    print()
    print("=== 汇总（pw=%d, aw=%d, 8bit 无符号 bias127 可表示 [%d,%d]）===" % (pw, aw, LO, HI))
    print(f"  case 数        : {agg['n_cases']}")
    print(f"  有效块数       : {agg['n_blocks']}")
    print(f"  累加步数       : {agg['n_steps']}")
    print(f"  e_b 实际范围   : [{agg['eb_min']}, {agg['eb_max']}]")
    print(f"  e_R 实际范围   : [{agg['eR_min']}, {agg['eR_max']}]")
    print(f"  e_b 越界块数   : {agg['eb_out']}")
    print(f"  e_R 越界步数   : {agg['eR_out']}")
    print()
    if agg["eb_out"] == 0 and agg["eR_out"] == 0:
        print("结论：本轮自然数据上 8 bit 无符号 + bias 127 未被突破，钳位不触发。")
    else:
        print("结论：存在越界，钳位会被触发，需在 8.11 补注入用例并复核失效计数。")

    out = ROOT / "results" / "processed" / "exp_range.json"
    out.write_text(json.dumps({"agg": agg, "rows": [(c, s) for c, s in rows],
                              "lo": LO, "hi": HI, "pw": pw, "aw": aw},
                             ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", out)


if __name__ == "__main__":
    main()
