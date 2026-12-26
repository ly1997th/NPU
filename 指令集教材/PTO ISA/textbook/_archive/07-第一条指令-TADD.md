# 第 7 章 第一条指令 TADD：如何读一条 ISA 页面

## 学习目标

读完本章，你应该能够：

1. 按“简介—数学语义—C++ 接口—约束—示例”的顺序读一条 LIB 指令页。
2. 解释 TADD 的迭代域、元素语义和有效区域要求。
3. 读懂 TADD 的 Auto、混合有效形状、Manual 三个示例。
4. 核对 A2/A3、Ascend 950、CPU_SIM 三类实现检查的差异。
5. 区分 LIB 的实现约定与 MIRROR 的架构契约，并指出至少两处层次差异。
6. 在 ASL 中找到 TADD 的一条规范性 MUST 语句。

## 先修知识

- 第 1–3 章：Tile、有效区域、物理形状、类型/布局合法性。
- 第 4 章：Tile 与 GlobalTensor 的分层。
- 第 5 章：事件与同步的基本概念。
- 会读 C++ 模板函数签名即可。

## 概念图与类比

读一条指令页，像读一张工业零件的规格表：

- **简介**告诉你这个零件是做什么的；
- **数学语义**给出最核心的计算规则；
- **C++ 接口**告诉你装配接口长什么样；
- **约束**告诉你哪些材料/尺寸/工位能用；
- **示例**给你一个最小装配样例；
- **实现检查**告诉你某一代设备的具体限制；
- **规范镜像/ASL**才是这个零件“必须满足”的最终契约。

![TADD：从使用到契约的三层阅读](../figures/07-tadd-layers.svg)

*图 7-1：LIB 使用页、MIRROR 镜像与 ASL 规范的分工。示意图，非规范。*

初学者最容易犯的错误，是把“规格表上的使用说明”当成“物理定律”。本章会反复提醒：LIB 页面是使用说明，MIRROR/ASL 才是架构契约。

## 7.1 为什么从 TADD 开始

TADD 是最适合作为第一条指令的例子：

- 它的数学语义简单：逐元素加法。
- 它有完整的页面结构：简介、数学语义、C++ 接口、约束、示例。
- 它的约束足够丰富：数据类型、布局、有效区域、代际差异、运行时断言。
- 它在 MIRROR 中有清晰的架构契约，可以直接对照。
- 它是 VEC 逐元素算术族的参考成员；MIRROR 说明 `TSUB`、`TMUL`、`TMAX`、`TMIN` 复用同一套 bundle schema，只改变元素运算。

学会读 TADD，后面读 `TSUB`、`TMUL`、`TADDS` 等页面会快很多。

## 7.2 页面结构

LIB 的 TADD 页面（`pto-isa-v9.2.2/docs/isa/TADD_zh.md`）按以下顺序组织：

| 小节 | 回答什么问题 | 读法 |
|---|---|---|
| 指令示意图 | 这个操作大概长什么样 | 先建立直观印象 |
| 简介 | 一句话说明 | 抓住“逐元素加法” |
| 数学语义 | 每个元素怎么算 | 记住迭代域和公式 |
| C++ 内建接口 | 怎么调用 | 看模板参数、返回值、事件参数 |
| 约束 | 哪些组合合法 | 分代际读，注意“实现检查” |
| 示例 | 最小可用代码 | 先读 Auto，再读 Manual |

## 7.3 规范定义的行为

### 7.3.1 数学语义

LIB 给出的语义是：

> 对每个元素 `(i, j)` 在有效区域内：`dst[i,j] = src0[i,j] + src1[i,j]`。

这里有两个关键词：

- **逐元素**：每个位置独立计算，不涉及跨元素归约。
- **有效区域内**：数学定义只覆盖有效区域。

### 7.3.2 迭代域

LIB 的约束段进一步说明：

- 该操作使用 `dst.GetValidRow()` / `dst.GetValidCol()` 作为迭代域。
- `dst`、`src0`、`src1` 可以使用不同的 C++ Tile 类型，包括不同的静态或动态 `ValidRow`/`ValidCol` 模板参数；前提是三者元素类型相同。
- A2A3、A5 和 CPU_SIM 都要求三个操作数的运行时有效行列数完全相同，不匹配时触发断言失败（`A2A3`/`A5`/`CPU_SIM` 代号含义见 → 第 14 章 §14.2）。

