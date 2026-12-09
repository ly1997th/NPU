# 第 13 章 C++ 与 IR 两个接口面：同一条指令的两种写法

## 学习目标

读完本章，你应该能够：

1. 说明 C++ 接口与 IR 接口的定位差异。
2. 把一条 C++ 指令名映射到对应的 `pto.*` 操作名。
3. 读懂同一指令的 C++ 与 IR 两种写法。
4. 说明 C++ 类型与 IR 类型之间的对应关系。
5. 说明 C++ 的 `RecordEvent`/`WaitEvents` 与 IR 的 DPS 结果传递差异。
6. 避免把两种接口的差异误当成架构语义差异。

## 先修知识

- 第 7A 章的 TADD 与 LIB 页面。
- 第 10 章的 TMATMUL。
- 第 11A/11B 章的通信指令。
- 基本的 MLIR 语法（`%value`、类型、属性）即可。

## 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | 接口面定位差异、命名映射、类型系统对照、参数/属性/可选操作数、DPS 与事件 |
| 与前章的关系 | 第 2 章 §2.4.1 给了 IR 片段最小读法；本章把两个接口面完整对照 |
| 与后章的关系 | 第 15 章讲"怎么实际读一个 IR 页面"；第 16 章讲规范溯源 |

**本章的核心结论**：两个接口面描述同一套架构语义，差异只在接口形态与承载方式。**不要把接口差异误当成语义差异。**

## 概念图与类比

同一条指令可以用两种“记谱法”写出来：

- **C++ 接口**像乐谱的“演奏版”：面向写 kernel 的开发者，用模板函数、出参和事件表达。
- **IR 接口**像乐谱的“分析版”：面向编译器/IR 工程师，用 `pto.*` 操作、`!pto.tile_buf<...>` 类型和 DPS（目标传递风格）表达。

两种记谱法描述的是同一段音乐。差异在记谱方式，不在旋律本身。

![C++ 与 IR：同一指令的两个接口面](../figures/13-cpp-ir.svg)

*图 13-1：C++ 接口与 IR 操作的对应关系。示意图，非规范。*

## 13.1 定位差异

COMMUNITY 的《C++接口与IR接口区别介绍》给出了一张对照表：

| | PTO虚拟指令集（C++） | PTO虚拟指令集（IR） |
|---|---|---|
| 接口形态 | C++ 模板函数，统一入口头文件 `<pto/pto-inst.hpp>` | `pto.*` 操作的文本装配形式 |
| 面向读者 | 编写 kernel/算子的开发者 | 编写或阅读编译器前端、查看指令汇编形态的工程师 |
| 结果传递 | 出参引用 `dst`，返回 `RecordEvent` | 目标传递风格（DPS），结果写入 `outs()` |
| 操作数类型 | C++ 类型（`Tile<>`、`GlobalTensor<>`、标量值） | IR 类型（`!pto.tile_buf<...>`、`!pto.partition_tensor_view<...>`、`!pto.ptr<T>`） |
| 变体表达 | 重载、模板参数、运行时枚举参数 | 点号后缀操作名、属性 `{...}`、可选操作数 |
| 文档粒度 | 一条指令一页 | 一组操作一页，页内按 `pto.xxx` 分段 |

页面明确：两章描述同一套架构语义；对有效区域内每个 `(i, j)` 的行为定义完全一致，差异只在接口形态与承载方式。指令的 IR（汇编）形态统一以 IR 章为准。

## 13.2 同一条指令的两种写法

以逐元素乘法 TMUL 为例。

C++ 接口（Auto 模式，逐字引自 COMMUNITY）：

```cpp
#include <pto/pto-inst.hpp>

using namespace pto;

void example() {
    using TileT = Tile<TileType::Vec, float, 16, 16>;
    TileT src0, src1, dst;
    TMUL(dst, src0, src1);
}
```

IR 操作（逐字引自 COMMUNITY）：

```mlir
pto.tmul ins(%a, %b : !pto.tile_buf<loc=vec, dtype=f32, rows=16, cols=16,
                  v_row=16, v_col=16, blayout=row_major, slayout=none_box,
                  fractal=512, pad=0>,
                  !pto.tile_buf<loc=vec, dtype=f32, rows=16, cols=16,
                  v_row=16, v_col=16, blayout=row_major, slayout=none_box,
                  fractal=512, pad=0>)
         outs(%c : !pto.tile_buf<loc=vec, dtype=f32, rows=16, cols=16,
                  v_row=16, v_col=16, blayout=row_major, slayout=none_box,
                  fractal=512, pad=0>)
```

两侧语义相同：对有效区域内每个 `(i, j)`，`dst[i,j] = src0[i,j] * src1[i,j]`。IR 用 `ins(...)` 列出输入、`outs(...)` 写出结果；C++ 用出参 `dst` 和返回值表达同样的关系。

## 13.3 命名映射规则

### 13.3.1 基本规则

