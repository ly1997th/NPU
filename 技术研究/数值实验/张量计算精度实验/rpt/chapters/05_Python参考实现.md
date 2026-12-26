# 5 八方案 Python 参考实现

第 3、4 章给出了八种方案的数值语义；本章给出与之一一对应的 Python 位级参考实现。实现目标不是吞吐，而是可复现、可对照、可逐位验收：给定相同的 FP8/E8M0 输入与 FP32 输出，实现必须与第 3、4 章的公式逐步一致。为此采用两条路径：标量 golden 用精确 dyadic 加法定义每一步的数学结果；NumPy 向量化路径只改变数据布局，必须与 golden 逐位一致。

$$
\boxed{\text{FP8码} \xrightarrow{(1)} \text{解码缓存} \xrightarrow{(2)} \text{块构建} \xrightarrow{(3)} \text{指数合并}(\alpha,\beta) \xrightarrow{(4)} \text{块间累加} \xrightarrow{(5)} \text{一次RNE32}}
$$

八个方案独立执行：`block_sum`、`finalize_block`、`d`、`S`、累加器均按方案重建，唯一共享的是只读解码缓存。这样既避免方案之间通过中间量“搭便车”，也使每个方案的失败可独立定位。

## 5.1 实现目标、边界与总体架构

实现目标可归纳为五条：

1. **语义一致**：3.2–3.9 的每一步与第 3、4 章的公式一一对应，包括块内三种对阶、E8M0 合并、块间三种累加与最终 RNE32。
2. **方案隔离**：每个方案独立调用块构建与累加流程；不缓存、不复用其他方案的块和、`d`、`S` 或累加器。只有解码缓存是共享的，因为它只依赖输入矩阵与格式。
3. **双路径互验**：标量 golden 是定义与验收基准；NumPy 向量化快路径必须与 golden 逐位一致，否则回退。
4. **位宽可核查**：golden 用 Python 无界整数，不强制中间位宽；硬件位宽、加法器宽度与指数范围另按 5.9 检查。
5. **配置可扫描**：`pw`、`aw` 不设固定上下限，由实验计划的 `presets` 给出；实现只检查参数关系与位宽约束。

两条路径的分工如下表。

**表 5-1**

| 项目 | 标量 golden | NumPy 向量化 |
|---|---|---|
| 数据布局 | 逐输出、逐块 | 输出并行、块号串行 |
| 每步加法 | 精确 dyadic 和 + 一次 RNE | 对阶/GRS + 定宽加 + 规格化 + RNE |
| 中间位宽 | 不限制，Python `int` | `int64`，中间幅值 `≤2^62`；超出回退 |
| 用途 | 定义、验收、抽样对照 | 参数扫描、批量实验 |
| 一致性要求 | 基准 | 必须与 golden 逐位相等 |

实现边界：

- 参考模型不模拟 RTL 时序、流水线延迟与物理面积；本轮也未进行综合或 PPA 测量，这些不属于本轮实验范围。
- 特殊值采用非 IEEE 映射，具体见 5.3.1；输入侧 NaN/Inf 只计数，不参与输出编码。
- golden 的精确加法不受 `aw≥pw+3` 约束；该条件只约束硬件/向量化路径的入口位宽，见 5.4.3 与 5.8。

## 5.2 统一数据结构与函数分解

核心数据结构如下表。

**表 5-2**

| 结构 | 关键字段 | 作用 |
|---|---|---|
| `Decoded` | `s,t,E,special` | 解码后的符号、整数尾数、整数指数与特殊值标记 |
| `Product` | `s,P,C` | 带符号乘积 `P=(-1)^s t_x t_w` 与指数和 `C=E_x+E_w` |
| `BlockResult` | `A,e,c_ref,h,valid` | 块和、块指数、参考指数、E8M0 合并值与有效性 |
| `FNum` | `sign,mag,e,is_zero,exp_flag` | `fpacc` 的符号-幅值表示；`sign·mag·2^e` |
| `TCAcc` | `R,e_R,is_zero,exp_flag` | `TCacc` 的补码尾数与整数指数；`R·2^{e_R}` |
| `DecodeCache` | `X_t,X_E,X_s,X_sp,W_t,W_E,W_s,W_sp` | 按格式缓存 X/W 的解码数组，只读 |

核心函数分解如下表；函数编号在后续代码与调用关系中复用。

> 完整表格见**附录 A.2**（第 5 章统一数据结构与函数分解，15 行数据）。