因此，TADD 的“有效区域”不是随便取一个 Tile 的有效区域，而是**以目的 Tile 的有效区域为迭代域，并要求三个操作数的运行时有效行列一致**。

### 7.3.3 架构层的行为

MIRROR 的 TADD 页面补充了架构层的行为（这些不是 LIB 的 C++ 使用说明）：

- 在完整 preflight 之后，逐元素相加，并原子地发布有效目的区域。
- 物理目的元素在 `ValidRow × ValidCol` 之外时，接收选定的 `PadValue`；`Null` 保持未定义，`Zero`、`Max`、`Min` 是已定义的填充。
- `TADD` 没有全局内存副作用（memory effects: none）。
- 两个源 payload 在第一次目的写入之前被快照，因此源/目的别名是“先读后写”的。

这三条对写正确程序很重要：TADD 不写 GM；不要假设有效区域外默认清零；源和目的可以是同一块 Tile，但结果按旧源值计算。

## 7.4 C++ 内建接口

LIB 页面给出的声明是：

```cpp
template <typename TileDataDst, typename TileDataSrc0, typename TileDataSrc1, typename... WaitEvents>
PTO_INST RecordEvent TADD(TileDataDst &dst, TileDataSrc0 &src0, TileDataSrc1 &src1, WaitEvents &... events);
```

声明位于 `include/pto/common/pto_instr.hpp`；公共包含头是 `<pto/pto-inst.hpp>`。

逐项读：

- `TileDataDst`、`TileDataSrc0`、`TileDataSrc1` 是三个 Tile 类型模板参数；它们不必是同一个 C++ 类型（约束段明确允许不同 Tile 类型，只要元素类型相同）。
- `WaitEvents...` 表示可以接受等待事件；返回类型是 `RecordEvent`。
- 函数参数是引用，说明 Tile 对象由调用者提供，TADD 不负责分配它们。

> **层次提醒**：这个签名是 LIB 的实现库接口，不是 MIRROR 的架构契约。架构层描述的是操作数和结果的角色、合法性、编码与效果；C++ 签名只是实现库暴露该操作的一种方式。

## 7.5 三个示例

### 7.5.1 Auto 示例

```cpp
#include <pto/pto-inst.hpp>

using namespace pto;

void example_auto() {
  using TileT = Tile<TileType::Vec, float, 16, 16>;
  TileT src0, src1, dst;
  TADD(dst, src0, src1);
}
```

读法：

1. `TileT` 是 `TileType::Vec`、`float`、物理形状 16×16 的 Tile 类型。
2. 三个 Tile 对象 `src0`、`src1`、`dst` 都已构造。
3. `TADD(dst, src0, src1)` 执行逐元素加法。
4. 示例没有显式设置有效区域，也没有传事件；这属于 Auto 风格的简化示例。TADD 实际使用 `dst` 的运行时有效行列作为迭代域，并检查三个操作数的有效行列是否一致。

### 7.5.2 混合静态/动态有效形状

```cpp
void example_mixed_valid_shape() {
  using DynamicTile = Tile<TileType::Vec, int32_t, 16, 16, BLayout::RowMajor, -1, -1>;
  using StaticTile = Tile<TileType::Vec, int32_t, 16, 16, BLayout::RowMajor, 16, 16>;
  DynamicTile dst(16, 16), src1(16, 16);
  StaticTile src0;
  TADD(dst, src0, src1);
}
```

这个例子说明：

- `DynamicTile` 的有效行列模板参数是 `-1`，构造时传入 `(16, 16)`；
- `StaticTile` 的有效行列是静态的 16×16；
- 三个操作数可以是不同的 C++ Tile 类型；
- 运行时，`dst`、`src0`、`src1` 的有效行列必须完全一致，否则会触发断言。

这正是“C++ 类型可以不同，但运行时有效区域必须一致”的具体例子。

### 7.5.3 Manual 示例

```cpp
void example_manual() {
  using TileT = Tile<TileType::Vec, float, 16, 16>;
  TileT src0, src1, dst;
  TASSIGN(src0, 0x1000);
  TASSIGN(src1, 0x2000);
  TASSIGN(dst,  0x3000);
  TADD(dst, src0, src1);
}
```

