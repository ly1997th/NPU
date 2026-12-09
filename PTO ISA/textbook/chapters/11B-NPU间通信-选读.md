# 第 11B 章 NPU 间通信（选读）

> **本章为选读**。如果你的目标只是理解单卡上的 Tile 编程与同步，可以跳过本章，直接读第 12 章。
> 本章涉及多卡通信、异步 DMA 引擎与集合通信原语，属于分布式执行范畴。

## 学习目标

读完本章，你应该能够：

1. 说明 `TPUT`/`TGET` 的方向语义、UB staging 机制与二维滑动分块。
2. 说明 `TGET_ASYNC` 的 `AsyncSession` 模型与 SDMA/URMA/RDMA 的支持范围。
3. 说明 `TBROADCAST`/`TREDUCE` 的语义与"只有根节点执行"的约束。
4. 根据"距离 / 同步性 / 数据方向"选择正确的通信原语。

## 先修知识

- 第 11A 章的通信三层次与 CV Pipe。
- 第 4 章的 GlobalTensor 与 GM↔Tile 搬运。
- 第 5 章的事件同步。

## 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 45–60 分钟 |
| 难度 | ★★★（选读） |
| 关键概念 | 远程读写、UB staging、二维滑动、AsyncSession、集合通信、根节点语义 |
| 与前章的关系 | 第 11A 章讲同一个 NPU 内部；本章把距离拉到跨设备 |
| 与后章的关系 | 第 12 章的 Auto/Manual 规则同样适用于通信指令 |

## 概念图与类比

跨 NPU 通信像跨仓库调货：

- **`TPUT`**：把本地货物**写**到远端仓库（本地 → 远端）。
- **`TGET`**：把远端货物**读**到本地仓库（远端 → 本地）。
- **UB staging**：货必须先装上本地工作台（UB Tile）才能转运，不能直接从仓库飞过去。
- **二维滑动**：货太大装不进一个托盘时，按行和列分块搬运，并遍历外层维度。
- **集合通信**：一个人广播、所有人接收；或者所有人交货、一个人归约。

## 11B.1 TPUT/TGET

### 11B.1.1 语义

- **`TPUT`**：远程写，把本地数据写入远端 NPU 内存；数据经 UB Tile 作为中间暂存。
- **`TGET`**：远程读，把远端 NPU 数据读到本地内存；同样经 UB Tile。

当 GlobalTensor 超出 UB Tile 容量时，`TPUT`/`TGET` 会自动执行**二维滑动**，沿行和列分块，并遍历外层维度。

### 11B.1.2 约束

- 源/目的 `RawDType` 必须一致；
- `TileData::DType` 必须等于源 `GlobalTensor::RawDType`；
- 源/目的 `layout` 必须一致；
- `dstGlobalData`/`srcGlobalData` 的本地/远端方向必须正确；
- staging Tile 必须预先在 UB 中分配；
- `TPUT` 的 `atomicType` 支持 `AtomicNone` 和 `AtomicAdd`；
- 乒乓形式要求 ping/pong Tile 类型和维度相同，且位于不重叠的 UB 偏移。

> **原子语义的规范依据**：`AtomicNone`/`AtomicAdd` 的架构定义见 [MIRROR] `pto-spec-v0.59.1.0/docs/tile/model/memory/atomics.md` 与 `docs/tile/model/memory/atomic-tstore.md`。

### 11B.1.3 乒乓形式

乒乓（ping/pong）形式用两块不重叠的 UB Tile 交替做 staging：一块在搬运时，另一块可以参与计算。要求两块 Tile 的类型和维度相同，且位于不重叠的 UB 偏移（否则会互相踩）。

## 11B.2 异步远程传输

`TGET_ASYNC` 启动一次从远端 GM 到本地 GM 的传输，并**立即返回** `AsyncEvent`。它使用引擎无关的 `AsyncSession`：用 `BuildAsyncSession<engine>()` 构建一次，再传给所有异步调用和事件等待。

### 11B.2.1 引擎支持范围

