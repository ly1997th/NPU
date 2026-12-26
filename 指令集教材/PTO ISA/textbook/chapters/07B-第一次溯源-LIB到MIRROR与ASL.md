# 第 7B 章 第一次溯源：从 LIB 到 MIRROR 与 ASL

## 学习目标

读完本章，你应该能够：

1. 说明 MIRROR 页面各小节的作用，区分 `Reader guide`（非规范）与契约小节（规范摘要）。
2. 说出 TADD 的编码类、block 组成、接受的数据类型集合、布局、填充、故障、别名与内存效果。
3. 解释 `BSTART` / `B.DATR` / `B.DIM` / `B.IOT` / `BSTOP` 各自在 block 里做什么。
4. 说出 PTO 主要数据格式的位宽与位域布局，知道"类型被接受"与"该类型有定义的元素结果"为什么不是一回事。
5. 指出 LIB 与 MIRROR 之间至少三处层次差异，并说明它们为什么不矛盾。
6. 在 ASL 中找到 TADD 的一条规范性 MUST 语句。

## 先修知识

- 第 7A 章的 TADD 用法、实现检查、三个层次（架构接受集合 / 实现检查 / 后端画像）。
- 第 3 章的有效区域、物理/有效形状、填充。
- 不需要会写 ASL，只需要会定位和引用。

## 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 90–120 分钟 |
| 难度 | ★★★（本书第一个"读规范"技能章） |
| 关键概念 | MIRROR 页面结构、`Reader guide`、selector 编码、block 组成、`PadValue`、故障、别名、ASL 的 NDF/DOC |
| 与前章的关系 | 第 7A 章讲了"怎么用、某代际允许什么"；本章讲"架构上到底定义了什么" |
| 与后章的关系 | 第 16 章把溯源方法系统化（NDF/DOC/编码细节）；第 8–11 章的"深入阅读"都复用本章的读法 |

本章的目的一句话：**让你能独立回答"这条指令在架构上保证什么"，并且知道去哪里找证据。**

## 概念图与类比

把三层材料想成三份地图：

- **LIB 页面**是"使用地图"：告诉你怎么调用、有哪些实现检查、示例怎么写。
- **MIRROR 页面**是"带注释的规范地图"：从 ASL 生成，给出可读的契约摘要，但注释部分不是规范。
- **ASL 文件**是"法律条文"：最终说什么算数。

使用地图方便，但不能替代法律条文；带注释的地图也可能把"解释"和"条文"混在一起，所以要看清楚哪一段是 `Reader guide`。

![规范溯源：LIB → MIRROR → ASL](../figures/16-spec-trace.svg)

*图 7B-1：从使用页到镜像，再到 ASL 的溯源路径。示意图，非规范。*

> **中文规范页面**：`pto-spec-v0.59.1.0/docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/` 下有规范参考文档的中文版（`arch` 77 页、`block` 172 页、`scalar` 494 页、`tile` 217 页）。**读契约时优先用中文版**，本节给出的英文路径把 `docs/` 换成该前缀即可得到中文版。注意：中文版只翻译 `Reader guide` 等解释性段落，`Normative identity`、字段名、类型名仍为英文原文——这正好对应"解释可读、契约以 ASL 为准"。

## 7B.1 为什么要溯源

第 7A 章已经暴露了三个 LIB 覆盖缺口：

| 缺口 | 表现 | 只有 MIRROR/ASL 能回答 |
|---|---|---|
| 填充语义 | LIB 的 TADD 页面完全没提有效区域外写什么 | 省略 `B.DATR` → `PadValue=Null`（未定义） |
| 编码身份 | LIB 把 TADD 暴露成一个 C++ 函数，看不出它有没有独立操作码 | `Standalone opcode: no`，由 `BSTART.VEC` 选择 |
| 故障与别名 | LIB 只给运行时断言，不给架构故障与源/目的别名规则 | `Fault_TileLegality` 条件；源在首次目的写入前快照 |

**通用规则**：只要你的程序依赖"没写出来的那部分行为"，就必须回到 [MIRROR]/[SPEC]。**不要从"LIB 没提"推断"默认清零""默认有序""默认不检查"。**