`TASSIGN` 是资源绑定指令，用于把 Tile 对象绑定到实现定义（implementation-defined）的片上地址。示例中的 `0x1000`、`0x2000`、`0x3000` 是示意的地址，不是架构规定的固定地址；具体可用的地址空间和约束要看 LIB 的 TASSIGN 页面与后端材料。

Manual 示例的意义：它展示了程序员显式控制 Tile 放置的方式。放置之后，TADD 的语义不变；改变的是 Tile 位于哪个片上位置。

## 7.6 约束逐条读

LIB 的“约束”段按代际组织，这是读 TADD 最重要的部分。

### 7.6.1 Atlas A2/A3

- `dst`、`src0`、`src1` 的数据类型必须相同，且必须是以下之一：`int32_t`、`int16_t`、`half`、`float`。
- 三个 Tile 的布局都必须是行主序（`TileData::isRowMajor`）。

### 7.6.2 Ascend 950PR/Ascend 950DT

- 三个操作数的数据类型必须相同，且必须是以下之一：`int32_t`、`uint32_t`、`int64_t`、`uint64_t`、`float`、`int16_t`、`uint16_t`、`half`、`bfloat16_t`、`uint8_t`、`int8_t`。
- 三个 Tile 的布局都必须是行主序。

### 7.6.3 CPU_SIM

- 三个操作数的数据类型必须相同。
- CPU_SIM 不额外限制为行主序；行主序、列主序及其他受支持的 Tile 布局分别使用对应操作数自身的偏移计算。

### 7.6.4 有效区域

- 使用 `dst.GetValidRow()` / `dst.GetValidCol()` 作为迭代域。
- 三个操作数可以是不同的 C++ Tile 类型，只要元素类型相同。
- A2A3、A5、CPU_SIM 都要求运行时有效行列完全一致；不匹配触发断言（代号含义见 → 第 14 章 §14.2）。

### 7.6.5 读约束的顺序

建议按以下顺序检查一个 TADD 调用：

1. 三个操作数的元素类型是否相同？
2. 目标代际是否支持这个元素类型？
3. 布局是否满足该代际要求？
4. 三个操作数的运行时有效行列是否一致？
5. 源 Tile 的有效区域内元素是否都已定义？（MIRROR 的合法性要求）

第 5 条在 LIB 的约束段没有展开，但 MIRROR 明确把它列为合法性要求；这是“实现约定”和“架构契约”的一处典型分工。

## 7.7 从 LIB 到 MIRROR：实现约定 vs 架构契约

MIRROR 的 TADD 页面开头写着：

- `GENERATED FROM: asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`
- `Normative ASL source: asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`

页面中的 `Reader guide` 明确是**非规范性解释**，真正的行为由 ASL 源拥有。这一点很重要：MIRROR 页面本身是可读派生文档，不是最高权威；最高权威是 ASL。

### 7.7.1 架构层的关键事实

MIRROR 给出的架构事实包括：

1. **没有独立操作码**：TADD 是 `selector-encoded-block-operation`，由 `BSTART.VEC` Mode 0 Function 0（TEPL selector `0x000`）选择。
2. **Block 组成**：`BSTART.VEC TADD, DataType`、`B.DATR PadValue, Layout`、`B.DIM LB0=ValidCol`、`B.DIM LB1=ValidRow`、`B.DIM LB2=Col`、`B.IOT ...`、`BSTOP`。
3. **接受的数据类型集合**：`FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`、`S64`、`S32`、`S16`、`S8`、`U64`、`U32`、`U16`、`U8`。
   - 但 MIRROR 同时说明：TADD 触及的浮点逐元素算术 profile 只对 `FP64`、`FP32`、`FP16`、`BF16` 定义；对 `TF32`、`HF32`、`E4M3`、`E5M2`，ASL 不给出元素结果。**“数据类型被接受”与“该类型有定义的元素结果”不是同一件事。**