**一句话流水线**：`decode_fp8_code → make_product → block_sum → finalize_block → [compute_d + fixed_exact_accumulate | fpacc_sum_ordered | tcacc_sum_ordered] → encode_fp32_rne`。

需要强调：函数表只共享代码，不共享中间结果。八个方案各自从 `block_sum` 开始重建，块和、`d`、`S` 与累加器不跨方案复用；唯一被多个方案读取的是 `DecodeCache`。

## 5.3 解码缓存与块构建

### 5.3.1 解码缓存

解码只依赖输入码字与格式，与方案无关，因此可以按矩阵版本缓存：

- X 按行缓存为 `X_t,X_E,X_s,X_sp`，W 按列缓存为 `W_t,W_E,W_s,W_sp`；
- 缓存键为 `(矩阵 id/版本, fmt)`；输入变化时整个缓存失效；
- 缓存只读，任何方案都不得写回中间量。

特殊值映射如下表。

**表 5-4**

| 输入 | 映射 | 位置 |
|---|---|---|
| E4M3 `S1111111`（NaN） | `+0`（`t=0,E=1,s=0`） | `decode_fp8_code` |
| E4M3 其余 `e=15` | 有限数，`t=8+m,E=15` | `decode_fp8_code` |
| E5M2 `e=31,m=0`（Inf） | 同符号最大有限值（`t=7,E=30`） | `decode_fp8_code` |
| E5M2 `e=31,m≠0`（NaN） | `+0` | `decode_fp8_code` |
| E8M0=255 | 所在块 `A=0,valid=False` | `finalize_block` |
| `0×Inf` | `0`（先映射再相乘） | 乘积阶段 |
| 最终 NaN | 不产生、不输出 qNaN | `encode_fp32_rne` |

这些映射是非 IEEE 的，实验统计必须与标准 IEEE 结果分开；输入侧 NaN/Inf 只单独计数，不参与输出编码。

### 5.3.2 块内三模式与块和

`T_b={i:P_i≠0}`；`block_sum` 只在 `T_b≠∅` 时执行。三种模式统一写成：

$$
A_{m,n,b}=
\begin{cases}
\sum_{i\in T_b}P_i\,2^{\,C_i-c_{\min,b}}, & \text{exact},\\[4pt]
\sum_{i\in T_b}\mathrm{sgn}(P_i)\,\mathrm{RNE}\!\left(|P_i|\,2^{\,C_i-c_{\max,b}+pw-w_P}\right), & \text{rne},\\[4pt]
\sum_{i\in T_b}\mathrm{sgn}(P_i)\left\lfloor|P_i|\,2^{\,C_i-c_{\max,b}+pw-w_P}\right\rfloor, & \text{trunc}.
\end{cases}
$$

其中窗口指数 $C_i-c_{\max,b}+pw-w_P$ 可能为正也可能为负：为正时是精确左移，为负时是带 RNE（`rne`）或向零截断（`trunc`）的右移。实现时统一用 `div_rne(mag,d)` / `div_trunc(mag,d)` 处理 $d=c_{\max,b}-C_i+w_P-pw$，$d\le0$ 时精确左移 $-d$ 位。

三种模式的参考指数、缩放偏置与位宽如下表。

**表 5-5**

| `mode` | 适用方案 | $c_{\mathrm{ref},b}$ | $\mathrm{off}_{\mathrm{ref}}$ | 块和位宽 |
|---|---|---|---|---|
| `exact` | 精确/定点、精确/浮点 | $c_{\min,b}$ | $2\mathrm{off}$ | $1+w_P+(c_{\max,b}-c_{\min,b})+4$；E4M3 最坏 41，E5M2 最坏 69 |
| `rne` | RNE/定点、RNE/浮点、RNE/补码 | $c_{\max,b}$ | $\mathrm{off}_w=2\mathrm{off}-(w_P-pw)$ | $pw+5$（RNE 不进位/进位吸收前提）；否则 $pw+6$ |
| `trunc` | 截断/定点、截断/浮点、截断/补码 | $c_{\max,b}$ | $\mathrm{off}_w$ | $pw+5$ |

### 5.3.3 E8M0 合并、空块与零和块

块有效当且仅当

$$
T_b\neq\varnothing,\qquad \alpha_{m,\lfloor b/2\rfloor}\neq255,\qquad \beta_{\lfloor b/2\rfloor,n}\neq255.
$$

有效块的合并指数与块指数为

