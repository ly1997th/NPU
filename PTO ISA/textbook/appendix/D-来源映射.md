# 附录 D 来源映射（全书）

本附录给出章节级来源总览。每章末尾还有更细的“本章来源与版本”表；本表用于快速定位主源。

## 版本基线

| 层级 | 快照 | 路径 |
|---|---|---|
| [SPEC] | pto-spec v0.59.1.0 | `pto-spec-v0.59.1.0/asl/` |
| [MIRROR] | pto-spec v0.59.1.0 | `pto-spec-v0.59.1.0/docs/`（12 个子目录：`arch`、`block`、`scalar`、`tile`、`virtual-isa`、`ndf`、`status`、`governance`、`development`、`releases`、`site`、`mkdocs`；清单见第 0 章 §0.3.1） |
| [LIB] | pto-isa v9.2.2 | `pto-isa-v9.2.2/docs/isa/`、`include/` |
| [MANUAL] | pto-isa v9.2.2 | `pto-isa-v9.2.2/docs/mkdocs/src/manual/` |
| [COMMUNITY] | CANN 9.2.X（920） | `cann-920-pto-isa/` |

## 章节映射

| 章 | 主题 | 主源 | 辅助源 |
|---|---|---|---|
| 0 | 如何使用本书 | 本地快照 `README.md`、`SNAPSHOT.json` | `AGENT_PROMPT.md` |
| 1 | PTO 是什么 | [MANUAL] `01-overview_zh.md` | [COMMUNITY] `programming_model/machine_model.md`；[LIB] `TADD_zh.md` |
| 2 | 执行模型 | [MANUAL] `02-machine-model_zh.md` | [COMMUNITY] `execution_model.md`、`machine_model.md`、`cv_pipe.md` |
| 3 | 状态、类型与有效区域 | [MANUAL] `03-state-and-types_zh.md` | [LIB] `conventions_zh.md`、`TADD_zh.md`；[MIRROR] TADD |
| 4 | Tile 与 GlobalTensor | [MANUAL] `04-tiles-and-globaltensor_zh.md` | [COMMUNITY] `tile_and_tensor_view.md`；[LIB] `TLOAD_zh.md`、`TSTORE_zh.md` |
| 5 | 同步与事件 | [MANUAL] `05-synchronization_zh.md` | [LIB] `conventions_zh.md`、`MGATHER_zh.md`、`TADD_zh.md` |
| 6 | 内存顺序与一致性 | [MANUAL] `10-memory-ordering-and-consistency_zh.md` | [MIRROR] `docs/arch/memory-model/ordering.md`（深入阅读） |
| 7A | 读一条指令页：TADD 用法与实现检查 | [LIB] `TADD_zh.md`、`TASSIGN_zh.md` | [MANUAL] 附录 B/C；[MIRROR] TADD |
| 7B | 第一次溯源：LIB → MIRROR → ASL | [MIRROR] TADD；[SPEC] `asl/.../TADD.asl` | [MIRROR] `docs/block/`、`docs/arch/data-types/formats/` |
| 8 | 逐元素与标量族 | [LIB] `TADDS_zh.md`、`TSHRS_zh.md` | [MANUAL] `06-instructions_zh.md`；[MIRROR] TADDS/TSHRS |
| 9 | 归约、广播与布局变换 | [LIB] `TROWSUM_zh.md`、`TROWEXPAND_zh.md`、`TCVT_zh.md`、`TTRANS_zh.md` | [MANUAL] 06；[MIRROR] 对应页面 |
| 10 | 数据搬运、矩阵与复杂运算 | [LIB] `TMATMUL_zh.md`、`MGATHER_zh.md`、`TQUANT_zh.md`、`TSORT32_zh.md` | [MANUAL] 04/06；[MIRROR] TMATMUL/MGATHER |
| 11A | 核内与核间：CV Pipe、TASSIGN、SYNCALL | [LIB] `TASSIGN_zh.md`、`SYNCALL_zh.md` | [COMMUNITY] `cv_pipe.md`；[MIRROR] `arch/state/core-synchronization.md`、`arch/features/tile-allocation.md` |
| 11B | NPU 间通信（选读） | [LIB] `docs/isa/comm/*` | [MIRROR] `tile/model/memory/{atomics,load-store,restart}.md` |
| 12 | Auto 与 Manual 编程 | [MANUAL] `07-programming_zh.md` | [LIB] TADD/TASSIGN/SYNCALL 示例 |
| 13 | C++ 与 IR 两个接口面 | [COMMUNITY] `menu/interface_comparison_zh.md` | [COMMUNITY] 头文件说明；[LIB] 指令页 |
| 14 | 硬件代际约束 | [LIB] TADD/TSHRS/TLOAD/TMATMUL | [COMMUNITY] `META/doc_version_920.json`；[MANUAL] 11 |
| 15 | IR 页面怎么读 | [COMMUNITY] `ir/resource_binding_ops.md`、`ir/tile_scalar_immediate_ops.md` | [COMMUNITY] 接口对照；17 页地图见附录 B.4 |
| 16 | 如何读规范 | [MIRROR] TADD | [SPEC] `asl/.../TADD.asl`；[LIB] TADD |
| 17 | 字节码、工具链与后端画像 | [MANUAL] `08`、`09`、`11` | [MANUAL] `07`；[MIRROR] `arch/memory-model/ordering.md` |
| 18 | 综合案例工作坊 | [COMMUNITY] 四层数据对象；[LIB]/[MIRROR]/[SPEC] TADD | [MANUAL] 07/10 |