4. **布局**：默认 `RowMajor`；显式 Layout 可以选择 `CUBE_M16` 或 `CUBE_M32`；`CUBE_N8`、Shared、混合布局非法；64 位操作只有在 `CUBE_M32` 下合法，`CUBE_M16` 拒绝。
5. **填充**：省略 `B.DATR` 选择 `PadValue=Null`；显式 `00/01/10/11` 分别选择 `Zero/Max/Min/Null`。
6. **故障**：缺少 LB0、B.IOT 格式错误、出现 B.IOR/B.IOS、源形状或载体宽度不匹配、源元素未定义、不支持的 DataType、目的容量非法，都会在目的效果之前触发 `Fault_TileLegality`。
7. **排序**：两个源 payload 在第一次目的写入前快照，源/目的别名按先读后写处理。
8. **内存效果**：无。

### 7.7.2 三处必须讲清楚的层次差异

#### 差异一：数据类型集合

- MIRROR 的架构接受集合包含 `FP64`、`TF32`、`HF32`、`E4M3`、`E5M2`、`S64`、`U64` 等。
- LIB 的 A2/A3 实现检查只允许 `int32_t`、`int16_t`、`half`、`float`；950 的实现检查允许更多，但仍不是 MIRROR 的全部集合。

**这不是矛盾，而是层次不同。** MIRROR 定义架构接受集合；LIB 的“实现检查”定义某一代实现实际检查/支持的范围。写程序时，如果你只查 LIB，可能会低估架构能力；如果你只查 MIRROR，可能会在某一代实现上失败。正确做法是：先用 LIB 确认目标代际的支持范围，再用 MIRROR 理解架构契约的完整集合。

#### 差异二：C++ 内建接口 vs 无独立操作码

- LIB 把 TADD 暴露为一个 C++ 模板函数。
- MIRROR 说 TADD 没有独立操作码，是被 `BSTART.VEC` 选择的块操作。

**这也不是矛盾。** C++ 内建接口是实现的编程接口；TADD 的架构编码仍然是 selector-encoded。不要把“有一个叫 TADD 的函数”误认为“有一条叫 TADD 的机器指令”。

#### 差异三：填充语义

- LIB 的 TADD 页面没有展开有效区域外的填充规则。
- MIRROR 明确规定：默认 `Null`（未定义），显式 `Zero/Max/Min` 才是已定义填充。

这是 LIB 的覆盖缺口，不是架构差异。写依赖填充值的程序时，必须回到 MIRROR/ASL，不能从 LIB 页面“没提”推断“默认清零”。

### 7.7.3 ASL 中的一条规范性语句

ASL 的 NDF 契约中有一句：

> TADD MUST select VEC Mode 0 Function 0 and MUST consume exactly two ordered Local Tile sources plus one newly allocated Local Tile destination.

这句话把 TADD 的架构身份说得很清楚：它是 VEC 的一个块操作，恰好消费两个有序 Local Tile 源和一个新分配的 Local Tile 目的。C++ 签名里的三个引用参数，是这句话在实现库中的投影，而不是它的替代品。

## 7.8 常见错误

> **常见错误 1：把 TADD 当成一条独立机器指令。**
> MIRROR 明确 `Standalone opcode: no`。TADD 是被 `BSTART.VEC` 选择的块操作。

> **常见错误 2：把 LIB 的 A2/A3 类型列表当成架构的全部类型集合。**
> MIRROR 的架构接受集合更大；LIB 只是某一代实现的检查范围。两者层次不同，不能互相替代。

> **常见错误 3：三个操作数的 C++ Tile 类型必须完全一样。**
> LIB 明确允许不同 Tile 类型，只要元素类型相同、运行时有效行列一致。

> **常见错误 4：有效区域不匹配只是“结果不对”，不会报错。**
> A2A3、A5、CPU_SIM 都要求运行时有效行列完全一致；不匹配会触发断言失败（代号含义见 → 第 14 章 §14.2）。

> **常见错误 5：TADD 会写全局内存。**
> MIRROR 明确 TADD 的 memory effects 为 none；它只写目的 Tile。

> **常见错误 6：有效区域外默认是 0。**
> MIRROR 的默认是 `Null`（未定义）；要零填充必须显式选择 `Zero`。

> **常见错误 7：示例没写事件，就说明不需要同步。**
> 示例可能是 Auto 风格；依赖是否存在、是否需要显式同步，要看生产者/消费者边界。

## 练习

### 概念题