$$
h_{m,n,b}=\alpha_{m,\lfloor b/2\rfloor}+\beta_{\lfloor b/2\rfloor,n}-254,
\qquad
e_{m,n,b}=c_{\mathrm{ref},b}-\mathrm{off}_{\mathrm{ref}}+h_{m,n,b}.
$$

`α=255` 或 `β=255` 时整块置零：$A_{m,n,b}=0$、$e_{m,n,b}=0$、`valid=False`，不计算 $h$。这是 E8M0=255 的唯一置零入口；`build_blocks` 必须使用 `finalize_block` 的返回值，不能沿用 `block_sum` 的原始 `A`。

空块（`T_b=∅`）与零和块（$T_b\neq\varnothing$ 但 $A=0$）的区别：

- 空块 `valid=False`，不选 $c_{\mathrm{ref}}$、不算 $h$、不参与 $d$、不进入累加器；
- 零和块 `valid=True`、$e$ 可计算，但 $d$ 扫描与累加都按 $A=0$ 跳过，不影响数值。

块构建伪代码如下（plain code，完整工程实现见 `experiments/`）：

```python
build_blocks(cache, m, n, alpha_row, beta_col, mode, cfg, fmt):
    blocks = []
    for b in 0 .. ceil(K/16)-1:
        prods = []
        for i in 0..15:
            idx = 16*b+i
            if idx >= K: break                 # 尾块补零 lane 不产生乘积
            prods.append(make_product(decode_x(cache,m,idx),
                                      decode_w(cache,idx,n)))
        A, c_ref, empty = block_sum(prods, mode, cfg.pw, wP(fmt))
        if empty:
            blocks.append(BlockResult(0,0,None,0,False))
        else:
            blocks.append(finalize_block(A,c_ref,
                          alpha_row[b//2],beta_col[b//2],mode,cfg,fmt))
    return blocks
```

## 5.4 块间累加实现

### 5.4.1 全局定点精确累加（3.2–3.4）

先扫描全部非空、非零块，确定统一的块间对齐指数：

$$
d_{m,n}=\max_{\substack{b\in\mathcal B_{m,n}\\A_{m,n,b}\neq0}}\left(-e_{m,n,b},\,0\right),
\qquad
S_{m,n}=\sum_{b}A_{m,n,b}\,2^{\,e_{m,n,b}+d_{m,n}}.
$$

输出值为 $S_{m,n}2^{-d_{m,n}}$，再按 5.5.2 做一次 RNE32。因为 $d_{m,n}\ge-e_{m,n,b}$，所有移位量非负；`S` 用 Python 无界整数，位宽随块数增加 $\lceil\log_2(K/16)\rceil$ 位，但不影响数值。

`compute_d` 只统计 `valid` 且 $A\neq0$ 的块；全空或全零时 $d=0$、$S=0$，最终输出 `+0`。

### 5.4.2 `fpacc` 有限精度累加（3.5–3.7）

每个有效块先转成 $aw+1$ 位有效幅值的浮点块：

$$
B_{m,n,b}=\mathrm{RNE}_{aw+1}\!\left(A_{m,n,b}\,2^{\,e_{m,n,b}}\right).
$$

首个有效块直接初始化累加器；其后每步只做一次精确 dyadic 加法与一次 RNE：

$$
\mathrm{fpadd}^{\mathrm{exact}}_{aw}\!\left((R,e_R),(B,e_B)\right)
=\mathrm{RNE}_{aw+1}\!\left(R\,2^{e_R}+B\,2^{e_B}\right).
$$

该定义与第 3 章“对阶/GRS → 加法 → 规格化 → RNE”的流水线等价：对阶只是把同一 dyadic 值改写成共同指数，完整 GRS 保留全部被移出位，最后仍是一次 RNE。区别在于 golden 不限制中间位宽，因此不需要模拟移位阈值或加法器宽度。

若累加器为零，下一块直接初始化；若两数恰好抵消，累加器回到零，后续块重新初始化。空块与零和块在进入累加器前已跳过。

### 5.4.3 `TCacc` 补码累加（3.8/3.9）

首块直入，不做入口 CLZ、也不做对阶：

$$
(R,e_R)\leftarrow(A_{m,n,b},e_{m,n,b}).
$$

该条款对应电路里的 $S_{\mathrm{acc}}=0$ 特判：累加器为零时不做对阶、不做加法、不做规格化。

其后每步是向最大指数对阶的单步更新：