| 引擎 | 支持范围 | 关键限制 |
|---|---|---|
| `DmaEngine::SDMA`（默认） | 通用 | **仅支持扁平连续的一维 tensor**；非一维或非连续布局不支持 |
| `DmaEngine::URMA` | 仅 Ascend 950PR/950DT（NPU_ARCH 3510） | 要求 CANN Toolkit `>= 9.1.0` |
| `DmaEngine::RDMA` | 仅 Ascend 950PR/950DT（NPU_ARCH 3510） | 平台/网卡限制以 LIB 页面为准 |

### 11B.2.2 使用要点

1. `AsyncSession` 构建一次，复用于所有异步调用与事件等待。
2. 异步调用立即返回 `AsyncEvent`；必须显式等待该事件后才能认为数据到达。
3. 选引擎前先确认目标代际是否支持，以及布局是否满足引擎限制。

## 11B.3 集合通信：TBROADCAST / TREDUCE

### 11B.3.1 语义

- **`TBROADCAST`**：把根节点数据广播到并行组所有 rank。
- **`TREDUCE`**：从多个远端 NPU 收集数据并在本地做逐元素归约。

### 11B.3.2 共同约束

- **只有根节点需要执行；非根节点调用属于未定义行为**；
- `ParallelGroup` 中的 tensor 指向各 rank 的远端缓冲区；
- 所有源/目的 tensor 假定形状和步幅相同；
- 当数据超出单个 UB Tile 时，通过二维滑动分块；若 Tile 具有静态 `ValidRow`/`ValidCol`，则对应 shape 必须能被整除；
- 引擎可选 `CollEngine::AIV`（默认）或 `CollEngine::CCU`（950，NPU_ARCH 3510）；CCU 路径需要宿主侧注册/启动 CCU kernel。

## 11B.4 选型表

| 需求 | 原语 | 关键约束 |
|---|---|---|
| 本地 → 远端写 | `TPUT` | 经 UB staging；方向不能写反 |
| 远端 → 本地读 | `TGET` | 同上 |
| 远端读且不想阻塞 | `TGET_ASYNC` + `AsyncSession` | SDMA 只支持扁平连续一维 |
| 一对多广播 | `TBROADCAST` | 只有根节点执行 |
| 多对一归约 | `TREDUCE` | 只有根节点执行 |
| 同核 Cube↔Vector | CV Pipe（→ 第 11A 章） | 两侧 `id`/方向/类型一致 |
| 同卡多核汇合 | `SYNCALL`（→ 第 11A 章） | 只保证 barrier 到达，不保证可见性 |

## 11B.5 常见错误

> **常见错误 1：把 `TPUT`/`TGET` 的本地/远端方向写反。**
> `TPUT` 是"本地写远端"，`TGET` 是"远端读本地"；源/目的地址方向错误会导致语义错误。

> **常见错误 2：用 `TGET_ASYNC` 的 SDMA 路径处理二维/非连续布局。**
> SDMA 异步路径目前只支持扁平连续的一维 tensor。

> **常见错误 3：在非根节点调用 `TBROADCAST`/`TREDUCE`。**
> 只有根节点需要执行；非根节点调用属于未定义行为。

> **常见错误 4：忘了预先分配 staging Tile。**
> `TPUT`/`TGET` 的 staging Tile 必须预先在 UB 中分配；二维滑动也复用这块 Tile。

> **常见错误 5：乒乓 Tile 放在重叠的 UB 偏移。**
> ping/pong Tile 必须位于不重叠的 UB 偏移，否则两块 staging 会互相覆盖。

> **常见错误 6：拿到 `AsyncEvent` 就认为数据已到。**
> `TGET_ASYNC` 立即返回；必须显式等待事件后才能读数据。

> **常见错误 7：在不支持 URMA/RDMA 的代际上使用它们。**
> URMA/RDMA 仅 Ascend 950PR/950DT（NPU_ARCH 3510）；URMA 还要求 CANN Toolkit `>= 9.1.0`。

## 练习

### 概念题

1. `TPUT` 与 `TGET` 的方向分别是什么？为什么需要 UB staging？
2. 什么是二维滑动？什么时候会触发？
3. `AsyncSession` 的作用是什么？为什么构建一次就可以复用？
4. 为什么"只有根节点执行"是 `TBROADCAST`/`TREDUCE` 的硬约束？

### 代码阅读

对照 §11B.4 的选型表，判断下列需求应该用哪个原语，并说明关键约束：

