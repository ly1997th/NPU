# 教材来源映射（工作版）

> 本文件是第一批的工作版；全书章节级来源映射见 `appendix/D-来源映射.md`。每章末尾仍有更细的“本章来源与版本”表。

本书每章末尾都有“本章来源与版本”表，逐条列出关键断言对应的层级与路径。本文件给出章节级总览，便于审阅和查证。

## 版本基线

| 层级 | 快照 | 路径 |
|---|---|---|
| [SPEC] | pto-spec v0.59.1.0 | `../pto-spec-v0.59.1.0/asl/` |
| [MIRROR] | pto-spec v0.59.1.0 | `../pto-spec-v0.59.1.0/docs/{arch,block,scalar,tile}/` |
| [LIB] | pto-isa v9.2.2 | `../pto-isa-v9.2.2/docs/isa/`、`../pto-isa-v9.2.2/include/` |
| [MANUAL] | pto-isa v9.2.2 | `../pto-isa-v9.2.2/docs/mkdocs/src/manual/` |
| [COMMUNITY] | CANN 9.2.X（920） | `../cann-920-pto-isa/` |

## 章节级映射

| 章 | 主题 | 主源 | 辅助源 | 备注 |
|---|---|---|---|---|
| 0 | 如何使用本书 | 本地快照 `README.md`、`SNAPSHOT.json` | `AGENT_PROMPT.md` | 版本与层级说明 |
| 1 | PTO 是什么 | [MANUAL] `01-overview_zh.md` | [COMMUNITY] `programming_model/machine_model.md`；[LIB] `TADD_zh.md` | 设计目标、架构特征、指令族地图 |
| 2 | 执行模型 | [MANUAL] `02-machine-model_zh.md` | [COMMUNITY] `execution_model.md`、`machine_model.md`、`cv_pipe.md` | SPMD/MPMD、三种顺序、CV Pipe |
| 3 | 状态、类型与有效区域 | [MANUAL] `03-state-and-types_zh.md` | [LIB] `conventions_zh.md`、`TADD_zh.md`；[MIRROR] `TADD.md` | 物理/有效形状、纸面执行 |
| 4 | Tile 与 GlobalTensor | [MANUAL] `04-tiles-and-globaltensor_zh.md` | [COMMUNITY] `tile_and_tensor_view.md`；[LIB] `TLOAD_zh.md`、`TSTORE_zh.md` | 四层数据对象、GM↔Tile 契约 |
| 5 | 同步与事件 | [MANUAL] `05-synchronization_zh.md` | [LIB] `conventions_zh.md`、`MGATHER_zh.md`、`TADD_zh.md` | 事件契约、RAW/WAR/WAW、显式握手 |
| 6 | 内存顺序与一致性 | [MANUAL] `10-memory-ordering-and-consistency_zh.md` | [MIRROR] `docs/arch/memory-model/ordering.md`（仅深入阅读） | 依赖有序一致性、未指定/实现定义 |
| 7 | 第一条指令 TADD | [LIB] `TADD_zh.md` | [MIRROR] `docs/tile/elementwise-tile-tile/arithmetic/TADD.md`；[SPEC] `asl/.../TADD.asl` | 页面阅读、实现检查、架构契约对照 |

## 重要边界与差异

1. **[MIRROR] 与 [SPEC] 的关系**：MIRROR 是 ASL 的生成镜像，页面中的 `Reader guide` 是非规范性解释；最高权威是 `asl/`。
2. **[LIB] 与 [MIRROR] 的类型集合差异**（第 7 章）：MIRROR 给出的 TADD 架构接受集合大于 LIB 的 A2/A3/950 实现检查范围。书中按“架构接受集合 vs 实现检查”区分，未把 LIB 类型列表写成架构契约。
3. **填充语义**（第 3、7 章）：LIB 的 TADD 页面未展开有效区域外的填充规则；MIRROR 明确默认 `Null`、显式 `Zero/Max/Min`。书中以 MIRROR 为准。
4. **MANUAL 交叉引用**（第 2 章）：MANUAL 02 §2.5 写“第 11 章”，本地手册的内存顺序章为第 10 章；书中已注明按第 10 章理解。
5. **事件模型页面缺口**（第 5 章）：LIB conventions 指向 `docs/coding/Event_zh.md`，该文件不在快照内；第 5 章依据 MANUAL 05 与 LIB conventions/MGATHER 示例，并明确说明缺口。
6. **COMMUNITY 覆盖范围**：只包含 CANN 920 快照的 4 个编程模型页、2 个接口说明页、17 个 IR 页面；其他代际/章节不在本地材料范围内。

## 代码块来源

第一批教材中的代码块均来自以下材料，未虚构 API：

| 代码块 | 来源 |
|---|---|
| SPMD `get_block_idx` / `base` C++ 与 IR 示例 | [COMMUNITY] `programming_model/execution_model.md` |
| 四层数据对象 `GlobalTensor` / `Tile` / `TLOAD` / `TSTORE` 示例 | [COMMUNITY] `programming_model/tile_and_tensor_view.md` |
| TADD Auto / 混合有效形状 / Manual 示例 | [LIB] `docs/isa/TADD_zh.md` |
| MGATHER `set_flag` / `wait_flag` 示例 | [LIB] `docs/isa/MGATHER_zh.md` |
| TLOAD/TSTORE 数学语义与接口签名 | [LIB] `docs/isa/TLOAD_zh.md`、`TSTORE_zh.md` |
| TADD ASL MUST 语句 | [SPEC] `asl/tile/elementwise-tile-tile/arithmetic/TADD.asl` |

## 版本

SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
