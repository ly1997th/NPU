# 第 7A 章 读一条指令页：TADD 的用法与实现检查

## 学习目标

读完本章，你应该能够：

1. 按"简介—数学语义—C++ 接口—约束—示例"的顺序读一条 LIB 指令页。
2. 解释 TADD 的迭代域、元素语义和有效区域要求。
3. 读懂 TADD 的 Auto、混合有效形状、Manual 三个示例。
4. 核对 A2/A3、Ascend 950、CPU_SIM 三类实现检查的差异。
5. 区分"架构接受集合""实现检查""后端画像"三个层次，并知道各自的查证位置。
6. 说明 `TASSIGN` 在 Auto 与 Manual 下的行为差异，避免把"写了 TASSIGN"当成"放置一定生效"。

## 先修知识

- 第 1–3 章：Tile、有效区域、物理形状、类型/布局合法性。
- 第 4 章：Tile 与 GlobalTensor 的分层。
- 第 5 章：事件与同步的基本概念。
- 会读 C++ 模板函数签名即可。

## 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60–90 分钟 |
| 难度 | ★★☆（本书第一个"读文档"技能章） |
| 关键概念 | 页面阅读法、迭代域、实现检查、架构接受集合、后端画像、`TASSIGN` |
| 与前章的关系 | 第 1–6 章建立了"Tile / 有效区域 / 顺序"的心智模型；本章第一次把它落到一条具体指令的文档上 |
| 与后章的关系 | 第 7B 章把同一条 TADD 追到 [MIRROR] 与 [SPEC]；第 8–11 章用同一套读法读其他指令；第 14 章展开代际对照 |

本章只讲"**怎么用、某一代际允许什么**"。TADD 在架构层到底定义了什么（编码、填充、故障、别名），放在第 7B 章，不要在这里一次读完。§7A.8 会把前六章和本章的零件装成一个最小完整流程，作为全书的第一个"串起来"的时刻。

## 概念图与类比

读一条指令页，像读一张工业零件的规格表：

- **简介**告诉你这个零件是做什么的；
- **数学语义**给出最核心的计算规则；
- **C++ 接口**告诉你装配接口长什么样；
- **约束**告诉你哪些材料/尺寸/工位能用；
- **示例**给你一个最小装配样例；
- **实现检查**告诉你某一代设备的具体限制；
- **规范镜像/ASL**才是这个零件"必须满足"的最终契约（第 7B 章）。

![TADD：从使用到契约的三层阅读](../figures/07-tadd-layers.svg)

*图 7A-1：LIB 使用页、MIRROR 镜像与 ASL 规范的分工。示意图，非规范。*

初学者最容易犯的错误，是把"规格表上的使用说明"当成"物理定律"。本章会反复提醒：LIB 页面是使用说明，MIRROR/ASL 才是架构契约。

## 7A.1 为什么从 TADD 开始

TADD 是最适合作为第一条指令的例子：

- 它的数学语义简单：逐元素加法。
- 它有完整的页面结构：简介、数学语义、C++ 接口、约束、示例。
- 它的约束足够丰富：数据类型、布局、有效区域、代际差异、运行时断言。
- 它在 MIRROR 中有清晰的架构契约，可以直接对照（第 7B 章）。
- 它是 VEC 逐元素算术族的参考成员；MIRROR 说明 `TSUB`、`TMUL`、`TMAX`、`TMIN` 复用同一套 bundle schema，只改变元素运算。

学会读 TADD，后面读 `TSUB`、`TMUL`、`TADDS` 等页面会快很多。

## 7A.2 页面结构

LIB 的 TADD 页面（`pto-isa-v9.2.2/docs/isa/TADD_zh.md`）按以下顺序组织：

| 小节 | 回答什么问题 | 读法 |
|---|---|---|
| 指令示意图 | 这个操作大概长什么样 | 先建立直观印象 |
| 简介 | 一句话说明 | 抓住"逐元素加法" |
| 数学语义 | 每个元素怎么算 | 记住迭代域和公式 |
| C++ 内建接口 | 怎么调用 | 看模板参数、返回值、事件参数 |
| 约束 | 哪些组合合法 | 分代际读，注意"实现检查" |
| 示例 | 最小可用代码 | 先读 Auto，再读 Manual |

