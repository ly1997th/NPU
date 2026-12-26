# -*- coding: utf-8 -*-
"""Split the report into per-chapter documents and compress redundant sections."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "数值计算实验报告.md"
OUT = ROOT / "chapters"

raw = SRC.read_bytes().decode("utf-8")
t = raw.replace("\r\n", "\n")
before_lines = t.count("\n") + 1


def cut(text, start, end, new):
    i = text.index(start)
    j = text.index(end, i)
    return text[:i] + new + text[j:]


# 1) Ch1.5: replace the full chapter enumeration with a pointer to the index.
old_org = ("组织结构：第1章绪论；第2章理论基础与数值模型；第3章矩阵乘计算方案与精度影响因素：3.2–3.5；"
           "第4章硬件实现方案：3.6–3.9；第5章八方案 Python 参考实现；第6章数据激励生成方案；"
           "第7章浮点矩阵乘精度评价指标：最小必要集；第8章实验计划与过程记录；"
           "第9章块内窗口与累加器位宽：3.2–3.5；第10章块间累加方法：3.6–3.9；"
           "第11章输出量化到 MX FP8 后的方案精度差距；第12章输出量化到 BF16 后的方案精度差距；"
           "第13章结论与建议；第14章给出复现配置；参考文献列于文末。")
new_org = ("组织结构：各章已拆分为独立文档，章节目录与阅读路径见"
           "[总目录](../数值计算实验报告.md)。")
assert old_org in t
t = t.replace(old_org, new_org)

# 2) Ch2.4: drop textbook exposition, keep the working definition.
t = cut(t, "## 2.4 dyadic有理数表示\n", "## 2.5 RNE舍入、ULP、guard/round/sticky",
        r"""## 2.4 dyadic有理数表示

Dyadic 有理数是形如 $a/2^b$（$a\in\mathbb{Z}$，$b\ge0$）的数，即分母为 2 的幂的分数；等价地，其二进制展开有限。它对加、减、乘封闭，对除法不封闭。IEEE 754 浮点数是 dyadic 有理数的子集；本实验的解码值、乘积与块和都可写成整数乘 $2^e$，因此对阶与求和可用整数精确完成，只在最终编码时舍入一次。

""")

# 3) Ch5.6: eight near-identical wrappers -> one generic skeleton.
new_56 = r"""## 5.6 八方案入口与单步实现

八个入口共享同一骨架，差异只有两处：块内模式 `mode∈{exact,rne,trunc}` 与块间累加器 `inter∈{fixed,fpacc,tcacc}`。工程实现为 `scheme_3_2` … `scheme_3_9` 八个独立函数，每次调用独立构建块和与累加器，只共享只读的 `DecodeCache`；共同骨架如下。

```python
def run_scheme(X, W, alpha, beta, cfg, fmt, mode, inter, cache=None):
    cache = cache or build_decode_cache(X, W, fmt)
    M, N = X.shape[0], W.shape[1]
    O = np.zeros((M, N), dtype=np.uint32)
    for m in range(M):
        for n in range(N):
            blocks = build_blocks(cache, m, n, alpha[m], beta[:, n],
                                  mode, cfg, fmt)
            if inter == "fixed":
                off_ref = 2 * (fmt.ob + fmt.mb)
                if mode != "exact":
                    off_ref -= 2 * (fmt.mb + 1) - cfg.pw
                d = compute_d(blocks, off_ref)
                S, exp2 = fixed_exact_accumulate(blocks, d)
                O[m, n] = encode_fp32_rne(S, exp2, cfg.overflow_mode)
            elif inter == "fpacc":
                acc = fpacc_sum_ordered(blocks, cfg)
                O[m, n] = (0 if acc.is_zero else
                           encode_fp32_rne(acc.sign * acc.mag, acc.e,
                                           cfg.overflow_mode))
            else:  # tcacc
                acc = tcacc_sum_ordered(blocks, cfg)
                O[m, n] = (0 if acc.is_zero else
                           encode_fp32_rne(acc.R, acc.e_R, cfg.overflow_mode))
    return O
```

方案到 `(mode, inter)` 的映射见表 5-9；`fixed` 分支的 `off_ref` 随块内模式取表 5-5 的值；`fpacc` 与 `tcacc` 的块和、指数合并与特殊值处理封装在各自的累加函数内。

