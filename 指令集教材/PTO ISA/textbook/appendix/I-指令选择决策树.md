# 附录 I 指令选择决策树

本附录解决一个具体问题：**我要做 X，该用哪条指令？**

用法：从 §I.1 的入口问题开始，按"是/否"往下走；找到候选指令后，**必须**去附录 B 查它的页面，再读页面确认约束（类型、布局、有效区域、代际）。

> **本附录只帮你缩小范围，不替代读指令页。** 候选指令的合法性永远以 [LIB] 页面与 [MIRROR]/[SPEC] 为准。
> 完整指令清单见 → 附录 B（141 个顶层页 + `comm/` 13 页）。

## I.1 入口：先分清你在哪一层

| 你的需求 | 去哪一节 |
|---|---|
| 把数据在 GM 与片上 Tile 之间搬运 | §I.2 搬运 |
| 对 Tile 做逐元素计算 | §I.3 逐元素 |
| 沿某个轴把多个元素压成一个值 | §I.4 归约 |
| 把一个值/一行/一列复制到更大区域 | §I.5 广播 |
| 改变元素的位置或排列（转置、抽取、插入、拼接） | §I.6 布局变换 |
| 做矩阵乘或矩阵-向量乘 | §I.7 矩阵 |
| 转换元素类型或量化 | §I.8 类型转换与量化 |
| 排序、随机数、初始化、打印 | §I.9 复杂操作 |
| 在同一个 Core 的 Cube 与 Vector 之间交换数据 | §I.10 核内通道 |
| 在多个 Core 之间汇合 | §I.11 核间同步 |
| 在多个 NPU 之间搬运或集合通信 | §I.12 NPU 间通信 |
| 把 Tile 绑定到确定的片上地址 | §I.13 资源绑定 |

## I.2 搬运（GM ↔ Tile）

| 需求 | 候选指令 | 关键约束 |
|---|---|---|
| 从 GM 读一块到 Tile | `TLOAD` | 元素**大小**相等；布局对匹配（ND→ND、DN→DN、NZ→NZ，Mat 另有跨布局路径）；运行时 shape 与有效行列 > 0 |
| 从 Tile 写一块到 GM | `TSTORE` | 源 Tile 位置必须是 `Vec`/`Mat`/`Acc`；布局对匹配；元素大小相同 |
| 提前预取（不阻塞） | `TPREFETCH` / `TPREFETCH_ASYNC` | 见页面 |
| 按索引从全局表取值 | `MGATHER`（+ `MGATHER_ADD`/`AND`/`CAS`/`DEC`/`EXCH`/`INC`/`MASK`/`MAX`/`MIN`/`OR`/`XOR` 变体） | 合并方式 `Coalesce::Row`/`Element`；越界策略 `GatherOOB::Clamp`/`Wrap`/`Undefined`；C++ 形式按 CPU/A2A3/950 分别定义 |
| 按索引把值写回全局表 | `MSCATTER`（+ `MSCATTER_ADD`/`AND`/`DEC`/`INC`/`MASK`/`MAX`/`MIN`/`OR`/`POPC`/`XOR` 变体） | 同上 |
| 累加器到 GM 的 fp 存储路径 | `TSTORE_FP` | 见页面；涉及 `FpTileData` 与 `STPhase` fp 别名 |

**决策要点**：
1. 先确认是"整块搬运"还是"按索引访存"——前者用 `TLOAD`/`TSTORE`，后者用 `MGATHER`/`MSCATTER`。
2. 搬运前先确认**布局对**。布局不匹配是 `TLOAD`/`TSTORE` 最常见的失败点。
3. 元素**大小**相等 ≠ 元素**类型**相等。

## I.3 逐元素（Tile-Tile 与 Tile-标量）

### I.3.1 两个 Tile 之间