> **页面结构与手册模板的关系**：手册附录 B（`appendix-b-instruction-contract-template_zh.md`）定义了一条指令文档"应该"有的章节：`Scope` / `Syntax` / `Operands` / `Semantics` / `Constraints` / `Diagnostics` / `Implementation-defined behavior` / `Compatibility` / `Examples`。LIB 的实际页面**没有完全照这个模板**——它缺 `Diagnostics`、`Implementation-defined behavior`、`Compatibility` 三节。这正好解释了后面会遇到的"**LIB 页面没写，但架构上确实有规定**"的现象：不是架构没规定，而是 LIB 页面没覆盖。

## 7A.3 数学语义与迭代域

### 7A.3.1 数学语义

LIB 给出的语义是：

> 对每个元素 `(i, j)` 在有效区域内：`dst[i,j] = src0[i,j] + src1[i,j]`。

这里有两个关键词：

- **逐元素**：每个位置独立计算，不涉及跨元素归约。
- **有效区域内**：数学定义只覆盖有效区域。

### 7A.3.2 迭代域

LIB 的约束段进一步说明：

- 该操作使用 `dst.GetValidRow()` / `dst.GetValidCol()` 作为迭代域。
- `dst`、`src0`、`src1` 可以使用不同的 C++ Tile 类型，包括不同的静态或动态 `ValidRow`/`ValidCol` 模板参数；前提是三者元素类型相同。
- A2A3、A5 和 CPU_SIM 都要求三个操作数的运行时有效行列数完全相同，不匹配时触发断言失败（`A2A3`/`A5`/`CPU_SIM` 代号含义见 → 第 14 章 §14.2）。

因此，TADD 的"有效区域"不是随便取一个 Tile 的有效区域，而是**以目的 Tile 的有效区域为迭代域，并要求三个操作数的运行时有效行列一致**。

## 7A.4 C++ 内建接口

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

## 7A.5 三个示例

### 7A.5.1 Auto 示例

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

### 7A.5.2 混合静态/动态有效形状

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

这正是"C++ 类型可以不同，但运行时有效区域必须一致"的具体例子。

### 7A.5.3 Manual 示例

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

## 7A.6 `TASSIGN` 速览与 Auto 下的空操作

第 7A.5.3 节引入了 `TASSIGN`，但它到第 11A 章才完整讲解。这里先给三个必须知道的点，否则你会在 Auto 模式下写出"看起来做了放置、实际什么都没做"的代码：

| 要点 | 内容 | 出处 |
|---|---|---|
| 作用 | 把 Tile 对象绑定到实现定义的片上地址，用于手动放置；不做计算 | [LIB] `TASSIGN_zh.md` |
| 两种形式 | 形式 1 `TASSIGN(obj, addr)`：运行时地址，无编译时边界检查；形式 2 `TASSIGN<Addr>(obj)`：编译时地址，含 `static_assert` 边界检查（SA-0351–SA-0354） | 同上 |
| **Auto 下是空操作** | 定义了 `__PTO_AUTO__` 时，`TASSIGN(tile, addr)` 是**空操作** | 同上"约束"段 |

同样的坑也适用于 `SYNCALL`：auto 构建路径（`__PTO_AUTO__`）下 `SYNCALL` 是 **no-op**（[LIB] `SYNCALL_zh.md`）。

**实践结论**：不要因为代码里"写了 `TASSIGN`/`SYNCALL`"就认为放置或同步一定生效。跨 Auto/Manual 复用同一段代码时，必须确认目标模式。完整讲解见 → 第 11A 章 §11A.2、第 12 章 §12.2.1。

## 7A.7 约束逐条读：三个层次先分清

LIB 的"约束"段按代际组织，这是读 TADD 最重要的部分。但在读之前，必须先把三个层次分清，否则一定会把"某一代能跑"当成"架构保证"。

### 7A.7.1 三个层次

| 层次 | 谁定义 | 回答什么问题 | 查证位置 |
|---|---|---|---|
| **架构接受集合** | [SPEC] ASL / [MIRROR] | 架构上允许哪些类型、形状、布局、编码 | `pto-spec-v0.59.1.0/asl/`、`docs/` |
| **实现检查** | [LIB] 页面的"实现检查"段 | 某一代实现实际检查/支持哪些子集 | `pto-isa-v9.2.2/docs/isa/*_zh.md` |
| **后端画像** | [MANUAL] 第 11 章 | 一个后端整体支持哪些能力子集、一致性等级是多少 | `11-backend-profiles-and-conformance_zh.md` |

