# 第 4 章 Tile 与 GlobalTensor：数据从哪里来，到哪里去

## 学习目标

读完本章，你应该能够：

1. 说出 PTO 上层数据对象的四个层次。
2. 解释为什么要把“全局张量视图”和“本地 Tile”分开。
3. 说明 Tile 数据模型与 GlobalTensor 数据模型各自包含什么。
4. 用 `TLOAD`/`TSTORE` 的数学语义描述一次 GM↔Tile 搬运。
5. 判断一次搬运中哪些形状/布局/域兼容性是必须检查的。

## 先修知识

- 第 1 章的 Tile 与有效区域。
- 第 2 章的机器模型与存储域。
- 第 3 章的物理形状、有效形状、步长。

## 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | 四层数据对象、view 模型 vs tile 模型、Tile 数据模型、GlobalTensor 数据模型、GM↔Tile 搬运契约 |
| 与前章的关系 | 第 3 章讲 Tile 自身；本章讲 Tile 与全局内存的关系 |
| 与后章的关系 | 第 7A 章 §7A.8 用本章的四层模型拼出第一个完整程序；第 10 章展开搬运/矩阵/复杂运算 |

**本章的 C++ 与 IR 示例是全书第一次出现完整的 `GlobalTensor` + `TLOAD` + `TSTORE` 组合**，值得逐行读懂。

## 概念图与类比

把 GM 想成一个仓库，Tile 想成工作台上的托盘：

- **全局地址入口**是仓库大门的门牌号，只告诉你“从哪里开始”，不告诉你仓库里货物怎么摆。
- **全局张量视图**是一张仓库地图：说明这块区域按什么形状、什么步长理解。
- **张量局部分区**是地图上圈出的“这次要取的那一块”。
- **本地 Tile** 是已经把货物搬到工作台上的托盘，可以直接参与计算。

![四层数据对象与 GM↔Tile 搬运](../figures/04-data-flow.svg)

*图 4-1：全局地址、张量视图、分区、本地 Tile，以及 TLOAD/TSTORE 的搬运路径。示意图，非规范。*

这四层描述的是同一份数据在不同阶段的表达方式，不是四份不同的数据。

## 4.1 为什么区分 view 与 tile

COMMUNITY 的《Tile 与 Tensor View》给出了理由。如果不区分 view 和 tile，上层模型就会不清楚：

- 数据现在还在 GM，还是已经进入片上；
- 当前操作是在“选一块数据”，还是在“真正搬数据”；
- 当前对象描述的是逻辑张量区域，还是本地计算缓冲；
- 后续操作应该接全局视图，还是接本地 tile。

PTO 用两套对象模型把这些阶段稳定保留下来：

- **view 模型**：关注“全局数据如何被理解和切分”；
- **tile 模型**：关注“片上数据如何被放置和使用”。

对写 kernel 的用户来说，这个区分通常比类型细节更重要。

## 4.2 四层数据对象

COMMUNITY 把上层编程模型中的数据对象分为四层：

| 层次 | C++ 表示 | IR 表示 | 它回答什么 |
|---|---|---|---|
| ① 全局地址入口 | `__gm__` 指针（如 `__gm__ float* in`） | `!pto.ptr<T>` | 数据从哪里开始 |
| ② 全局张量视图 | `pto::GlobalTensor<Element, Shape, Stride, Layout>` | `!pto.tensor_view<...>` | 这块全局内存按什么张量形状/步长理解 |
| ③ 张量局部分区 | 带偏移和子形状的 `GlobalTensor` | `!pto.partition_tensor_view<...>` | 这次要处理哪一块 |
| ④ 本地 Tile | `pto::Tile<...>` | `!pto.tile_buf<...>` | 已经进入片上、可直接计算的数据块 |

### 4.2.1 全局地址入口

`__gm__` 指针只表达“某类元素的全局地址”，不携带 shape、stride、切片或 tile 布局。它更像 kernel 的原始输入/输出句柄。单独一个指针还不足以表达“这是一块怎样的张量”。

### 4.2.2 全局张量视图

`GlobalTensor`（IR 中为 `tensor_view`）描述：

- 全局张量的逻辑 shape；
- 与 shape 对应的 stride / layout 解释方式。

从用户角度看，这一步是在说：“这块全局内存要按什么张量形状来理解，每一维应该怎样寻址。”它仍然是全局对象，还不是本地计算对象。

### 4.2.3 张量局部分区

`partition_tensor_view`（C++ 侧通过带偏移的 `GlobalTensor` 构造）进一步把全局张量视图收缩到逻辑分区。它表达：