"""
t = cut(t, "## 5.6 八方案函数代码\n",
        "`tcacc_sum_ordered` 内部按块号递增调用单步封装", new_56)

old_bullet = "- 8 个函数的重复是刻意的，对应“每方案独立运算”；跨方案只共享 `DecodeCache`。"
new_bullet = "- 八个入口函数相互独立，对应“每方案独立运算”；跨方案只共享 `DecodeCache`。"
assert old_bullet in t
t = t.replace(old_bullet, new_bullet)

# 4) Ch5.12: keep the notation table, drop duplicated sync notes.
new_512 = r"""## 5.12 与第 3、4 章的记号对应

**表 5-9**

| 方案 | `mode` | `inter_acc` | 第 5 章入口 |
|---|---|---|---|
| 精确/定点 | `exact` | `fixed` | `scheme_3_2` |
| RNE/定点 | `rne` | `fixed` | `scheme_3_3` |
| 截断/定点 | `trunc` | `fixed` | `scheme_3_4` |
| 精确/浮点 | `exact` | `fpacc` | `scheme_3_5` |
| RNE/浮点 | `rne` | `fpacc` | `scheme_3_6` |
| 截断/浮点 | `trunc` | `fpacc` | `scheme_3_7` |
| RNE/补码 | `rne` | `tcacc` | `scheme_3_8` |
| 截断/补码 | `trunc` | `tcacc` | `scheme_3_9` |

第 3、4 章的 $\mathrm{rne}_{aw}$ 指保留 $aw+1$ 位有效幅值的舍入，本章记作 $\mathrm{RNE}_{aw+1}$；$\mathrm{fpadd}_{aw}$ 对应 `fpadd_exact`；$\mathrm{TCadd}_{aw}$ 对应 `tcadd_step`。三组记号同义。

"""
t = cut(t, "## 5.12 与第 3、4 章的对应及同步说明\n", "## 5.13 本章小结", new_512)

# ---------------------------------------------------------------------------
# Split at top-level headings.
# ---------------------------------------------------------------------------
lines = t.split("\n")
heads = [i for i, l in enumerate(lines) if l.startswith("# ")]
assert lines[heads[0]].startswith("# 张量计算精度实验")

FILES = {
    "# 1 绪论": "01_绪论.md",
    "# 2 理论基础与数值模型": "02_理论基础与数值模型.md",
    "# 3 矩阵乘计算方案与精度影响因素：3.2–3.5": "03_计算方案_3.2-3.5.md",
    "# 4 硬件实现方案：3.6–3.9": "04_硬件实现_3.6-3.9.md",
    "# 5 八方案 Python 参考实现": "05_Python参考实现.md",
    "# 6 数据激励生成方案": "06_数据激励生成.md",
    "# 7 浮点矩阵乘精度评价指标：最小必要集": "07_精度评价指标.md",
    "# 8 实验计划与过程记录": "08_实验计划与过程.md",
    "# 9 块内窗口与累加器位宽：3.2–3.5": "09_结果_3.2-3.5.md",
    "# 10 块间累加方法：3.6–3.9": "10_结果_3.6-3.9.md",
    "# 11 输出量化到 MX FP8 后的方案精度差距": "11_输出量化_MXFP8.md",
    "# 12 输出量化到 BF16 后的方案精度差距": "12_输出量化_BF16.md",
    "# 13 结论与建议": "13_结论与建议.md",
    "# 14 复现配置": "14_复现配置.md",
    "# 附录 A 大表": "附录A_数据表.md",
    "# 附录 B 输出量化往返明细": "附录B_输出量化明细.md",
    "# 参考文献": "参考文献.md",
}

OUT.mkdir(exist_ok=True)
report = []
for k in range(1, len(heads)):
    h = heads[k]
    end = heads[k + 1] if k + 1 < len(heads) else len(lines)
    heading = lines[h]
    if heading not in FILES:
        raise SystemExit("unmapped heading: " + heading)
    body = "\n".join(lines[h:end]).strip() + "\n"
    body = body.replace("](figures/", "](../figures/")
    body += "\n---\n\n[返回总目录](../数值计算实验报告.md)\n"
    name = FILES[heading]
    (OUT / name).write_bytes(body.replace("\n", "\r\n").encode("utf-8"))
    report.append((name, body.count("\n") + 1))

# ---------------------------------------------------------------------------
# New index.
# ---------------------------------------------------------------------------
index = r"""# 张量计算精度实验：MX FP8 矩阵乘八种累加方案的数值对比

**文档版本**：v1.0　**日期**：2026-12-07　**作者**：（待补）