## 代码块来源

| 代码块 | 来源 |
|---|---|
| SPMD `get_block_idx` / `base` C++ 与 IR 示例 | [COMMUNITY] `programming_model/execution_model.md` |
| 四层数据对象 `GlobalTensor` / `Tile` / `TLOAD` / `TSTORE` 示例 | [COMMUNITY] `programming_model/tile_and_tensor_view.md` |
| TADD Auto / 混合有效形状 / Manual 示例 | [LIB] `docs/isa/TADD_zh.md` |
| TADDS Auto / Manual 示例 | [LIB] `docs/isa/TADDS_zh.md` |
| TSHRS 示例 | [LIB] `docs/isa/TSHRS_zh.md` |
| TROWSUM / TROWEXPAND / TCVT / TTRANS 示例 | [LIB] 对应 `_zh.md` 页面 |
| TMATMUL Auto / Manual 示例 | [LIB] `docs/isa/TMATMUL_zh.md` |
| MGATHER `set_flag` / `wait_flag` 示例 | [LIB] `docs/isa/MGATHER_zh.md` |
| TASSIGN / SYNCALL 示例 | [LIB] `docs/isa/TASSIGN_zh.md`、`SYNCALL_zh.md` |
| TMUL 的 C++ / IR 两种写法 | [COMMUNITY] `menu/interface_comparison_zh.md` |
| `pto.alloc_tile` / `pto.tshrs` IR 示例 | [COMMUNITY] `ir/resource_binding_ops.md`、`ir/tile_scalar_immediate_ops.md` |
| TADD ASL MUST 语句 | [SPEC] `asl/tile/elementwise-tile-tile/arithmetic/TADD.asl` |
| 第一个完整程序（纸面）教学场景 | 本书组合 | 第 4 章四层数据对象 + 第 7A 章 TADD Auto 示例；非完整 kernel。首次出现在第 7A 章 §7A.8，第 18 章 §18.1 复述骨架作为审查对象 |

## 重要边界与差异

1. **MIRROR 与 SPEC**：MIRROR 是 ASL 的生成镜像；`Reader guide` 非规范；最高权威是 ASL。
2. **LIB 与 MIRROR 类型集合**：MIRROR 是架构接受集合，LIB 的“实现检查”是具体代际的检查范围；两者层次不同。
3. **填充语义**：LIB 的 TADD 页面未展开；MIRROR/ASL 明确默认 `Null`、显式 `Zero/Max/Min`。
4. **MANUAL 交叉引用**：MANUAL 02 §2.5 写“第 11 章”，本地手册的内存顺序章为第 10 章；书中已注明。
5. **事件模型页面缺口**：`docs/coding/Event_zh.md` 不在 LIB 快照内；第 5 章已说明依据与缺口。
6. **COMMUNITY 覆盖范围**：只包含 920 快照的 4 个编程模型页、2 个接口说明页、17 个 IR 页面；其他代际/章节不在本地材料范围内。
7. **指令页统计**：`docs/isa/` 顶层 141 个中文页 = 139 个指令页 + README/约定 2 个参考页；`manifest.yaml` 登记 138 条（`TPARTSEL` 未登记）；头文件 134 个唯一 API。附录 B §B.1 已统一说明四个口径。
8. **规范中文版**：`pto-spec-v0.59.1.0/docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/` 下有 960 个中文页面（arch 77 / block 172 / scalar 494 / tile 217），读契约时优先用中文版。
9. **MIRROR 的 `tile/model/` 共享模型**（98 页）此前未被本书引用，现已在第 3/6/7B/10/11A/11B 章接入（valid-region、definedness、legality、numeric、memory、state、capacity）。
10. **LIB `docs/coding/` 缺口**：LIB 页面引用的 `../coding/cpu_sim_zh.md`、`../coding/Event_zh.md` 不在快照内；第 5 章与第 9 章已标注。

## 版本

SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