$$
\mathrm{TCadd}_{aw}\!\left((R,e_R),(A,e)\right):
\qquad
\begin{aligned}
&E=\max(e_R,e),\qquad d=\min\bigl(\lvert e-e_R\rvert,\ \mathrm{cap}(x,aw)\bigr),\\
&(S_{\mathrm{keep}},\mathrm{GRD},\mathrm{STK})=\mathrm{tc\_grs}(x,d),\\
&\mathrm{corr}=\mathrm{GRD}\land(\mathrm{STK}\lor S_{\mathrm{keep}}[0]),\\
&S=\text{大指数一方}+S_{\mathrm{keep}}+\mathrm{corr},\\
&(R',e_R')=\mathrm{tc\_norm}(S,E,aw).
\end{aligned}
$$

其中 $x$ 是指数较小的一方，$\mathrm{cap}(x,aw)=\max(aw+2,\ \mathrm{bitlen}(\lvert x\rvert)+1)$；本报告的全部配置满足 $aw\ge pw+3$，此时操作数不超过 $aw+2$ 位、$\mathrm{cap}$ 恰为 $aw+2$。$\mathrm{tc\_norm}$ 是“ovf 判据 → 右规 1 位并用 `corr_r` 修正 / 否则符号感知 CLZ 左规”的规格化，结果满足 $\lvert R'\rvert\in[2^{aw},2^{aw+1})$；$S=0$ 时返回零累加器。零则置 `is_zero`；空集约定为 $(0,-\infty)$，最终输出 $+0$。

`tc_grs` 与 `tc_corr` 是这一路径唯一的舍入原语：

```python
tc_grs(x, d):
    if d <= 0: return x, 0, 0            # d = 0：无移位
    keep = x >> d                        # 补码算术右移 = floor(x / 2^d)
    grd  = (x >> (d - 1)) & 1            # 第 d-1 位
    stk  = 1 if (x & ((1 << (d - 1)) - 1)) else 0   # 第 0..d-2 位的或
    return keep, grd, stk                # d = 1 时 stk 恒为 0
tc_corr(keep, grd, stk):
    return grd & (stk | (keep & 1))      # carry-in，使 floor 修正为 Q_k
```

`keep + tc_corr(...)` 与 $Q_k(x)=\operatorname{sgn}(x)\,\mathrm{RNE}(\lvert x\rvert/2^k)$ 逐位相等（40 万组随机 + $x\in[-4096,4096]$、$k\in[0,13]$ 穷举，0 违例），因此块间对阶与右规修正**允许对负数直接用补码算术右移**，不需要先取幅值。

golden 的 `tcadd_step` 与位宽无关：块和 $A$ 可达 $pw+5$ 位、首块 $R$ 可未规格化，Python 无界整数都能表示。硬件/向量化路径才需要固定位宽：本报告的全部配置满足 $aw\ge pw+3$，块和可直接放入 $aw+2$ 位累加器，移位器 $aw+2$ 位、加法器 $aw+3$ 位，且因 $d$ 被封顶而**不随指数差膨胀**。

### 5.4.4 零、完全抵消与累加顺序

- 零累加器不携带指数，以 `is_zero=True` 标记；一方为零时加法直接返回另一方，不执行对齐，也不调用 `CLZ(0)`。
- 两个非零值相加恰为零时返回零累加器；后续有效块重新初始化。最终为零输出 `+0`。
- 块间累加严格按块号递增；不同顺序会产生不同舍入，不能用 `np.sum` 等可交换归约替代。八个方案各自维护自己的累加器，互不共享。

## 5.5 舍入原语与最终 RNE32

### 5.5.1 `rne_p` 与窗口舍入

设 $S$ 为带符号整数、$E$ 为 LSB 指数，值 $S2^E$；目标为 $p$ 位有效幅值。令 $L=\mathrm{bitlen}(|S|)$：

- $L>p$：令 $k=L-p$，对 $|S|/2^k$ 做 RNE，结果乘以 $2^{E+k}$；若 RNE 进位到 $2^p$，再右移 1 位并把指数加 1（精确，无额外舍入）。
- $L\le p$：精确左移 $p-L$ 位，指数减去 $p-L$。