- 某个局部子区域；
- 这个子区域的 shape；
- 它与上游全局张量之间的逻辑关系。

它回答的是“这次要处理哪一块”。常见场景包括：当前 block 只处理整张量中的一块、当前循环轮次只处理某个子块、当前一次 `TLOAD`/`TSTORE` 只对应其中一个局部区域。

### 4.2.4 本地 Tile

`tile_buf`（C++ 中为 `Tile<...>`）是本地 tile 对象，显式带有：

- 地址空间；
- 元素类型；
- 物理尺寸；
- 有效尺寸；
- 布局 / pad / fractal 等配置。

它已经不是“全局张量的一种看法”，而是“已经进入片上、已经放到某个具体本地位置、可以直接参与搬运/逐元素/矩阵/归约计算”的工作对象。

> **写法差异提示**：COMMUNITY 页面在抽象层使用 `TileType::Loc` 描述本地 tile；LIB 的具体示例使用 `TileType::Vec` 等枚举。两者属于不同接口层的写法，本书不把它们当作同一枚举的别名；具体枚举以对应材料为准。

## 4.3 典型使用路径

COMMUNITY 给出的典型路径是：

| 步骤 | C++ | IR |
|---|---|---|
| ① 全局地址 | `__gm__` 指针（内核参数） | `ptr` |
| ② 构造全局视图 | 构造 `GlobalTensor<...>` | `make_tensor_view` |
| ③ 切出分区 | 构造带偏移的 `GlobalTensor<...>` | `partition_view` |
| ④ 搬到片上 | `TLOAD` | `tload` / `tprefetch` |
| ⑤ 本地计算 | 在 `Tile<...>` 上 | 在 `tile_buf` 上 |
| ⑥ 写回 | `TSTORE` | `tstore` |

对应的 C++ 示例（来源：COMMUNITY《Tile 与 Tensor View》）：

```cpp
using GT = pto::GlobalTensor<float,
                             pto::Shape<1,1,1,32,32>,
                             pto::Stride<1,1,1,32,1>>;
using TileT = pto::Tile<pto::TileType::Vec, float, 32, 32>;

GT gin(in);        // ①→② 从 __gm__ 指针构造全局视图
TileT t;           // ④ 本地 tile 对象
TLOAD(t, gin);     // ②→④ 从全局搬到片上
// ... 在 t 上做本地计算 ...
TSTORE(gout, t);   // ④→② 写回
```

这段示例中，`in` 是输入全局指针；`gout` 是另一个全局张量视图，原片段省略了它的构造。`Shape<1,1,1,32,32>` 的最后两维构成 32×32 的逻辑视图，`Stride<1,1,1,32,1>` 表示行步长 32、列步长 1；前面维度为 1，在这个教学片段中不展开。

对应的 IR 示例（来源同上）：

```mlir
%tv = pto.make_tensor_view %arg0,
  shape = [%c32, %c32],
  strides = [%c32, %c1]
  : !pto.tensor_view<?x?xf32>

%pv = pto.partition_view %tv,
  offsets = [%c0, %c0],
  sizes = [%c32, %c32]
  : !pto.tensor_view<?x?xf32> -> !pto.partition_tensor_view<32x32xf32>
```

这条路径可以直观理解为：

1. 先说明“整块全局内存是什么张量”；
2. 再说明“这次取其中哪一块”；
3. 再把这一块搬到片上作为 tile 使用。

## 4.4 Tile 数据模型

MANUAL 第 4 章 §4.2 指出，Tile 是计算类指令的主要架构数据对象。Tile 契约包含：

- 元素类型与形状类别；
- 有效区域元数据（`Rv`、`Cv`）；
- 在指令合法性中要求的位置-意图角色；
- 后端合法性需要的布局/对齐属性。

这和上一章的内容衔接：Tile 不是只有“数据”，它还有元数据和角色。

## 4.5 GlobalTensor 数据模型

MANUAL 第 4 章 §4.3 指出，GlobalTensor（或等价内存视图）表示可寻址的全局内存数据。其架构可见契约包括：

- 与相关 Tile 操作兼容的元素类型；
- 内存指令要求的地址与步长解释；
- 在顺序约束下的可见性行为。

注意最后一条：GlobalTensor 不只是“地址 + 形状”，它还涉及可见性。跨代理读写 GM 时，什么时候能看到对方写入，是内存顺序章节的问题。

## 4.6 GM↔Tile 搬运契约

MANUAL 第 4 章 §4.4 明确：`TLOAD` 与 `TSTORE` 指令族是 GM 与 Tile 的主要桥接。一致性实现必须保持：

