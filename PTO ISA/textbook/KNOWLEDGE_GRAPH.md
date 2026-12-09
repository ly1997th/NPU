# PTO ISA 知识图谱

本文件把全书概念组织成一张可查、可讲的图。节点是概念，边是学习依赖；材料层（SPEC/MIRROR/LIB/MANUAL/COMMUNITY）在底部提供依据。

![PTO ISA 知识图谱](figures/knowledge-graph.svg)

*图 KG-1：PTO ISA 知识图谱。示意图，非规范。*

## 1. 图谱（Mermaid）

```mermaid
graph TD
  subgraph 基础与执行
    HDC[Host / Device / Core]
    SPMD[SPMD / MPMD]
    AM[Auto / Manual]
    EM[执行模型]
  end
  subgraph 数据与顺序
    TILE[Tile]
    VR[有效区域 Rv/Cv]
    GT[GlobalTensor]
    MV[TLOAD / TSTORE]
    SYNC[同步与事件]
    MO[内存顺序]
    CV[CV Pipe]
  end
  subgraph 指令与接口
    FAM[8 个指令族]
    TADD[TADD]
    IR[IR 17 族]
    CPP[C++ 接口]
  end
  subgraph 材料与治理
    SPEC[SPEC / ASL]
    MIR[MIRROR]
    LIB[LIB]
    MAN[MANUAL]
    COM[COMMUNITY]
    GEN[硬件代际]
    TOOL[字节码 / 工具链 / 后端画像]
  end
  HDC --> EM
  SPMD --> EM
  AM --> EM
  EM --> SYNC
  SYNC --> MO
  TILE --> VR
  GT --> MV
  MV --> TILE
  TILE --> FAM
  VR --> FAM
  FAM --> TADD
  SYNC --> TADD
  MO --> TADD
  CV --> FAM
  TADD --> CPP
  FAM --> IR
  IR --> COM
  CPP --> COM
  MAN --> EM
  MAN --> MO
  LIB --> FAM
  LIB --> TADD
  MIR --> TADD
  SPEC --> MIR
  COM --> GEN
  LIB --> GEN
  MAN --> TOOL
  GEN --> TOOL
```

## 2. 节点表

| 节点 | 含义 | 首次系统讲解 | 主要依据 |
|---|---|---|---|
| Host / Device / Core | 三个概念执行代理 | 第 2 章 | MANUAL 02；COMMUNITY machine_model |
| SPMD / MPMD | 工作映射方式 | 第 2 章 | COMMUNITY execution_model；MANUAL 02 |
| Auto / Manual | 两种编程风格 | 第 2、12 章 | MANUAL 02/07 |
| 执行模型 | 代理、粒度、派发、顺序 | 第 2 章 | MANUAL 02；COMMUNITY execution_model |
| Tile | 片上数据块对象 | 第 1、3 章 | MANUAL 01/03；LIB conventions |
| 有效区域 Rv/Cv | 语义覆盖范围 | 第 3 章 | MANUAL 03；LIB conventions |
| GlobalTensor | 全局张量视图 | 第 4 章 | MANUAL 04；COMMUNITY tile_and_tensor_view |
| TLOAD / TSTORE | GM↔Tile 搬运 | 第 4 章 | MANUAL 04；LIB TLOAD/TSTORE |
| 同步与事件 | 顺序点与依赖 | 第 5 章 | MANUAL 05；LIB conventions/MGATHER |
| 内存顺序 | 可见性与一致性 | 第 6 章 | MANUAL 10 |
| CV Pipe | Cube↔Vector 核内通道 | 第 2、11A 章 | COMMUNITY cv_pipe |
| 8 个指令族 | 指令分类地图 | 第 1、8–11B 章 | MANUAL 06；LIB 指令页 |
| TADD | 逐元素加法参考指令 | 第 7A/7B 章 | LIB TADD；MIRROR/ASL TADD |
| IR 17 族 | IR 层操作地图 | 第 15 章（地图见附录 B.4） | COMMUNITY 17 个 IR 页面 |
| C++ 接口 | 实现库的 C++ 暴露 | 第 7、13 章 | LIB 指令页；COMMUNITY 接口对照 |
| SPEC / ASL | 最高语义权威 | 第 16 章 | pto-spec asl/ |
| MIRROR | ASL 生成镜像 | 第 16 章 | pto-spec docs/ |
| LIB | 实现库使用文档 | 第 7A–11 章 | pto-isa docs/isa |
| MANUAL | 叙事性手册 | 第 1–6、17 章 | pto-isa docs/mkdocs |
| COMMUNITY | IR/接口/代际文档 | 第 13–15 章 | cann-920-pto-isa |
| 硬件代际 | A2/A3/950/A6 等边界 | 第 14 章 | LIB 实现检查；COMMUNITY 元数据 |
| 字节码/工具链/后端画像 | 验证、序列化、能力门控 | 第 17 章 | MANUAL 08/09/11 |