负数在幅值上做 RNE，符号单独保留。`rne_p` 是 3.5–3.7 的 `fpacc` 与 `encode_fp32` 使用的原语，本章保持不变。3.8/3.9 的块间对阶与右规修正**不调用** `rne_p`，而是走 4.4.3 的 `tc_grs` + `tc_corr`（补码算术右移 + carry-in），该组合与 `rne_p` 在幅值上的 RNE 逐位等价，因此负数同样不需要先取幅值；只有 3.9 的块内 `trunc_pw` 必须先取幅值。所有“舍入到 $aw+1$ 位有效幅值”的步骤统一调用 $p=aw+1$。

```python
rne_p(S, E, p):
    if S == 0: return Zero
    sign = -1 if S < 0 else +1
    mag = |S|; L = bitlen(mag)
    if L > p:
        k = L - p
        q, r = divmod(mag, 2^k); half = 2^(k-1)
        if r > half or (r == half and q is odd): q += 1
        e = E + k
        if q == 2^p: q >>= 1; e += 1
    else:
        q = mag << (p - L); e = E - (p - L)
    return FNum(sign, q, e)          # q ∈ [2^(p-1), 2^p)
```

窗口模式的逐 lane 除法用两个简化原语：

```text
div_rne(mag, d):    d <= 0 时返回 mag << (-d)；否则对 mag/2^d 做 RNE
div_trunc(mag, d):  d >= 0 时返回 mag >> d；否则返回 mag << (-d)
```

### 5.5.2 最终编码

对值 $S2^E$ 按 3.1.3 编码为 FP32：

1. $S=0$ 输出 `+0`；取符号与 $|S|$，令 $L=\mathrm{bitlen}(|S|)$，量级指数为 $E+L-1$。
2. 有效位数 $p<23$ 时左移补零，转换无舍入；$p=23$ 精确；$p>23$ 时对低位做 RNE，额外误差 $\le0.5$ ulp$_{32}$。
3. 上溢：指数大于 127，或 RNE 进位抬高指数超 127，`inf` 模式输出 Inf，`sat` 模式输出同符号最大有限值。
4. 下溢：指数小于 $-126$ 按次正规编码，收集 sticky，ties-to-even；小于半最小次正规输出带符号零，恰好一半选 0。
5. 精确零输出 `+0`；非零负数下溢到零输出 `-0`；正常流程不产生 NaN，不输出 qNaN。

## 5.6 八方案入口与单步实现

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

`tcacc_sum_ordered` 内部按块号递增调用单步封装 `tcadd_step(R, eR, A, e, aw)`，golden 与向量化路径共用同一份定义：

```python
def tcadd_step(R, eR, A, e, aw):
    if R == 0:                                  # 种子：S_acc == 0 特判
        return A, e
    E = max(eR, e)
    small, large = (A, R) if e < eR else (R, A)
    d = min(abs(e - eR), max(aw + 2, bitlen(small) + 1))   # 封顶
    keep, grd, stk = tc_grs(small, d)
    S = large + keep + tc_corr(keep, grd, stk)   # corr 作 carry-in
    if S == 0:
        return 0, 0
    L = bitlen(S)
    if L > aw + 1:                              # ovf：右规 j 位 + corr_r
        j = L - (aw + 1)
        keep, grd, stk = tc_grs(S, j)
        S = keep + tc_corr(keep, grd, stk)
        E += j
        if bitlen(S) > aw + 1:                   # corr_r 进位到 2^(aw+1)
            S >>= 1
            E += 1
    else:                                       # 符号感知 CLZ 左规，精确
        k = aw + 1 - L
        S <<= k
        E -= k
    return S, E
```

**说明**：

- 八个入口函数相互独立，对应“每方案独立运算”；跨方案只共享 `DecodeCache`。
- 3.8/3.9 的移位封顶与右规修正不在入口函数中展开，由 `tcacc_sum_ordered` / `tcadd_step` 及其向量化实现处理。
- 以上为标量 golden；4.8 的向量化实现按同一模式表运行，必须与八个入口函数逐位一致。

## 5.7 数值等价性与黄金基准

`fpadd_exact` 的定义是“精确 dyadic 和 + 一次 RNE”，它与第 3、4 章 3.5–3.7 的“对阶/GRS → 加法 → 规格化 → RNE”流水线等价，理由有三点：

1. 对阶只把两个操作数改写成共同指数，不改变它们的 dyadic 值；
2. guard/round/sticky 完整保留被移出位时，加法器得到的仍是精确和；
3. 规格化只是移动小数点，最后仍是一次 RNE。

因此 3.5–3.7 的 golden 不依赖加法器位宽、移位阈值或入口是否规格化；它定义的是“每步舍入一次”的数学结果。

