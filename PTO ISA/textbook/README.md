# PTO ISA 入门：从 Tile 心智模型到规范溯源

这是一本依据指定版本的 PTO ISA 材料编写的中文入门教材。教材仓库只保存教材与校验工具，外部材料快照由 `.gitignore` 排除，因此从公开仓库直接克隆时这些目录可能不存在。快照的版本、来源、可访问性和待核实项见 [`SOURCE_MANIFEST.md`](SOURCE_MANIFEST.md)。目标读者具备 C/C++ 基础、了解寄存器/内存/指令/并行等基本概念，但不熟悉 Tile 编程、昇腾 NPU、PTO 汇编或 PTO ISA。

## 版本基线

| 层级 | 本地快照 | 版本标识 |
|---|---|---|
| [SPEC] / [MIRROR] | `../pto-spec-v0.59.1.0/` | v0.59.1.0，commit `a89a53d4…` |
| [LIB] / [MANUAL] | `../pto-isa-v9.2.2/` | v9.2.2，commit `1da1f782…` |
| [COMMUNITY] | `../cann-920-pto-isa/` | CANN 9.2.X（版本码 920） |

三套版本体系分别标注，不强行对齐。

## 审校入口

- [`REVIEW_REPORT.md`](REVIEW_REPORT.md)：基于当前可访问材料的审校报告、修改依据、未解决项和验证结果。
- [`SOURCE_MANIFEST.md`](SOURCE_MANIFEST.md)：原始材料清单及可访问性记录。

## 全书目录

### 导读

- `00-导读.md`：读者定位、版本基线、五层材料、章节地图、阅读路线。

### 第一部分：心智模型（第 1–6 章）

1. `chapters/01-什么是PTO.md`：设计目标、五个架构特征、架构边界、指令族地图。
2. `chapters/02-执行模型.md`：Host/Device/Core、Tile block、SPMD/MPMD、三种顺序、CV Pipe。
3. `chapters/03-状态类型与有效区域.md`：架构状态、类型类别、合法性四维、物理/有效形状、纸面执行。
4. `chapters/04-Tile与GlobalTensor.md`：四层数据对象、GM↔Tile 搬运契约、TLOAD/TSTORE。
5. `chapters/05-同步与事件.md`：RAW/WAR/WAW、event 契约、显式 `set_flag`/`wait_flag` 握手。
6. `chapters/06-内存顺序与一致性.md`：依赖有序一致性、可见性、未指定 vs 实现定义。

### 第二部分：使用指令（第 7A–12 章）

- `chapters/07A-读一条指令页-TADD用法与实现检查.md`：页面阅读法、三个示例、分代约束、三个层次、`TASSIGN` 速览、第一个完整程序（纸面）。
- `chapters/07B-第一次溯源-LIB到MIRROR与ASL.md`：MIRROR 页面结构、block 字段、数据格式、三处层次差异、ASL 的 MUST。
- `chapters/08-逐元素与标量族.md`：TADDS、TSHRS、标量类型来源、A6 语义差异。
- `chapters/09-归约广播与布局变换.md`：TROWSUM、TROWEXPAND、TCVT、TTRANS、CPU_SIM 双架构路径、五步检查法。
- `chapters/10-数据搬运矩阵与复杂运算.md`：TLOAD/TSTORE、TMATMUL、MGATHER、TQUANT、TSORT32。
- `chapters/11A-核内与核间-CV Pipe与TASSIGN与SYNCALL.md`：通信三层次、CV Pipe、TASSIGN、SYNCALL 及其边界。
- `chapters/11B-NPU间通信-选读.md`：TPUT/TGET、异步 DMA、TBROADCAST/TREDUCE（**选读**）。
- `chapters/12-Auto与Manual编程.md`：职责边界、空操作陷阱、可移植规则、反模式、调试流程。

### 第三部分：接口与代际（第 13–15 章）

- `chapters/13-C++与IR两个接口面.md`：定位差异、TMUL 两种写法、命名/类型映射、DPS。
- `chapters/14-硬件代际约束.md`：代际代号对照表、架构接受集合 vs 实现检查、后端画像最小定义、TADD/TSHRS/TLOAD/TMATMUL 代际对比。
- `chapters/15-IR指令族精读.md`：IR 页面读法、`pto.alloc_tile`、`pto.tshrs`（17 页地图见附录 B.4）。

### 第四部分：规范溯源与进阶（第 16–18 章）

- `chapters/16-如何读规范.md`：MIRROR 结构、NDF MUST、DOC 函数、溯源方法系统化。
- `chapters/17-字节码工具链与后端画像.md`：三层契约、验证边界、字节码 v1、画像/一致性等级、形式化内存顺序（**选读**）。
- `chapters/18-综合案例工作坊.md`：知识图谱、十项设计审查清单、找问题练习。

### 附录