## 7B.2 MIRROR 页面结构

以 TADD 为例，MIRROR 页面（`pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`）包含：

| 小节 | 作用 | 规范性 |
|---|---|---|
| `GENERATED FROM` | 指出生成来源 ASL 路径 | 元数据 |
| `Normative ASL source` | 规范 ASL 路径 | 元数据 |
| `Normative identity` | 指令身份锚点 | 规范身份 |
| `Reader guide` | 面向读者的解释 | **非规范** |
| `Classification and execution engine` | 指令类与执行引擎 | 契约摘要 |
| `Assembly` | 汇编形式 | 契约 |
| `Encoding` | 编码载体/selector/function/mode | 契约 |
| `Encoding class` | 是否 selector-encoded、是否有独立操作码 | 契约 |
| `Operands and results` | 操作数/结果角色 | 契约 |
| `Decode` / `Operation` | 从 ASL 生成的函数片段 | 规范片段 |
| `Block composition` | 指令的 block 组成 | 契约 |
| `Defaults and encoded zero` | 默认值与编码零的含义 | 契约 |
| `Legality` | 合法性约束 | 契约 |
| `State effects` | 状态效果（含填充） | 契约 |
| `Memory effects and ordering` | 内存效果与顺序 | 契约 |
| `Exceptions` | 故障条件 | 契约 |
| `Examples` | 示例 | 非规范示例 |

### 7B.2.1 `Reader guide` 是非规范的

MIRROR 页面在 `Reader guide` 开头明确写着：

> **Non-normative explanation.** Exact behavior remains owned by the ASL source and generated contract on this page.

这句话的意思是：`Reader guide` 里的解释、设计意图、类比，都是帮助你理解的，不是最终契约。你不能用 `Reader guide` 推翻 `Legality`/`Exceptions`/ASL。

## 7B.3 架构层的关键事实

MIRROR 给出的架构事实包括：

1. **没有独立操作码**：TADD 是 `selector-encoded-block-operation`，由 `BSTART.VEC` Mode 0 Function 0（TEPL selector `0x000`）选择。
2. **Block 组成**：`BSTART.VEC TADD, DataType`、`B.DATR PadValue, Layout`、`B.DIM LB0=ValidCol`、`B.DIM LB1=ValidRow`、`B.DIM LB2=Col`、`B.IOT ...`、`BSTOP`。
3. **接受的数据类型集合**：`FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`、`S64`、`S32`、`S16`、`S8`、`U64`、`U32`、`U16`、`U8`。
   - 但 MIRROR 同时说明：TADD 触及的浮点逐元素算术 profile 只对 `FP64`、`FP32`、`FP16`、`BF16` 定义；对 `TF32`、`HF32`、`E4M3`、`E5M2`，ASL 不给出元素结果。**"数据类型被接受"与"该类型有定义的元素结果"不是同一件事。**
4. **布局**：默认 `RowMajor`；显式 Layout 可以选择 `CUBE_M16` 或 `CUBE_M32`；`CUBE_N8`、Shared、混合布局非法；64 位操作只有在 `CUBE_M32` 下合法，`CUBE_M16` 拒绝。
5. **填充**：省略 `B.DATR` 选择 `PadValue=Null`；显式 `00/01/10/11` 分别选择 `Zero/Max/Min/Null`。
6. **故障**：缺少 LB0、`B.IOT` 格式错误、出现 `B.IOR`/`B.IOS`、源形状或载体宽度不匹配、源元素未定义、不支持的 DataType、目的容量非法，都会在目的效果之前触发 `Fault_TileLegality`。
7. **排序**：两个源 payload 在第一次目的写入前快照，源/目的别名按先读后写处理。
8. **内存效果**：无。

## 7B.4 Block 字段最小解释

第 7B.3 节第 2 条列出了 TADD 的 block 组成，但没解释这些命令是什么。下面按 [MIRROR] `docs/block/` 下的页面给出最小解释——**只讲"它做什么"，不讲编码细节**。

