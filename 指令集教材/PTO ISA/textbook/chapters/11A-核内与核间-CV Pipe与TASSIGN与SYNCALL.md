# 第 11A 章 核内与核间：CV Pipe、TASSIGN、SYNCALL

## 学习目标

读完本章，你应该能够：

1. 区分核内、核间、NPU 间三个层次的通信/同步，并说出各自适合的原语。
2. 说明 CV Pipe 的 push/pop/free 流程与五条约束。
3. 说明 `TASSIGN` 的两种形式、四个静态检查，以及自动模式下的空操作行为。
4. 说明 `SYNCALL` 的参与者集合、实现路径和"只保证 barrier 到达"的边界。
5. 判断什么时候不需要 CV Pipe、什么时候不能用 `SYNCALL` 替代数据可见性同步。

## 先修知识

- 第 2 章的 Host/Device/Core 与执行域。
- 第 5 章的事件同步与冒险类别。
- 第 7A 章 §7A.6 的 `TASSIGN` 速览。

## 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60–90 分钟 |
| 难度 | ★★☆ |
| 关键概念 | 通信三层次、CV Pipe、`TASSIGN`、`SYNCALL`、barrier 与可见性的区别 |
| 与前章的关系 | 第 5 章讲了"顺序从哪来"；本章讲"跨执行单元的顺序与数据交换用什么原语" |
| 与后章的关系 | 第 11B 章讲 NPU 间通信（选读）；第 12 章把 Auto/Manual 与空操作陷阱系统化 |

**本章只讲"同一个 NPU 内部"的两类问题**：核内（Cube↔Vector）与核间（Core↔Core）。跨 NPU 的事在第 11B 章。

## 概念图与类比

把通信分成三个距离：

- **核内**：同一个 Core 里的 Cube 与 Vector 交换数据，用 CV Pipe。
- **核间**：同一个 NPU 上的多个 Core 汇合，用 `SYNCALL`。
- **NPU 间**：跨设备读写/广播/归约，用 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`，异步版本再加 `AsyncSession`（→ 第 11B 章）。

距离越远，越要问：这是"搬数据"还是"建立顺序"？是同步还是异步？是点对点还是集合通信？

![核间通信与核内 CV Pipe](../figures/11-communication.svg)

*图 11A-1：核内 CV Pipe、核间屏障、NPU 间读写/集合通信。示意图，非规范。*

## 11A.1 核内：CV Pipe

### 11A.1.1 它解决什么问题

CV Pipe 描述 Cube（AIC）与 Vector（AIV）之间的**核内数据通道**。它不是所有 PTO 程序的必需品，但在 Cube 与 Vector 需要结构化交换数据时非常有用。

CV Pipe 关注的问题：

- 哪一侧是生产者，哪一侧是消费者；
- 数据按 C2V 还是 V2C 方向流动；
- 同一个 pipe 的两侧如何通过 `id` 对齐；
- 一个条目如何经历 `push -> pop -> free`；
- 条目传递的是本地 tile，还是张量视图描述。

### 11A.1.2 接口对照

| 语义 | C++ 内建接口 | IR 操作 |
|---|---|---|
| 初始化 pipe | （由 `TPipe` 模板参数声明） | `pto.aic_initialize_pipe` / `pto.aiv_initialize_pipe` |
| 生产者推送 | `TPUSH(Pipe&, ...)` | `pto.tpush_to_aiv` / `pto.tpush_to_aic` |
| 消费者弹出 | `TPOP(Pipe&, ...)` | `pto.tpop_from_aic` / `pto.tpop_from_aiv` |
| 消费后释放 | `TFREE(Pipe&, ...)` | `pto.tfree_from_aic` / `pto.tfree_from_aiv` |
| 分配全局槽位 | `TALLOC(Pipe&, GlobalData&)` | — |

> **命名提示**：C++ 侧是一个多态接口 `TPUSH`/`TPOP`，IR 侧把方向烘焙进操作名（`pto.tpush_to_aiv` / `pto.tpush_to_aic`）。它们不是两条不同指令，而是同一条指令的方向特化（→ 第 13 章 §13.3.3）。

### 11A.1.3 最小使用流程

1. 在 Cube 侧和 Vector 侧分别初始化同一个 `id` 的 pipe；
2. 生产者侧执行 `push`；
3. 消费者侧执行 `pop`；
4. 消费完成后执行对应的 `free`。

### 11A.1.4 必须遵守的约束

- 两侧 `id` 必须一致；
- 两侧方向必须一致（C2V 或 V2C）；
- 条目类型必须一致；
- `pop` 后必须有匹配的 `free`；
- `split` / `nosplit` 语义必须一致。

### 11A.1.5 什么时候不需要它

COMMUNITY 明确说明：如果只是普通的全局内存读写、本地 tile 计算或常规 `TLOAD`/`TSTORE` 流程，**通常不需要使用 CV Pipe**。不要为了"看起来高级"而引入不必要的通道。

## 11A.2 资源绑定：TASSIGN

### 11A.2.1 作用

`TASSIGN` 把 Tile 对象绑定到实现定义的片上地址，用于手动放置。它不做计算。

### 11A.2.2 两种形式

```cpp
// 形式 1：运行时地址，无编译时边界检查
template <typename T, typename AddrType>
PTO_INST void TASSIGN(T& obj, AddrType addr);