3.8/3.9 的 `TCadd` 不属于这一类。它的 golden 不是“精确和 + 一次 RNE”，而是 4.4.3 的单步：**先把指数较小的一方右移并舍入到 $E=\max$ 的网格，再做整数加法，最后按 ovf/CLZ 规格化并对右规移出位再舍入一次**。因此 3.8/3.9 的 golden 必须显式实现 `tc_grs` / `tc_corr` / `tcadd_step`，不能用“精确和 + `rne_p`”替代——后者对应的是对阶到最小指数的 `fpacc` 语义，与 `TCacc` 并不等价。

为避免 golden 自证，3.8/3.9 另有一条独立的精确有理数对照路径（`bit_exact.tcadd_frac`）：它把被移位一方除以 $2^d$ 得到 `Fraction`，再对精确余数做 round-half-to-even，完全不使用位运算与 sticky 压缩。两条路径在 20 万组随机 $(R,e_R,A,e,aw)$ 上逐位一致（0 违例），并作为 bit-exact 验收的必测项。

需要特别说明 3.8/3.9 的入口与位宽：

- 第 4 章 4.3.1/4.4.1 第 1 步规定 $d=\min(\lvert e_{m,n,b}-e_R\rvert,aw+2)$；本报告的全部配置满足 $aw\ge pw+3$，被移位一方不超过 $aw+2$ 位，封顶后移出部分只剩符号位、贡献恒为 0。golden 侧仍按 $\max(aw+2,\mathrm{bitlen}(\lvert x\rvert)+1)$ 取封顶，以保持与位宽无关。
- 第 4 章 4.3.1/4.4.1 第 3 步规定 ovf 时右规 1 位；golden 侧以 $j=L-(aw+1)$ 统一处理，按第 4 步同一规则对移出位做一次舍入，在 $aw\ge pw+3$ 下 $j$ 恒为 1。
- golden 用 Python 无界整数，已覆盖上述情形；向量化路径按同一规则实现。

## 5.8 NumPy 向量化

### 5.8.1 输出并行、块号串行

向量化只并行化互不依赖的输出 $(m,n)$，块号循环必须保持递增：

```text
for b in 0 .. ceil(K/16)-1:          # 必须递增，不能用可交换归约
    for tile in partition(M, N):     # 输出并行
        块和 → 对阶右移舍入(corr) → 加 → ovf/CLZ 规格化 → 右规修正(corr_r)
```

八个方案各自运行自己的向量化流程；每个方案独立重建块和与累加器，只读取共享的 `DecodeCache`。这样既保留“每方案独立运算”的语义，也避免八个方案重复解码输入。

### 5.8.2 定宽、回退与逐位验收

向量化路径用 `int64` 实现定宽运算，必须满足：

1. **位宽准入**：块和、对齐后的和、累加器幅值均需 `≤2^62`；`exact` 模式按 $1+w_P+(c_{\max}-c_{\min})+4$ 估算，窗口模式按 $pw+6$ 估算。E5M2 的 69 位块和、3.2–3.4 的大 `S` 不进入 `int64` 快路径。
2. **回退**：超出 62 位的 tile 回退到 golden；固定累加的 `S` 按输出用 Python `int` 汇总，最终逐输出编码。
3. **对阶移位**：3.5–3.7 按 `fpacc` 的操作数位长判断；3.8/3.9 按 $d=\min(\lvert e-e_R\rvert,\max(aw+2,\mathrm{bitlen}+1))$ 计算并封顶，不得用“超过阈值就整体并入 sticky”的分支替代封顶。
4. **右规**：3.8/3.9 的和超出 $aw+1$ 位时必须右规并对移出位做一次 `corr_r` 舍入；不得直接对宽和调用 `rne_p`。
5. **零与顺序**：零累加器（`S_acc == 0` 特判）、完全抵消、块号递增规则与 golden 相同；禁止用 `np.sum` 替代按块号累加。
6. **逐位验收**：每个 tile 与 golden 的 `uint32` 输出比较；不一致立即回退并记测试失败。

**表 5-6**