| 运算 | Tile-Tile | Tile-标量 / 立即数 |
|---|---|---|
| 加 | `TADD` | `TADDS` |
| 减 | `TSUB` | `TSUBS` |
| 乘 | `TMUL` | `TMULS` |
| 除 | `TDIV` | `TDIVS` |
| 取大 | `TMAX` | `TMAXS` |
| 取小 | `TMIN` | `TMINS` |
| 按位与 | `TAND` | `TANDS` |
| 按位或 | `TOR` | `TORS` |
| 按位异或 | `TXOR` | `TXORS` |
| 左移 | `TSHL` | `TSHLS` |
| 右移 | `TSHR` | `TSHRS` |
| 比较 | `TCMP` | `TCMPS` |
| 选择 | `TSEL` | `TSELS` |

### I.3.2 单目与超越函数

| 运算 | 指令 |
|---|---|
| 绝对值 | `TABS` |
| 取负 | `TNEG` |
| 按位取反 | `TNOT` |
| ReLU | `TRELU` / `TPRELU`（带参数）/ `TLRELU`（Leaky ReLU，标量变体） |
| 倒数 | `TRECIP` |
| 平方根 / 倒数平方根 | `TSQRT` / `TRSQRT` |
| 指数 | `TEXP` |
| 对数 | `TLOG` |
| 幂 | `TPOW` / `TPOWS` |
| 取余 | `TREM` / `TREMS` |
| 浮点取模 | `TFMOD` / `TFMODS` |
| 乘加 | `TMADD` / `TMULA` / `TAXPY` |
| 按掩码选择 | `TPARTSEL` |

### I.3.3 三个必须记住的差异

1. **标量类型来源不同**：`TADDS` 用**源** Tile 的 `DType`；`TSHRS` 用**目的** Tile 的 `DType`。不要互相外推。
2. **`TSHRS` 有代际语义差异**：A2/A3 与 950 只接受零和正标量；**A6 允许负标量并反转方向**（按 `|scalar|` 左移），64 位移位量按 `scalar & 63` 截断。
3. **不要从一条指令的约束外推到另一条**：例如 `TADDS` 页面明确要求行主序，`TSHRS` 页面没有给出同样的断言。

## I.4 归约（沿轴压成一个值）

| 需求 | 按行（每行一个结果） | 按列（每列一个结果） |
|---|---|---|
| 求和 | `TROWSUM` | `TCOLSUM` |
| 求积 | `TROWPROD` | `TCOLPROD` |
| 最大值 | `TROWMAX` | `TCOLMAX` |
| 最小值 | `TROWMIN` | `TCOLMIN` |
| 最大值索引 | `TROWARGMAX` | `TCOLARGMAX` |
| 最小值索引 | `TROWARGMIN` | `TCOLARGMIN` |
| 部分归约（Union） | `TPARTADD` / `TPARTMUL` / `TPARTMAX` / `TPARTMIN` / `TPARTARGMAX` / `TPARTARGMIN` | 同左 |

**决策要点**：
1. **"按行"= 每行一个结果（沿列求和）**，不是"沿行方向求和"。`TROWSUM` 的语义是 `dst[i,0] = sum_j src[i,j]`。
2. `TROWSUM`/`TTRANS` 等签名**要求显式传入 `tmp`**；`tmp` 是否被使用、需要多大按代际不同。
3. `TROWSUM` 的目的 Tile 可以是 ND 布局，或**列数严格为 1 的 DN 布局**。
4. CPU_SIM 上 `TROWSUM` 分 `A5` 与 `A2A3 兼容路径` 两条架构路径，类型集合与数值行为都不同（→ 第 9 章 §9.1.4）。

## I.5 广播（把一个值/一行/一列复制到更大区域）

| 需求 | 指令 |
|---|---|
| 把每行第 0 列广播到整行 | `TROWEXPAND` |
| 把每列第 0 行广播到整列 | `TCOLEXPAND` |
| 广播后做加/减/乘/除/取大/取小/指数差 | `TROWEXPANDADD` / `SUB` / `MUL` / `DIV` / `MAX` / `MIN` / `EXPDIF`；`TCOLEXPANDADD` / `SUB` / `MUL` / `DIV` / `MAX` / `MIN` / `EXPDIF` |
| 标量广播 | `TEXPANDS` |
| 广播后填充 | `TFILLPAD_EXPAND` |