- 定义有效域内的元素映射语义；
- 在事件/event synchronization 与内存模型约束下的顺序保证；
- 量化/缩放与模式属性的已记录行为。

### 4.6.1 TLOAD 与 TSTORE 的数学语义

LIB 的 TLOAD 页面给出的概念语义是（二维视图，带基础偏移 `r_0`、`c_0`）：

```text
dst[i, j] = src[r_0 + i, c_0 + j]
```

TSTORE 页面给出的概念语义是：

```text
dst[r_0 + i, c_0 + j] = src[i, j]
```

这两条式子说明：

- 搬运不是“整块 memcpy”的模糊描述，而是有明确的元素映射；
- 偏移和步长决定源/目的地址；
- Tile 的有效区域决定参与搬运的元素范围（具体以各指令约束为准）。

## 4.7 TLOAD/TSTORE 的 C++ 形态

LIB 的 TLOAD 页面给出的主接口是：

```cpp
template <typename TileData, typename GlobalData, typename... WaitEvents>
PTO_INST RecordEvent TLOAD(TileData &dst, GlobalData &src, WaitEvents &... events);
```

此外还有带 `TLoadL2Hint` 的首模板参数重载。TSTORE 的主接口是：

```cpp
template <typename TileData, typename GlobalData, AtomicType atomicType = AtomicType::AtomicNone,
          typename... WaitEvents>
PTO_INST RecordEvent TSTORE(GlobalData& dst, TileData& src, WaitEvents&... events);
```

TSTORE 还有带量化标量、带 `FpTileData`、`TSTORE_FP` 等重载。这里不需要背下所有重载，先记住三点：

1. 两个接口都带 `WaitEvents...`，说明它们可以参与事件顺序；
2. 两个接口都要求 Tile 与 GlobalTensor 的类型/布局/元素大小兼容；
3. 具体支持哪些位置、布局、数据类型，取决于实现检查和硬件代际。

### 4.7.1 约束示例（不要当成完整清单）

TLOAD 的 A2/A3 实现检查包括：

- `TileData::DType` 必须是若干整型/浮点类型之一；
- 目标 tile 位置必须是 `TileType::Vec` 或 `TileType::Mat`；
- `sizeof(TileData::DType) == sizeof(GlobalData::DType)`；
- 运行时所有源 shape 值和 `dst.GetValidRow()/GetValidCol()` 必须大于 0；
- Vec Tile 只支持匹配的布局（ND→ND、DN→DN、NZ→NZ），Mat Tile 还支持部分跨布局转换。

TSTORE 的 A2/A3 实现检查包括：

- 源 tile 位置必须是 `TileType::Vec`、`TileType::Mat` 或 `TileType::Acc`；
- 运行时目标 shape 和源有效行列必须大于 0；
- Vec/Mat 源的类型必须是若干整型/浮点类型之一，且 Tile 与 GlobalTensor 的元素大小相同；
- 布局必须匹配 ND/DN/NZ，或满足特殊的单行/单列情况。

这些约束非常长，本书不会在正文里全部展开。学习方法是：**先掌握四层模型和元素映射，再在具体指令页逐条核对约束。**

## 4.8 形状与域兼容性

MANUAL 第 4 章 §4.5 规定，对于搬运和布局变换操作：

- 源域与目标域必须满足指令定义的兼容约束；
- 域外行为必须要么显式定义（如 pad/fill），要么声明为未指定；
- 后端合法性检查必须对不支持的 shape/layout 组合给出确定性拒绝。

这三条是排查搬运错误的顺序：

1. 源域和目标域的 shape/有效区域是否兼容？
2. 域外元素应该被填充还是保持未指定？
3. 这个后端是否支持这种 shape/layout 组合？

## 4.9 布局变换类操作

MANUAL 第 4 章 §4.6 指出，extract/insert/reshape/transpose 等操作是对 Tile 域的架构级变换。这类操作必须定义：

- 索引空间映射；
- 有效域映射；
- 部分覆盖域行为；
- 存在硬件差异时的实现定义约束。

对初学者来说，最容易忽略的是“有效域映射”：布局变换不仅改变元素的排列，还可能改变哪些元素仍然有效。读这类指令时，要同时看索引映射和有效区域。

## 4.10 常见误解

> **常见误解 1：`__gm__` 指针就是张量。**
> 指针只表达全局地址，不携带 shape、stride、切片或布局。必须先构造 `GlobalTensor`/`tensor_view`，才能表达“这是一块怎样的张量”。

> **常见误解 2：GlobalTensor 和 Tile 可以互换。**
> 它们属于不同层次：view 描述“全局数据如何被理解和切分”，tile 描述“片上数据如何被放置和使用”。合法操作也不同。