三者的关系是**包含关系**：架构接受集合 ⊇ 某一代的实现检查 ⊇ 该后端画像声明的子集。

> **一句话记忆**：只查 LIB → 低估架构能力；只查 MIRROR → 可能在某一代实现上失败。**先用 LIB 确认目标代际支持范围，再用 MIRROR 理解架构完整契约。** 第 7B 章会用 TADD 的类型集合做一次完整演示；第 14 章展开代际对照。

### 7A.7.2 Atlas A2/A3

- `dst`、`src0`、`src1` 的数据类型必须相同，且必须是以下之一：`int32_t`、`int16_t`、`half`、`float`。
- 三个 Tile 的布局都必须是行主序（`TileData::isRowMajor`）。

### 7A.7.3 Ascend 950PR/Ascend 950DT

- 三个操作数的数据类型必须相同，且必须是以下之一：`int32_t`、`uint32_t`、`int64_t`、`uint64_t`、`float`、`int16_t`、`uint16_t`、`half`、`bfloat16_t`、`uint8_t`、`int8_t`。
- 三个 Tile 的布局都必须是行主序。

### 7A.7.4 CPU_SIM

- 三个操作数的数据类型必须相同。
- CPU_SIM 不额外限制为行主序；行主序、列主序及其他受支持的 Tile 布局分别使用对应操作数自身的偏移计算。

> **注意**：CPU_SIM 是仿真器路径，不是硬件代际。它的宽松行为不能反推到任何 NPU 代际上。第 9 章 §9.1.4 会用 `TROWSUM` 展示 CPU_SIM 内部还分 `A5` 与 `A2A3 兼容路径` 两条架构路径。

### 7A.7.5 有效区域

- 使用 `dst.GetValidRow()` / `dst.GetValidCol()` 作为迭代域。
- 三个操作数可以是不同的 C++ Tile 类型，只要元素类型相同。
- A2A3、A5、CPU_SIM 都要求运行时有效行列完全一致；不匹配触发断言（代号含义见 → 第 14 章 §14.2）。

### 7A.7.6 读约束的顺序

建议按以下顺序检查一个 TADD 调用：

1. 三个操作数的元素类型是否相同？
2. 目标代际是否支持这个元素类型？
3. 布局是否满足该代际要求？
4. 三个操作数的运行时有效行列是否一致？
5. 源 Tile 的有效区域内元素是否都已定义？（MIRROR 的合法性要求，见 → 第 7B 章 §7B.3）

第 5 条在 LIB 的约束段没有展开，但 MIRROR 明确把它列为合法性要求；这是"实现约定"和"架构契约"的一处典型分工。

## 7A.8 把前面学的串起来：第一个完整程序（纸面）

前面六章 + 本章前半部分给了你一堆零件：四层数据对象（第 4 章）、Tile 与有效区域（第 3 章）、事件与同步（第 5 章）、`TASSIGN` 与 Auto/Manual（本章）。这里把它们装成**一个最小完整流程**，让你看到它们怎么协作。

> **这不是可运行程序**。它是把本地材料里的片段组合成的教学场景，用来演示"每一步在做什么、该查什么"。其中 `gout` 的构造、事件与 kernel 入口都被省略了。

```cpp
using GT = pto::GlobalTensor<float,
                             pto::Shape<1,1,1,32,32>,
                             pto::Stride<1,1,1,32,1>>;
using TileT = pto::Tile<pto::TileType::Vec, float, 32, 32>;

GT gin(in);            // ① 全局地址 → 全局张量视图
TileT src0, src1;      // ② 本地 Tile（已分配，位置待定）
TLOAD(src0, gin);      // ③ GM → Tile
TLOAD(src1, gin);      // ③ GM → Tile
TileT dst;
TADD(dst, src0, src1); // ④ 逐元素相加
TSTORE(gout, dst);     // ⑤ Tile → GM
```

### 7A.8.1 逐步拆解