C++ 为 PascalCase，IR 为小写并带 `pto.` 前缀：

```text
TMUL  <->  pto.tmul
TLOAD <->  pto.tload
```

在另一章查找同一条指令时，直接变换大小写并加/去前缀即可。

### 13.3.2 变体后缀

C++ 用下划线后缀，IR 用点号后缀：

| C++ | IR |
|---|---|
| `TMATMUL` | `pto.tmatmul` |
| `TMATMUL_ACC` | `pto.tmatmul.acc` |
| `TMATMUL_BIAS` | `pto.tmatmul.bias` |
| `TMATMUL_MX` | `pto.tmatmul.mx` |

### 13.3.3 方向特化

C++ 用一个多态接口配合方向模板参数，IR 将方向烘焙进操作名：

| C++ | IR |
|---|---|
| `TPUSH` | `pto.tpush_to_aiv` / `pto.tpush_to_aic` |
| `TPOP` | `pto.tpop_from_aiv` / `pto.tpop_from_aic` |
| `TALLOC` | `pto.talloc_to_aiv` / `pto.talloc_to_aic` |
| `TFREE` | `pto.tfree_from_aiv` / `pto.tfree_from_aic` |

这解释了一个常见困惑：C++ 里看到的是一个 `TPUSH`，IR 里却看到两个方向名。它们不是两条不同指令，而是同一条指令的方向特化。

## 13.4 类型系统对照

### 13.4.1 Tile 类型

| C++ `Tile<>` 模板参数 | IR `!pto.tile_buf<>` 参数 | 含义 |
|---|---|---|
| `TileType::Vec` / `Acc` / `Mat` … | `loc=vec` / `acc` / `mat` / `left` / `right` / `scaling` / `ctrl` | 位置空间 |
| `float` / `half` / `bfloat16_t` / `int32_t` … | `f32` / `f16` / `bf16` / `i32` … | 元素类型 |
| `Rows` / `Cols` | `rows` / `cols` | 物理形状 |
| `ValidRow` / `ValidCol` | `v_row` / `v_col` | 有效区域 |
| `BLayout::RowMajor` / `ColMajor` | `blayout=row_major` / `col_major` | 块布局 |
| `SLayout::NoneBox` / `RowMajor` … | `slayout=none_box` / `row_major` … | 存储布局 |
| `SFractalSize` | `fractal=512` / `1024` | 分形粒度 |
| `PadVal` | `pad` | 填充值 |

IR 侧元素类型还有 `f8E4M3`、`f8E5M2`、`!pto.hif8`、`!pto.f4E1M2x2`、`!pto.f4E2M1x2` 等低精度形式。

### 13.4.2 全局内存与指针

| C++ | IR |
|---|---|
| `GlobalTensor<>` | `!pto.partition_tensor_view<MxNxdtype>` |
| 由 C++ 对象封装的地址能力 | `!pto.ptr<T, space>`、memref |

### 13.4.3 动态有效形状

- C++：模板参数传 `-1`，运行期通过构造参数指定。
- IR：类型中写 `v_row=?` / `v_col=?`，由 `pto.alloc_tile` 的 `valid_row` / `valid_col` 操作数在创建处提供：

```mlir
%t1 = pto.alloc_tile valid_row = %c16 valid_col = %c256
    : !pto.tile_buf<loc=acc, dtype=f32, rows=16, cols=256,
                    v_row=?, v_col=?, blayout=col_major, ...>
```

## 13.5 参数、属性与可选操作数

C++ 的编译期模板参数与运行时枚举参数，在 IR 侧统一为操作属性：

| C++ | IR |
|---|---|
| `TMATMUL_MX<AccPhase::Final>(...)` | `pto.tmatmul.mx ... {accPhase = #pto<acc_phase final>}` |
| `TCVT(dst, src, RoundMode, SaturationMode)` | `pto.tcvt ... {rmode = #pto<round_mode RINT>, satmode = ...}` |

C++ 的重载族在 IR 侧常用可选操作数表达：

| C++ 重载 | IR |
|---|---|
| `TCVT(dst, src, tmp, mode, ...)` | `pto.tcvt ins(<src>[, <tmp>] ...)`，`tmp` 可选 |

## 13.6 结果传递与同步

- C++ 的计算/搬运接口通常返回 `RecordEvent`，结果写入出参 `dst`；通过 `WaitEvents&&...` 可变尾参建立与先前操作的依赖关系。TASSIGN/SYNCALL 等控制类接口返回 `void`，属于例外。
- IR 计算与搬运类操作均为 DPS，无 SSA 返回值；产生句柄或做查询的操作返回 SSA 值（如 `pto.alloc_tile`、`pto.load`、`pto.tpop_from_*`、`pto.get_block_idx`）。
- IR 侧缓冲区生命周期相关的同步令牌由 `pto.get_buf` / `pto.rls_buf` 管理（见“指针与视图操作”）。