| 命令 | 类别 | 做什么 | TADD 里的用法 | 依据 |
|---|---|---|---|---|
| `BSTART.VEC` | 块起始 | 开启一个 VEC 块，并通过 selector / mode / function 选定要执行的操作 | Mode 0 Function 0（TEPL selector `0x000`）= TADD | `block/encoding/C.BSTART*.md` |
| `B.DATR` | 头部属性 | 可选 32 位命令，**锁存**本块 Tile 操作要读的数据属性：`DataType`、`Layout`、`PadValueOrByteId`、`CMode`、`RMode`、`Sat`、`Canonicalize`，以及两个 ExecutionMask 控制 `PredInv`/`Zero`。它**不改变任何 Tile、寄存器或内存状态**，只记录值 | 承载 `PadValue` 与 `Layout`；省略时 `PadValue=Null`、`Layout=RowMajor` | `block/attributes/B.DATR.md` |
| `B.DIM` | 头部属性 | 写一个 bundle-local 维度寄存器 `LB0`/`LB1`/`LB2`（绝对 GPR + 17 位立即数的低 16 位，零扩展）。**`B.DIM` 本身不给寄存器含义**，由操作 schema 决定 | TADD 读 `LB0`=ValidCol、`LB1`=ValidRow、`LB2`=Col；`LB0` 必须提供且非零 | `block/attributes/B.DIM.md`、`block/model/schema/dimensions.md` |
| `B.IOT` | 头部操作数 | 把 Local Tile 绑定到当前块的操作：一条 `B.IOT` 最多命名两个源 Tile、一个可选新目的、一个 PE 参与模式，以及结束绑定序列的 `L` 标志。**它自身不执行任何东西**，只追加一条绑定记录；源在 stage-2 准备阶段解析，早于任何目的分配 | 恰好一条终止性 Local `B.IOT`，提供两个有序源 + 一个新分配的目的；`B.IOR`/`B.IOS` 不被接受 | `block/operands/B.IOT.md` |
| `BSTOP` | 块结束 | 结束当前块 | 收尾 | `block/encoding/C.BSTART.md` |

三条容易踩的规则：

1. **头部命令有位置约束**。`B.DATR` 只能在块活跃且仍在头部时出现（`BSTART` 之后、第一条主体指令之前），每块至多一次，且必须出现在任何 `B.IOR`/`B.IOT`/`B.IOS` 之前；违反会触发 `Fault_BundleControl`。
2. **相对选择器表示"第几代"**。`T#1` 是最新的 T 代，`T#2` 是次新的一代。所以 MIRROR 的 worked example 里写 `T#1`、`T#2` 是在说"两个源分别是最近两代 Local Tile"。
3. **源在目的分配之前解析**。这正是 TADD"源/目的别名按先读后写处理"的机制来源：`ResolveBundleRelativeTileSources` 在 stage-2 准备阶段把选择器映射到物理 Tile，早于任何目的分配。

> **不需要现在掌握编码**。`B.IOT` 的 6 位相对选择器、`funct3` 生命周期选择、`SizeCode` 检查顺序等细节属于第 16 章的进阶内容。本章只要能回答"这个命令在 block 里负责什么"。

## 7B.5 数据类型最小解释

第 7B.3 节第 3 条列了 16 个类型，但一个都没解释。下面按 [MIRROR] `docs/arch/data-types/formats/` 的逐格式页面给出位域布局（全部已核实）：