**决策要点**：
- `TROWEXPAND` 取的是 `src[i, 0]`——**不是把整行复制过去**。
- A5 的源静态 `ValidCol` 必须为 1 或动态值 `-1`；单标量行广播应使用有效列数 1。

## I.6 布局变换（改变位置/排列）

| 需求 | 指令 |
|---|---|
| 转置 | `TTRANS` |
| 抽取子块 | `TEXTRACT` / `TEXTRACT_FP` |
| 插入子块 | `TINSERT` / `TINSERT_FP` |
| 拼接 | `TCONCAT` |
| 重排形状 | `TRESHAPE` |
| 交错 / 解交错 | `TINTERLEAVE` / `TDEINTERLEAVE` |
| 在 Tile 域内按索引收集/散布 | `TGATHER` / `TGATHERB` / `TSCATTER` |
| 填充 | `TFILLPAD` / `TFILLPAD_INPLACE` / `TFILLPAD_EXPAND` |
| 移动（含 fp 路径） | `TMOV` / `TMOV_FP` |
| IMG2COL | `TIMG2COL` |

**决策要点**：
- 布局变换不只改变元素排列，**还可能改变哪些元素仍然有效**（有效域映射）。读这类指令时同时看索引映射和有效区域。
- `TTRANS` 的 A2/A3 约束：源布局必须行主序；元素大小 1/2/4 字节；源/目的元素大小一致；`tmp` 大小按元素宽度、形状、路径计算。

## I.7 矩阵

| 需求 | 指令 |
|---|---|
| 矩阵 × 矩阵 | `TMATMUL` |
| 矩阵 × 矩阵（带累加） | `TMATMUL_ACC` |
| 矩阵 × 矩阵（带偏置） | `TMATMUL_BIAS` |
| 矩阵 × 矩阵（MX 量化） | `TMATMUL_MX` / `TMATMUL_MX_HIF4` |
| 矩阵 × 向量 | `TGEMV` |
| 矩阵 × 向量（带累加/偏置/MX） | `TGEMV_ACC` / `TGEMV_BIAS` / `TGEMV_MX` |

**决策要点**：
1. **操作数角色是硬约束**：`TileLeft::Loc == Left`、`TileRight::Loc == Right`、`TileRes::Loc == Acc`。
2. **累加器步幅约束**：`((m + 15) / 16) * 16 == TileRes::Rows`（`m = TileLeft::ValidRow`；TGEMV 的 `m = 1`）。间距对不上即使形状"看起来对"也会失败。
3. A2/A3 支持的四组 `(C, A, B)` 三元组：`(int32_t, int8_t, int8_t)`、`(float, half, half)`、`(float, float, float)`、`(float, bfloat16_t, bfloat16_t)`。
4. 950 布局要求更严格（Left `!isRowMajor` + `SFractal==RowMajor`；Right `isRowMajor` + `SFractal==ColMajor`；Acc `!isRowMajor` + `SFractal==RowMajor`）。
5. 运行时 `m/k/n` 必须在 `[1, 4095]`。

## I.8 类型转换与量化

| 需求 | 指令 |
|---|---|
| 元素类型转换（带舍入/饱和） | `TCVT` |
| 高精度 → 低精度量化（MX / INT8 仿射） | `TQUANT` / `TQUANT_DN` / `TQUANT_HIF4` |
| 反量化 | `TDEQUANT` |
| 设置量化标量/向量参数 | `SET_QUANT_SCALAR` / `SET_QUANT_VECTOR` |