1. 把本地 32×32 的 float Tile 写到另一张卡的 GM。
2. 从另一张卡读回 1×1024 的连续 float 数组，且不想阻塞当前核。
3. 把根节点的权重广播到 8 张卡。
4. 把 8 张卡的梯度收集到一张卡上做求和。

### 纸面实验

1. 一个 `TPUT` 的源 `GlobalTensor` 在本地、目的在远端；如果把方向反过来，语义变成什么？
2. 一个 64×64 的 `GlobalTensor` 要经 16×16 的 UB Tile 做 `TGET`。大致需要多少个分块？
3. 如果源/目的 tensor 的步幅不同，`TBROADCAST` 会怎样？应该先查什么？

### 约束核对

根据 LIB 页面判断：

1. `TGET_ASYNC` 的 SDMA 路径支持二维布局吗？
2. `TPUT` 的 `atomicType` 支持哪些取值？规范依据在哪里？
3. URMA/RDMA 需要什么代际与工具链版本？
4. `TBROADCAST` 在非根节点上调用是什么行为？

### 规范溯源

1. 打开 [MIRROR] `pto-spec-v0.59.1.0/docs/tile/model/memory/atomics.md`，找出 `AtomicNone`/`AtomicAdd` 的规范依据。
2. 打开 [MIRROR] `pto-spec-v0.59.1.0/docs/tile/model/memory/load-store.md` 与 `restart.md`，说明 GM↔Tile 搬运与重启语义。
3. 对 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`：记录"**本地镜像未覆盖**"，并说明需要补充哪一层材料（COMMUNITY，或 LIB `docs/isa/comm/` 之外的规范材料）。

## 本章小结

- `TPUT` 是本地写远端、`TGET` 是远端读本地；两者都经 UB staging，超容量时自动二维滑动。
- `TGET_ASYNC` 立即返回 `AsyncEvent`，用 `AsyncSession` 复用会话；SDMA 只支持扁平连续一维，URMA/RDMA 仅 950 且有工具链要求。
- `TBROADCAST`/`TREDUCE` 只有根节点执行；非根节点调用是未定义行为。
- 选原语先问三件事：距离（核内/核间/NPU 间）、同步性（同步/异步）、方向（点对点/集合）。

## 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 远程写 | Remote Write (`TPUT`) | 经 UB staging 把本地数据写入远端 NPU 内存 | 第 11B 章 |
| 远程读 | Remote Read (`TGET`) | 经 UB staging 把远端 NPU 数据读到本地内存 | 第 11B 章 |
| 二维滑动 | 2D Sliding | 数据超出单个 UB Tile 容量时，沿行和列分块并遍历外层维度 | 第 11B 章 |
| 暂存 Tile | Staging Tile | 远程传输时预先在 UB 中分配的中间 Tile | 第 11B 章 |
| 异步会话 | AsyncSession | 异步 DMA 调用共享的引擎无关会话对象 | 第 11B 章 |
| 集合通信 | Collective Communication | 广播、归约等多参与者通信 | 第 11B 章 |
| 根节点 | Root Rank | 集合通信中唯一需要执行指令的参与者 | 第 11B 章 |
| 乒乓 | Ping-Pong | 用两块不重叠 UB Tile 交替做 staging 的形式 | 第 11B 章 |

## 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| `TPUT`/`TGET` 语义、约束、乒乓 | [LIB] | `pto-isa-v9.2.2/docs/isa/comm/TPUT_zh.md`、`TGET_zh.md` |
| `TGET_ASYNC` 的 SDMA/URMA/RDMA 约束 | [LIB] | `pto-isa-v9.2.2/docs/isa/comm/TGET_ASYNC_zh.md` |
| `TBROADCAST`/`TREDUCE` 语义与约束 | [LIB] | `pto-isa-v9.2.2/docs/isa/comm/TBROADCAST_zh.md`、`TREDUCE_zh.md` |
| 原子语义（`AtomicNone`/`AtomicAdd`） | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/memory/atomics.md`、`docs/tile/model/memory/atomic-tstore.md` |
| GM↔Tile 搬运与重启语义 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/memory/load-store.md`、`docs/tile/model/memory/restart.md` |
| `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE` 的镜像缺口 | — | 本地镜像未覆盖；需补充 COMMUNITY 或 LIB `docs/isa/comm/` 之外的规范材料 |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