| 步 | 做了什么 | 该查什么 | 依据 |
|---:|---|---|---|
| ① | 从 `__gm__ float* in` 构造全局张量视图。`Shape` 的最后两维构成 32×32 逻辑视图，`Stride` 给出行步长 32、列步长 1 | 视图是否携带了 shape/stride；前面维度为 1 时怎么理解 | 第 4 章 §4.2–§4.3 |
| ② | 声明三个本地 Tile。**声明不等于放置**：位置由 Auto 的工具链或 Manual 的 `TASSIGN` 决定 | `TileType::Vec` 属于哪个存储域（UB）；容量与对齐 | 第 3 章；第 11A 章 §11A.2.3 |
| ③ | 两次 `TLOAD` 把 GM 数据搬到片上 | 元素大小是否相等、布局对是否匹配（ND→ND）、运行时有效行列是否大于 0 | 第 4 章 §4.7；第 10 章 §10.2 |
| ④ | `TADD` 以 `dst` 的有效区域为迭代域做逐元素加法 | 三个操作数元素类型是否相同、目标代际是否支持、运行时有效行列是否一致 | 本章 §7A.3、§7A.7 |
| ⑤ | `TSTORE` 把结果写回 GM | 源 Tile 位置是否支持、布局对、元素大小 | 第 4 章 §4.7 |

### 7A.8.2 三条你现在还答不了的追问

这三问是第 7B 章、第 6 章和第 12 章的内容。**先记下来，不要在这里硬猜**：

1. **`dst` 有效区域外的元素是什么值？** → 第 7B 章 §7B.3（默认 `Null`，未定义）。
2. **`TSTORE` 写完之后，另一个 Core 立刻能读到吗？** → 第 6 章（不能；要靠事件/同步建立可见性）。
3. **这段代码在 Auto 与 Manual 下行为一样吗？** → 第 12 章（`TASSIGN` 在 Auto 下是空操作；同步责任归属不同）。

### 7A.8.3 一个必须避免的误读

这段代码里**没有 `set_flag`/`wait_flag`**，也没有 `TASSIGN`。这**不等于**"不需要同步"或"不需要放置"：

- 省略可能是因为它在 Auto 模式下，由工具链推导；
- 也可能只是教学片段省略了上下文。

**判断是否需要同步，要看生产者/消费者依赖，而不是看示例里有没有某个函数调用**（→ 第 5 章 §5.6）。

## 7A.9 常见错误

> **常见错误 1：把 LIB 的 A2/A3 类型列表当成架构的全部类型集合。**
> MIRROR 的架构接受集合更大；LIB 只是某一代实现的检查范围。两者层次不同，不能互相替代（第 7B 章 §7B.4 会给出具体对比）。

> **常见错误 2：三个操作数的 C++ Tile 类型必须完全一样。**
> LIB 明确允许不同 Tile 类型，只要元素类型相同、运行时有效行列一致。

> **常见错误 3：有效区域不匹配只是"结果不对"，不会报错。**
> A2A3、A5、CPU_SIM 都要求运行时有效行列完全一致；不匹配会触发断言失败。

> **常见错误 4：示例没写事件，就说明不需要同步。**
> 示例可能是 Auto 风格；依赖是否存在、是否需要显式同步，要看生产者/消费者边界（→ 第 5 章）。

> **常见错误 5：在 Auto 模式下指望 `TASSIGN` 生效。**
> `__PTO_AUTO__` 下 Tile 的 `TASSIGN` 是空操作（见 §7A.6）。

> **常见错误 6：把 CPU_SIM 的行为当成硬件行为。**
> CPU_SIM 是仿真器路径，布局/类型/数值细节可能与硬件不同。

> **常见错误 7：以为 LIB 页面没写就等于架构没规定。**
> LIB 页面缺 `Diagnostics` / `Implementation-defined behavior` / `Compatibility` 三节（见 §7A.2）；填充语义、编码类、故障条件都要到 [MIRROR]/[SPEC] 找。

## 练习

### 概念题

1. 为什么 TADD 适合作为第一条学习的指令？它覆盖了哪些页面结构？
2. TADD 的迭代域由哪个操作数决定？三个操作数的运行时有效区域必须满足什么关系？
3. "架构接受集合""实现检查""后端画像"三者是什么关系？各去哪里查？
4. LIB 页面缺了手册附录 B 模板中的哪三节？这会带来什么后果？
5. §7A.8 的完整流程里，为什么"没写 `set_flag`/`wait_flag`"不能推出"不需要同步"？

### 代码阅读

阅读 7A.5.1 的 Auto 示例：

1. `TileT` 的元素类型和物理形状是什么？
2. `TADD(dst, src0, src1)` 的迭代域由谁决定？
3. 如果 `src1` 的运行时有效区域是 15×16，而 `dst` 是 16×16，在 A2/A3 上会发生什么？依据哪条材料？