## 3. 关键边与学习含义

| 边 | 含义 | 学习提示 |
|---|---|---|
| Host/Device/Core → 执行模型 | 执行模型建立在三个代理上 | 先分清“谁准备、谁调度、谁执行” |
| Tile → 有效区域 | Tile 的语义只在有效区域内定义 | 先问 Rv/Cv，再看元素公式 |
| GlobalTensor → TLOAD/TSTORE → Tile | 数据从 GM 经视图/分区进入片上 | 先分清“选数据”与“搬数据” |
| 执行模型 → 同步与事件 → 内存顺序 | 顺序与可见性逐层递进 | 先依赖，再事件，最后可见性 |
| Tile/有效区域 → 指令族 → TADD | 指令族建立在 Tile/有效区域上 | 先地图，后代表指令 |
| 同步/内存顺序 → TADD | TADD 也受顺序/可见性约束 | 不要只看数学式子 |
| TADD → C++ 接口 | C++ 是 TADD 的一种接口面 | 不要把接口当契约 |
| 指令族 → IR 17 族 → COMMUNITY | IR 是另一接口面 | C++ 与 IR 对照学 |
| MANUAL → 执行模型/内存顺序 | 手册建立心智模型 | 先手册，后实现库 |
| LIB → 指令族/TADD/代际 | 实现库提供使用与检查 | 实现检查是代际子集 |
| MIRROR → TADD；SPEC → MIRROR | 规范溯源链 | Reader guide 非规范 |
| COMMUNITY/LIB → 硬件代际 | 代际约束来源 | 不要外推到未覆盖代际 |
| MANUAL → 字节码/工具链/后端画像 | 进阶治理 | 理解“单后端能跑≠可移植” |

## 4. 三条学习路径

### 4.1 自学者（推荐顺序）

1. 第 0 章 → 第 1–6 章：建立心智模型。
2. 第 7A 章：学会读一条指令页，并看到第一个完整程序；第 7B 章：完成第一次溯源。
3. 第 8–10 章：按族学代表指令；第 11A 章：核内与核间；第 11B 章（选读）：NPU 间通信。
4. 第 12 章：Auto/Manual 与可移植规则。
5. 第 13–15 章：C++/IR 与代际。
6. 第 16 章：规范溯源。
7. 第 17 章（选读）→ 第 18 章：工具链与综合审查。
8. 附录按需查：F（缩写）、G（练习答案）、H（报错排查）、I（指令选择）。

### 4.2 授课者

- 核心 9 讲：第 1–7B 章 + 第 12 章。
- 指令族专题：第 8–11A 章按需选讲；第 11B 章作为分布式专题。
- 接口/代际专题：第 13–15 章。
- 规范/工具链专题：第 16–17 章。
- 课程设计：第 18 章 + 附录 C 实验。

### 4.3 查证者

1. 先在节点表找到概念 → 章节。
2. 打开该章“本章来源与版本”。
3. 按“LIB → MIRROR → ASL”顺序查证。
4. 若材料未覆盖，记录缺口，不用预训练知识补全。

## 5. 章节—图谱对照

| 章 | 图谱节点 |
|---|---|
| 0 | 材料与治理（全部） |
| 1 | Tile、有效区域、位置-意图、Auto/Manual、事件同步 |
| 2 | Host/Device/Core、SPMD/MPMD、执行模型、CV Pipe |
| 3 | Tile、有效区域、物理/有效形状 |
| 4 | GlobalTensor、TLOAD/TSTORE、Tile |
| 5 | 同步与事件、RAW/WAR/WAW |
| 6 | 内存顺序、可见性 |
| 7A | TADD 用法、C++ 接口、实现检查、三个层次、第一个完整程序 |
| 7B | LIB/MIRROR/SPEC 溯源、block 字段、数据格式 |
| 8 | 8 个指令族中的逐元素/标量 |
| 9 | 归约/广播/布局变换 |
| 10 | 搬运/矩阵/复杂运算 |
| 11A | CV Pipe、TASSIGN、SYNCALL |
| 11B | NPU 间通信（选读） |
| 12 | Auto/Manual、可移植性 |
| 13 | C++ 接口、IR 接口 |
| 14 | 硬件代际、实现检查 |
| 15 | IR 17 族 |
| 16 | SPEC/MIRROR/ASL 溯源 |
| 17 | 字节码/工具链/后端画像 |
| 18 | 全图综合 |

## 6. 使用说明

- 本图谱是教学组织图，不是规范架构图；节点关系用于学习，不替代材料。
- 图中的“边”表示学习依赖，不表示硬件数据流或架构强制关系。
- 新增概念时，同步更新节点表、章节对照和 SVG 图。