| 场景 | 位宽估计 | 路径 |
|---|---|---|
| 精确/定点 E4M3 `exact` | 最坏 41 位 | `int64` 快路径 |
| 精确/定点 E5M2 `exact` | 最坏 69 位 | golden/`object` 回退 |
| RNE/定点、截断/定点、RNE/浮点–截断/补码窗口 | `pw+6`（含 RNE 进位） | `pw≤56` 时 `int64`，否则回退 |
| 精确/定点–截断/定点块间 `S` | 随 $K$ 与 $d$ 增长，可达数百位 | 逐输出 Python `int` 汇总 |
| RNE/补码、截断/补码入口（$aw\ge pw+3$） | 入口 `aw+2`、移位器 `aw+2`、加法器 `aw+3`；不随指数差膨胀 | `int64` |

## 5.9 位宽、指数与配置检查

**表 5-7**

| 量 | 约束 |
|---|---|
| 最小对齐块和 | $1+w_P+(c_{\max,b}-c_{\min,b})+4$；E4M3 最坏 41，E5M2 最坏 69；“38 位”只是 E4M3 且跨度 ≤25 的特例 |
| 窗口块和 | $pw+5$（RNE 不进位/进位吸收前提）；否则 RNE 需 $pw+6$；截断始终 $pw+5$ |
| `fpacc` 寄存器 | $aw+2$ 位（1 符号 + 1 隐藏 + $aw$ 尾数）；加法器 $aw+3$ 位；移位器 $aw+2$ 位 |
| `tcacc` 寄存器 | $aw+2$ 位（要求 $aw\ge pw+3$，块和 $pw+5$ 位可完整放入） |
| `tcacc` 移位器 | $aw+2$ 位（对阶右移量封顶 $aw+2$，**不随指数差膨胀**） |
| `tcacc` 加法器 | $aw+3$ 位（带 carry-in，宽度只由入口操作数决定，不随指数差膨胀） |
| `tcacc` 直入条件 | $aw\ge pw+3$；入口寄存器/移位器/加法器为 $aw+2/aw+2/aw+3$ 位 |
| `tcacc` 对阶封顶 | $d=\min(\lvert e-e_R\rvert,\max(aw+2,\mathrm{bitlen}(\lvert x\rvert)+1))$；$aw\ge pw+3$ 下恰为 $aw+2$ |
| 内部指数 | 8 bit 无符号，bias 127，可表示 $[-127,128]$；越界饱和钳位并置上溢/下溢标志 |
| 块间求和位宽 | 随 $\lceil\log_2(K/16)\rceil$ 对数增长，不是严格与 $K$ 无关 |

指数检查：

- golden 用 Python 无界整数，不强制位宽；`expcheck=True` 时对块指数 $e$ 与累加器指数 $e_R$ 检查是否落在 8 bit 无符号 bias 127 的可表示范围 $[-127,128]$，越界置标志（位 0 上溢、位 1 下溢），不改变数值。
- 硬件路径在块入口按 3.1.1 对 $e$ 做饱和钳位并置上溢/下溢标志；该钳位只置标志、不改变 golden 数值，属于独立的 `hardware_clamp` 选项，不进入 golden 的默认语义。
- `validate_config` 检查 `pw≥1`、`aw≥1`、`overflow_mode`、`wE=8`，以及 3.8/3.9 的 `aw≥pw+3`。`pw`、`aw` 的取值集合由实验计划的 `presets` 提供，本章不预设上下限。

**向最大指数对阶下的指数动态（3.8/3.9）。** 块指数 $e$ 与累加器指数 $e_R$ 用 8 bit 无符号寄存器实现，bias 127，可表示 $[-127,128]$。对阶方向对指数范围的影响必须单独说明：

- 每步 $E=\max(e_{m,n,b},e_R)$，因此 $e_R$ 不会低于两个操作数指数的较小者；单步内 $e_R$ 的**上移量**只有两种来源：ovf 右规（$+1$）与 CLZ 左规（$-k$，$k\ge0$）。
- 因此 $e_R$ 的取值范围被“块指数集合的 max”与“单步最大左规量”夹住：$e_R\le\max_b e_{m,n,b}+1$，$e_R\ge\min_b e_{m,n,b}-k_{\max}$。
- 但 $e_{m,n,b}=c_{\max,b}-\mathrm{off}_w+h_{m,n,b}$ 的绝对取值由格式与 E8M0 决定：E4M3 的理论范围为 $[-272,264]$、E5M2 为 $[-286,280]$，均超出 $[-127,128]$。因此块入口必须做饱和钳位并置上溢/下溢标志；钳位只置标志、不改变 golden 数值。
- 指数差不参与位宽：$d$ 被封顶，移位器与加法器宽度与 $|e-e_R|$ 无关，因此指数位宽的选择只影响可覆盖的 $e$ 范围，不影响数据通路宽度。