| 格式 | carrier | lane | lanes/carrier | 符号位 | 指数位 | 尾数位 | 指数偏置 | 备注 |
|---|---:|---:|---:|---|---|---|---:|---|
| `FP64` | 64 | 64 | 1 | 1 @ 63 | 11（62:52） | 52（51:0） | 1023 | |
| `FP32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 23（22:0） | 127 | |
| `TF32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 10（22:13） | 127 | 另有 13 个必须为 0 的低位 |
| `HF32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 11（22:12） | 127 | 另有 12 个必须为 0 的低位 |
| `FP16` | 16 | 16 | 1 | 1 @ 15 | 5（14:10） | 10（9:0） | 15 | |
| `BF16` | 16 | 16 | 1 | 1 @ 15 | 8（14:7） | 7（6:0） | 127 | 与 FP32 同指数宽度 |
| `E4M3` | 8 | 8 | 1 | 1 @ 7 | 4（6:3） | 3（2:0） | 7 | |
| `E5M2` | 8 | 8 | 1 | 1 @ 7 | 5（6:2） | 2（1:0） | 15 | |
| `E2M1X2` | 8 | 4 | 2 | 1 @ 3 | 2（2:1） | 1（0:0） | 1 | 4 位 lane，每 carrier 打包两个 |
| `E1M2X2` | 8 | 4 | 2 | 1 @ 3 | 0 | 3（2:0） | 0 | 无指数位 |
| `E8M0` | 8 | 8 | 1 | 无 | 8（7:0） | 无 | 127 | 缩放格式，不是普通浮点 |
| `HiF8` | 8 | 8 | 1 | — | 0–4 | 1–3 | 无固定偏置 | 点域解码 |

整数类型 `S64`/`S32`/`S16`/`S8`/`U64`/`U32`/`U16`/`U8` 见 `docs/arch/data-types/integer.md`。

**三条必须记住的结论：**

1. **"类型被接受"≠"该类型有定义的元素结果"**。TADD 的架构接受集合包含 `TF32`/`HF32`/`E4M3`/`E5M2`，但 TADD 触及的浮点逐元素算术 profile 只对 `FP64`/`FP32`/`FP16`/`BF16` 给出元素结果；对其余四种，ASL **不给出元素结果**。
2. **`TF32`/`HF32` 不是"32 位容器里放 32 位浮点"**。它们用 32 位 carrier，但只有 10/11 位尾数，低位必须为 0。`TF32` 页面明确说：这些必须为 0 的低位"正是更宽 carrier 必须丢弃的低位"，所以由窄化得到的 carrier 一定能通过编码检查。
3. **`E8M0` 不是数值类型**。它的 8 位全是指数，没有符号位和尾数位，用于 MX 类缩放（第 10 章 §10.5.1）。

> **完整速查表**见 → 附录 F（缩写与代号）中的"数据格式"一节。

## 7B.6 三处必须讲清楚的层次差异

### 差异一：数据类型集合

- MIRROR 的架构接受集合包含 `FP64`、`TF32`、`HF32`、`E4M3`、`E5M2`、`S64`、`U64` 等 16 种。
- LIB 的 A2/A3 实现检查只允许 `int32_t`、`int16_t`、`half`、`float`；950 的实现检查允许更多，但仍不是 MIRROR 的全部集合。

**这不是矛盾，而是层次不同。** MIRROR 定义架构接受集合；LIB 的"实现检查"定义某一代实现实际检查/支持的范围。写程序时，如果你只查 LIB，可能会低估架构能力；如果你只查 MIRROR，可能会在某一代实现上失败。正确做法是：先用 LIB 确认目标代际的支持范围，再用 MIRROR 理解架构契约的完整集合。

### 差异二：C++ 内建接口 vs 无独立操作码

- LIB 把 TADD 暴露为一个 C++ 模板函数。
- MIRROR 说 TADD 没有独立操作码，是被 `BSTART.VEC` 选择的块操作。

**这也不是矛盾。** C++ 内建接口是实现的编程接口；TADD 的架构编码仍然是 selector-encoded。不要把"有一个叫 TADD 的函数"误认为"有一条叫 TADD 的机器指令"。

### 差异三：填充语义

- LIB 的 TADD 页面没有展开有效区域外的填充规则。
- MIRROR 明确规定：默认 `Null`（未定义），显式 `Zero/Max/Min` 才是已定义填充。

这是 LIB 的覆盖缺口，不是架构差异。写依赖填充值的程序时，必须回到 MIRROR/ASL，不能从 LIB 页面"没提"推断"默认清零"。

## 7B.7 ASL 中的一条规范性语句

ASL 的 NDF 契约中有一句：

> TADD MUST select VEC Mode 0 Function 0 and MUST consume exactly two ordered Local Tile sources plus one newly allocated Local Tile destination.

这句话把 TADD 的架构身份说得很清楚：它是 VEC 的一个块操作，恰好消费两个有序 Local Tile 源和一个新分配的 Local Tile 目的。C++ 签名里的三个引用参数，是这句话在实现库中的投影，而不是它的替代品。

## 7B.8 常见错误

> **常见错误 1：把 TADD 当成一条独立机器指令。**
> MIRROR 明确 `Standalone opcode: no`。TADD 是被 `BSTART.VEC` 选择的块操作。

> **常见错误 2：把 LIB 的 A2/A3 类型列表当成架构的全部类型集合。**
> MIRROR 的架构接受集合更大；LIB 只是某一代实现的检查范围。两者层次不同，不能互相替代。

> **常见错误 3：有效区域外默认是 0。**
> MIRROR 的默认是 `Null`（未定义）；要零填充必须显式选择 `Zero`。

> **常见错误 4：TADD 会写全局内存。**
> MIRROR 明确 TADD 的 memory effects 为 none；它只写目的 Tile。

> **常见错误 5：认为"类型被接受"就等于"该类型有定义的元素结果"。**
> `TF32`/`HF32`/`E4M3`/`E5M2` 在 TADD 的接受集合里，但 ASL 不给出它们的元素结果。

> **常见错误 6：把 `B.DIM` 的 `LB0`/`LB1`/`LB2` 当成固定含义。**
> `B.DIM` 本身不给寄存器含义；是操作 schema 决定。TADD 读作 `ValidCol`/`ValidRow`/`Col`，换一条指令含义可能不同。

> **常见错误 7：把 `Reader guide` 当成规范。**
> `Reader guide` 明确是非规范性解释；最终行为由 ASL 拥有。

## 练习

### 概念题

1. 为什么"C++ 有 TADD 函数"不能推出"架构有一条 TADD 独立操作码"？
2. `B.DATR` 与 `B.DIM` 各自在 block 里做什么？它们改变 Tile 状态吗？
3. 为什么"类型被接受"与"该类型有定义的元素结果"必须分开看？举 TADD 的例子。
4. `TF32` 与 `FP32` 都用 32 位 carrier，为什么必须当作不同格式？

### 代码阅读

打开 TADD 的 MIRROR 页面（`pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`，或中文版对应路径）：

1. 找到 `GENERATED FROM` 和 `Normative ASL source` 的路径。
2. 找到 `Standalone opcode` 的值。
3. 找到 `PadValue` 的默认值和显式编码。
4. 找到 `Exceptions` 中至少三条故障条件。
5. 确认 `Reader guide` 开头是否写着非规范声明。

### 纸面实验

1. 一个 FP32 Tile 的物理形状是 8×64，有效区域是 7×60，填充为 `Zero`。执行 TADD 后，有多少个元素被计算？多少个被定义为 0？
2. 如果填充是 `Null`，有效区域外有多少个元素有定义？
3. 三个操作数中，`src1` 的有效区域是 7×59。按 A2/A3 的实现检查是否合法？按 MIRROR 的合法性要求呢？

### 约束核对

判断下列说法属于哪一层（架构契约 / 实现约定 / 硬件代际约束），并指出依据路径：

1. TADD 的三个操作数运行时有效行列必须一致，不匹配触发断言。
2. TADD 省略 `B.DATR` 时 `PadValue=Null`。
3. A2/A3 上 TADD 只支持 `int32_t`、`int16_t`、`half`、`float`。
4. TADD 的两个源在第一次目的写入前快照。
5. TADD 没有全局内存副作用。

### 规范溯源

打开 `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`，找到：

1. `standalone_opcode` 的值；
2. 接受的数据类型集合；
3. 一条以 `MUST` 开头的规范性语句；
4. `PadValue` 的默认值。

再打开 `pto-spec-v0.59.1.0/docs/block/attributes/B.DIM.md`，确认 `B.DIM` 是否给 `LB0`/`LB1`/`LB2` 赋予固定含义。

## 本章小结

- 溯源链是 LIB（怎么用）→ MIRROR（契约摘要）→ ASL（最终条文）；`Reader guide` 非规范。
- TADD 没有独立操作码，由 `BSTART.VEC` Mode 0 Function 0 选择；block 由 `BSTART`/`B.DATR`/`B.DIM`/`B.IOT`/`BSTOP` 组成。
- `B.DATR` 只锁存属性不改状态；`B.DIM` 只写 `LB` 寄存器不给含义；`B.IOT` 只追加绑定不执行。
- 有效区域外默认 `Null`（未定义），要零填充必须显式选择 `Zero`。
- 架构接受 16 种类型，但浮点逐元素 profile 只对 `FP64`/`FP32`/`FP16`/`BF16` 给出元素结果。
- "类型被接受"与"该类型有定义结果"、"C++ 有函数"与"架构有操作码"都是必须分开的两件事。
- 规范参考文档有中文版（`docs/site/i18n/zh-CN/...`），读契约时优先用中文版。

## 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 选择器编码 | Selector-Encoded | 指令没有独立操作码，由 bundle 中的 selector/function/mode 选择 | 第 7B 章 |
| 块 | Block | 由 `BSTART` 开启、`BSTOP` 结束的指令束；TADD 是一个 block 操作 | 第 7B 章 |
| 块数据属性 | Block Data Attributes (`B.DATR`) | 锁存本块操作要读的数据属性的头部命令，不改变状态 | 第 7B 章 |
| 束内维度寄存器 | Bundle-local Dimension (`LB0`/`LB1`/`LB2`) | 由 `B.DIM` 写入、含义由操作 schema 决定的维度寄存器 | 第 7B 章 |
| 预检 | Preflight | 在产生目的效果之前完成的合法性检查 | 第 7B 章 |
| 填充值 | PadValue | 有效区域外物理元素的写入语义（Zero/Max/Min/Null） | 第 7B 章 |
| 别名 | Aliasing | 源和目的指向同一块 Tile/存储的情况 | 第 7B 章 |
| Tile 合法性故障 | Fault_TileLegality | 操作数/编码/形状/类型等不合法时触发的故障 | 第 7B 章 |
| 束控制故障 | Fault_BundleControl | 头部命令位置或次数违规时触发的故障 | 第 7B 章 |
| 载体 | Carrier | 存放一个或多个逻辑 lane 的物理位宽 | 第 7B 章 |

## 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| TADD 无独立操作码、selector 编码 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md` "Encoding class"/"Encoding" |
| 架构接受的数据类型集合、布局、填充、故障、别名、内存效果 | [MIRROR] | 同上 "Legality""State effects""Memory effects and ordering""Exceptions" |
| TADD MUST 语句 | [SPEC] | `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`（NDF 契约） |
| `B.DATR` 语义与位置约束 | [MIRROR] | `pto-spec-v0.59.1.0/docs/block/attributes/B.DATR.md` |
| `B.DIM` 语义、`LB` 寄存器无固定含义 | [MIRROR] | `pto-spec-v0.59.1.0/docs/block/attributes/B.DIM.md`、`docs/block/model/schema/dimensions.md` |
| `B.IOT` 语义、相对选择器、源解析时机 | [MIRROR] | `pto-spec-v0.59.1.0/docs/block/operands/B.IOT.md` |
| `BSTART` 编码类 | [MIRROR] | `pto-spec-v0.59.1.0/docs/block/encoding/C.BSTART.md`、`C.BSTART.STD.md` |
| 各数据格式的 carrier/lane/位域布局 | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/data-types/formats/{fp64,fp32,tf32,hf32,fp16,bf16,e4m3,e5m2,e2m1x2,e1m2x2,e8m0,hif8}.md` |
| 整数类型 | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/data-types/integer.md` |
| 规范参考文档中文版 | [MIRROR] | `pto-spec-v0.59.1.0/docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/` |
| LIB 页面的使用说明与实现检查 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md` |
| 分层模型与降层不变量 | [MANUAL] | `08-virtual-isa-and-ir_zh.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