**决策要点**：
- `TCVT` 有四种重载（是否显式给 `SaturationMode`、是否给 `tmp`）。**"接口里有 `tmp`"不等于"所有代际都使用它"**：CPU_SIM 接受但不访问存储；950 接受但不使用；A2/A3 只在特定转换中使用。
- `TQUANT` 的 MX 路径按 **32 元素**分组（依据是 [LIB]，不是 [MIRROR] 的 `mx-formats.md`）；INT8 路径是仿射量化，无分组，输入必须是 `FP32`。
- A2/A3 的 INT8 转换链是 `FP32 → S32 → FP32 → FP16 → INT8`（5 阶段，通过 `tmp`）；950 用原生广播 + 类型转换，无需 `tmp`。

## I.9 复杂操作

| 需求 | 指令 |
|---|---|
| 32 元素块排序（值+索引对） | `TSORT32` |
| 归并排序 | `TMRGSORT` |
| 直方图 | `THISTOGRAM` |
| 随机数 | `TRANDOM` |
| 初始化（常量/三角） | `TCI` / `TTRI` |
| 打印（调试） | `TPRINT` |

**决策要点**：
- `TSORT32`：按值**降序**，相同值索引小者优先；`dst` 存**值-索引对**（float 为 `R × 2C`，half 为 `R × 4C`）；3 参数形式要求 `validCol % 32 == 0`，4 参数形式通过 `tmp` 支持非 32 对齐尾部。底层 SFU 指令是 `VBS32`（`vbitsort`）。
- `TPRINT` 属于运行时与调试操作；对应的 IR 页面 `runtime_and_debug_ops.md` **没有**"实现检查"小节。

## I.10 核内通道（CV Pipe）

| 需求 | C++ | IR |
|---|---|---|
| 初始化 pipe | `TPipe` 模板参数声明 | `pto.aic_initialize_pipe` / `pto.aiv_initialize_pipe` |
| 生产者推送 | `TPUSH` | `pto.tpush_to_aiv` / `pto.tpush_to_aic` |
| 消费者弹出 | `TPOP` | `pto.tpop_from_aic` / `pto.tpop_from_aiv` |
| 消费后释放 | `TFREE` | `pto.tfree_from_aic` / `pto.tfree_from_aiv` |
| 分配全局槽位 | `TALLOC` | — |

**决策要点**：**普通 GM 读写、本地 Tile 计算或常规 `TLOAD`/`TSTORE` 通常不需要 CV Pipe。** 只有 Cube 与 Vector 需要结构化交换数据时才引入。两侧 `id`、方向（C2V/V2C）、条目类型、`split`/`nosplit` 必须一致；`pop` 后必须有匹配的 `free`。

> **命名澄清**：附录 B §B.3 的"核间通信"族（`TALLOC`/`TFREE`/`TPOP`/`TPUSH`）就是这些 CV Pipe 操作，**不是** NPU 间通信。

## I.11 核间同步

| 需求 | 指令 | 关键边界 |
|---|---|---|
| 跨核屏障（硬件路径） | `SYNCALL<SyncCoreType>()` | 只保证 barrier 到达；**不保证数据可见性** |
| 跨核屏障（软件路径） | `SYNCALL<Mode, CoreType>(gmWorkspace, usedCores)` | `gmWorkspace` 首次使用前必须清零；所有参与核必须以相同顺序、相同次数进入 |
| 生产者/消费者顺序（核内流水线） | `set_flag` / `wait_flag` | LIB 的实现层表达；架构要求是顺序与可见性 |
| 资源绑定（手动放置） | `TASSIGN` | **Auto 模式下是空操作** |

**决策要点**：
- `SYNCALL` 的参与者集合由 kernel 的编译与启动方式决定，**不由 `SYNCALL` 决定**。
- barrier 前后的跨核 GM 读写需要自行 `dcci` / `dsb`。
- auto 构建路径下 `SYNCALL` 是 no-op；CPU_SIM 下所有重载都是兼容性空操作。

## I.12 NPU 间通信（`docs/isa/comm/`，不在附录 B 的 141 页内）