这三条解释了为什么两种接口的“同步表达”看起来不同：C++ 用返回值 + 事件参数，IR 用 DPS + 显式 SSA 句柄/令牌。架构上的顺序要求仍然一致。

## 13.7 常见错误

> **常见错误 1：认为 C++ 函数与 IR 操作永远一一对应。**
> 变体后缀和方向特化会改变名字；例如 `TPUSH` 在 IR 中分成 `pto.tpush_to_aiv` / `pto.tpush_to_aic`。

> **常见错误 2：把 C++ 的 `RecordEvent` 当成 IR 的 SSA 返回值。**
> C++ 返回事件并写出参；IR 计算/搬运类是 DPS，结果在 `outs()` 中，不产生 SSA 返回值。

> **常见错误 3：忽略 IR 的显式执行域标记。**
> C++ 由编译器根据操作推断执行域；IR 需要 `pto.section.cube` / `pto.section.vector` 或 `kernel_kind` 显式标记。

> **常见错误 4：把两种类型系统混用。**
> C++ 的 `Tile<>`/`GlobalTensor<>` 与 IR 的 `!pto.tile_buf`/`!pto.partition_tensor_view` 有对应关系，但不是同一个类型对象。

> **常见错误 5：把接口差异当成语义差异。**
> 两种接口在有效区域内的行为定义完全一致；差异只在承载方式。

## 练习

### 概念题

1. C++ 与 IR 的定位差异是什么？各自面向谁？
2. 为什么 IR 使用 DPS，而 C++ 使用出参 + `RecordEvent`？
3. `TPUSH` 在 IR 中为什么有两个方向名？

### 代码阅读

阅读 13.2 的 TMUL 示例：

1. C++ 例子中三个 Tile 的类型是什么？
2. IR 例子中 `ins(...)` 有几个输入？`outs(...)` 的结果类型是什么？
3. 两侧的数学语义是否相同？依据是什么？

### 纸面实验

1. 把 `TMATMUL_ACC` 映射到 IR 操作名。
2. 把 `pto.tmatmul.mx` 映射回 C++ 名称。
3. 把 `TLOAD` 映射到 IR 操作名。
4. 把 `pto.tpop_from_aic` 映射回 C++ 接口名（提示：方向特化）。

### 约束核对

根据 COMMUNITY 接口页判断：

1. C++ 的 `TileType::Vec` 对应 IR 的哪个 `loc` 值？
2. C++ 的 `ValidRow`/`ValidCol` 对应 IR 的哪些参数？
3. C++ 的动态有效形状 `-1` 在 IR 中如何表达？
4. `TCVT` 的可选 `tmp` 在 IR 中如何表达？

### 规范溯源

打开 `cann-920-pto-isa/docs/menu/interface_comparison_zh.md`，找到：

1. 定位差异表；
2. TMUL 的两种写法；
3. 命名映射规则；
4. 结果传递与同步的差异。

再打开 `cann-920-pto-isa/docs/PTO-ISA-Header-and-Library-Description_zh.md`，找到 C++ 接口的总体说明。

## 本章小结

- C++ 与 IR 是同一套架构语义的两个接口面；差异在接口形态与承载方式。
- C++ 用模板函数、出参 `dst`、`RecordEvent`、`WaitEvents`；IR 用 `pto.*`、`!pto.tile_buf`、DPS `outs()`。
- 命名映射：PascalCase ↔ `pto.` 小写；`_ACC` ↔ `.acc`；方向特化会拆成多个 IR 名。
- 类型映射：Tile 参数 ↔ tile_buf 参数；GlobalTensor ↔ partition_tensor_view；动态有效形状用 `v_row=?`/`v_col=?` + alloc_tile 操作数。
- 不要把接口差异误当成架构语义差异。

## 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 接口面 | Interface Surface | C++ 或 IR 呈现同一套指令语义的方式 | 第 13 章 |
| 目标传递风格 | Destination-Passing Style (DPS) | 结果写入 `outs()`、不产生 SSA 返回值的 IR 风格 | 第 13 章 |
| 方向特化 | Direction Specialization | 把方向烘焙进 IR 操作名的做法 | 第 13 章 |
| 执行域标记 | Execution Domain Marker | IR 中显式标记 cube/vector 的机制 | 第 13 章 |

## 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| C++/IR 定位差异、TMUL 两种写法、命名映射、类型对照、结果传递 | [COMMUNITY] | `cann-920-pto-isa/docs/menu/interface_comparison_zh.md` |
| C++ 头文件与库文件总体说明 | [COMMUNITY] | `cann-920-pto-isa/docs/PTO-ISA-Header-and-Library-Description_zh.md` |
| C++ 接口的 `RecordEvent`/`WaitEvents` 形态 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md`、`TLOAD_zh.md` 等 |
| IR `pto.*` 操作与 `!pto.tile_buf` 类型 | [COMMUNITY] | `cann-920-pto-isa/docs/ir/resource_binding_ops.md`、`elementwise_binary_ops.md` 等 |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