// 形式 2：编译时地址，含静态边界检查
template <std::size_t Addr, typename T>
PTO_INST void TASSIGN(T& obj);
```

形式 2 的 `Addr` 是非类型模板参数，编译器会做 `static_assert` 检查：

| 检查项 | 条件 | 断言 ID |
|---|---|---|
| 内存空间存在 | `capacity > 0` | SA-0351 |
| Tile 可放入内存 | `tile_size <= capacity` | SA-0352 |
| 地址未越界 | `Addr + tile_size <= capacity` | SA-0353 |
| 地址对齐 | `Addr % alignment == 0` | SA-0354 |

### 11A.2.3 内存空间、容量与对齐

内存空间、容量和对齐由 Tile 的 `TileType` 决定。LIB 页面给出的部分容量如下：

| TileType | 内存空间 | A2/A3 容量 | 950 容量 | 对齐 |
|---|---|---:|---:|---:|
| Vec | UB | 192KB | 256KB | 32B |
| Mat | L1 | 512KB | 512KB | 32B |
| Left | L0A | 64KB | 64KB | 32B |
| Right | L0B | 64KB | 64KB | 32B |
| Acc | L0C | 128KB | 256KB | 32B |
| Bias | Bias | 1KB | 4KB | 32B |
| Scaling | FBuffer | 2KB | 4KB | 32B |

这些容量可以通过编译标志覆盖，具体见 LIB 页面。

> **缩写说明**：`UB`（Unified Buffer）、`L1`、`L0A`/`L0B`/`L0C`、`Bias`、`FBuffer` 是片上存储空间的名称；完整缩写表见 → 附录 F。容量与分配的架构依据见 [MIRROR] `docs/tile/model/capacity/{local,shared}.md` 与 `docs/arch/features/tile-allocation.md`。

### 11A.2.4 自动模式下的行为

如果 `obj` 是 Tile（含 ConvTile）：

- 手动模式（未定义 `__PTO_AUTO__`）：`addr` 必须是整数类型，并被重新解释为 Tile 的存储地址；
- 自动模式（定义了 `__PTO_AUTO__`）：`TASSIGN(tile, addr)` 是**空操作**。

如果 `obj` 是 `GlobalTensor`：`addr` 必须是指针类型，且指向的元素类型必须匹配 `GlobalTensor::DType`。

### 11A.2.5 示例

```cpp
void example_runtime() {
  using TileT = Tile<TileType::Vec, float, 16, 16>;
  TileT a, b, c;
  TASSIGN(a, 0x1000);
  TASSIGN(b, 0x2000);
  TASSIGN(c, 0x3000);
  TADD(c, a, b);
}
```

> **注意**：这段代码在 `__PTO_AUTO__` 下编译时，三次 `TASSIGN` 全部是空操作；`TADD` 仍然执行，但 Tile 的放置由工具链决定。跨模式复用时要特别小心（→ 第 12 章 §12.2.1）。

## 11A.3 核间屏障：SYNCALL

### 11A.3.1 语义

`SYNCALL` 是跨核同步屏障。两个模板参数各自独立：

- `SyncCoreType` 选参与者集合：`AIVOnly`（默认）、`AICOnly`、`Mix`（AIC+AIV）；
- `SyncAllMode` 选实现路径：`Hard`（FFTS 硬件旗标，无 workspace 重载）、`Soft`（GM 共享原子计数器，带 workspace 重载）。

数学语义不是逐元素运算，而是 **barrier 到达关系**：属于当前参与者集合的每个 Core 都执行过该 `SYNCALL` 之后，任一 Core 方可继续。Hard 与 Soft 的语义相同，只是实现路径不同。

### 11A.3.2 接口

```cpp
// 硬件模式（所有 CoreType 通用）
template <SyncCoreType CoreType = SyncCoreType::AIVOnly>
PTO_INST void SYNCALL();