1. 为什么 TADD 适合作为第一条学习的指令？它覆盖了哪些页面结构？
2. TADD 的迭代域由哪个操作数决定？三个操作数的运行时有效区域必须满足什么关系？
3. 为什么“C++ 有 TADD 函数”不能推出“架构有一条 TADD 独立操作码”？

### 代码阅读

阅读 7.5.1 的 Auto 示例：

1. `TileT` 的元素类型和物理形状是什么？
2. `TADD(dst, src0, src1)` 的迭代域由谁决定？
3. 如果 `src1` 的运行时有效区域是 15×16，而 `dst` 是 16×16，在 A2/A3 上会发生什么？依据哪条材料？

### 纸面实验

一个 FP32 Tile 的物理形状是 8×64，有效区域是 7×60，填充为 `Zero`：

1. 执行 TADD 后，有效区域内有多少个元素被计算？
2. 物理 Tile 一共有多少个元素？
3. 有效区域外有多少个元素被定义为 0？
4. 如果填充是 `Null`，有效区域外有多少个元素有定义？

### 约束核对

根据 LIB 的 TADD 页面，判断下列组合在对应目标上是否通过实现检查：

1. Atlas A2/A3，`bfloat16_t`，行主序，三个操作数有效区域一致。
2. Ascend 950PR，`bfloat16_t`，行主序，三个操作数有效区域一致。
3. CPU_SIM，`float`，列主序，三个操作数有效区域一致。
4. Atlas A2/A3，`float`，行主序，但 `src1` 有效区域比 `dst` 少一列。

### 规范溯源

打开 `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`，找到：

1. `Standalone opcode` 的值；
2. 接受的数据类型集合；
3. 一条以 `MUST` 开头的规范性语句；
4. `PadValue` 的默认值。

再打开 `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`，确认 `Reader guide` 是非规范性解释，并找到 `Normative ASL source` 的路径。

## 本章小结

- 读一条 LIB 指令页的顺序：简介—数学语义—C++ 接口—约束—示例。
- TADD 以 `dst` 的有效区域为迭代域，要求三个操作数运行时有效行列一致。
- LIB 的类型/布局/代际检查是“实现约定”；MIRROR 的类型集合、编码、填充、故障是“架构契约”。
- TADD 没有独立操作码，由 `BSTART.VEC` 选择；C++ 函数只是实现库的暴露方式。
- 有效区域外默认 `Null`（未定义），要零填充必须显式选择 `Zero`。
- 遇到类型集合、填充、编码等问题，回到 MIRROR/ASL；遇到目标代际支持范围，查 LIB/COMMUNITY。

## 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 内建接口 | Intrinsic | 实现库提供的、可在 C++ 中直接调用的指令接口 | 第 7 章 |
| 选择器编码 | Selector-Encoded | 指令没有独立操作码，由 bundle 中的 selector/function/mode 选择 | 第 7 章 |
| 预检 | Preflight | 在产生目的效果之前完成的合法性检查 | 第 7 章 |
| 填充值 | PadValue | 有效区域外物理元素的写入语义（Zero/Max/Min/Null） | 第 7 章 |
| 别名 | Aliasing | 源和目的指向同一块 Tile/存储的情况 | 第 7 章 |
| Tile 合法性故障 | Fault_TileLegality | 操作数/编码/形状/类型等不合法时触发的故障 | 第 7 章 |

## 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| TADD 简介、数学语义、C++ 接口、约束、示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md` |
| TADD 使用 `dst.GetValidRow()/GetValidCol()` | [LIB] | 同上“有效区域”段 |
| A2/A3、950、CPU_SIM 实现检查 | [LIB] | 同上“约束”段 |
| TADD 无独立操作码、selector 编码 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md` “Encoding class”/“Encoding” |
| 架构接受的数据类型集合、布局、填充、故障、别名、内存效果 | [MIRROR] | 同上“Legality”“State effects”“Memory effects and ordering”“Exceptions” |
| TADD MUST 语句 | [SPEC] | `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`（NDF 契约） |
| 物理形状/有效形状/步长通用约定 | [LIB] | `pto-isa-v9.2.2/docs/isa/conventions_zh.md` |
| TASSIGN 的资源绑定用途 | [LIB] | `pto-isa-v9.2.2/docs/isa/README.md`、`TASSIGN_zh.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