> **常见误解 3：TLOAD 会把整个 GlobalTensor 都搬进来。**
> TLOAD 的语义是 `dst[i,j] = src[r0+i, c0+j]`，参与范围由 Tile 的有效区域和指令约束决定，不是无条件整块复制。

> **常见误解 4：任何布局都能加载到任何 Tile。**
> TLOAD/TSTORE 对布局对有明确要求（例如 ND→ND、DN→DN、NZ→NZ，以及部分 Mat 路径的跨布局转换）。不支持的组合会被后端拒绝。

> **常见误解 5：TSTORE 写完，其他代理立刻就能看到。**
> GM 可见性受内存顺序与同步约束。写完之后的可见性需要事件/同步边界，不能假设自动全局可见。

## 练习

### 概念题

1. 四层数据对象分别是什么？为什么不能只用 `__gm__` 指针？
2. view 模型和 tile 模型各自关注什么？
3. 为什么 TLOAD/TSTORE 的数学语义要写出基础偏移 `r_0`、`c_0`？

### 代码阅读

阅读 4.3 节的 C++ 示例，回答：

1. `GT` 和 `TileT` 分别是什么类型？
2. `TLOAD(t, gin)` 的源和目标分别属于哪一层？
3. 示例中 `gout` 的声明被省略了；它应该是什么类型的对象？
4. 如果 `t` 的有效区域小于 32×32，TLOAD 会搬多少元素？以哪条材料为准？

### 纸面实验

1. 一个 TLOAD 的源视图基础偏移是 `r_0=4, c_0=8`，Tile 有效区域是 2×3。写出 `dst(1,2)` 对应的源坐标。
2. 一个 TSTORE 的源 Tile 有效区域是 3×4，目标视图基础偏移是 `r_0=0, c_0=2`。写出 `src(2,3)` 写到的目标坐标。
3. 如果源 Tile 的有效区域是 3×4，但目标视图的可用区域只有 2×4，这次 TSTORE 是否可能合法？应该先查哪一层材料？

### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/04-tiles-and-globaltensor_zh.md`，找到：

1. GM↔Tile 搬运契约的三条要求；
2. 形状与域兼容性的三条规则；
3. 布局变换类操作必须定义的四项内容。

再打开 `pto-isa-v9.2.2/docs/isa/TLOAD_zh.md`，找到 TLOAD 的数学语义和 C++ 接口，比较“架构级桥接”与“实现库接口”的表述差异。

## 本章小结

- 数据对象分为全局地址、全局张量视图、张量分区、本地 Tile 四层。
- view 负责“怎么理解/切分全局数据”，tile 负责“片上怎么放/怎么用”。
- Tile 契约包含元素类型、形状、有效区域、位置-意图、布局/对齐。
- TLOAD/TSTORE 是 GM↔Tile 的主要桥接，元素映射由基础偏移、步长和有效区域决定。
- 搬运合法性要同时检查 shape/域兼容、布局组合和硬件代际约束。

## 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 全局地址入口 | Global Address Entry | 只表达全局地址、不携带 shape/stride 的入口 | 第 4 章 |
| 全局张量视图 | Global Tensor View | 按 shape/stride 解释全局内存的对象 | 第 4 章 |
| 张量分区 | Tensor Partition | 从全局视图中切出的局部子区域 | 第 4 章 |
| 本地 Tile 对象 | Local Tile | 已进入片上、可直接参与计算的 Tile | 第 4 章 |
| 搬运契约 | Movement Contract | GM↔Tile 的元素映射、顺序与属性行为 | 第 4 章 |

## 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| 四层数据对象与典型路径 | [COMMUNITY] | `cann-920-pto-isa/docs/programming_model/tile_and_tensor_view.md` |
| view 与 tile 的区分理由 | [COMMUNITY] | 同上 |
| Tile 数据模型 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/04-tiles-and-globaltensor_zh.md` §4.2 |
| GlobalTensor 数据模型 | [MANUAL] | 同上 §4.3 |
| GM↔Tile 搬运契约 | [MANUAL] | 同上 §4.4 |
| 形状/域兼容与布局变换 | [MANUAL] | 同上 §4.5–§4.6 |
| TLOAD/TSTORE 数学语义与 C++ 接口 | [LIB] | `pto-isa-v9.2.2/docs/isa/TLOAD_zh.md`、`TSTORE_zh.md` |
| TLOAD/TSTORE 实现检查示例 | [LIB] | 同上“约束”段 |
| 物理形状/有效形状/步长 | [LIB] | `pto-isa-v9.2.2/docs/isa/conventions_zh.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