## 摘要

本报告研究 MX FP8（E4M3/E5M2 + E8M0 块缩放）矩阵乘中八种累加方案的数值精度。实验限定为 $M=N=1$ 的单输出长点积，覆盖 D1–D5 合成分布与 Qwen、DeepSeek、GLM 真实资产校准数据，扫描 $pw=20$–$28$、$aw=26$–$44$，以解码输入的精确 dyadic 和为唯一参考。八种方案由「块内处理 × 块间累加」组合而成，短名为 精确/定点、RNE/定点、截断/定点、精确/浮点、RNE/浮点、截断/浮点、RNE/补码、截断/补码；定义见第 3、4 章。

主要结论：3.2 与独立 RNE32 编码的精确参考逐位一致（ULP max 0.5）；$pw$ 是主要精度旋钮；$aw\ge30$ 后 3.5–3.7 的块间误差基本饱和，而 3.8/3.9 在 $aw\ge29$ 即饱和、且块序不可交换；输入量化误差比累加误差高约 11.3–12.3 个数量级；输出量化为 MX FP8 或 BF16 后，八方案的往返误差完全一致，累加方案的差异在工程上不可见。全部实验约 $6.14\times10^{7}$ 个 case×配置。

**关键词**：MX FP8；E4M3/E5M2；E8M0 块缩放；矩阵乘累加；舍入误差；ULP；尾数窗口；累加器位宽

## 章节目录

| 章 | 文档 | 内容 |
|---|---|---|
| 1 | [绪论](chapters/01_绪论.md) | 研究背景、问题定义、研究现状与报告结构 |
| 2 | [理论基础与数值模型](chapters/02_理论基础与数值模型.md) | dot16/GEMM、FP8/E8M0、dyadic、RNE/ULP、特殊值 |
| 3 | [块内方案 3.2–3.5](chapters/03_计算方案_3.2-3.5.md) | 块内精确/RNE/截断与块间定点 |
| 4 | [块间方案 3.6–3.9](chapters/04_硬件实现_3.6-3.9.md) | `fpacc` 与 `TCacc` 的硬件数据通路 |
| 5 | [Python 参考实现](chapters/05_Python参考实现.md) | 标量 golden、向量化、位宽与验收 |
| 6 | [数据激励](chapters/06_数据激励生成.md) | D1–D5、真实切片、精确参考与分桶 |
| 7 | [精度评价指标](chapters/07_精度评价指标.md) | 7 项核心指标与组合判定 |
| 8 | [实验计划与过程](chapters/08_实验计划与过程.md) | 参数网格、批次、覆盖率与质检 |
| 9 | [结果：3.2–3.5](chapters/09_结果_3.2-3.5.md) | `pw`/`aw` 对块内方案的影响 |
| 10 | [结果：3.6–3.9](chapters/10_结果_3.6-3.9.md) | `fpacc` 与 `TCacc`、`aw` 饱和、块序 |
| 11 | [输出量化 MX FP8](chapters/11_输出量化_MXFP8.md) | 往返误差与方案差异 |
| 12 | [输出量化 BF16](chapters/12_输出量化_BF16.md) | 往返误差与方案差异 |
| 13 | [结论与建议](chapters/13_结论与建议.md) | 选型、硬件建议、局限性 |
| 14 | [复现配置](chapters/14_复现配置.md) | 环境、依赖、命令与数据位置 |
| 附录 A | [数据表](chapters/附录A_数据表.md) | 正文放不下的大体量表格 |
| 附录 B | [输出量化往返明细](chapters/附录B_输出量化明细.md) | 第 11 章完整数据 |
| — | [参考文献](chapters/参考文献.md) | 引用文献 |

## 阅读路径

- 只看结论：第 13 章；
- 方案语义与硬件含义：第 3、4 章；
- 实现、数据、指标与实验设置：第 5–8 章；
- 结果与误差分析：第 9–12 章；
- 复现：第 14 章与附录。

**编号说明**：各章为独立文档，图表编号沿用全文编号（如图 3-1、表 9-3），跨章引用按章号查找。代码、数据与图片分别位于 `experiments/`、`results/`、`figures/`。
"""
(SRC).write_bytes(index.replace("\n", "\r\n").encode("utf-8"))

print("before lines", before_lines)
print("index lines", index.count("\n") + 1)
for name, n in report:
    print(f"{n:5d}  {name}")
print("total chapter lines", sum(n for _, n in report))