// 软件模式 — GM 共享原子计数器
template <SyncAllMode Mode, SyncCoreType CoreType = SyncCoreType::AIVOnly, typename GlobalData,
          std::enable_if_t<is_global_data_v<GlobalData>, int> = 0>
PTO_INST void SYNCALL(GlobalData &gmWorkspace, int32_t usedCores = 0);
```

Soft 模式的 `gmWorkspace` 只用首个 `int32` 作为共享到达计数器；首次使用前必须清零。`usedCores` 为 0 时由指令自动推算；显式指定时可以小于 launch 核数，但未参与的核不得调用 `SYNCALL`。

### 11A.3.3 最关键的边界

LIB 页面明确：**`SYNCALL` 只保证 barrier 到达这一件事，业务数据的顺序与可见性都要调用方自己负责。**

具体包括：

- 它不参与 PTO 的 Event 自动依赖编排（不接受 `WaitEvents`，也不返回 `RecordEvent`）；
- 它不会等待本核前序数据指令（如 `TSTORE`）落地；
- Hard 与 Soft 都不刷业务数据的 cache；
- barrier 前后跨核读写 GM 需自行 `dcci` / `dsb`。

Soft 模式还要求所有参与核以相同顺序、相同次数进入同一组 barrier；某个核多进或少进一次，就会错轮并可能卡死。

其他重要约束：

- 参与者集合由 kernel 的编译与启动方式决定，不由 `SYNCALL` 决定；
- A2/A3 的 Hard AIC-only 不能编译成纯 cube kernel，需按 MIX 编译；A5 用 `dav-c310-cube` 即可；
- auto 构建路径（`__PTO_AUTO__`）下 `SYNCALL` 为 no-op；
- CPU_SIM 中所有 `SYNCALL` 重载当前都是兼容性空操作。

> **为什么 `SYNCALL` 不保证可见性**：`SYNCALL` 的架构依据是 [MIRROR] `docs/arch/state/core-synchronization.md` 与 `docs/scalar/sys/SYNC.CORE.md`，它定义的是"核级同步状态"与"集体相位屏障"，不是内存可见性边界。内存可见性由第 6 章的内存顺序模型与事件同步负责。**把 barrier 当 fence 是最常见的跨核错误。**

### 11A.3.4 示例

```cpp
void example_hard_aiv() { SYNCALL(); }                         // 全 AIV 核
void example_hard_aic() { SYNCALL<SyncCoreType::AICOnly>(); } // 全 AIC 核
void example_hard_mix() { SYNCALL<SyncCoreType::Mix>(); }     // AIC+AIV
```

## 11A.4 常见错误

> **常见错误 1：把 `SYNCALL` 当成数据可见性屏障。**
> 它只保证 barrier 到达；业务数据的顺序与可见性需要调用方自己用事件/`dcci`/`dsb` 等保证。

> **常见错误 2：在 Auto 模式下指望 `TASSIGN` 生效。**
> 自动模式下 `TASSIGN(tile, addr)` 是空操作；手动放置只在 Manual 路径有意义。

> **常见错误 3：所有数据交换都用 CV Pipe。**
> 普通 GM 读写、本地 Tile 计算或常规 `TLOAD`/`TSTORE` 通常不需要 CV Pipe。

> **常见错误 4：Soft `SYNCALL` 的参与者进出次数不一致。**
> Soft 模式按到达次数推算轮次；多进/少进会错轮甚至卡死。

> **常见错误 5：以为 CV Pipe 两侧的 `id`/方向可以不同。**
> 两侧 `id`、方向、条目类型、`split`/`nosplit` 语义必须全部一致。

> **常见错误 6：忘了 `pop` 之后的 `free`。**
> `pop` 后必须有匹配的 `free`，否则条目槽位不会被回收。

> **常见错误 7：把 `SYNCALL` 的参与者集合当成由 `SYNCALL` 自己决定。**
> 参与者集合由 kernel 的编译与启动方式决定；`SyncCoreType` 只是选择"在已确定的集合里覆盖哪一类核"。

## 练习

### 概念题

1. 核内与核间分别适合用什么原语？`SYNCALL` 属于哪一层？
2. `TASSIGN` 的两种形式有什么区别？自动模式下 Tile 的 `TASSIGN` 行为是什么？
3. `SYNCALL` 的 Hard 与 Soft 语义相同吗？实现路径有什么区别？
4. 为什么 `SYNCALL` 不能替代数据可见性同步？它的架构依据定义的是什么？
5. 什么情况下不需要 CV Pipe？

### 代码阅读

阅读 11A.2.5 的 `TASSIGN` 示例：

1. `TASSIGN(a, 0x1000)` 属于哪种形式？有没有编译时边界检查？
2. 如果这段代码在 `__PTO_AUTO__` 下编译，三次 `TASSIGN` 会做什么？
3. `TADD(c, a, b)` 依赖 `TASSIGN` 的什么效果？
4. 如果改用形式 2 `TASSIGN<0x1000>(a)`，会多出哪四项检查？

### 纸面实验

1. 一个 Vec Tile 在 A2/A3 上需要 200KB 空间，`TASSIGN<0x0>(tile)` 是否能通过静态检查？为什么？
2. 一个 Soft `SYNCALL` 使用 4 个核，但某个核只调用了 3 次，其他核调用了 4 次。可能发生什么？
3. 一个 CV Pipe 的 Cube 侧用 `id=0`、方向 C2V，Vector 侧用 `id=1`、方向 C2V。哪几条约束被违反？

### 约束核对

根据 LIB 页面判断：

1. `TASSIGN` 形式 2 的四个静态检查分别是什么？
2. Soft `SYNCALL` 的 `gmWorkspace` 首次使用前必须做什么？
3. A2/A3 上 `Acc` 类型 Tile 的容量是多少？950 上呢？
4. `SYNCALL` 在 auto 构建路径下的行为是什么？CPU_SIM 下呢？

### 规范溯源

**先说结论（已核实）**：`pto-spec-v0.59.1.0/docs/` 下**没有** `TASSIGN`、`SYNCALL` 的独立镜像页面。它们的架构依据分散在共享模型页面中：

| 主题 | 镜像页面（`pto-spec-v0.59.1.0/docs/` 下；中文版把 `docs/` 换成 `docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/`） |
|---|---|
| Tile 分配 | `arch/features/tile-allocation.md` |
| 分配状态 | `tile/model/state/allocation.md` |
| 分配合法性 | `tile/model/legality/allocation-capacity.md` |
| 容量模型 | `tile/model/capacity/local.md`、`tile/model/capacity/shared.md` |
| 核内同步 | `arch/state/core-synchronization.md` |
| 核内同步指令 | `scalar/sys/SYNC.CORE.md` |
| 设计决策记录 | `status/decisions/ADR-SCALAR-0007-sync-core-collective-phase-barrier.md` |

任务：

1. 打开 `arch/features/tile-allocation.md`，找出 Tile 分配在架构层由谁定义、`TASSIGN` 的"实现定义地址"属于哪一类陈述。
2. 打开 `arch/state/core-synchronization.md` 与 `scalar/sys/SYNC.CORE.md`，说明 `SYNCALL` 的"barrier 到达"语义在规范中的位置，以及为什么它不涉及业务数据可见性。
3. 打开 `tile/model/capacity/local.md`，核对 §11A.2.3 容量表的架构依据。

## 本章小结

- 通信/同步分三个距离：核内 CV Pipe、核间 `SYNCALL`、NPU 间 `TPUT`/`TGET`/集合通信（第 11B 章）。
- CV Pipe 的流程是初始化同 `id` → `push` → `pop` → `free`；两侧 `id`、方向、条目类型、`split`/`nosplit` 必须一致；普通 GM 读写不需要它。
- `TASSIGN` 用于手动资源绑定；形式 2 有四个 `static_assert` 检查；自动模式下 Tile 的 `TASSIGN` 是空操作。
- `SYNCALL` 只保证 barrier 到达；数据顺序与可见性要调用方自己保证；auto 构建路径与 CPU_SIM 下是空操作。
- 参与者集合由 kernel 的编译与启动方式决定，不由 `SYNCALL` 决定。

## 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 资源绑定 | Resource Binding | 把 Tile 绑定到实现定义的片上地址（`TASSIGN`） | 第 7A 章 |
| 核内数据通道 | CV Pipe (Cube-Vector Pipe) | Cube（AIC）与 Vector（AIV）之间的核内数据通道 | 第 2 章 |
| 跨核屏障 | Cross-Core Barrier | 参与者汇合后再继续的同步原语（`SYNCALL`） | 第 11A 章 |
| 参与者集合 | Participant Set | 由 kernel 编译与启动方式决定的、参与 barrier 的核集合 | 第 11A 章 |
| 硬件屏障路径 | Hard Mode | 用 FFTS 硬件旗标实现的 `SYNCALL` 路径 | 第 11A 章 |
| 软件屏障路径 | Soft Mode | 用 GM 共享原子计数器实现的 `SYNCALL` 路径 | 第 11A 章 |

## 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| `TASSIGN` 形式、静态检查、容量、自动模式 | [LIB] | `pto-isa-v9.2.2/docs/isa/TASSIGN_zh.md` |
| `SYNCALL` 语义、接口、约束、示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/SYNCALL_zh.md` |
| CV Pipe 流程、接口对照与约束 | [COMMUNITY] | `cann-920-pto-isa/docs/programming_model/cv_pipe.md` |
| CV Pipe 的 IR 操作名 | [COMMUNITY] | `cann-920-pto-isa/docs/ir/cv_pipe_ops.md` |
| Tile 分配与容量模型 | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/features/tile-allocation.md`、`docs/tile/model/state/allocation.md`、`docs/tile/model/legality/allocation-capacity.md`、`docs/tile/model/capacity/{local,shared}.md` |
| 核内同步与 barrier | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/state/core-synchronization.md`、`docs/scalar/sys/SYNC.CORE.md`、`docs/status/decisions/ADR-SCALAR-0007-sync-core-collective-phase-barrier.md` |
| 内存可见性与事件同步 | [MANUAL] | `10-memory-ordering-and-consistency_zh.md` §10.4；`05-synchronization_zh.md` §5.3 |
| `TASSIGN`/`SYNCALL` 的独立镜像页面 | — | 本地镜像未覆盖；架构依据见上两行 |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