| 需求 | 指令 |
|---|---|
| 本地写远端 | `TPUT` / `TPUT_ASYNC` / `TPUT_ASYNC_NOTIFY` |
| 远端读本地 | `TGET` / `TGET_ASYNC` |
| 一对多广播 | `TBROADCAST` |
| 多对一归约 | `TREDUCE` |
| 通信侧 gather / scatter | `TGATHER` / `TSCATTER` |
| 通知 / 测试 / 等待 | `TNOTIFY` / `TTEST` / `TWAIT` |

**决策要点**：
1. `TPUT`/`TGET` 都经 **UB staging**；staging Tile 必须预先在 UB 中分配；超出 UB Tile 容量时自动**二维滑动**。
2. `TGET_ASYNC` 立即返回 `AsyncEvent`，用 `AsyncSession`（`BuildAsyncSession<engine>()` 构建一次、复用）；**SDMA 只支持扁平连续一维**，URMA/RDMA 仅 950（NPU_ARCH 3510）且 URMA 要求 CANN Toolkit ≥ 9.1.0。
3. `TBROADCAST`/`TREDUCE` **只有根节点执行**；非根节点调用是未定义行为。
4. 乒乓形式要求 ping/pong Tile 类型和维度相同，且位于**不重叠的 UB 偏移**。

## I.13 资源绑定

| 需求 | 指令 |
|---|---|
| 运行时地址绑定（无编译时检查） | `TASSIGN(obj, addr)` |
| 编译时地址绑定（含 4 个 `static_assert`） | `TASSIGN<Addr>(obj)` |
| 设置 FMATRIX（IMG2COL 类） | `SETFMATRIX` |
| 设置 IMG2COL padding / 重复 | `SET_IMG2COL_PADDING` / `SET_IMG2COL_RPT` |

**决策要点**：
- 形式 2 的四个断言：SA-0351 内存空间存在、SA-0352 Tile 可放入、SA-0353 地址未越界、SA-0354 地址对齐。
- 容量与对齐由 `TileType` 决定（`Vec`→UB、`Mat`→L1、`Left`→L0A、`Right`→L0B、`Acc`→L0C、`Bias`→Bias、`Scaling`→FBuffer）。
- **Auto 模式（`__PTO_AUTO__`）下 `TASSIGN(tile, addr)` 是空操作。**

## I.14 选型后的必做检查

找到候选指令后，按这个顺序确认（每一步都能在附录 H 找到对应的报错形态）：

| # | 检查 | 依据 |
|---:|---|---|
| 1 | 元素类型是否一致？目标代际是否支持？ | [LIB] 该指令页"约束/实现检查" |
| 2 | Tile 位置（`TileType`）是否被该指令支持？ | 同上 |
| 3 | 布局（`blayout`/`slayout`/分形）是否满足？布局对是否匹配？ | 同上 |
| 4 | 有效区域：迭代域取谁的？运行时行列是否满足约束？ | 同上"有效区域"段 |
| 5 | 是否需要 `tmp`？大小与代际是否满足？ | 同上；第 9、10 章 |
| 6 | 域外元素是填充还是未指定？程序是否依赖域外值？ | [MIRROR] `State effects`；第 3 章 §3.10.2 |
| 7 | 同步：RAW/WAR/WAW 在哪里？Auto 还是 Manual？ | 第 5、12 章 |
| 8 | 跨代理可见性是否建立？ | 第 6 章；第 11A 章 §11A.3.3 |
| 9 | 代际：这是哪一代的约束？`A5`/`A6` 等代号是否有型号对应？ | 第 14 章 §14.2 |
| 10 | 关键断言来自 LIB 还是 MIRROR/ASL？ | 第 7B、16 章 |

## I.15 维护说明

新增指令或发现选型遗漏时：
1. 先确认该指令在 `docs/isa/` 顶层还是 `comm/` 子目录；
2. 更新本附录对应小节；
3. 如果是"两个指令容易混淆"，把区分要点写进该小节的"决策要点"；
4. 不要在本附录写具体代际的类型列表——那些属于指令页，会随版本变化。