### 代码阅读（Manual 示例）

阅读 7A.5.3 的 Manual 示例：

1. 三次 `TASSIGN` 分别做了什么？它们改变 TADD 的语义了吗？
2. 如果这段代码在定义了 `__PTO_AUTO__` 的环境下编译，三次 `TASSIGN` 会怎样？
3. 形式 1 与形式 2 的 `TASSIGN` 有什么区别？哪一种有编译时检查？

### 纸面实验

一个 FP32 Tile 的物理形状是 8×64，有效区域是 7×60：

1. 有效区域内有多少个元素会被 TADD 计算？
2. 物理 Tile 一共有多少个元素？
3. 有效区域外有多少个元素？
4. 有效区域外的元素一定被写成 0 吗？本章能回答这个问题吗？（提示：见 → 第 7B 章）

### 约束核对

根据 LIB 的 TADD 页面，判断下列组合在对应目标上是否通过实现检查：

1. Atlas A2/A3，`bfloat16_t`，行主序，三个操作数有效区域一致。
2. Ascend 950PR，`bfloat16_t`，行主序，三个操作数有效区域一致。
3. CPU_SIM，`float`，列主序，三个操作数有效区域一致。
4. Atlas A2/A3，`float`，行主序，但 `src1` 有效区域比 `dst` 少一列。

### 规范溯源

打开 `pto-isa-v9.2.2/docs/isa/TADD_zh.md`：

1. 标出哪些内容是"实现检查"、哪些是语义、哪些是示例。
2. 找出该页面**没有**覆盖、但手册附录 B 模板要求覆盖的章节。
3. 打开手册 `appendix-b-instruction-contract-template_zh.md`，把模板的 10 个必需章节与 TADD 实际页面的章节列成对照表。

## 本章小结

- 读一条 LIB 指令页的顺序：简介—数学语义—C++ 接口—约束—示例。
- TADD 以 `dst` 的有效区域为迭代域，要求三个操作数运行时有效行列一致。
- 三个层次必须分清：架构接受集合（[SPEC]/[MIRROR]）⊇ 实现检查（[LIB] 分代际）⊇ 后端画像（[MANUAL] 11）。
- LIB 页面缺 `Diagnostics` / `Implementation-defined behavior` / `Compatibility`；"没写"不等于"没规定"。
- `TASSIGN` 在 Auto 模式下是空操作；`SYNCALL` 在 auto 构建路径下是 no-op。
- CPU_SIM 是仿真器路径，不能反推硬件代际。

## 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 内建接口 | Intrinsic | 实现库提供的、可在 C++ 中直接调用的指令接口 | 第 7A 章 |
| 迭代域 | Iteration Domain | 指令逐元素计算所覆盖的索引范围，TADD 取 `dst` 的有效行列 | 第 7A 章 |
| 架构接受集合 | Architecture-Accepted Set | [SPEC]/[MIRROR] 规定的完整类型/形状/布局集合 | 第 7A 章 |
| 实现检查 | Implementation Check | [LIB] 页面按代际列出的实际检查范围 | 第 7A 章 |
| 后端画像 | Backend Profile | [MANUAL] 11 描述的后端能力子集与一致性等级 | 第 7A 章 |
| 资源绑定 | Resource Binding | 把 Tile 绑定到实现定义的片上地址（`TASSIGN`） | 第 7A 章 |

## 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| TADD 简介、数学语义、C++ 接口、约束、示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md` |
| TADD 使用 `dst.GetValidRow()/GetValidCol()` | [LIB] | 同上"有效区域"段 |
| A2/A3、950、CPU_SIM 实现检查 | [LIB] | 同上"约束"段 |
| 指令文档模板的必需章节 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/appendix-b-instruction-contract-template_zh.md` §B.2 |
| 后端画像与一致性等级 | [MANUAL] | `11-backend-profiles-and-conformance_zh.md` |
| `TASSIGN` 两种形式与 Auto 空操作 | [LIB] | `pto-isa-v9.2.2/docs/isa/TASSIGN_zh.md` |
| `SYNCALL` auto 路径 no-op | [LIB] | `pto-isa-v9.2.2/docs/isa/SYNCALL_zh.md` |
| 物理形状/有效形状/步长通用约定 | [LIB] | `pto-isa-v9.2.2/docs/isa/conventions_zh.md` |
| 架构接受集合与实现检查的层次关系 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`（详见第 7B 章） |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