**实测指数范围。** 在 `pw=24, aw=36` 上重放 `fpacc`（3.5–3.7）与 `tcacc`（3.8/3.9）的累加轨迹，覆盖 12 个 case_set、24576 个 case、23,591,802 个有效块、31,455,712 个累加步：$e_b\in[-42,-6]$、$e_R\in[-63,-19]$，越界块数 0、越界步数 0。即本报告的自然数据与真实切片上，8 bit 无符号 + bias 127 的钳位分支从不触发；该分支仍必须保留，因为理论范围超出可表示范围。

## 5.10 测试与验收

> 完整表格见**附录 A.3**（第 5 章测试与验收项，16 行数据）。

验收要求：八方案全部通过；`Fraction` 对照与 golden vs 向量化是必测项；任何向量化不一致都必须视为实现错误，而不是“允许的近似”。

## 5.11 实现顺序

1. `FPFormat`、`SchemeConfig`、`Decoded`、`Product`、`BlockResult`、`FNum`、`TCAcc`。
2. `decode_fp8_code`、`build_decode_cache`、`make_product`；`rne_p`、`div_rne`、`div_trunc`。
3. `block_sum`（`exact`）、`finalize_block`、`encode_fp32_rne`；3.2 与 `Fraction` 对照。
4. 加 `rne`/`trunc` 窗口，得到 3.3/3.4。
5. `rne_aw_block`、`fadd_exact`、`fpacc_sum_ordered`，得到 3.5–3.7。
6. `tc_grs`、`tc_corr`、`tc_shift_cap`、`tcadd_step`、`tcacc_sum_ordered`，得到 3.8/3.9；补 `Q_k` 等价、bit vs Fraction、深对阶、$d$ 封顶、`ovf`/`corr_r` 与负数 floor 对阶测试。
7. 八个方案入口与矩阵循环；解码缓存。
8. 向量化快路径：输出并行、块号串行；与 golden 逐位对照；`int64` 估算与回退。
9. 实验 presets、特殊值统计、指数标志与性能记录。

## 5.12 与第 3、4 章的记号对应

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

## 5.13 本章小结

本章把第 3、4 章的八种方案落实为可执行的 Python 参考实现，主要结论如下。

1. **一套模式表覆盖八方案**：`mode∈{exact,rne,trunc}` 与 `inter_acc∈{fixed,fpacc,tcacc}` 的组合唯一确定 3.2–3.9；八个入口函数独立执行，不共享块和、`d`、`S` 或累加器。
2. **两条路径、一个语义**：标量 golden 定义每步结果；NumPy 向量化只改变数据布局，必须与 golden 逐位一致。3.5–3.7 的 golden 是“精确 dyadic 和 + 一次 `rne_p`”；3.8/3.9 的 golden 是向最大指数对阶的单步 `tcadd_step`（对阶右移舍入 + `corr` carry-in + ovf/CLZ 规格化 + `corr_r`），并另有一条独立的 `Fraction` 对照路径做 bit-exact 验收。
3. **舍入原语统一**：3.5–3.7 的块转浮点与每步累加都用 $\mathrm{RNE}_{aw+1}$，最终编码用 $\mathrm{RNE}_{32}$，负数一律在幅值上舍入；3.8/3.9 的块间对阶与右规修正改用补码算术右移加 `corr`/`corr_r`（与 $Q_k$ 逐位等价，负数无需取幅值），只有 3.9 的块内 `trunc_pw` 必须先取幅值。
4. **特殊值与零明确**：E8M0=255 在 `finalize_block` 置零；空块、零和块、中途完全抵消与最终零分别处理；零累加器对应电路的 $S_{\mathrm{acc}}=0$ 特判（直接装载，不对阶、不加法、不规格化）；不输出 qNaN，不传播 NaN/Inf。
5. **位宽与指数可核查**：golden 不强制位宽；硬件/向量化路径要求 3.8/3.9 取 $aw\ge pw+3$，按 8 bit 无符号 bias 127 检查指数并置标志；3.8/3.9 的对阶移位量被封顶，因此移位器与加法器位宽不随指数差膨胀；`pw`、`aw` 的扫描范围由后续实验计划给出。

本章的实现与第 3、4 章的数值语义、位宽口径和特殊值规则一致，为第 6 章的数据构造、高精度参考与后续 bit-exact 对照提供统一基准。

---

[返回总目录](../数值计算实验报告.md)