- `appendix/A-术语表.md`：全书术语总表（**唯一事实源**）。
- `appendix/B-指令索引.md`：141 个顶层中文页索引（139 指令页 + 2 参考页）。**由 `tools/gen_appendix_b.py` 自动生成，请勿手工编辑**。
- `appendix/C-实验手册.md`：可提交的纸面/代码阅读/规范溯源实验。
- `appendix/D-来源映射.md`：章节级来源总览与代码块来源。
- `appendix/E-常见误解集.md`：常见误解与纠正。
- `appendix/F-缩写与代号.md`：全书缩写、代号与单位速查。
- `appendix/G-练习参考答案.md`：各章练习的要点与依据路径。
- `appendix/H-报错排查路径.md`：从诊断类别到排查步骤。
- `appendix/I-指令选择决策树.md`：从"我要做什么"到候选指令。

### 工具

- `tools/gen_appendix_b.py`：从 `pto-isa-v9.2.2/docs/isa/` 与 `manifest.yaml` 生成附录 B，内含自校验（族统计与表格行数一致、页面集合无遗漏无多余）。
- `tools/build_merged.py`：从分章文件与附录生成 `PTO-ISA-Textbook.md`。
- `tools/verify.py`：全稿一致性校验（术语标签、索引覆盖、缩写覆盖、题号覆盖、模板一致性、交叉引用）。

### 归档

- `_archive/`：已被合并替代的历史文件（`GLOSSARY.md`、`SOURCE_MAP.md`），不再维护，正文不引用。

### 写作计划

- `PLAN.md`：本书的写作计划与章节设计依据。**这是给维护者看的，不是学习内容**；学习请从 `00-导读.md` 开始。

### 知识图谱

- `KNOWLEDGE_GRAPH.md`：节点表、边表、三条学习路径、章节对照。
- `figures/knowledge-graph.svg`：可视化知识图谱。

### 合并版

- `PTO-ISA-Textbook.md`：全书合并版，图片路径已调整为 `figures/`，便于一次性阅读或打印。**由 `tools/build_merged.py` 生成，请勿手工编辑**。

### 图片

`figures/` 下有 19 张 SVG 示意图，覆盖材料层级、架构特征、执行模型、有效区域、数据流、冒险、内存序、TADD 三层、指令族、归约/广播、矩阵数据流、通信、Auto/Manual、C++/IR、硬件代际、IR 页面读法、规范溯源、工具链和知识图谱。

## 阅读顺序

1. 先读第 0 章，了解材料层级与版本。
2. 第 1–6 章建立心智模型：PTO 是什么、谁在执行、状态与有效区域、Tile 与 GlobalTensor、同步、内存顺序。
3. 第 7A 章学会读一条 LIB 指令页，并看到第一个完整程序（纸面）；第 7B 章完成第一次从 LIB 到 MIRROR/ASL 的溯源。
4. 第 8–11 章按指令族学习代表指令（第 11B 章选读）；第 12 章理解 Auto/Manual 与可移植规则。
5. 第 13–15 章学习 C++/IR 接口面与硬件代际约束。
6. 第 16 章系统化规范溯源；第 17 章为工具链选读；第 18 章做综合审查。
7. 附录按需查：F（缩写）、G（练习答案）、H（报错排查）、I（指令选择）、B（指令索引）。

## 材料使用规则

- 正文首先用手册建立概念，再用实现库学习使用，最后用规范确认契约。
- 架构契约来自 `../pto-spec-v0.59.1.0/` 的 `asl/` 与 `docs/`。
- 实现约定来自 `../pto-isa-v9.2.2/docs/isa/` 与 `include/`。
- 硬件代际约束来自 `../cann-920-pto-isa/` 与 LIB 的“实现检查”段。
- 本地材料未覆盖的问题，书中直接写“本地材料未覆盖”，不用预训练知识补全。

## 实验说明

本书采用纸面/代码阅读实验，不依赖编译环境。练习分为概念题、代码阅读、纸面实验、规范溯源四类。所有代码块标注来源；本书不虚构 API、指令名或参数。

## 状态

全书 18 章 + 9 个附录 + 知识图谱已完成。每章含学习目标、先修知识、本章路线图、概念图/类比、核心概念、示例、机制/指令表、常见误解/错误、练习、本章小结、术语增量表、本章来源与版本；模板偏离登记在 `00-导读.md` §0.5.2。

图片为 SVG 示意图，不是规范图；知识图谱是教学组织图，不是架构图。

## 维护约定

1. **单一事实源**：术语只在 `appendix/A-术语表.md` 维护；指令索引只在 `appendix/B-指令索引.md`（脚本生成）；来源映射只在 `appendix/D-来源映射.md`。
2. **改章节先改导航**：章节号或标题变动时，必须同步 `README.md`、`00-导读.md`、`PLAN.md`、`KNOWLEDGE_GRAPH.md`、`appendix/D-来源映射.md`，然后重新运行 `tools/build_merged.py`。
3. **提交前跑校验**：`python tools/verify.py`。缺少被 `.gitignore` 排除的外部快照时，依赖快照的项目会显示 `SKIP`，不能把 `SKIP` 解读为语义已经核验。
4. **不引入本地材料以外的知识**：材料未覆盖就写"本地材料未覆盖"，并说明需要补充哪一层（见 `00-导读.md` §0.4）。
