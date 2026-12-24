# PTO ISA 入门：从 Tile 心智模型到规范溯源

> **本文件由 `tools/build_merged.py` 自动生成，请勿手工编辑。**
> 重新生成：在 `textbook/` 下运行 `python tools/build_merged.py`。
> 唯一事实源是 `chapters/` 与 `appendix/` 下的分文件。

这是一本依据指定版本的 PTO ISA 材料编写的中文入门教材。教材仓库不携带被 `.gitignore` 排除的外部快照，因此公开仓库克隆后不能仅凭本文件完成全部语义复核。材料的来源、访问状态和待核实项见 `SOURCE_MANIFEST.md`。目标读者具备 C/C++ 基础、了解寄存器/内存/指令/并行等基本概念，但不熟悉 Tile 编程、昇腾 NPU、PTO 汇编或 PTO ISA。

## 版本基线

| 层级 | 本地快照 | 版本标识 |
|---|---|---|
| [SPEC] / [MIRROR] | `../pto-spec-v0.59.1.0/` | v0.59.1.0，commit `a89a53d4…` |
| [LIB] / [MANUAL] | `../pto-isa-v9.2.2/` | v9.2.2，commit `1da1f782…` |
| [COMMUNITY] | `../cann-920-pto-isa/` | CANN 9.2.X（版本码 920） |

三套版本体系分别标注，不强行对齐。

---

## 第 0 章 如何使用本书

### 0.1 这本书写给谁

本书面向具备 C/C++ 基础、了解寄存器、内存、指令与并行等基本体系结构概念，但没有接触过 Tile 编程、昇腾 NPU、PTO 汇编或 PTO ISA 的读者。你不需要预先了解 ASL，也不需要先成为编译器或后端工程师。

本书的目标不是把你训练成 PTO 规范专家，而是让你建立一套可以继续自学和查证的心智模型：知道 PTO 在解决什么问题，知道一条指令的语义、使用方式和硬件边界分别该去哪里找，知道什么时候该读手册、什么时候该读实现库、什么时候必须回到规范。

### 0.2 全书版本基线

本书只依据本地材料写作，版本基线如下。三套版本体系分别标注，不强行对齐。

| 层级 | 本地快照 | 版本标识 |
|---|---|---|
| [SPEC] / [MIRROR] | `pto-spec-v0.59.1.0/` | v0.59.1.0，commit `a89a53d48f5708328be609fe2e6296ac8bdb4bc2` |
| [LIB] / [MANUAL] | `pto-isa-v9.2.2/` | v9.2.2，commit `1da1f78246fa94e1ab1122ccb593a65750c67b38` |
| [COMMUNITY] | `cann-920-pto-isa/` | CANN 9.2.X（版本码 920） |

pto-spec 的 0.59.x 与 pto-isa 的 9.2.x 属于不同版本体系；本书不会把二者当成同一版本线的两个编号。

### 0.3 本地材料的五个层级

本书会反复使用五个层级标记。它们不是五种“说法”，而是五种不同性质的依据：

| 标记 | 本地材料 | 它回答什么问题 | 本书中的用法 |
|---|---|---|---|
| [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/` | 整体心智模型：执行模型、状态、同步、内存序、编程契约 | 第一部分的主线 |
| [LIB] | `pto-isa-v9.2.2/docs/isa/`、`include/` | 实现库如何暴露和使用指令：C++ 接口、参数、示例、实现检查 | 第二部分的主线 |
| [COMMUNITY] | `cann-920-pto-isa/` | IR 层语义、C++/IR 两个接口面、硬件代际约束 | 第三部分的主线 |
| [MIRROR] | `pto-spec-v0.59.1.0/docs/`（全部子目录，见下） | ASL 的生成镜像：规范的可读派生文档 | 第四部分及每章"深入阅读" |
| [SPEC] | `pto-spec-v0.59.1.0/asl/` | 最高语义权威：指令到底定义了什么行为 | 第四部分，做最终溯源 |

![PTO ISA 材料层级与学习顺序](figures/00-layers.svg)

*图 0-1：五个材料层级与学习顺序。示意图，非规范。*

一条实用规则：**先用手册建立概念，再用实现库学会使用，最后用规范确认契约。** 不要从 ASL 开始读起。

#### 0.3.1 [MIRROR] 的完整子目录清单

`pto-spec-v0.59.1.0/docs/` 下共有 12 个子目录。本书正文主要使用 `arch`、`block`、`scalar`、`tile` 四个，但其余目录在查证时同样可用，不要因为本书没提就认为它们不存在：

| 子目录 | 内容 | 本书使用情况 |
|---|---|---|
| `arch/` | 架构层：`overview`、`state`、`programming-model`、`data-types`、`features`、`dispatch`、`memory-model`、`system-registers` | 第 1/3/6/7/10 章引用 |
| `block/` | 块模型：`model`（schema/operands/faults/commit/lifecycle/memory/state）、`operands`（`B.IOT`/`B.IOR`/`B.IOS`/`B.ASSEMBLE`/`B.SUBVIEW`）、`encoding`（`C.BSTART*`）、`attributes`、`execution` | 第 7B 章引用 |
| `scalar/` | 标量指令族：`agu`、`alu`、`amo`、`bru`、`fsu`、`sys`、`model` | 本书未展开（超出 Tile 教学范围） |
| `tile/` | Tile 指令族：`elementwise-tile-tile`、`tile-scalar-and-immediate`、`reduce-and-expand`、`memory-and-data-movement`、`matrix-and-matrix-vector`、`layout-and-rearrangement`、`irregular-and-complex`、`model` | 第 7A–11 章引用 |
| `virtual-isa/` | `tileop-macro-assembly.md`：Tile 操作的宏汇编形式 | 第 7B 章引用（worked example 的宏形式） |
| `ndf/` | `supplements/`：NDF 契约的补充材料 | 第 16 章参考 |
| `status/` | 决策记录（ADR），如 `decisions/ADR-CUBE-0008-*.md` | 查证设计意图时使用 |
| `governance/` | 规范治理流程 | 本书未使用 |
| `development/` | 规范开发过程材料 | 本书未使用 |
| `releases/` | 版本发布记录 | 核对版本差异时使用 |
| `site/`、`mkdocs/` | 文档站点构建产物 | 本书未使用 |

### 0.4 三类陈述不能混写

本书会严格区分三类陈述：

1. **架构契约**：来自 [SPEC]/[MIRROR]，回答“这条指令在架构上定义了什么行为”。
2. **实现约定**：来自 [LIB]，回答“实现库如何暴露它、要求什么类型和布局、给出什么示例”。
3. **硬件代际约束**：来自 [COMMUNITY] 或 [LIB] 的“实现检查”段，回答“某一代 Ascend/Atlas 支持什么、限制什么”。

三者发生冲突时，以 [SPEC]/[MIRROR] 为准；本书会在"深入阅读"中明确指出差异，不用"通常""可能"把差异抹平。若本地材料没有覆盖某个问题，本书会直接写"本地材料未覆盖"，并说明需要补充哪一层级。

> **权威层级冲突提示**：本地 [MANUAL] 多处写"逐条指令语义仍以 `docs/isa/*_zh.md` 为准"（`01-overview_zh.md` §1.4/§1.5、`06-instructions_zh.md` §6.1、附录 D §D.5），而 [MIRROR] 每页都声明"Exact behavior remains owned by the ASL source"。本书采用后者（[SPEC] > [MIRROR] > [LIB]），完整理由与取舍见第 1 章 §1.4 的"权威层级冲突说明"。

### 0.5 本书的写法

每一章遵循同一条主线：

1. **概念**：为什么需要这个概念，它解决什么问题。
2. **示例**：最小可用示例；代码块标注来源。
3. **练习**：概念题、代码阅读、纸面实验、规范溯源。
4. **溯源**：章末列出关键断言对应的材料层级与路径。

#### 0.5.1 章内固定模板

| 顺序 | 小节 | 是否必需 | 说明 |
|---:|---|:---:|---|
| 1 | 学习目标 | 必需 | 可检验的行为动词，不用"了解""熟悉" |
| 2 | 先修知识 | 必需 | 指向本书具体章节，不用外部资料 |
| 3 | 本章路线图 | 必需 | 预计用时 / 难度 / 关键概念 / 与前后章的关系 |
| 4 | 概念图与类比 | 必需 | 配 SVG 图 + 一句"示意图，非规范" |
| 5 | 核心概念 | 必需 | 术语中英对照 + 动机 |
| 6 | 最小示例 | 必需* | 代码块必须标注来源；*选读章可省，但须显式写"本章无代码示例" |
| 7 | 机制或指令表 | 必需 | 表格用于对照，不用于堆砌 |
| 8 | 常见误解 / 常见错误 | 必需 | 每条给"误解—纠正—依据" |
| 9 | 练习 | 必需 | 概念题 / 代码阅读 / 纸面实验 / 约束核对 / 规范溯源 |
| 10 | 本章小结 | 必需 | 只写可带走的结论 |
| 11 | 术语增量表 | 必需 | 中文—English—定义—首次出现 |
| 12 | 本章来源与版本 | 必需 | 关键断言—层级—路径 |

#### 0.5.2 模板偏离登记

模板允许偏离，但偏离必须在章内显式声明，不能静默缺失。当前登记如下：

| 章 | 偏离项 | 原因 | 处理 |
|---|---|---|---|
| 第 7 章 | 拆为 7A / 7B 两章 | 单章认知负荷过高（原本 370 行 / 41 题） | 7A 讲"读一条 LIB 页"，7B 讲"第一次溯源" |
| 第 11 章 | 拆为 11A / 11B 两章 | 核内/核间与 NPU 间通信是两类问题 | 11B 标为选读 |
| 第 15 章 | 无概念图 | 内容是"IR 页面地图"，本身就是图 | 17 页地图表移入附录 B；正文补一张读法示意图 |
| 第 17 章 | 无代码示例 | 内容是工具链契约，本地材料未提供可运行代码 | 章内显式声明"本章无代码示例" |
| 第 18 章 | 用"知识图谱"替代概念图 | 本章本身就是综合 | 保留，并补一句说明 |

新增或修改章节时，如果要偏离模板，请在本表登记一行。

### 0.6 章节地图

| 部分 | 章 | 主题 | 主源 | 预计用时 |
|---|---|---|---|---|
| 导读 | 0 | 如何使用本书与版本基线 | 本地快照说明 | 20 分钟 |
| 第一部分：心智模型 | 1 | PTO 是什么 | MANUAL 01；COMMUNITY machine_model | 40 分钟 |
| | 2 | 执行模型（含 IR 片段最小读法） | MANUAL 02；COMMUNITY execution_model | 60 分钟 |
| | 3 | 状态、类型与有效区域 | MANUAL 03；LIB conventions；MIRROR `tile/model/shape` | 60 分钟 |
| | 4 | Tile 与 GlobalTensor | MANUAL 04；COMMUNITY tile_and_tensor_view | 60 分钟 |
| | 5 | 同步与事件 | MANUAL 05；LIB conventions | 60 分钟 |
| | 6 | 内存顺序与一致性 | MANUAL 10 | 60 分钟 |
| 第二部分：使用指令 | 7A | 读一条指令页：TADD 用法与实现检查 | LIB TADD；手册附录 B/C | 60–90 分钟 |
| | 7B | 第一次溯源：LIB → MIRROR → ASL | MIRROR TADD；SPEC TADD.asl；`docs/block/`、`docs/arch/data-types/` | 90–120 分钟 |
| | 8 | 逐元素与标量族 | LIB 指令页；COMMUNITY IR | 60 分钟 |
| | 9 | 归约、广播与布局变换 | LIB 指令页 | 75 分钟 |
| | 10 | 数据搬运、矩阵与复杂运算 | LIB 指令页 | 75 分钟 |
| | 11A | 核内与核间：CV Pipe、TASSIGN、SYNCALL | LIB 指令页；COMMUNITY cv_pipe；MIRROR `arch/state`、`arch/features` | 60–90 分钟 |
| | 11B | NPU 间通信（**选读**） | LIB `docs/isa/comm/` | 45–60 分钟 |
| | 12 | Auto 与 Manual 编程 | MANUAL 07；LIB 示例 | 60 分钟 |
| 第三部分：接口与代际 | 13 | C++ 与 IR 两个接口面 | COMMUNITY 接口说明 | 60 分钟 |
| | 14 | 硬件代际约束（含代号对照表） | LIB 实现检查；COMMUNITY 元数据；MANUAL 11 | 60 分钟 |
| | 15 | IR 页面怎么读 | COMMUNITY IR 页面（地图见附录 B.4） | 45–60 分钟 |
| 第四部分：规范溯源 | 16 | 如何读规范（进阶） | MIRROR、ASL | 60 分钟 |
| | 17 | 字节码、工具链与后端画像（**选读**） | MANUAL 08/09/11；MIRROR `arch/memory-model` | 90 分钟 |
| | 18 | 综合案例工作坊 | 全部层级 | 90 分钟 |

**总时长估计**：必修路径（第 0–16 章 + 第 18 章）约 16–20 小时；加上选读与附录约 22–26 小时。

### 0.7 阅读路线

- **自学者**：按章顺序读。第 1–6 章建立模型，第 7A 章学会读一条指令并看到第一个完整程序，第 7B 章完成第一次溯源，之后按兴趣进入指令族和规范。遇到不认识的缩写先查附录 F；做完练习后对照附录 G；看到报错先查附录 H。
- **授课者**：第一部分全部讲；第二部分必修第 7A、7B、8、9、12 章，第 10、11A 章选讲，第 11B 章作为专题；第三、四部分作为专题或选读。附录 C 的 6 个综合实验可作为课程作业（含评分标准）。
- **查证者**：直接看每章末尾的"本章来源与版本"，再按路径回到原文。规范参考文档有中文版（`pto-spec-v0.59.1.0/docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/`），优先用中文版。
- **只想解决具体问题的人**：附录 I（指令选择决策树）→ 附录 B（指令索引）→ 对应指令页 → 附录 H（报错排查）。


### 0.8 本书约定

- `Tile`：片上固定大小的数据块对象；具体类型与用法见 [LIB]。
- `GM`：global memory，全局内存；通过 `GlobalTensor` 等视图访问。
- `Rv` / `Cv`：有效行数 / 有效列数；语义只在有效区域内定义。
- `Auto` / `Manual`：PTO 支持的两种编程风格；前者更多依赖工具链补全放置与同步，后者由程序员显式控制。
- 代码块若未特别说明，均逐字引自标注的本地材料；本书不虚构 API、指令名或参数。
- 纸面实验不需要编译环境；你只需要纸、笔和本书给出的材料路径。
- **索引从 0 开始**：本书所有纸面实验与示例中的行列索引、偏移、block 编号都从 0 开始。

### 0.9 遇到问题先查哪里

| 你遇到的问题 | 先查 |
|---|---|
| 不认识的大写代号 / 缩写（如 `UB`、`MTE2`、`A5`、`FFTS`） | **附录 F** 缩写与代号 |
| 某个概念的定义与首次讲解位置 | **附录 A** 术语表 |
| 这条指令是什么、有哪些页面 | **附录 B** 指令索引（脚本生成，含 IR 页面地图） |
| 我要做 X，该用哪条指令 | **附录 I** 指令选择决策树 |
| 看到一条报错 / 结果不对 | **附录 H** 报错排查路径 |
| 做完练习想对答案 | **附录 G** 练习参考答案 |
| 这个说法属于哪一层（架构契约 / 实现约定 / 代际约束） | 第 7A 章 §7A.7.1 + 第 14 章 §14.1 |
| 两个页面说法不一致 | 第 1 章 §1.4 权威层级冲突说明 + 第 16 章 §16.5.2 |
| 材料里根本没写 | 写"本地材料未覆盖"，说明需要补哪一层；不要用常识补全 |
| 想找可提交的综合作业 | **附录 C** 实验手册（含评分标准） |

**最常用的一条**：不认识的缩写先查附录 F，不要猜。本地材料对很多代号（如 `A5`/`A6`/`FFTS`/`SDMA`）**没有给出全称或型号对应**，附录 F 会明确标出哪些是"材料未定义"。

### 本章小结

本书的起点不是 ASL，而是手册建立的整体模型；实现库负责“怎么用”，社区文档负责“IR 与代际边界”，规范负责“最终契约”。记住这条顺序，后面的章节才不会把实现约定误当成架构契约。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 虚拟指令集架构 | Virtual ISA (VISA) | 由架构定义、可在不同实现上保持可观察语义的指令集契约 | 第 0 章 |
| Tile | Tile | 片上固定大小的数据块对象，带形状、有效区域、位置与布局属性 | 第 0 章 |
| 全局内存 | Global Memory (GM) | 片外可寻址内存，通过全局张量视图访问 | 第 0 章 |
| 有效区域 | Valid Region | 指令语义实际覆盖的行列范围，记作 `Rv × Cv` | 第 0 章 |
| 自动模式 | Auto Mode | 工具链承担更多放置、顺序与调度推导的编程风格 | 第 0 章 |
| 手动模式 | Manual Mode | 程序员显式控制放置、同步与顺序的编程风格 | 第 0 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| 版本基线与 commit | [SPEC]/[LIB] | `pto-spec-v0.59.1.0/SNAPSHOT.json`；`pto-isa-v9.2.2/SNAPSHOT.json` |
| 材料层级与本地区域 | 本地快照 | `PTO ISA/README.md`、各层 `SNAPSHOT.json` |
| 回答契约与层级标记 | 本地约定 | `PTO ISA/AGENT_PROMPT.md` |
| 章节顺序与教学主线 | 本书设计 | 本文件与 `textbook/PLAN.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 1 章 PTO 是什么：从通用指令到 Tile 虚拟 ISA

### 学习目标

读完本章，你应该能够：

1. 用自己的话解释 PTO 的四条设计目标。
2. 说出 PTO 的五个架构特征，并说明“有效区域优先”意味着什么。
3. 区分“架构定义”与“实现定义”。
4. 列出 PTO 的八个指令族，并各举一个指令例子。
5. 知道遇到一个 PTO 问题时，应该先查手册、实现库还是规范。

### 先修知识

- 知道寄存器、内存、指令、函数调用等基本概念。
- 知道矩阵乘法、逐元素加法等基本数值运算。
- 不需要了解昇腾硬件、ASL 或编译器后端。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 40 分钟 |
| 难度 | ★☆☆ |
| 关键概念 | 虚拟 ISA、四条设计目标、五个架构特征、架构边界、权威来源冲突、8 个指令族 |
| 与前章的关系 | 第 0 章给了五层材料与版本基线；本章第一次说"PTO 是什么" |
| 与后章的关系 | 第 2 章讲"谁在执行"，第 3 章讲"状态与有效区域"，第 7A 章把本章的指令族地图落到第一条指令 |

本章是全书唯一一章会**显式处理材料冲突**的地方（§1.4 的权威层级冲突说明）。如果你只想快速上手，可以先读 §1.2、§1.5、§1.7，§1.4 等需要查证时再回来。

### 概念图与类比

可以把一次 PTO 计算想象成一条工厂流水线：

- **Tile** 是流水线上的一托盘零件，不是单个零件。
- **有效区域** 是这托盘里“真正装了零件”的那一块；托盘边缘可能还有空格。
- **位置-意图角色** 说明这托盘零件准备送到哪个工位（矩阵乘、向量运算、累加器等）。
- **事件与同步** 是工位之间的交接信号：上一道工序完成，下一道才能开始。

![PTO 的五个架构特征与边界](figures/01-architecture.svg)

*图 1-1：Tile、有效区域、位置-意图、双编程模型、事件同步，以及架构边界。示意图，非规范。*

这个类比只帮助你建立直觉，不构成规范。真正的语义以本地材料为准。

### 1.1 为什么需要 PTO

PTO 是一个虚拟指令集架构（Virtual ISA，VISA）。它的设计目标不是“再发明一套汇编”，而是解决四个问题（MANUAL 第 1 章 §1.1）：

1. **在硬件代际演进中提供稳定架构契约**：不同代 Ascend/Atlas 硬件的微结构会变，但程序希望保持可观察语义。
2. **以 Tile 为中心定义语义，并显式定义有效区域行为**：计算不再以单个标量为中心，而是以数据块为中心；块内哪些元素有效必须说清楚。
3. **明确区分“架构定义”与“实现定义”**：哪些行为是架构保证的，哪些只是某个后端的实现选择，不能混为一谈。
4. **在内建接口、IR 与后端代码生成之间建立可验证桥接**：同一条指令可以在 C++ 内建接口、IR 和机器代码之间保持语义对应。

对初学者来说，最重要的是第 2 条和第 3 条：**Tile 与有效区域是 PTO 的一等对象；架构与实现必须分开读。**

### 1.2 PTO 的五个架构特征

MANUAL 第 1 章 §1.2 把 PTO 与通用 GPU ISA 的差异概括为五个“一等架构对象”：

| 特征 | 含义 | 初学者需要记住什么 |
|---|---|---|
| **Tile 为主计算单位** | 指令语义定义在 Tile 域上，而不是单个元素上 | 先问“这条指令吃几个 Tile”，再问“每个元素怎么算” |
| **有效区域优先** | `Rv`（有效行）/`Cv`（有效列）定义架构计算的覆盖范围 | 有效区域之外的值默认没有语义，除非指令另有说明 |
| **位置-意图模型** | `Mat/Left/Right/Acc/Bias/Scale` 等类型参与合法性约束 | Tile 不只是“一块内存”，它还带有“准备给谁用”的角色 |
| **双编程模型** | Auto 与 Manual 都是架构层公民 | Auto 不是“没有规则”，Manual 也不是“绕过规则” |
| **事件中心同步** | 顺序通过事件与 event synchronization 显式表达 | 文本相邻不等于执行有序；顺序要由依赖和同步建立 |

#### 1.2.1 什么是“位置-意图模型”

同样是 16×16 的浮点 Tile，放在不同位置、准备给不同执行部件使用时，合法性可能不同。PTO 用 `Mat/Left/Right/Acc/Bias/Scale` 这类角色来描述“这个 Tile 在指令中扮演什么位置”。这样，合法性检查就不只是看“类型对不对”，还要看“这个位置能不能接受这种 Tile”。

本书后续会用具体指令说明这些角色，这里先记住：**Tile 的合法性是多个维度的组合，不是单一类型检查。**

### 1.3 架构边界：什么由 PTO 定义，什么不由 PTO 定义

MANUAL 第 1 章 §1.3 给出了清晰的边界。

**架构层定义：**

- 有效区域内可观察的指令结果；
- 必须满足的顺序与同步语义；
- 对用户和工具链可见的合法性边界。

**架构层不定义：**

- 微架构调度细节；
- 片上布局的具体实现；
- 后端特定优化策略。

后端差异必须以“实现定义约束”的形式记录。这句话很重要：当你看到“某个后端支持某种布局/类型”时，要先判断它是架构契约还是实现约束。前者去 [SPEC]/[MIRROR] 找，后者去 [LIB]/[COMMUNITY] 找。

### 1.4 权威来源：三种材料怎么配合

MANUAL 第 1 章 §1.4 指出，PTO 的权威来源包括：

- 单条指令语义：PTO ISA 参考（实现库的 `docs/isa/`）；
- 公共 API 签名：`include/pto/common/pto_instr.hpp`；
- 手册本身：把上述来源组合成完整的虚拟 ISA 契约。

但本书还要再往前推一层：**实现库的 `docs/isa/` 是"实现库如何暴露和使用指令"，不是最高语义权威。** 真正定义"这条指令在架构上做了什么"的，是 [SPEC] 的 ASL 及其 [MIRROR] 镜像。实现库的页面会告诉你 C++ 签名、支持的类型、示例和实现检查；这些非常重要，但它们属于"实现约定"。

> **权威层级冲突说明（必读）**
>
> 本地材料对"逐条指令语义的最高权威"有两种说法，本书必须显式交代，不能含糊过去：
>
> | 说法 | 出处 | 原文要点 |
> |---|---|---|
> | `docs/isa/*_zh.md` 是逐条语义权威 | [MANUAL] `01-overview_zh.md` §1.4、§1.5；`06-instructions_zh.md` §6.1；`appendix-d-instruction-family-matrix_zh.md` §D.5 | "逐条指令语义仍以 `docs/isa/*_zh.md` 为准" |
> | ASL 拥有最终行为 | [MIRROR] 每页 `Reader guide` 抬头；`GENERATED FROM` / `Normative ASL source` 元数据 | "Exact behavior remains owned by the ASL source and generated contract on this page." |
>
> **本书的取舍**：采用第二种，即 [SPEC] ASL > [MIRROR] > [LIB]。理由有三条：
>
> 1. [MIRROR] 页面是 ASL 的生成产物，页面自己声明行为归 ASL 所有；一个派生文档不可能比它的源更权威。
> 2. [LIB] 页面在多处存在覆盖缺口（已核实：TADD 的填充语义、编码类、故障条件在 LIB 页面均未展开），这些缺口只能在 [MIRROR]/[SPEC] 补齐。
> 3. [MANUAL] 的说法可以理解为"在实现库文档体系内部，`docs/isa/` 是逐条语义入口"；它与"ASL 是跨仓库的规范源头"并不必然互斥。
>
> **实践建议**：查"怎么用 / 某代际支持什么"→ 先看 [LIB]；查"架构上到底定义了什么"→ 必须回到 [MIRROR]/[SPEC]。如果你在别处看到"`docs/isa/` 是权威"的说法，不要认为本书写错了——这是本地两套材料之间的真实差异，第 7B 章 §7B.6 与第 16 章会用 TADD 的填充语义做一次完整演示。

因此本书的阅读顺序是：

1. 先用 [MANUAL] 建立整体模型；
2. 再用 [LIB]/[COMMUNITY] 学会使用与硬件边界；
3. 最后用 [SPEC]/[MIRROR] 做规范溯源。

### 1.5 指令族地图

MANUAL 第 6 章 §6.2 把 PTO 指令族分为八类。先建立这张地图，后面学具体指令时才不会迷路：

| 指令族 | 典型指令 | 一句话说明 |
|---|---|---|
| 同步与资源绑定 | `SYNCALL`、`TASSIGN` | 建立顺序点，或把 Tile 绑定到确定的片上位置 |
| Tile-Tile 逐元素运算 | `TADD`、`TSUB`、`TMUL` | 两个 Tile 逐元素计算 |
| Tile-标量 / Tile-立即数运算 | `TADDS`、`TMULS`、`TSHRS` | 一个 Tile 与标量/立即数逐元素计算 |
| 轴归约与扩展 | `TROWSUM`、`TCOLSUM`、`TROWEXPAND` | 沿行/列归约，或把一行/一列广播开 |
| 内存操作 | `TLOAD`、`TSTORE`、`MGATHER` | GM 与 Tile 之间搬运，含索引访存 |
| 矩阵乘与 GEMV | `TMATMUL`、`TGEMV` | 矩阵乘矩阵、矩阵乘向量 |
| 数据搬运与布局变换 | `TEXTRACT`、`TINSERT`、`TTRANS` | 在 Tile 域内做抽取、插入、转置等 |
| 不规则/复杂操作 | `TSORT32`、`TQUANT`、`TPARTADD` | 排序、量化、部分归约等特种操作 |

这张表只是地图，不是完整清单。本地 [LIB] 快照的 `docs/isa/` 顶层包含 141 个中文页（不含 `comm/` 子目录），其中 139 个是指令页，另有 `README_zh.md` 与 `conventions_zh.md` 两个参考页；后续章节会按族选代表精讲，附录 B 给出全量索引（脚本生成，含四个计数口径说明）。

#### 1.5.1 三套指令族分类对照（必读）

本地材料里有**三套不同的指令族分类**，本书与附录 B 分别采用了其中两套。不了解这一点会一直困惑"到底有几个族"。

| 出处 | 分类数 | 分类清单 |
|---|---:|---|
| [MANUAL] `06-instructions_zh.md` §6.2（**本章采用**） | **8** | 同步与资源绑定；Tile-Tile 逐元素运算；Tile-标量与 Tile-立即数运算；轴归约与扩展运算；内存操作（GM↔Tile 与索引变体）；矩阵乘与 GEMV 运算；数据搬运与布局变换；不规则/复杂操作 |
| [LIB] `docs/isa/README_zh.md`（**附录 B 采用**） | **10** | 同步；手动/资源绑定；逐元素（Tile-Tile）；Tile-标量/Tile-立即数；轴归约/扩展；内存（GM↔Tile）；矩阵乘；数据搬运/布局；复杂指令；**核间通信** |
| [MANUAL] `01-overview_zh.md` §1.5 | 7 | 同步与资源绑定；逐元素与标量/Tile 运算；归约/扩展运算；内存搬运与索引内存操作；矩阵/向量矩阵运算；布局与数据搬运变换；不规则与复杂操作 |

**两条必须记住的差异**：

1. **LIB 的 10 类把"同步"与"手动/资源绑定"拆开**（MANUAL 的 8 族把它们合成"同步与资源绑定"）。所以"8 族"与"10 类"不是矛盾，是拆分粒度不同。
2. **"核间通信"（`TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`）只出现在 LIB 的 10 类里**，不在 MANUAL 的 8 族/7 类中。第 11B 章讲的正是这一族；如果你按 8 族去找通信指令，会找不到。

**实践建议**：查"某条指令属于哪一族"用**附录 B**（LIB 10 类，与指令页一致）；理解"架构层怎么划分指令族"用**本章的 8 族**（MANUAL 06 §6.2）。


### 1.6 机器模型预览：Tile 总是和“位置”绑在一起

COMMUNITY 的《PTO 机器模型》给出了三个概念层：

- **Host**：编译、准备参数、提交任务、回收结果；
- **Device**：把 tile 级工作映射到执行资源，并维护可观察顺序；
- **Core**：执行单个 tile 指令序列，是最小的逻辑执行代理。

在 Core 上，常见的逻辑执行部件包括 cube（矩阵计算）、vector（逐元素、归约、搬运）、scalar/fix（控制、辅助计算、部分同步）、memory（全局与片上搬运）。这些名字不要求与底层硬件单元一一对应，但在 PTO 中有明确的语义边界。

机器模型中的存储也不是一块统一内存，而是一组具名逻辑域：`GM`、`MAT`、`LEFT`、`RIGHT`、`ACC`、`BIAS`、`VEC`。典型数据流包括：

- `GM -> VEC`
- `GM -> MAT -> LEFT/RIGHT/BIAS`
- `ACC -> GM`
- `VEC -> GM`

这解释了一个初学者容易忽略的点：**PTO 的 Tile 不是一个脱离资源背景的抽象值，而是始终与机器模型中的位置绑定。** 同一份数据从 GM 搬到 VEC，再搬到 MAT，可能对应不同的 Tile 对象和不同的合法性约束。

### 1.7 最小的心智模型

先看一条最简单的逐元素指令 TADD。实现库给出的数学语义是（LIB `docs/isa/TADD_zh.md`）：

> 对每个元素 `(i, j)` 在有效区域内：`dst[i,j] = src0[i,j] + src1[i,j]`。

这句话包含三个关键信息：

1. **它是逐元素的**：每个位置独立计算；
2. **它只在有效区域内成立**：有效区域之外没有定义；
3. **它有三个 Tile 操作数**：两个源、一个目的。

到了第 7A 章你会看到，这条看似简单的指令还带着类型、布局、有效区域、代际支持等一整套约束。这就是 PTO 的学习方式：**先抓住语义骨架，再逐层加上合法性约束。**

### 1.8 常见误解

> **常见误解 1：PTO 是一种硬件 ISA。**
> PTO 是虚拟指令集架构（Virtual ISA）。MANUAL 第 1 章明确把“微架构调度细节、片上布局实现、后端优化策略”排除在架构定义之外；具体硬件如何实现是后端画像的问题。

> **常见误解 2：Tile 就是一个大寄存器。**
> Tile 带有元素类型、物理形状、有效区域、位置-意图角色、布局/对齐等属性；它的合法性是多维度的，不是“放得下就行”。

> **常见误解 3：Auto 模式没有规则。**
> Auto 只是把放置、顺序、调度更多地交给工具链推导；生成代码仍然必须保持虚拟 ISA 语义。Auto 与 Manual 都是架构层公民（MANUAL 第 1 章 §1.2、第 7 章）。

> **常见误解 4：C++ 接口就是架构契约。**
> C++ 内建接口是实现库的暴露方式；它回答“怎么调用”，不回答“架构上必须怎样”。架构契约要回到 [SPEC]/[MIRROR]。

### 练习

#### 概念题

1. 用三句话解释 PTO 的四条设计目标。
2. 为什么“有效区域优先”对 Tile 编程特别重要？如果一条指令不说明有效区域，会带来什么问题？
3. 架构层定义什么、不定义什么？各举两个例子。

#### 代码阅读

打开 `pto-isa-v9.2.2/docs/isa/TADD_zh.md`，回答：

1. 哪一部分是 C++ 内建接口？
2. 哪一部分是“实现检查”，也就是硬件代际约束？
3. 哪一部分是数学语义？

#### 纸面实验

假设一个 Tile 的物理形状是 16×16，但有效区域是 8×8。执行 TADD 后，哪些位置的 `dst` 有定义？哪些位置没有定义？如果指令没有声明有效区域外的填充行为，你应该假设那些位置是什么？

#### 规范溯源

打开 `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`，找到：

1. `GENERATED FROM` 指向哪个 ASL 文件？
2. `Normative ASL source` 指向哪个路径？
3. 页面中的 `Reader guide` 是规范性内容还是非规范性解释？

### 本章小结

- PTO 是面向 Tile 编程的虚拟 ISA，目标是跨代稳定、有效区域优先、架构与实现分离、接口/IR/后端可验证桥接。
- 五个架构特征是 Tile、有效区域、位置-意图、双编程模型、事件中心同步。
- 架构定义可观察结果、顺序同步和合法性边界；不定义微架构调度、片上布局实现和后端优化。
- 实现库回答“怎么用”，规范回答“架构上是什么”；两者不能混写。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| PTO | Parallel Tile Operation | Ascend CANN 定义的面向 Tile 编程的虚拟指令集架构 | 第 1 章 |
| 位置-意图模型 | Position-Intent Model | 用 `Mat/Left/Right/Acc/Bias/Scale` 等角色参与 Tile 合法性约束的模型 | 第 1 章 |
| 架构契约 | Architectural Contract | 架构保证的可观察行为、顺序与合法性边界 | 第 1 章 |
| 实现定义 | Implementation-Defined | 由具体后端决定、但不得改变架构可观察语义的行为 | 第 1 章 |
| 事件同步 | Event Synchronization | 用事件在生产者/消费者之间建立顺序点的机制 | 第 1 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| PTO 全称与定位 | [COMMUNITY] | `cann-920-pto-isa/docs/PTO-ISA-Header-and-Library-Description_zh.md` |
| 四条设计目标 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/01-overview_zh.md` §1.1 |
| 五个架构特征 | [MANUAL] | 同上 §1.2 |
| 架构边界 | [MANUAL] | 同上 §1.3 |
| 权威来源 | [MANUAL] | 同上 §1.4 |
| 八个指令族 | [MANUAL] | `06-instructions_zh.md` §6.2 |
| Host/Device/Core、存储域、数据流 | [COMMUNITY] | `cann-920-pto-isa/docs/programming_model/machine_model.md` |
| TADD 数学语义 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md` |
| TADD 镜像来源标记 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 2 章 执行模型：谁在执行，顺序从哪里来

### 学习目标

读完本章，你应该能够：

1. 说明 Host、Device、Core 三个概念代理各自负责什么。
2. 解释为什么 PTO 程序不能按“单线程顺序程序”来理解。
3. 区分文本顺序、数据依赖顺序和同步顺序。
4. 说明 SPMD 与 MPMD 的区别，以及 `block_idx` / `subblock_idx` 的用途。
5. 说明 Auto 与 Manual 在同步和放置上的职责分工。
6. 判断什么时候需要使用 CV Pipe，什么时候不需要（完整讲解在第 11A 章）。
7. 读懂一个最小 IR 片段的 `%x =`、`ins(...)`、`outs(...)` 与 `!pto.*<...>` 类型。

### 先修知识

- 第 1 章的 Tile、有效区域、架构边界。
- 了解“并发”“依赖”“生产者/消费者”这些基本概念即可。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | Host/Device/Core、Tile block、SPMD/MPMD、三种顺序、架构可见顺序域、IR 片段最小读法 |
| 与前章的关系 | 第 1 章说"PTO 是什么"；本章说"谁在执行、顺序从哪来" |
| 与后章的关系 | 第 5 章把"顺序"落到事件同步，第 6 章落到内存可见性；第 11A 章展开 CV Pipe |

**本章有一个 5 分钟的 IR 片段最小读法**（§2.4.1 末尾的引用块）。后面章节会零星出现 IR 片段，先掌握那三句话就够用，完整内容在第 13 章。

### 概念图与类比

把 PTO 执行想象成一家餐厅：

- **Host** 是前台：接单、准备菜单和原料、把订单交给后厨、最后把菜交给客人。
- **Device** 是后厨调度员：决定哪些订单先做、哪些可以并行、哪些要等前一道工序。
- **Core** 是具体工位：真正切菜、炒菜、装盘。
- **Tile block** 是一张订单里的一个任务包；没有依赖的任务包可以同时做，也可以换顺序做。

![Host、Device、Core 与 Tile block](figures/02-execution.svg)

*图 2-1：三个概念代理、Tile block 与 Core 上的逻辑执行部件。示意图，非规范。*

调度员可以改变做菜顺序，但不能让“还没切好的菜”直接下锅。PTO 保证的是**可观察结果不被破坏**，而不是固定调度顺序。

### 2.1 为什么不能按单线程程序理解

COMMUNITY 的《PTO 执行模型》开篇就指出：PTO 的执行模型不是“单线程顺序程序”的直接映射，而是把函数、执行域、数据依赖和同步关系共同组织成一个可分析的并发执行模型。PTO 只承诺保持程序的可观察语义，不把某一种具体调度细节写死在 C++/IR 语义里。

这句话可以拆成三层：

1. 程序里不只有“一条接一条的指令”，还有函数、执行域、Tile、view、event 等对象。
2. 不同执行域（例如矩阵计算和向量计算）可以并行推进。
3. 只要数据依赖、事件依赖和显式同步没有被破坏，内部调度可以变化。

### 2.2 三个概念代理：Host、Device、Core

MANUAL 第 2 章 §2.2 把抽象 PTO 机器分为三个概念代理：

| 代理 | 职责 | 初学者要记住的边界 |
|---|---|---|
| **Host machine** | 准备负载、提交执行、管理全局资源 | Host 不直接算 Tile；它决定“送什么程序、带什么参数、什么时候提交” |
| **Device machine** | 在执行资源间调度 Tile 程序 | Device 可以把独立工作并行、乱序、映射到不同资源 |
| **Core machine** | 执行 Tile/标量指令和同步原语 | Core 是最小的逻辑执行代理，负责真正的指令流 |

实现可以在内部采用不同的映射，但必须保持架构可见行为一致。也就是说，三个代理是**逻辑概念**，不是要求每个芯片都长成这三层。

COMMUNITY 的《PTO 机器模型》进一步补充了每一层的细节：

- **Host** 负责构造或加载 PTO 程序、触发编译/缓存、准备 kernel 参数与全局内存对象、组织 tile 图/任务图、向一个或多个设备实例提交任务并等待完成。Host 视角并不要求文档规定统一的宿主 API；它强调的是职责边界。
- **Device** 把工作拆成多个 tile block。每个 block 处理一部分输入/输出区域，拥有自己的 block 标识，可以与其他独立 block 并行执行。混合执行模型下还会区分 `block_idx` 与 `subblock_idx`。
- **Core** 不只是执行 tile 算子，还包含标量控制能力：控制流、地址计算、事件与同步协调。Core 上常见的逻辑执行部件包括 cube、vector、scalar/fix、memory。

#### 2.2.1 为什么 Tile 总是和“位置”绑在一起

COMMUNITY 的机器模型把存储描述为一组具名逻辑域：`GM`、`MAT`、`LEFT`、`RIGHT`、`ACC`、`BIAS`、`VEC`。这些域共同决定：

- 数据当前位于哪一层资源；
- 哪些搬运路径是合法的；
- 哪些计算 op 可以消费该对象；
- 哪些读写组合可能引入同步需求。

因此，PTO 中的 Tile 不是脱离资源背景的抽象值，而是始终与机器模型中的位置绑定。后面读 `TLOAD`/`TSTORE` 和矩阵指令时，这个观点会反复出现。

### 2.3 程序粒度：Tile 程序

MANUAL 第 2 章 §2.3 把 PTO 程序描述为：

- 程序是对 tile、scalar、memory、event 值进行操作的有序指令序列；
- 执行单元可以并发处理相互独立的 Tile 程序；
- 可见顺序必须遵循数据依赖与显式同步语义。

注意“有序指令序列”和“并发处理”并不矛盾：每个 Tile 程序内部有顺序，但多个独立程序之间可以并发。PTO 不要求你把整个设备看成一个巨大的顺序执行器。

### 2.4 派发与调度：SPMD 与 MPMD

MANUAL 第 2 章 §2.4 规定：调度策略属于实现定义，但受架构规则约束：

- 独立工作可以乱序并行执行；
- 有依赖的工作必须满足要求的 happens-before 关系；
- 后端/运行时可以采用 SPMD、MPMD 或混合派发模型。

COMMUNITY 的《PTO 执行模型》给出了更具体的编程视角。

#### 2.4.1 编译单元、函数单元、执行域

- **编译单元**：C++ 中对应源文件/翻译单元，IR 中对应 `module`，承载函数、符号和顶层属性。
- **函数单元**：C++ 中为普通函数，IR 中为 `func.func`，承载输入参数、tile/view/pipe/event 对象、控制流与顺序结构。
- **执行域**：很多 PTO 程序区分不同执行域，例如 cube 路径负责矩阵计算，vector 路径负责逐元素与搬运。

两种接口形态对执行域的处理不同：

- **C++ 内建接口**：执行域由编译器根据所用操作自动推断。例如使用 `TMATMUL` 走 cube 路径，使用 `TADD` 走 vector 路径，用户无需显式声明。
- **IR 操作**：执行域需要显式标记，通过 `pto.section.cube` / `pto.section.vector` 或等价的 `kernel_kind` 函数属性进入。

这解释了一个常见困惑：为什么同一段算法在 C++ 和 IR 里的"组织方式"看起来不同。C++ 把执行域推断藏在编译器里，IR 则把它显式写出来。

> **IR 片段最小读法（本章只需这 5 分钟）**
>
> 本章和后面几章会零星出现 IR 片段。完整的 IR 接口在第 13 章讲，这里只给"能读懂"的最小规则：
>
> | 语法 | 含义 |
> |---|---|
> | `%x = ...` | 定义一个 SSA 值 `x`。同一个块内一个名字只定义一次 |
> | `pto.get_block_idx` | 一个 `pto.*` 操作。命名规则：C++ 的 `TADD` → IR 的 `pto.tadd`（PascalCase 转小写加 `pto.` 前缀） |
> | `ins(%a, %b : T1, T2)` | 输入操作数及其类型。冒号后面是类型列表 |
> | `outs(%c : T3)` | 输出操作数及其类型。**IR 的计算/搬运类操作把结果写进 `outs(...)`，不返回 SSA 值**（DPS，目标传递风格） |
> | `!pto.tile_buf<...>` | Tile 的 IR 类型，尖括号里是属性：`loc`（位置）、`dtype`、`rows`/`cols`（物理形状）、`v_row`/`v_col`（有效区域）、`blayout`/`slayout`（布局）、`fractal`、`pad` |
> | `!pto.tensor_view<...>` / `!pto.partition_tensor_view<...>` | 全局张量视图 / 张量分区 |
> | `i64 to index` | 类型转换，`index` 是 MLIR 的索引类型 |
> | `//` 或 `;` | 注释 |
>
> 记住三句话就够了：**`%x =` 是定义；`ins(...)` 是输入、`outs(...)` 是输出；`!pto.xxx<...>` 是类型。** 遇到看不懂的片段，先找这三样，其余细节到第 13 章再补。

#### 2.4.2 SPMD

SPMD（Single Program, Multiple Data）表示所有参与执行的 block 运行同一份 kernel 入口，只是每个 block 根据自己的运行时身份处理不同的数据区域。常见做法是：

- 通过 `get_block_idx()`（IR 中为 `pto.get_block_idx`）取得当前 block 编号；
- 必要时结合 `get_subblockid()` / `get_subblockdim()`；
- 计算当前 block 负责的 view offset 或 tile offset。

COMMUNITY 给出的 C++ 示例：

```cpp
auto bid = get_block_idx();
auto base = bid * tile_rows;
```

对应的 IR 写法：

```mlir
%bid_i64 = pto.get_block_idx
%bid = pto.index_cast %bid_i64 : i64 to index
%base = pto.muli %bid, %tile_rows : index
```

这段代码只表达“用 block 编号乘每块行数，得到当前 block 的基址”。`tile_rows` 是示例中的变量，具体取值由你的程序决定。

SPMD 适合：规则的张量分块、block 间结构一致的计算、大多数矩阵计算/逐元素计算/规则搬运路径。

#### 2.4.3 MPMD

MPMD（Multiple Program, Multiple Data）表示不同执行资源可以在同一整体任务中执行不同的程序阶段。对 PTO 用户来说，通常可以理解为：

- 不同 block 负责不同阶段；
- 宿主侧分别提交多个不同职责的 kernel；
- 或在更高层任务组织中，把不同执行阶段分给不同入口函数。

MPMD 更适合：producer/consumer 分阶段执行、明确区分不同计算职责的多阶段程序、需要把大任务拆成不同 kernel 职责单元的场景。

#### 2.4.4 怎么选

COMMUNITY 给出的判断很简单：

- 所有 block 只是处理不同数据分片，但执行逻辑相同 → 优先 SPMD。
- 不同执行单元承担不同程序职责，而不是同一程序在不同数据上的重复实例 → 更接近 MPMD。

### 2.5 三种“顺序”

COMMUNITY 的《PTO 执行模型》提醒我们，PTO 程序中至少存在三种顺序：

1. **文本顺序**：你写代码的顺序，最直观，但不等于执行顺序。
2. **数据依赖顺序**：值的使用关系、buffer 读写关系、view/tile 连接关系形成的顺序。
3. **同步顺序**：显式同步建立的更强顺序边界。

PTO 真正保证的是：

- 数据依赖不能被破坏；
- 事件依赖不能被破坏；
- 显式同步定义的架构可观察顺序不能被破坏。

这就是为什么“代码里相邻”不能推出“硬件一定按这个顺序执行”。如果两条操作没有数据依赖，也没有同步关系，后端完全可能调整它们的执行顺序。

### 2.6 架构可见顺序域

MANUAL 第 2 章 §2.5 把顺序语义定义在三个域上：

1. **程序顺序域**：在单一依赖链中，后续操作必须观察到前序已提交效果。
2. **事件/同步域**：事件操作与 event synchronization 必须建立架构定义的顺序点。
3. **内存可见性域**：`TLOAD`/`TSTORE` 的可见性遵循内存顺序约束。

> **原文交叉引用说明**：MANUAL 02 §2.5 在内存可见性域处写的是“第 11 章”，而本地手册中讲内存顺序与一致性的是第 10 章。本书按第 10 章理解；这是一个手册内部章节编号的交叉引用差异，不影响语义内容。

### 2.7 Auto 与 Manual 的职责

MANUAL 第 2 章 §2.6 给出了架构层的职责模型：

- **Auto 模式**：编译器/运行时应当自动插入合法同步与放置策略；用户意图保留为架构可见语义，执行细节由工具链管理。
- **Manual 模式**：程序员负责显式放置、顺序控制与流水线安全调度；工具链必须保留显式编写的同步语义。

MANUAL 第 7 章进一步把责任写成契约：

- Auto：工具链应当自动推导合法放置、顺序与调度；生成代码必须保持虚拟 ISA 语义；在等价源码与选项下，用户可见行为必须保持确定性。
- Manual：程序员可以显式控制放置与同步；用户显式编写的依赖与顺序点必须被保留；非法手工配置必须以可执行诊断失败。

对初学者来说，最实用的理解是：**Auto 减少你手写放置和同步的工作量，但不取消正确性责任；Manual 给你控制权，但要求你对放置和顺序负责。**

### 2.8 实现定义边界

MANUAL 第 2 章 §2.7 列出属于实现定义、且必须在后端画像中说明的内容：

- 调度启发策略；
- 流水线占用与发射细节；
- 内部缓冲与临时放置；
- 后端支持子集的合法性约束。

这些差异不得改变架构定义语义。换句话说，后端可以“怎么排得更快”，但不能“把语义排错”。

### 2.9 CV Pipe 一句话预览

Cube（AIC）与 Vector（AIV）之间有一条**核内数据通道**，叫 CV Pipe。它的基本动作是生产者 `push`、消费者 `pop`、消费后 `free`，两侧的 `id`、方向、条目类型必须一致。

**现在只需要记住一件事**：普通的全局内存读写、本地 Tile 计算或常规 `TLOAD`/`TSTORE` 流程**通常不需要** CV Pipe。不要为了"看起来高级"而引入不必要的通道。

完整讲解（接口对照、约束、选型）见 → 第 11A 章 §11A.1。


### 2.10 常见误解

> **常见误解 1：代码里先写 A 再写 B，硬件就一定先执行 A。**
> PTO 保证数据依赖、事件依赖和显式同步定义的顺序；没有这些约束的独立操作可以被并行或乱序执行。

> **常见误解 2：所有 block 都按固定编号顺序执行。**
> 独立 block 可以由设备并行、乱序、映射到不同 cluster/Core；PTO 承诺的是可观察语义不被破坏，不是固定调度顺序。

> **常见误解 3：Auto 模式不需要理解同步。**
> Auto 只是把同步推导更多交给工具链；生成代码仍必须保持虚拟 ISA 语义。理解依赖和同步边界，才能写出可移植、可调试的程序。

> **常见误解 4：`block_idx` 和 `subblock_idx` 是一回事。**
> `block_idx` 通常表示逻辑 block 编号；`subblock_idx` 表示 block 内更细粒度的执行参与者编号。混合执行模型下两者都可能参与偏移计算。

> **常见误解 5：所有数据交换都要用 CV Pipe。**
> COMMUNITY 明确说，普通 GM 读写、本地 tile 计算或常规 `TLOAD`/`TSTORE` 通常不需要 CV Pipe。

### 练习

#### 概念题

1. Host、Device、Core 各自负责什么？为什么 Host 不直接执行 Tile 计算？
2. 为什么独立 block 可以乱序执行，但程序仍然能保持正确？
3. 文本顺序、数据依赖顺序、同步顺序有什么区别？各举一个例子。

#### 代码阅读

阅读下面的 SPMD 片段（来源：COMMUNITY《PTO 执行模型》）：

```cpp
auto bid = get_block_idx();
auto base = bid * tile_rows;
```

1. 如果 `bid = 3`、`tile_rows = 16`，`base` 是多少？
2. 这段代码假设了 block 之间怎样的数据划分方式？
3. 如果要进一步在一个 block 内区分 subblock，你会使用哪个接口？

#### 纸面实验

假设有 4 个 tile block，彼此没有数据依赖。Device 是否可以只先执行 block 2 和 block 3，再执行 block 0 和 block 1？为什么？如果 block 1 需要读取 block 0 的结果，这个重排还能发生吗？

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/02-machine-model_zh.md`，找到：

1. 三个概念代理的定义；
2. 架构可见顺序域的三个层次；
3. 实现定义边界包含哪些内容。

再打开 `cann-920-pto-isa/docs/programming_model/machine_model.md`，比较它对 Host 职责的描述与 MANUAL 有什么互补关系。

### 本章小结

- PTO 程序不是单线程顺序程序；Host、Device、Core 是三个逻辑代理，分别负责准备/提交、调度、执行。
- Tile 程序内部有序，多个独立程序可以并发；可见顺序由数据依赖、事件依赖和显式同步保证。
- SPMD 适合同一逻辑处理不同数据分片；MPMD 适合不同执行资源承担不同职责。
- Auto 与 Manual 是同一执行模型下的两种使用方式；实现可以改变调度细节，但不能改变架构可观察语义。
- CV Pipe 是 Cube/Vector 之间的结构化通道，普通 GM 读写不需要它。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 宿主机 | Host machine | 准备负载、提交执行、管理全局资源的逻辑代理 | 第 2 章 |
| 设备机 | Device machine | 在执行资源间调度 Tile 程序的逻辑代理 | 第 2 章 |
| 核心机 | Core machine | 执行 Tile/标量指令和同步原语的最小逻辑执行代理 | 第 2 章 |
| Tile 块 | Tile block | Device 上处理一部分输入/输出区域的工作单元 | 第 2 章 |
| 单程序多数据 | SPMD | 所有 block 运行同一入口、处理不同数据分片 | 第 2 章 |
| 多程序多数据 | MPMD | 不同执行资源执行不同程序阶段/职责 | 第 2 章 |
| 执行域 | Execution domain | cube/vector 等逻辑执行范围 | 第 2 章 |
| CV Pipe | Cube-Vector Pipe | Cube（AIC）与 Vector（AIV）之间的核内数据通道 | 第 2 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| 三个概念代理与职责 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/02-machine-model_zh.md` §2.2 |
| 程序粒度与并发 | [MANUAL] | 同上 §2.3 |
| 派发/调度与 SPMD/MPMD | [MANUAL] | 同上 §2.4 |
| 架构可见顺序域 | [MANUAL] | 同上 §2.5 |
| Auto/Manual 职责 | [MANUAL] | 同上 §2.6；`07-programming_zh.md` §7.2 |
| 实现定义边界 | [MANUAL] | 同上 §2.7 |
| 编译单元/函数/执行域、SPMD/MPMD、三种顺序 | [COMMUNITY] | `cann-920-pto-isa/docs/programming_model/execution_model.md` |
| Host/Device/Core、存储域、数据流 | [COMMUNITY] | `cann-920-pto-isa/docs/programming_model/machine_model.md` |
| CV Pipe 接口与约束 | [COMMUNITY] | `cann-920-pto-isa/docs/programming_model/cv_pipe.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 3 章 状态、类型与有效区域

### 学习目标

读完本章，你应该能够：

1. 说出 PTO 架构状态包含哪几类对象。
2. 区分 Tile 合法性的四个维度。
3. 解释物理形状（physical shape）与有效形状（valid shape）的区别。
4. 用 `Rv`/`Cv` 描述一条指令的计算范围，并判断有效区域外的值是否有定义。
5. 对一个部分有效的 Tile 做纸面执行，算出哪些元素被写入。

### 先修知识

- 第 1 章的 Tile、有效区域、位置-意图模型。
- 第 2 章的 Host/Device/Core 与程序粒度。
- 知道矩阵的行主序/列主序、步长（stride）的基本含义。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | 架构状态四类、类型类别、合法性四维、物理形状 vs 有效形状、步长、填充、有效区域语义 |
| 与前章的关系 | 第 1–2 章建立了 Tile 与执行模型；本章给"什么样的 Tile 是合法的" |
| 与后章的关系 | 第 4 章讲 Tile 与 GlobalTensor 的分层；第 7A/7B 章用 TADD 演示这些约束怎么落地 |

**本章最容易错的是物理形状与有效形状混用**（§3.5.1）。做题前先确认自己理解了"有效形状描述算哪些，物理形状和步长描述放在哪"。

### 概念图与类比

把 Tile 想成一个托盘：

- **物理形状**是托盘本身的格子数，例如 8 行 × 64 列。
- **有效形状**是这次真正装了零件的区域，例如 7 行 × 60 列。
- **布局**决定零件在托盘里怎么排：行主序是一行一行放，列主序是一列一列放。
- **数据类型**是每个格子里放的是什么规格的零件。
- **位置-意图角色**说明这盘零件要送去哪个工位。
- **有效区域外**的格子可能被要求填零、填最大值，也可能保持未定义；这取决于指令的填充（padding）语义。

![物理形状、有效形状与填充](figures/03-valid-region.svg)

*图 3-1：物理形状 8×6、有效区域 7×5 与有效区域外的格子。示意图，非规范。*

托盘类比只帮助理解，不替代规范。

### 3.1 为什么需要状态模型

一条指令是否正确，不只取决于“算得对不对”，还取决于：

- 它读写了哪些架构可见状态；
- 它接受的类型是否合法；
- 它在哪些元素上有定义；
- 它在什么位置、以什么布局存在。

如果没有统一的状态与类型模型，编译器、验证器和硬件就无法对“这段程序是否合法”达成一致。MANUAL 第 3 章的目的，就是定义 PTO 虚拟 ISA 操作可见的架构状态模型以及类型契约。

### 3.2 架构状态模型

MANUAL 第 3 章 §3.2 把架构层抽象的概念状态分为四类：

| 状态类别 | 包含什么 | 对程序的意义 |
|---|---|---|
| **Tile 值及其元数据** | Tile 的元素、形状、有效区域元数据等 | 计算的主要对象 |
| **标量值与立即数属性** | 标量整型/浮点/index、立即数属性 | 控制流、地址计算、标量参数 |
| **全局内存视图与地址** | 全局内存的可寻址视图 | 数据搬运的源/目的 |
| **同步/事件相关的可见顺序状态** | event/token 等 | 建立生产者/消费者顺序 |

后端内部的临时状态不在本章范围内，除非它影响架构可观察行为。这一点很重要：你在 C++ 里看到的临时变量、寄存器分配、缓存位置，不一定属于架构状态；但它们的副作用如果影响可观察结果，就必须被架构语义约束。

### 3.3 类型类别

MANUAL 第 3 章 §3.3 列出 PTO 虚拟 ISA 的类型类别：

- Tile 类值（`!pto.tile<...>`）；
- 内存/全局视图（`!pto.memref<...>` 或等价类）；
- 标量整型/浮点/index 类；
- 用于同步依赖的事件/token 类。

每个指令族必须定义每个操作数/结果位置可接受的类型类别。注意这里说的是“类型类别”，不是具体的 C++ 类型。C++ 的 `float`、`half`、`int32_t` 是实现库暴露的具体类型；架构层关心的是“这个位置接受哪一类值”。

### 3.4 Tile 合法性的四个维度

MANUAL 第 3 章 §3.4 指出，Tile 合法性受以下维度约束：

1. **元素类型（dtype）**：这个 Tile 装的是什么类型的数据。
2. **形状与有效区域兼容性**：源/目的的形状、有效行列是否满足指令要求。
3. **位置-意图角色**：`Mat/Left/Right/Acc/Bias/Scale` 等角色是否匹配。
4. **布局与对齐约束**：后端支持的布局子集、对齐要求。

虚拟 ISA 定义合法性接口，具体支持集合由后端画像定义。也就是说：

- “这条指令要求两个源 Tile 的有效区域相同”可能是架构/指令级约束；
- “A2/A3 只支持行主序”则是实现库给出的代际约束。

读材料时要分清这两类句子。

### 3.5 物理形状与有效形状

LIB 的 `docs/isa/conventions_zh.md` 给出了非常实用的区分：

- `Rows` / `Cols` 描述**物理存储形状**；
- `GetValidRow()` / `GetValidCol()` 描述**活跃区域**；
- 改变有效形状不会改变物理步长。

对于非 fractal Tile，元素 `(i, j)` 的偏移是：

```text
offset(i, j) = i * RowStride + j * ColStride
```

其中：

- RowMajor 的步长是 `(Cols, 1)`；
- ColMajor 的步长是 `(1, Rows)`。

#### 3.5.1 一个容易算错的例子

LIB conventions 给出了一个 A5 上的例子：

- 元素类型：`int64_t` / `uint64_t`；
- 物理形状：`[64, 4]`；
- 有效形状：`[64, 1]`；
- 布局：RowMajor。

因为物理列数是 4，行步长仍然是 4 个元素（32 字节）。按行归约的结果会落在偏移 `0, 4, 8, ...` 上。如果你误把“有效列数 1”当成物理步长，就会把不同行的结果写到相邻的位置，导致结果错位。

这个例子说明：**有效形状描述“算哪些”，物理形状和步长描述“放在哪”。两者不能混用。**

#### 3.5.2 对齐与分配

LIB conventions 还指出，64 位 Vec Tile 的 32 字节对齐要求作用在物理维度上：

- RowMajor 要求 `Cols % 4 == 0`；
- ColMajor 要求 `Rows % 4 == 0`。

有效维度可以更小，但要满足具体指令的约束。你应该分配完整的物理 Tile；有效区域外的填充区与相邻的独立分配是不同的概念。某些指令（例如 `TSCATTER`）还有自己的填充写语义，需要看对应指令页。

### 3.6 有效区域语义

MANUAL 第 3 章 §3.5 把有效区域提升为架构一等语义：

- 语义定义仅作用于声明的有效域索引；
- 有效域之外的值，在未明确说明时为未指定；
- 多输入操作必须定义域兼容规则；
- 标准记号用 `Rv` 与 `Cv` 表示有效行/有效列。

LIB conventions 把这句话写得更具体。对于指令页中的“对每个元素 `(i, j)` 在有效区域内”，意思是：

- `valid_row = dst.GetValidRow()`、`valid_col = dst.GetValidCol()`，除非指令显式定义了不同的域（例如某些操作可能使用源 Tile 的有效区域）；
- 数学解释只对 `0 <= i < valid_row`、`0 <= j < valid_col` 的 `dst[i, j]` 有定义；
- 有效区域外的元素是**未指定**的，除非指令显式说明（不要假设它们被清零或保留）；
- 多操作数指令默认假设输入 Tile 与迭代域兼容，除非约束段给出更严格的要求。

#### 3.6.1 TADD 的有效区域约束

LIB 的 TADD 页面给出了一个具体例子：

- 该操作使用 `dst.GetValidRow()` / `dst.GetValidCol()` 作为迭代域；
- `dst`、`src0`、`src1` 可以使用不同的 C++ Tile 类型，包括不同的静态或动态 `ValidRow`/`ValidCol` 模板参数；前提是三者元素类型相同；
- A2A3、A5 和 CPU_SIM 都要求三个操作数的运行时有效行列数完全相同，不匹配时触发断言失败（`A2A3`/`A5`/`CPU_SIM` 这几个代号的含义与覆盖范围见 → 第 14 章 §14.2）。

这告诉我们两件事：

1. **C++ 类型可以不同，但运行时有效区域必须一致**；
2. **有效区域不是“建议”，而是合法性的一部分**。

### 3.7 属性契约与诊断

MANUAL 第 3 章 §3.6 要求指令属性（比较模式、舍入模式、变换模式等）必须定义：

- 类型与取值域约束；
- 默认行为（如存在）；
- 对语义与合法性检查的影响；
- 无效取值的诊断要求。

§3.7 进一步要求类型/状态验证诊断应包含：

- 操作数位置；
- 期望类型类别与实际类型类别；
- 相关合法性维度（dtype/layout/location/shape）；
- 面向 CI 稳定性的确定性错误标识。

对学习者来说，这意味着：**看到一个“非法”报错时，不要只问“类型对不对”，还要问“位置、布局、形状、有效区域哪一维不满足”。**

### 3.8 纸面执行：一个部分有效的 TADD

MIRROR 的 TADD 页面给出了一个非规范性的 worked example（读者指南）：

- 物理形状：8 × 64；
- 有效区域：7 × 60；
- 数据类型：FP32；
- 填充：Zero；
- 宏形式：`TADD <Row=8, Col=64, ValidRow=7, ValidCol=60, FP32, Zero>, T#1, T#2, ->T<2KB>`。

执行后：

- 有效区域内的 7 × 60 = 420 个元素被逐元素相加；
- 物理 Tile 共 8 × 64 = 512 个元素；
- 有效区域外有 512 - 420 = 92 个元素；
- 因为填充是 `Zero`，这 92 个元素被定义为 0。

如果填充是 `Null`（MIRROR 说明省略 `B.DATR` 时默认是 `Null`），那么有效区域外的元素保持未定义。这个例子非常适合练习“有效区域”和“填充”的区别。

### 3.10 规范层的状态与形状模型（深入阅读）

前面九节把"有效性"讲成了规则。现在给出这些规则在规范层的**具体模型**——它们位于 [MIRROR] `pto-spec-v0.59.1.0/docs/tile/model/` 与 `docs/arch/`，是**多条指令共用的契约**，不是某条指令的页面。

> **中文版**：`pto-spec-v0.59.1.0/docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/` 下有全部这些页面的中文版，读契约时优先用中文版。

#### 3.10.1 有效区域与容量：`tile/model/shape/valid-region.md`

规范层的定义（要点）：

- **有效区域是位于物理 `rows × columns` 形状左上角的 `valid_rows × valid_columns` 矩形**；操作在有效区域上计算，物理形状的其余部分是填充。
- 该单元定义五个辅助函数：`TileDescriptorShapeLegal`（在推导行数下检查所请求形状）、`TileDescriptorPhysicalShapeLegal`（检查已存储的物理形状）、`TileStorageBytes`（计算物理形状存储量）、`TileStorageFitsCapacity`（与容量比较）、`MinimumTileCapacityBytesForShape`（搜索 SizeCode 1–12）。
- `TileDescriptorShapeLegal(capacity_bytes, columns, valid_rows, valid_columns, data_type)` 成立的条件：① `DerivedTileRows` 非零；② `valid_rows` 不超过推导行数，且 `valid_columns` 不超过 `columns`；③ `valid_rows × valid_columns` 不超过逻辑元素容量。
- **存储计量按位打包**：两个四位元素占一个字节，奇数的最后一个元素向上取整；行配对的 `E2M1X2` 和 `E1M2X2` 对每一行分别向上取整。

**这条澄清了一个常见误解**：有效区域不是"任意子区域"，而是**左上角对齐的矩形**。

#### 3.10.2 元素是否已定义：`tile/model/definedness/elements.md`

这是本章最重要的一处补充——规范层用一个**位图**跟踪"哪些元素已定义"：

每个 `TileInfo` 携带三项 definedness 状态：

| 状态 | 含义 |
|---|---|
| `defined_elements`（或 `packed_defined_elements`） | 每元素一位的位图；打包 carrier 的 Tile 用"每逻辑元素一位" |
| `defined_valid_elements` | 有效区域内已定义元素的个数 |
| `contents_defined` | 当且仅当 `defined_valid_elements == valid_rows × valid_columns` 时为 TRUE |

三条关键规则：

1. **`ReadTileElement` 断言所选元素已定义**；`TileElementDefined` 回答同一问题但不断言。**这就是"源元素未定义"会触发 `Fault_TileLegality` 的机制来源**（→ 第 7B 章 §7B.3）。
2. **整区域生产者**调用 `MarkTileValidRegionDefined`（设置有效区域每一位 + `contents_defined`）或 `MarkTilePhysicalRegionDefined`（整个物理形状）。
3. **`ApplyTilePadding` 的行为必须记住**：

| `PadValue` | 域外元素 |
|---|---|
| `Zero` / `Max` / `Min` | 被写入对应值，**并且变为已定义** |
| `Null` | **写入零载体，但保持未定义** |

**第 3 条是本章最容易被忽略的细节**：即使物理存储里域外位置是 0，`Null` 填充下这些元素在语义上**仍然是未定义的**。所以"我读出来是 0"不能推出"它有定义"。

#### 3.10.3 元素位置与步长：`tile/model/definedness/elements.md`

元素位置由布局决定：

| 布局 | 元素位置计算 |
|---|---|
| `RowMajor` | `row × columns + column` |
| `ColumnMajor` | `column × rows + row` |
| `ZN` / `NZ` | 使用 **16 行 × 32 字节** 的分形；内宽 = 256 位 ÷ 元素位宽 |
| `CUBE` 布局 | 使用 CUBE payload 索引 |

这与 §3.5 的 `offset(i, j) = i * RowStride + j * ColStride` 是一致的：`RowMajor` 的步长是 `(Cols, 1)`，`ColMajor` 是 `(1, Rows)`。

**`ZN`/`NZ` 的分形粒度（16 行 × 32 字节）解释了为什么 `fractal=512`/`1024` 会出现在 IR 类型里**（512 位 = 64 字节，1024 位 = 128 字节）。

#### 3.10.4 类型与布局表：`tile/model/legality/dtype-layout.md`

该单元持有 Tile 合法性谓词查询的**纯类型与布局表**，回答两个问题：① 某个操作族接受哪些 `TileDataType`；② 一个以某类型存储的 Tile 何时可以被当作另一类型读取。

**两个必须分清的概念**：

| 概念 | 含义 |
|---|---|
| **backing type**（后备类型） | Tile 描述符里存的 `data_type` |
| **operation type**（操作类型） | 指令用来解释元素的类型；对 bundle 操作通常来自 `BSTART` 的 `DataType` |

主要类型集合：

| 集合名 | 内容 |
|---|---|
| `TileVecArithmeticDataTypeSupported` | `FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`，以及 8/16/32/64 位有符号与无符号整数（共 16 种） |
| `TileVecScalarIntegerDataTypeSupported` | 8 个整数类型 `S8`–`U64` |
| `TileFloatingElementwiseDataTypeSupported` | `FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2` |
| `TileCarrierOnlyDataTypeSupported` | 所有不超过 8 字节的非打包类型，含原始 64 位 carrier |
| `TileExpdifTypePairLegal` | `FP16→FP16`/`FP32`、`BF16→BF16`/`FP32`、`FP32→FP32` |

布局：`TileElementwiseLayoutSupported` 接受 `RowMajor`、`CUBE_M16`、`CUBE_M32`——这正是 TADD 的布局规则（§7B.3 第 4 条）。

打包类型（每字节两个四位元素）：`E2M1X2`、`E1M2X2`、`HiF4X2`、`S4X2`、`U4X2`。

> **`TileVecArithmeticDataTypeSupported` 的 16 种类型与 TADD 的架构接受集合完全一致**（第 7B 章 §7B.3 第 3 条）。这说明 TADD 的类型集合不是随便定的，而是来自这个共享表。
>
> **同时注意**：`TileFloatingElementwiseDataTypeSupported` 包含 `TF32`/`HF32`/`E4M3`/`E5M2`（8 种），但 TADD 触及的浮点逐元素算术 profile **只对 `FP64`/`FP32`/`FP16`/`BF16` 给出元素结果**。所以"在类型集合里"与"有定义的元素结果"仍然是两件事（→ 第 7B 章 §7B.5）。

#### 3.10.5 架构状态与寄存器：`arch/state/` 与 `arch/programming-model/`

| 页面 | 内容 | 对应本章 |
|---|---|---|
| `arch/state/definedness.md` | 架构层 definedness 概念的路由单元（本身不含可执行定义，指向依赖单元） | §3.2 架构状态 |
| `arch/state/tile-descriptor.md` | Tile 描述符 | §3.2 |
| `arch/programming-model/tile-registers.md` | Tile 寄存器 | §3.2、§3.4 |
| `arch/programming-model/shared-tile-registers.md` | 共享 Tile 寄存器 | 同上 |
| `arch/programming-model/scalar-registers.md` | 标量寄存器 | §3.2 标量值 |
| `arch/programming-model/predicate-registers.md` | 谓词寄存器 | 同上 |
| `arch/programming-model/execution-context.md` | 执行上下文 | 第 2 章 |
| `arch/state/core-synchronization.md` | 核级同步状态 | 第 5 章；第 11A 章 |

**注意 `arch/state/definedness.md` 的一个特点**：它是一个"**只命名不定义**"的单元——页面明确说它"declares no function, type, constant, state variable, `DOC-BEGIN` region or `NDF-BEGIN` clause"，只拥有架构名字并路由到真正含 definedness 状态的依赖单元。查证时要跟着依赖链走，不要在路由页上找规则。

#### 3.10.6 其他相关页面

| 页面 | 什么时候查 |
|---|---|
| `tile/model/legality/descriptor-shape.md` | 描述符形状合法性 |
| `tile/model/legality/operand-schema.md` | 操作数 schema |
| `tile/model/legality/pe-mask.md` | PE 掩码相关合法性 |
| `tile/model/legality/matrix-*.md`（6 页） | 矩阵相关的形状/操作数/函数合法性 |
| `tile/model/state/{allocation,descriptors,local-registers,shared-registers,types}.md` | 架构状态细节 |
| `tile/model/capacity/{local,shared}.md` | 容量模型（→ 第 11A 章） |
| `arch/data-types/{integer,floating-point,format-descriptor,numeric-formats,numeric-classification}.md` | 数值类型体系 |
| `arch/overview/{architecture,encoding-ownership,instruction-classification}.md` | 架构总览（→ 第 1 章） |

### 3.11 常见误解

> **常见误解 0：读出来是 0 就说明这个元素有定义。**
> `ApplyTilePadding` 在 `Null` 填充下**写入零载体但保持未定义**（[MIRROR] `docs/tile/model/definedness/elements.md`）。所以域外元素即使存储里是 0，语义上仍然未定义；`ReadTileElement` 对未定义元素会断言失败。

> **常见误解 1：物理形状就是有效形状。**
> LIB conventions 明确区分 `Rows/Cols` 与 `GetValidRow()/GetValidCol()`；改变有效形状不改变物理步长。把两者混用会导致地址计算错误。

> **常见误解 2：有效区域外一定是 0 或被保留。**
> 默认是未指定，除非指令显式声明填充行为。TADD 的 `Zero`/`Max`/`Min`/`Null` 就是不同填充语义的例子。

> **常见误解 3：三个操作数必须使用完全相同的 C++ Tile 类型。**
> TADD 页面明确允许不同的 C++ Tile 类型，包括不同的静态/动态有效形状模板参数，只要元素类型相同且运行时有效行列数一致。

> **常见误解 4：合法类型在所有代际都一样。**
> 类型支持是“架构接受集合”和“实现检查”两个层次的问题；A2/A3、950、CPU_SIM 的支持范围可能不同。第 7A/7B 章会用 TADD 展示这种差异。

### 练习

#### 概念题

1. 架构状态包含哪四类对象？为什么后端临时状态通常不在架构状态里？
2. Tile 合法性的四个维度是什么？各举一个可能导致非法的例子。
3. 为什么“有效区域外未指定”比“有效区域外清零”更常见？

#### 代码阅读

阅读 TADD 的有效区域约束（`pto-isa-v9.2.2/docs/isa/TADD_zh.md`）：

1. 迭代域用的是哪个 Tile 的有效行列？
2. 三个操作数是否必须使用相同的 C++ Tile 类型？
3. 运行时有效行列数不匹配会发生什么？

#### 纸面实验

1. 一个 RowMajor Tile 的物理形状是 `[64, 4]`，有效形状是 `[64, 1]`，元素类型是 64 位。第 3 行的结果元素偏移是多少？
2. 一个 8×64 的 FP32 Tile，有效区域 7×60，填充 `Zero`。执行 TADD 后，有多少个元素被定义为 0？如果填充是 `Null`，有多少个元素有定义？
3. 在上题中，如果 `src0` 的有效区域是 7×60，`src1` 的有效区域是 7×59，TADD 在 A2/A3 上是否合法？为什么？

#### 规范溯源

打开 `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`，找到：

1. `ValidRow` / `ValidCol` 在 worked example 中如何取值；
2. `PadValue` 的 `Zero`、`Max`、`Min`、`Null` 分别意味着什么；
3. 这段 worked example 是规范性内容还是非规范性解释。

### 本章小结

- 架构状态包括 Tile 值及元数据、标量/立即数、全局内存视图、同步/事件状态。
- Tile 合法性由 dtype、形状/有效区域、位置-意图角色、布局/对齐共同决定。
- 物理形状决定存储与步长；有效形状决定语义覆盖范围；两者不能混用。
- 有效区域外默认未指定，除非指令显式定义填充行为。
- 读一条指令时，先找迭代域，再找类型/布局/代际约束。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 架构状态 | Architectural State | 架构可见的 Tile、标量、全局内存视图、同步/事件状态 | 第 3 章 |
| 物理形状 | Physical Shape | Tile 的实际存储行列数，决定步长与分配 | 第 3 章 |
| 有效形状 | Valid Shape | 本次计算真正覆盖的行列范围，记作 `Rv × Cv` | 第 3 章 |
| 步长 | Stride | 相邻行/列元素在存储中的间隔 | 第 3 章 |
| 填充 | Padding | 有效区域外元素的写入语义（Zero/Max/Min/Null 等） | 第 3 章 |
| 类型类别 | Type Class | 架构层对操作数/结果可接受类型的分类 | 第 3 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| 架构状态四类对象 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/03-state-and-types_zh.md` §3.2 |
| 类型类别 | [MANUAL] | 同上 §3.3 |
| Tile 合法性四维 | [MANUAL] | 同上 §3.4 |
| 有效区域语义、`Rv/Cv` | [MANUAL] | 同上 §3.5 |
| 属性契约与诊断 | [MANUAL] | 同上 §3.6–§3.7 |
| 物理形状/有效形状、步长、对齐 | [LIB] | `pto-isa-v9.2.2/docs/isa/conventions_zh.md` |
| TADD 有效区域与运行时约束 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md` |
| TADD 8×64/7×60/Zero worked example | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md` |
| 有效区域定义、容量与 SizeCode | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/shape/valid-region.md` |
| 元素已定义位图、`contents_defined`、`ApplyTilePadding` | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/definedness/elements.md` |
| 元素位置与分形粒度（16 行 × 32 字节） | [MIRROR] | 同上 |
| 类型与布局表、backing type vs operation type | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/legality/dtype-layout.md` |
| 架构状态与寄存器模型 | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/state/`、`docs/arch/programming-model/` |
| 数值类型体系 | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/data-types/` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 4 章 Tile 与 GlobalTensor：数据从哪里来，到哪里去

### 学习目标

读完本章，你应该能够：

1. 说出 PTO 上层数据对象的四个层次。
2. 解释为什么要把“全局张量视图”和“本地 Tile”分开。
3. 说明 Tile 数据模型与 GlobalTensor 数据模型各自包含什么。
4. 用 `TLOAD`/`TSTORE` 的数学语义描述一次 GM↔Tile 搬运。
5. 判断一次搬运中哪些形状/布局/域兼容性是必须检查的。

### 先修知识

- 第 1 章的 Tile 与有效区域。
- 第 2 章的机器模型与存储域。
- 第 3 章的物理形状、有效形状、步长。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | 四层数据对象、view 模型 vs tile 模型、Tile 数据模型、GlobalTensor 数据模型、GM↔Tile 搬运契约 |
| 与前章的关系 | 第 3 章讲 Tile 自身；本章讲 Tile 与全局内存的关系 |
| 与后章的关系 | 第 7A 章 §7A.8 用本章的四层模型拼出第一个完整程序；第 10 章展开搬运/矩阵/复杂运算 |

**本章的 C++ 与 IR 示例是全书第一次出现完整的 `GlobalTensor` + `TLOAD` + `TSTORE` 组合**，值得逐行读懂。

### 概念图与类比

把 GM 想成一个仓库，Tile 想成工作台上的托盘：

- **全局地址入口**是仓库大门的门牌号，只告诉你“从哪里开始”，不告诉你仓库里货物怎么摆。
- **全局张量视图**是一张仓库地图：说明这块区域按什么形状、什么步长理解。
- **张量局部分区**是地图上圈出的“这次要取的那一块”。
- **本地 Tile** 是已经把货物搬到工作台上的托盘，可以直接参与计算。

![四层数据对象与 GM↔Tile 搬运](figures/04-data-flow.svg)

*图 4-1：全局地址、张量视图、分区、本地 Tile，以及 TLOAD/TSTORE 的搬运路径。示意图，非规范。*

这四层描述的是同一份数据在不同阶段的表达方式，不是四份不同的数据。

### 4.1 为什么区分 view 与 tile

COMMUNITY 的《Tile 与 Tensor View》给出了理由。如果不区分 view 和 tile，上层模型就会不清楚：

- 数据现在还在 GM，还是已经进入片上；
- 当前操作是在“选一块数据”，还是在“真正搬数据”；
- 当前对象描述的是逻辑张量区域，还是本地计算缓冲；
- 后续操作应该接全局视图，还是接本地 tile。

PTO 用两套对象模型把这些阶段稳定保留下来：

- **view 模型**：关注“全局数据如何被理解和切分”；
- **tile 模型**：关注“片上数据如何被放置和使用”。

对写 kernel 的用户来说，这个区分通常比类型细节更重要。

### 4.2 四层数据对象

COMMUNITY 把上层编程模型中的数据对象分为四层：

| 层次 | C++ 表示 | IR 表示 | 它回答什么 |
|---|---|---|---|
| ① 全局地址入口 | `__gm__` 指针（如 `__gm__ float* in`） | `!pto.ptr<T>` | 数据从哪里开始 |
| ② 全局张量视图 | `pto::GlobalTensor<Element, Shape, Stride, Layout>` | `!pto.tensor_view<...>` | 这块全局内存按什么张量形状/步长理解 |
| ③ 张量局部分区 | 带偏移和子形状的 `GlobalTensor` | `!pto.partition_tensor_view<...>` | 这次要处理哪一块 |
| ④ 本地 Tile | `pto::Tile<...>` | `!pto.tile_buf<...>` | 已经进入片上、可直接计算的数据块 |

#### 4.2.1 全局地址入口

`__gm__` 指针只表达“某类元素的全局地址”，不携带 shape、stride、切片或 tile 布局。它更像 kernel 的原始输入/输出句柄。单独一个指针还不足以表达“这是一块怎样的张量”。

#### 4.2.2 全局张量视图

`GlobalTensor`（IR 中为 `tensor_view`）描述：

- 全局张量的逻辑 shape；
- 与 shape 对应的 stride / layout 解释方式。

从用户角度看，这一步是在说：“这块全局内存要按什么张量形状来理解，每一维应该怎样寻址。”它仍然是全局对象，还不是本地计算对象。

#### 4.2.3 张量局部分区

`partition_tensor_view`（C++ 侧通过带偏移的 `GlobalTensor` 构造）进一步把全局张量视图收缩到逻辑分区。它表达：

- 某个局部子区域；
- 这个子区域的 shape；
- 它与上游全局张量之间的逻辑关系。

它回答的是“这次要处理哪一块”。常见场景包括：当前 block 只处理整张量中的一块、当前循环轮次只处理某个子块、当前一次 `TLOAD`/`TSTORE` 只对应其中一个局部区域。

#### 4.2.4 本地 Tile

`tile_buf`（C++ 中为 `Tile<...>`）是本地 tile 对象，显式带有：

- 地址空间；
- 元素类型；
- 物理尺寸；
- 有效尺寸；
- 布局 / pad / fractal 等配置。

它已经不是“全局张量的一种看法”，而是“已经进入片上、已经放到某个具体本地位置、可以直接参与搬运/逐元素/矩阵/归约计算”的工作对象。

> **写法差异提示**：COMMUNITY 页面在抽象层使用 `TileType::Loc` 描述本地 tile；LIB 的具体示例使用 `TileType::Vec` 等枚举。两者属于不同接口层的写法，本书不把它们当作同一枚举的别名；具体枚举以对应材料为准。

### 4.3 典型使用路径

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

### 4.4 Tile 数据模型

MANUAL 第 4 章 §4.2 指出，Tile 是计算类指令的主要架构数据对象。Tile 契约包含：

- 元素类型与形状类别；
- 有效区域元数据（`Rv`、`Cv`）；
- 在指令合法性中要求的位置-意图角色；
- 后端合法性需要的布局/对齐属性。

这和上一章的内容衔接：Tile 不是只有“数据”，它还有元数据和角色。

### 4.5 GlobalTensor 数据模型

MANUAL 第 4 章 §4.3 指出，GlobalTensor（或等价内存视图）表示可寻址的全局内存数据。其架构可见契约包括：

- 与相关 Tile 操作兼容的元素类型；
- 内存指令要求的地址与步长解释；
- 在顺序约束下的可见性行为。

注意最后一条：GlobalTensor 不只是“地址 + 形状”，它还涉及可见性。跨代理读写 GM 时，什么时候能看到对方写入，是内存顺序章节的问题。

### 4.6 GM↔Tile 搬运契约

MANUAL 第 4 章 §4.4 明确：`TLOAD` 与 `TSTORE` 指令族是 GM 与 Tile 的主要桥接。一致性实现必须保持：

- 定义有效域内的元素映射语义；
- 在事件/event synchronization 与内存模型约束下的顺序保证；
- 量化/缩放与模式属性的已记录行为。

#### 4.6.1 TLOAD 与 TSTORE 的数学语义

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

### 4.7 TLOAD/TSTORE 的 C++ 形态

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

#### 4.7.1 约束示例（不要当成完整清单）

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

### 4.8 形状与域兼容性

MANUAL 第 4 章 §4.5 规定，对于搬运和布局变换操作：

- 源域与目标域必须满足指令定义的兼容约束；
- 域外行为必须要么显式定义（如 pad/fill），要么声明为未指定；
- 后端合法性检查必须对不支持的 shape/layout 组合给出确定性拒绝。

这三条是排查搬运错误的顺序：

1. 源域和目标域的 shape/有效区域是否兼容？
2. 域外元素应该被填充还是保持未指定？
3. 这个后端是否支持这种 shape/layout 组合？

### 4.9 布局变换类操作

MANUAL 第 4 章 §4.6 指出，extract/insert/reshape/transpose 等操作是对 Tile 域的架构级变换。这类操作必须定义：

- 索引空间映射；
- 有效域映射；
- 部分覆盖域行为；
- 存在硬件差异时的实现定义约束。

对初学者来说，最容易忽略的是“有效域映射”：布局变换不仅改变元素的排列，还可能改变哪些元素仍然有效。读这类指令时，要同时看索引映射和有效区域。

### 4.10 常见误解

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

### 练习

#### 概念题

1. 四层数据对象分别是什么？为什么不能只用 `__gm__` 指针？
2. view 模型和 tile 模型各自关注什么？
3. 为什么 TLOAD/TSTORE 的数学语义要写出基础偏移 `r_0`、`c_0`？

#### 代码阅读

阅读 4.3 节的 C++ 示例，回答：

1. `GT` 和 `TileT` 分别是什么类型？
2. `TLOAD(t, gin)` 的源和目标分别属于哪一层？
3. 示例中 `gout` 的声明被省略了；它应该是什么类型的对象？
4. 如果 `t` 的有效区域小于 32×32，TLOAD 会搬多少元素？以哪条材料为准？

#### 纸面实验

1. 一个 TLOAD 的源视图基础偏移是 `r_0=4, c_0=8`，Tile 有效区域是 2×3。写出 `dst(1,2)` 对应的源坐标。
2. 一个 TSTORE 的源 Tile 有效区域是 3×4，目标视图基础偏移是 `r_0=0, c_0=2`。写出 `src(2,3)` 写到的目标坐标。
3. 如果源 Tile 的有效区域是 3×4，但目标视图的可用区域只有 2×4，这次 TSTORE 是否可能合法？应该先查哪一层材料？

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/04-tiles-and-globaltensor_zh.md`，找到：

1. GM↔Tile 搬运契约的三条要求；
2. 形状与域兼容性的三条规则；
3. 布局变换类操作必须定义的四项内容。

再打开 `pto-isa-v9.2.2/docs/isa/TLOAD_zh.md`，找到 TLOAD 的数学语义和 C++ 接口，比较“架构级桥接”与“实现库接口”的表述差异。

### 本章小结

- 数据对象分为全局地址、全局张量视图、张量分区、本地 Tile 四层。
- view 负责“怎么理解/切分全局数据”，tile 负责“片上怎么放/怎么用”。
- Tile 契约包含元素类型、形状、有效区域、位置-意图、布局/对齐。
- TLOAD/TSTORE 是 GM↔Tile 的主要桥接，元素映射由基础偏移、步长和有效区域决定。
- 搬运合法性要同时检查 shape/域兼容、布局组合和硬件代际约束。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 全局地址入口 | Global Address Entry | 只表达全局地址、不携带 shape/stride 的入口 | 第 4 章 |
| 全局张量视图 | Global Tensor View | 按 shape/stride 解释全局内存的对象 | 第 4 章 |
| 张量分区 | Tensor Partition | 从全局视图中切出的局部子区域 | 第 4 章 |
| 本地 Tile 对象 | Local Tile | 已进入片上、可直接参与计算的 Tile | 第 4 章 |
| 搬运契约 | Movement Contract | GM↔Tile 的元素映射、顺序与属性行为 | 第 4 章 |

### 本章来源与版本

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

---

## 第 5 章 同步与事件：顺序不是免费的

### 学习目标

读完本章，你应该能够：

1. 说出同步要解决的三种典型冒险：RAW、WAR、WAW。
2. 解释 event synchronization 契约的三条要求。
3. 说明事件与依赖模型为什么能支持流水线交接和资源复用。
4. 区分 Auto 与 Manual 模式下同步责任的归属。
5. 读懂一个显式 `set_flag` / `wait_flag` 示例，并说明它保护了什么。

### 先修知识

- 第 2 章的执行模型、三种顺序、生产者/消费者概念。
- 第 4 章的 TLOAD/TSTORE 搬运路径。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | RAW/WAR/WAW、event synchronization 契约、事件与依赖模型、Auto/Manual 同步职责、`set_flag`/`wait_flag` |
| 与前章的关系 | 第 2 章讲了"三种顺序"；本章把顺序落到事件 |
| 与后章的关系 | 第 6 章把事件顺序提升到内存可见性；第 11A 章讲核间屏障 |

**本章会引入一批实现层的流水线名**（`PIPE_MTE2`、`PIPE_V`、`EVENT_ID0`）。它们是 LIB 的具体名字，不是架构抽象；不认识的缩写查 → 附录 F。

### 概念图与类比

把同步想成接力赛的交接：

- 上一棒跑完并把接力棒交到下一棒手里，下一棒才能起跑。
- 如果两个人只是站在相邻的跑道上，并不等于交接已经发生。
- 事件就是“交接完成”的信号；没有这个信号，下一棒可能提前起跑或拿到旧状态。

![三类冒险与事件握手](figures/05-hazards.svg)

*图 5-1：RAW、WAR、WAW 与事件握手。示意图，非规范。*

同步不是为了让程序“看起来更安全”而多加几道锁，而是为了在真正存在依赖的地方建立可观察的顺序。

### 5.1 为什么需要同步

PTO 程序允许不同资源域、不同流水线和不同片上对象在依赖允许时并行推进（COMMUNITY《PTO 执行模型》）。这意味着：

- 不能把所有 Tile 操作都按普通串行算子理解；
- 同步是执行模型的一等组成部分；
- 内存副作用和地址空间会影响调度分析。

如果两条操作之间存在数据依赖，但没有任何顺序保证，那么消费者可能读到旧值、半成品，或者在生产者还没写完时就开始读。同步的任务，就是把这些依赖变成架构定义的顺序点。

### 5.2 冒险类别

MANUAL 第 5 章 §5.4 把同步需求通常来自的冒险分为：

| 冒险 | 含义 | 一个 Tile 场景 |
|---|---|---|
| **RAW（写后读）** | 后面的读依赖前面的写 | `TLOAD` 写入 Tile 后，`TADD` 读取该 Tile |
| **WAR（读后写）** | 后面的写不能覆盖前面还没读完的数据 | 消费者还在读某个 Tile，生产者准备复用同一块存储 |
| **WAW（写后写）** | 两次写之间的顺序必须确定 | 两个生产者先后写同一块 Tile 或同一段 GM |
| **跨流水线交接冒险** | 内存/向量/矩阵域之间的交接 | 索引 Tile 从搬运流水线交给向量流水线消费 |

后端可以在内部优化冒险处理，但必须保持架构可观察顺序。

> **中文标签说明**：本地材料（MANUAL 05 §5.4、LIB 各指令页）只使用英文缩写 `RAW`/`WAR`/`WAW`，没有给出中文标签。本书按体系结构领域的通行定义标注：`RAW` = Read After Write = **写后读**（先写后读）；`WAR` = Write After Read = **读后写**（先读后写）；`WAW` = Write After Write = **写后写**。记忆方法：英文缩写是"后发生的操作 / 先发生的操作"，中文标签是"先发生的操作 + 后发生的操作"，两者顺序相反。看到别处的中文写法时，请以英文缩写为准。

### 5.3 event synchronization 契约

MANUAL 第 5 章 §5.3 规定，event synchronization 用于在操作集合之间建立顺序关系。一致性实现必须保证：

1. 顺序点之前的操作结果，按照内存模型对顺序点之后的消费者可见；
2. 优化与降层过程保持同步语义；
3. 不支持的同步形式以确定性诊断拒绝。

这三条分别对应“语义”“编译正确性”“错误处理”。第 1 条尤其重要：事件不是只影响调度，它还影响**可见性**。顺序点之前的写，必须在顺序点之后对消费者可见。

### 5.4 事件与依赖模型

MANUAL 第 5 章 §5.5 要求事件模型提供确定性依赖关系，以支持：

- 生产者与消费者指令组之间的流水线交接；
- Tile 与内存资源的安全复用；
- 在等价程序顺序与依赖描述下可复现执行。

这里的“确定性”意味着：给定相同的程序顺序和依赖描述，事件建立的顺序关系应当是确定的，而不是“看后端心情”。这也是为什么事件不能只被当成性能提示。

### 5.5 Auto 与 Manual 的同步职责

MANUAL 第 5 章 §5.6 给出了职责分工：

- **Auto 模式**：编译器/运行时应当自动插入合法同步。
- **Manual 模式**：当依赖无法自然保证时，程序员必须提供显式同步。
- 工具链必须不删除必要的用户显式同步，除非证明存在等价顺序保持。

结合第 2 章 §2.7 与 MANUAL 07 §7.2 的契约：Auto 模式下，工具链应当自动推导合法放置、顺序与调度；Manual 模式下，用户显式编写的依赖与顺序点必须被保留。

对学习者的建议：即使使用 Auto 模式，也要能指出程序里的生产者/消费者边界。否则一旦出现性能调优或跨后端迁移，你就无法判断同步是否仍然充分。

### 5.6 代码中的事件：一个显式握手示例

LIB 的 MGATHER 页面给出了一个显式 pipe 握手示例（该示例标注适用于 Atlas A2/A3 与 Ascend 950PR/950DT）。它先加载索引 Tile，然后让向量流水线消费这个索引：

```cpp
TLOAD(idx, idxGM);
set_flag(PIPE_MTE2, PIPE_V, EVENT_ID0);
wait_flag(PIPE_MTE2, PIPE_V, EVENT_ID0);
MGATHER<Coalesce::Row, GatherOOB::Clamp>(dst, tableGM, idx);
```

这段代码表达的顺序是：

1. `TLOAD` 把索引数据从 GM 搬到 `idx` Tile；
2. `set_flag(PIPE_MTE2, PIPE_V, EVENT_ID0)` 表示搬运流水线（MTE2）完成，向向量流水线（V）发出信号；
3. `wait_flag(PIPE_MTE2, PIPE_V, EVENT_ID0)` 让向量侧等待这个信号；
4. `MGATHER` 在索引 Tile 就绪后，才在向量流水线上消费它。

这里的 `PIPE_MTE2`、`PIPE_V`、`EVENT_ID0` 是**实现库/后端层面的具体名字**，不是本书虚构的抽象。它们出现在 LIB 的 MGATHER 页面中，属于该实现的事件表达方式。不同后端可能使用不同的底层同步原语，但架构要求是相同的：在消费者读取之前，生产者的结果必须可见。

#### 5.6.1 接口签名中的 `WaitEvents`

LIB 的 TADD、TLOAD、TSTORE 等接口签名都带有 `WaitEvents...`（或 `WaitEvents&... events`），并返回 `RecordEvent`。例如 TADD：

```cpp
template <typename TileDataDst, typename TileDataSrc0, typename TileDataSrc1, typename... WaitEvents>
PTO_INST RecordEvent TADD(TileDataDst &dst, TileDataSrc0 &src0, TileDataSrc1 &src1, WaitEvents &... events);
```

签名说明这些操作可以接受等待事件，并记录事件。但 TADD 的基础示例没有显式传入事件：

```cpp
using TileT = Tile<TileType::Vec, float, 16, 16>;
TileT src0, src1, dst;
TADD(dst, src0, src1);
```

这并不表示“TADD 不需要顺序”，而是说明在 Auto 模式下，工具链可以承担同步推导；如果依赖无法自然保证，Manual 模式需要程序员显式提供同步。不要把“示例没写事件”误读成“架构允许无顺序”。

> **本地材料范围说明**：LIB conventions 指向更细的事件模型页面 `docs/coding/Event_zh.md`，但该页面不在本书的 LIB 快照范围内。本章关于事件契约的断言来自 MANUAL 第 5 章和 LIB 的 conventions/MGATHER 示例；更细的 Event 编程模型需要补充 LIB 的 `docs/coding/` 材料。

### 5.7 同步诊断

MANUAL 第 5 章 §5.7 建议同步诊断包含：

- 缺失或无效依赖上下文；
- 冲突的顺序假设；
- 请求的同步形式超出后端能力；
- 可复现的错误类别与消息文本。

当你看到“缺少同步”或“顺序假设冲突”的诊断时，应该回到程序里找生产者/消费者边界，而不是盲目加一个全局屏障。

### 5.8 常见误解

> **常见误解 1：代码里相邻就是有序。**
> PTO 只保证数据依赖、事件依赖和显式同步定义的顺序。没有这些约束的相邻操作可以被并行或乱序执行。

> **常见误解 2：事件只是性能提示。**
> event synchronization 建立的是架构定义的顺序点，影响可见性；不是可有可无的优化开关。

> **常见误解 3：Auto 模式下不用理解同步。**
> Auto 只是让工具链承担更多同步推导；生成代码仍必须保持虚拟 ISA 语义。理解依赖边界是调试和迁移的基础。

> **常见误解 4：示例没有 `set_flag`/`wait_flag`，就说明不需要同步。**
> 示例可能处于 Auto 模式，或者省略了上下文。判断是否需要同步，要看生产者/消费者依赖，而不是看示例里有没有某个函数调用。

### 练习

#### 概念题

1. RAW、WAR、WAW 各是什么？各举一个 Tile 场景。
2. event synchronization 契约的三条要求是什么？
3. 为什么“顺序点之前的写对之后的消费者可见”属于同步语义，而不只是调度问题？

#### 代码阅读

阅读 5.6 节的 MGATHER 示例：

1. 哪条指令生产 `idx` Tile？哪条指令消费它？
2. `set_flag` / `wait_flag` 建立的是哪两个 pipe 之间的顺序？
3. 如果把这两条 flag 语句删掉，`MGATHER` 可能读到什么？这属于哪类冒险？

#### 纸面实验

假设有如下操作序列（仅用于分析，不是完整程序）：

1. `TLOAD` 把数据写入 Tile `A`；
2. `TADD` 读取 `A` 和 `B`，写入 `C`；
3. `TSTORE` 把 `C` 写回 GM；
4. 另一个生产者准备复用 `A` 的存储。

请指出：哪些位置存在 RAW、WAR 或 WAW？哪些边界需要显式同步？哪些可以由数据依赖自然保证？

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/05-synchronization_zh.md`，找到：

1. event synchronization 契约的三条要求；
2. 冒险类别的四项；
3. Auto/Manual 同步职责的三条。

再打开 `pto-isa-v9.2.2/docs/isa/MGATHER_zh.md`，找到显式握手示例，并说明它保护的是哪一类冒险。

### 本章小结

- 并行执行需要同步来处理 RAW、WAR、WAW 和跨流水线交接冒险。
- event synchronization 在操作集合之间建立顺序点，并保证顺序点前后的可见性。
- 事件模型支持流水线交接、资源复用和可复现执行。
- Auto 模式由工具链推导同步；Manual 模式由程序员显式保证；工具链不得删除必要的显式同步。
- 示例里的 `set_flag`/`wait_flag` 是具体实现表达；架构要求是顺序与可见性。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 写后读 | RAW | Read After Write：后面的读依赖前面的写（真依赖） | 第 5 章 |
| 读后写 | WAR | Write After Read：后面的写不能覆盖前面未读完的数据（反依赖） | 第 5 章 |
| 写后写 | WAW | 两次写之间的顺序必须确定 | 第 5 章 |
| 顺序点 | Ordering Point | 事件/同步建立的架构可见顺序边界 | 第 5 章 |
| 事件同步 | Event Synchronization | 用事件在生产者和消费者之间建立顺序点 | 第 5 章 |
| 握手 | Handshake | 生产者发出完成信号、消费者等待该信号的同步模式 | 第 5 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| 同步原语与 event synchronization 契约 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/05-synchronization_zh.md` §5.2–§5.3 |
| RAW/WAR/WAW 与跨流水线冒险 | [MANUAL] | 同上 §5.4 |
| 事件与依赖模型 | [MANUAL] | 同上 §5.5 |
| Auto/Manual 同步职责 | [MANUAL] | 同上 §5.6；`07-programming_zh.md` §7.2 |
| 同步诊断 | [MANUAL] | 同上 §5.7 |
| `set_flag`/`wait_flag` 的用途 | [LIB] | `pto-isa-v9.2.2/docs/isa/conventions_zh.md` §事件与同步 |
| MGATHER 显式握手示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/MGATHER_zh.md` §Row Coalesce—Embedding Lookup |
| TADD/TLOAD/TSTORE 的 `WaitEvents` 签名 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md`、`TLOAD_zh.md`、`TSTORE_zh.md` |
| Auto/Manual 架构职责 | [MANUAL] | `02-machine-model_zh.md` §2.6 |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 6 章 内存顺序与一致性：谁先看到谁

### 学习目标

读完本章，你应该能够：

1. 解释“依赖有序一致性”这个基线模型。
2. 区分本地 Tile、全局内存视图和同步状态在可见性上的角色。
3. 说明生产者写入在什么条件下对消费者可见。
4. 区分“未指定行为”与“实现定义行为”。
5. 写出一条生产者/消费者程序的同步要求。

### 先修知识

- 第 2 章的三种顺序与架构可见顺序域。
- 第 5 章的事件同步与冒险类别。
- 第 4 章的 GlobalTensor 与 TLOAD/TSTORE 搬运路径。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★★ |
| 关键概念 | 依赖有序一致性、内存可见性域、顺序保证、未指定 vs 实现定义、生产者/消费者时间线 |
| 与前章的关系 | 第 5 章讲"事件建立顺序"；本章讲"顺序如何体现为可见性" |
| 与后章的关系 | 第 11A 章的 `SYNCALL` 只给 barrier 不给可见性；第 17 章 §17.9 展开形式化内存顺序 |

**本章是全书第一个 ★★★ 章**。如果觉得吃力，先抓住一句话：**同步点之前的写，必须在同步点之后对依赖消费者可见。** 其余都是这句话的展开。

### 概念图与类比

把全局内存想成一块共享白板：

- 每个工位（Core）可以先在自己的便签（本地 Tile/缓存）上计算；
- 需要让别人看到时，才写到白板上；
- 但“写上去”和“别人看到”不是同一件事：别人可能还在看旧的白板照片（缓存），也可能还没收到“我写完了”的信号。

![生产者/消费者与内存可见性](figures/06-memory-order.svg)

*图 6-1：生产者写入、同步信号与消费者读取之间的可见性关系。示意图，非规范。*

事件/同步就是“我已经写到白板上了，你可以来看”的交接信号。PTO 不要求所有工位时时刻刻看到完全一致的白板，但要求在必要的顺序点之后，依赖的消费者能看到生产者的写入。

### 6.1 为什么需要内存顺序

PTO 程序允许不同资源域、不同流水线和不同片上对象在依赖允许时并行推进。只要存在多个代理访问同一份全局内存，就会遇到：

- 生产者什么时候把数据写到 GM；
- 消费者什么时候能从 GM 读到新值；
- 中间是否有缓存/缓冲；
- 哪些重排是允许的，哪些会破坏可观察语义。

MANUAL 第 10 章的目的，就是定义 PTO 虚拟 ISA 操作的架构可见内存顺序与可见性保证。

### 6.2 内存对象与顺序域

MANUAL 第 10 章 §10.2 把架构可见内存域分为：

| 内存对象/域 | 说明 |
|---|---|
| **Tile 本地值** | 片上局部数据，通常不直接被其他代理看到 |
| **全局内存视图** | 通过内存操作访问的全局内存 |
| **同步状态** | 影响可见性边界的 event/token 等状态 |

后端私有缓存/缓冲属于实现定义，但必须满足架构可见顺序结果。换句话说，后端可以有自己的缓存策略，但不能让程序观察到与架构顺序矛盾的结果。

### 6.3 一致性基线：依赖有序一致性

MANUAL 第 10 章 §10.3 给出的基线模型是“依赖有序一致性”：

- 数据依赖与显式同步定义必须满足的可见顺序；
- 相互独立操作在内部可以重排；
- 必需同步点必须建立定义的可见性关系。

这三句话可以这样理解：

1. **有依赖的地方必须有序**：消费者依赖生产者的数据，就必须看到正确的值。
2. **没有依赖的地方可以优化**：两条互不相干的操作，后端可以调整顺序。
3. **同步点是可见性的边界**：在必需同步点之后，生产者写入必须对依赖消费者可见。

这个模型既不是“所有操作全局顺序一致”，也不是“完全没有顺序”。它把顺序放在真正需要的地方。

### 6.4 顺序保证

MANUAL 第 10 章 §10.4 规定，一致性实现必须保证：

- 在必需同步/顺序点之后，生产者写入对依赖消费者可见；
- 显式依赖链中的内存操作保持链路顺序；
- event synchronization 与事件依赖定义的顺序在内存可见性上得到体现。

注意第三条：事件不仅影响“谁先执行”，还影响“谁先看到”。如果事件建立了顺序点，那么顺序点之前的写，必须在顺序点之后对消费者可见。

### 6.5 未指定与实现定义行为

MANUAL 第 10 章 §10.5 区分了两类“不由架构完全规定”的行为：

| 类别 | 含义 | 例子 |
|---|---|---|
| **未指定（unspecified）** | 架构没有规定结果，程序不应依赖 | 在定义域外访问或解释数据 |
| **实现定义（implementation-defined）** | 由具体后端决定，但必须在后端画像中说明 | 时序/缓存策略细节 |

后端内存优化只允许在不破坏可见顺序语义时进行。读到“某个缓存策略”“某个流水线时序”时，先判断它是实现定义还是架构保证；不要把实现细节写成程序依赖。

### 6.6 编程要求

MANUAL 第 10 章 §10.6 给出程序应当遵守的要求：

- 在生产者/消费者边界使用显式同步；
- 在无定义依赖时避免假设隐式全局顺序；
- 避免依赖未指定域外值；
- 在非工具自动同步场景下，Manual 模式程序员必须显式确保顺序。

对初学者来说，最实用的检查清单是：

1. 这段数据是谁写的？
2. 谁读它？
3. 读写之间有没有事件/同步边界？
4. 如果没有，程序有没有依赖一个架构不保证的顺序？

### 6.7 一个生产者/消费者时间线

下面是一个概念时间线，用来说明可见性要求；它不是具体 API 的调用示例：

```text
生产者 Core：
  TSTORE 把结果写入 GM
  ── 发出事件/同步信号 ──▶

消费者 Core：
  ◀── 等待事件/同步信号 ──
  TLOAD 从 GM 读取结果
```

架构要求是：

- 在消费者等待到同步信号之后，生产者的 TSTORE 结果必须对消费者的 TLOAD 可见；
- 如果消费者没有等待，或者同步没有覆盖到这段数据，消费者可能读到旧值；
- 具体的 flag/pipe 名字属于实现层，不能替代“生产者/消费者边界”的分析。

第 5 章的 MGATHER 示例展示了实现层如何用 `set_flag`/`wait_flag` 建立搬运流水线与向量流水线之间的顺序；本章把这个例子提升到内存可见性层面：**同步点之前的写，必须在同步点之后对依赖消费者可见。**

### 6.8 形式化内存顺序在哪里

[MIRROR] 有一个形式化的内存顺序单元（`pto-spec-v0.59.1.0/docs/arch/memory-model/ordering.md`，对应 ASL `asl/arch/memory-model/ordering.asl`），用 `coherence`、`reads-from`、`synchronizes-with`、`preserved program order` 等关系判断一个候选执行是否被允许。

**本章不展开它**——对建立可见性直觉没有必要，反而会引入大量形式化符号。它属于工具链与一致性验证的范围，放在 → 第 17 章 §17.9。

本章你只需要带走一句话：**架构层有形式化的顺序关系；实现层有缓存和流水线细节；两者不能用同一句话混写。**

#### 6.8.1 规范层的内存模型页面清单

| 页面（`pto-spec-v0.59.1.0/docs/` 下；中文版把 `docs/` 换成 `docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/`） | 内容 | 对应本章 |
|---|---|---|
| `arch/memory-model/ordering.md` | 形式化内存顺序（coherence / reads-from / synchronizes-with / preserved program order），判定候选执行是否被 PTO-RC 允许 | §6.3–§6.4；完整展开见 → 第 17 章 §17.9 |
| `tile/model/memory/load-store.md` | GM↔Tile 搬运的架构契约 | §6.2 全局内存视图；第 4 章 §4.6 |
| `tile/model/memory/atomics.md` | 原子语义（`AtomicNone`/`AtomicAdd`） | 第 11B 章 `TPUT` 的 `atomicType` |
| `tile/model/memory/atomic-tstore.md` | `TSTORE` 的原子变体 | 同上 |
| `tile/model/memory/stride.md` | 步长语义 | 第 3 章 §3.5 |
| `tile/model/memory/addressing.md` | 寻址 | 第 4 章 |
| `tile/model/memory/gather-scatter.md` | 索引访存 | 第 10 章 MGATHER |
| `tile/model/memory/restart.md` | 中断后重启语义 | 第 17 章 |
| `tile/model/memory/gm-atom-red.md` | GM 原子归约 | 第 11B 章 `TREDUCE` |
| `tile/model/memory/gm-obligation-progress.md` | GM 义务进度 | 第 17 章 |
| `tile/model/definedness/elements.md` | 元素已定义位图、`contents_defined` | §6.5 未指定行为；第 3 章 §3.10.2 |

**一条把本章与第 3 章连起来的结论**：第 6 章说"有效区域外默认未指定"，其机制在 `tile/model/definedness/elements.md`——`Null` 填充下域外元素**写入零载体但保持未定义**。所以"未指定"不是"没写"，而是"写了但语义上未定义"。**读出 0 不等于有定义。**


### 6.9 常见误解

> **常见误解 1：PTO 保证顺序一致性（sequential consistency）。**
> MANUAL 10 §10.3 的基线是“依赖有序一致性”：有依赖和显式同步的地方必须有序，独立操作可以重排。不是所有操作全局顺序一致。

> **常见误解 2：写进缓存就等于别人能看到。**
> 后端私有缓存/缓冲属于实现定义；架构只保证在必需同步点之后，依赖消费者能看到生产者写入。

> **常见误解 3：事件只影响计算顺序，不影响内存可见性。**
> MANUAL 10 §10.4 明确要求 event synchronization 与事件依赖定义的顺序在内存可见性上得到体现。

> **常见误解 4：有效区域外的值只要“看起来合理”就可以用。**
> 有效区域外默认是未指定；依赖未指定值会让程序行为不可移植。

> **常见误解 5：独立操作也一定按文本顺序执行。**
> 相互独立操作可以在内部重排；文本顺序不等于执行顺序。

### 练习

#### 概念题

1. 什么是“依赖有序一致性”？它和“所有操作全局顺序一致”有什么区别？
2. 内存可见性域包含哪几类对象？
3. 未指定行为与实现定义行为有什么区别？各举一个例子。

#### 代码阅读

阅读第 6.7 节的概念时间线，回答：

1. 生产者的哪条操作产生数据？消费者的哪条操作读取数据？
2. 如果消费者在生产者发出信号之前就执行 TLOAD，可能读到什么？
3. 这个例子中，同步点保护的是 RAW、WAR 还是 WAW？

#### 纸面实验

假设有两个 Core：

- Core A 执行 `TSTORE(gm, tileA)`，然后发出事件；
- Core B 等待事件后执行 `TLOAD(tileB, gm)`。

请回答：

1. 在事件之前，Core B 读 GM 是否一定看到 `tileA`？为什么？
2. 在事件之后，Core B 读 GM 是否一定看到 `tileA`？依据哪条架构保证？
3. 如果 Core A 和 Core B 访问的是不同的 GM 地址，是否还需要这个事件？这取决于什么？

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/10-memory-ordering-and-consistency_zh.md`，找到：

1. 依赖有序一致性的三条内容；
2. 顺序保证的三条内容；
3. 未指定与实现定义行为的区别。

再打开 `pto-spec-v0.59.1.0/docs/arch/memory-model/ordering.md`，只读 Reader guide 的 Purpose and scope 与 Boundaries 两节，记录它使用了哪些形式化关系名称（不需要理解全部细节；本章不展开，完整位置见 → 第 17 章 §17.9）。

### 本章小结

- PTO 的内存顺序基线是依赖有序一致性：依赖和显式同步处必须有序，独立操作可以重排。
- 架构可见内存域包括 Tile 本地值、全局内存视图和同步状态；后端缓存属于实现定义。
- 在必需同步点之后，生产者写入必须对依赖消费者可见；事件顺序必须体现在内存可见性上。
- 有效区域外访问/解释通常是未指定；缓存/时序细节是实现定义。
- 写生产者/消费者代码时，先找数据依赖，再找同步边界，最后才看具体 flag/pipe。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 内存顺序 | Memory Ordering | 多个代理对同一内存对象读写时的可见顺序规则 | 第 6 章 |
| 依赖有序一致性 | Dependency-Ordered Consistency | 依赖和显式同步定义必须满足的可见顺序模型 | 第 6 章 |
| 可见性 | Visibility | 一个代理的写入何时能被另一个代理观察到 | 第 6 章 |
| 未指定行为 | Unspecified Behavior | 架构没有规定、程序不应依赖的行为 | 第 6 章 |
| 实现定义行为 | Implementation-Defined Behavior | 由后端决定但必须记录的行为 | 第 6 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| 内存对象与顺序域 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/10-memory-ordering-and-consistency_zh.md` §10.2 |
| 依赖有序一致性基线 | [MANUAL] | 同上 §10.3 |
| 顺序保证 | [MANUAL] | 同上 §10.4 |
| 未指定与实现定义行为 | [MANUAL] | 同上 §10.5 |
| 编程要求 | [MANUAL] | 同上 §10.6 |
| 诊断与一致性测试 | [MANUAL] | 同上 §10.7 |
| 事件同步与可见性 | [MANUAL] | `05-synchronization_zh.md` §5.3；`10-memory-ordering-and-consistency_zh.md` §10.4 |
| 形式化 ordering 单元 | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/memory-model/ordering.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 7A 章 读一条指令页：TADD 的用法与实现检查

### 学习目标

读完本章，你应该能够：

1. 按"简介—数学语义—C++ 接口—约束—示例"的顺序读一条 LIB 指令页。
2. 解释 TADD 的迭代域、元素语义和有效区域要求。
3. 读懂 TADD 的 Auto、混合有效形状、Manual 三个示例。
4. 核对 A2/A3、Ascend 950、CPU_SIM 三类实现检查的差异。
5. 区分"架构接受集合""实现检查""后端画像"三个层次，并知道各自的查证位置。
6. 说明 `TASSIGN` 在 Auto 与 Manual 下的行为差异，避免把"写了 TASSIGN"当成"放置一定生效"。

### 先修知识

- 第 1–3 章：Tile、有效区域、物理形状、类型/布局合法性。
- 第 4 章：Tile 与 GlobalTensor 的分层。
- 第 5 章：事件与同步的基本概念。
- 会读 C++ 模板函数签名即可。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60–90 分钟 |
| 难度 | ★★☆（本书第一个"读文档"技能章） |
| 关键概念 | 页面阅读法、迭代域、实现检查、架构接受集合、后端画像、`TASSIGN` |
| 与前章的关系 | 第 1–6 章建立了"Tile / 有效区域 / 顺序"的心智模型；本章第一次把它落到一条具体指令的文档上 |
| 与后章的关系 | 第 7B 章把同一条 TADD 追到 [MIRROR] 与 [SPEC]；第 8–11 章用同一套读法读其他指令；第 14 章展开代际对照 |

本章只讲"**怎么用、某一代际允许什么**"。TADD 在架构层到底定义了什么（编码、填充、故障、别名），放在第 7B 章，不要在这里一次读完。§7A.8 会把前六章和本章的零件装成一个最小完整流程，作为全书的第一个"串起来"的时刻。

### 概念图与类比

读一条指令页，像读一张工业零件的规格表：

- **简介**告诉你这个零件是做什么的；
- **数学语义**给出最核心的计算规则；
- **C++ 接口**告诉你装配接口长什么样；
- **约束**告诉你哪些材料/尺寸/工位能用；
- **示例**给你一个最小装配样例；
- **实现检查**告诉你某一代设备的具体限制；
- **规范镜像/ASL**才是这个零件"必须满足"的最终契约（第 7B 章）。

![TADD：从使用到契约的三层阅读](figures/07-tadd-layers.svg)

*图 7A-1：LIB 使用页、MIRROR 镜像与 ASL 规范的分工。示意图，非规范。*

初学者最容易犯的错误，是把"规格表上的使用说明"当成"物理定律"。本章会反复提醒：LIB 页面是使用说明，MIRROR/ASL 才是架构契约。

### 7A.1 为什么从 TADD 开始

TADD 是最适合作为第一条指令的例子：

- 它的数学语义简单：逐元素加法。
- 它有完整的页面结构：简介、数学语义、C++ 接口、约束、示例。
- 它的约束足够丰富：数据类型、布局、有效区域、代际差异、运行时断言。
- 它在 MIRROR 中有清晰的架构契约，可以直接对照（第 7B 章）。
- 它是 VEC 逐元素算术族的参考成员；MIRROR 说明 `TSUB`、`TMUL`、`TMAX`、`TMIN` 复用同一套 bundle schema，只改变元素运算。

学会读 TADD，后面读 `TSUB`、`TMUL`、`TADDS` 等页面会快很多。

### 7A.2 页面结构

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

### 7A.3 数学语义与迭代域

#### 7A.3.1 数学语义

LIB 给出的语义是：

> 对每个元素 `(i, j)` 在有效区域内：`dst[i,j] = src0[i,j] + src1[i,j]`。

这里有两个关键词：

- **逐元素**：每个位置独立计算，不涉及跨元素归约。
- **有效区域内**：数学定义只覆盖有效区域。

#### 7A.3.2 迭代域

LIB 的约束段进一步说明：

- 该操作使用 `dst.GetValidRow()` / `dst.GetValidCol()` 作为迭代域。
- `dst`、`src0`、`src1` 可以使用不同的 C++ Tile 类型，包括不同的静态或动态 `ValidRow`/`ValidCol` 模板参数；前提是三者元素类型相同。
- A2A3、A5 和 CPU_SIM 都要求三个操作数的运行时有效行列数完全相同，不匹配时触发断言失败（`A2A3`/`A5`/`CPU_SIM` 代号含义见 → 第 14 章 §14.2）。

因此，TADD 的"有效区域"不是随便取一个 Tile 的有效区域，而是**以目的 Tile 的有效区域为迭代域，并要求三个操作数的运行时有效行列一致**。

### 7A.4 C++ 内建接口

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

### 7A.5 三个示例

#### 7A.5.1 Auto 示例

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

#### 7A.5.2 混合静态/动态有效形状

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

#### 7A.5.3 Manual 示例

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

### 7A.6 `TASSIGN` 速览与 Auto 下的空操作

第 7A.5.3 节引入了 `TASSIGN`，但它到第 11A 章才完整讲解。这里先给三个必须知道的点，否则你会在 Auto 模式下写出"看起来做了放置、实际什么都没做"的代码：

| 要点 | 内容 | 出处 |
|---|---|---|
| 作用 | 把 Tile 对象绑定到实现定义的片上地址，用于手动放置；不做计算 | [LIB] `TASSIGN_zh.md` |
| 两种形式 | 形式 1 `TASSIGN(obj, addr)`：运行时地址，无编译时边界检查；形式 2 `TASSIGN<Addr>(obj)`：编译时地址，含 `static_assert` 边界检查（SA-0351–SA-0354） | 同上 |
| **Auto 下是空操作** | 定义了 `__PTO_AUTO__` 时，`TASSIGN(tile, addr)` 是**空操作** | 同上"约束"段 |

同样的坑也适用于 `SYNCALL`：auto 构建路径（`__PTO_AUTO__`）下 `SYNCALL` 是 **no-op**（[LIB] `SYNCALL_zh.md`）。

**实践结论**：不要因为代码里"写了 `TASSIGN`/`SYNCALL`"就认为放置或同步一定生效。跨 Auto/Manual 复用同一段代码时，必须确认目标模式。完整讲解见 → 第 11A 章 §11A.2、第 12 章 §12.2.1。

### 7A.7 约束逐条读：三个层次先分清

LIB 的"约束"段按代际组织，这是读 TADD 最重要的部分。但在读之前，必须先把三个层次分清，否则一定会把"某一代能跑"当成"架构保证"。

#### 7A.7.1 三个层次

| 层次 | 谁定义 | 回答什么问题 | 查证位置 |
|---|---|---|---|
| **架构接受集合** | [SPEC] ASL / [MIRROR] | 架构上允许哪些类型、形状、布局、编码 | `pto-spec-v0.59.1.0/asl/`、`docs/` |
| **实现检查** | [LIB] 页面的"实现检查"段 | 某一代实现实际检查/支持哪些子集 | `pto-isa-v9.2.2/docs/isa/*_zh.md` |
| **后端画像** | [MANUAL] 第 11 章 | 一个后端整体支持哪些能力子集、一致性等级是多少 | `11-backend-profiles-and-conformance_zh.md` |

三者的关系是**包含关系**：架构接受集合 ⊇ 某一代的实现检查 ⊇ 该后端画像声明的子集。

> **一句话记忆**：只查 LIB → 低估架构能力；只查 MIRROR → 可能在某一代实现上失败。**先用 LIB 确认目标代际支持范围，再用 MIRROR 理解架构完整契约。** 第 7B 章会用 TADD 的类型集合做一次完整演示；第 14 章展开代际对照。

#### 7A.7.2 Atlas A2/A3

- `dst`、`src0`、`src1` 的数据类型必须相同，且必须是以下之一：`int32_t`、`int16_t`、`half`、`float`。
- 三个 Tile 的布局都必须是行主序（`TileData::isRowMajor`）。

#### 7A.7.3 Ascend 950PR/Ascend 950DT

- 三个操作数的数据类型必须相同，且必须是以下之一：`int32_t`、`uint32_t`、`int64_t`、`uint64_t`、`float`、`int16_t`、`uint16_t`、`half`、`bfloat16_t`、`uint8_t`、`int8_t`。
- 三个 Tile 的布局都必须是行主序。

#### 7A.7.4 CPU_SIM

- 三个操作数的数据类型必须相同。
- CPU_SIM 不额外限制为行主序；行主序、列主序及其他受支持的 Tile 布局分别使用对应操作数自身的偏移计算。

> **注意**：CPU_SIM 是仿真器路径，不是硬件代际。它的宽松行为不能反推到任何 NPU 代际上。第 9 章 §9.1.4 会用 `TROWSUM` 展示 CPU_SIM 内部还分 `A5` 与 `A2A3 兼容路径` 两条架构路径。

#### 7A.7.5 有效区域

- 使用 `dst.GetValidRow()` / `dst.GetValidCol()` 作为迭代域。
- 三个操作数可以是不同的 C++ Tile 类型，只要元素类型相同。
- A2A3、A5、CPU_SIM 都要求运行时有效行列完全一致；不匹配触发断言（代号含义见 → 第 14 章 §14.2）。

#### 7A.7.6 读约束的顺序

建议按以下顺序检查一个 TADD 调用：

1. 三个操作数的元素类型是否相同？
2. 目标代际是否支持这个元素类型？
3. 布局是否满足该代际要求？
4. 三个操作数的运行时有效行列是否一致？
5. 源 Tile 的有效区域内元素是否都已定义？（MIRROR 的合法性要求，见 → 第 7B 章 §7B.3）

第 5 条在 LIB 的约束段没有展开，但 MIRROR 明确把它列为合法性要求；这是"实现约定"和"架构契约"的一处典型分工。

### 7A.8 把前面学的串起来：第一个完整程序（纸面）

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

#### 7A.8.1 逐步拆解

| 步 | 做了什么 | 该查什么 | 依据 |
|---:|---|---|---|
| ① | 从 `__gm__ float* in` 构造全局张量视图。`Shape` 的最后两维构成 32×32 逻辑视图，`Stride` 给出行步长 32、列步长 1 | 视图是否携带了 shape/stride；前面维度为 1 时怎么理解 | 第 4 章 §4.2–§4.3 |
| ② | 声明三个本地 Tile。**声明不等于放置**：位置由 Auto 的工具链或 Manual 的 `TASSIGN` 决定 | `TileType::Vec` 属于哪个存储域（UB）；容量与对齐 | 第 3 章；第 11A 章 §11A.2.3 |
| ③ | 两次 `TLOAD` 把 GM 数据搬到片上 | 元素大小是否相等、布局对是否匹配（ND→ND）、运行时有效行列是否大于 0 | 第 4 章 §4.7；第 10 章 §10.2 |
| ④ | `TADD` 以 `dst` 的有效区域为迭代域做逐元素加法 | 三个操作数元素类型是否相同、目标代际是否支持、运行时有效行列是否一致 | 本章 §7A.3、§7A.7 |
| ⑤ | `TSTORE` 把结果写回 GM | 源 Tile 位置是否支持、布局对、元素大小 | 第 4 章 §4.7 |

#### 7A.8.2 三条你现在还答不了的追问

这三问是第 7B 章、第 6 章和第 12 章的内容。**先记下来，不要在这里硬猜**：

1. **`dst` 有效区域外的元素是什么值？** → 第 7B 章 §7B.3（默认 `Null`，未定义）。
2. **`TSTORE` 写完之后，另一个 Core 立刻能读到吗？** → 第 6 章（不能；要靠事件/同步建立可见性）。
3. **这段代码在 Auto 与 Manual 下行为一样吗？** → 第 12 章（`TASSIGN` 在 Auto 下是空操作；同步责任归属不同）。

#### 7A.8.3 一个必须避免的误读

这段代码里**没有 `set_flag`/`wait_flag`**，也没有 `TASSIGN`。这**不等于**"不需要同步"或"不需要放置"：

- 省略可能是因为它在 Auto 模式下，由工具链推导；
- 也可能只是教学片段省略了上下文。

**判断是否需要同步，要看生产者/消费者依赖，而不是看示例里有没有某个函数调用**（→ 第 5 章 §5.6）。

### 7A.9 常见错误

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

### 练习

#### 概念题

1. 为什么 TADD 适合作为第一条学习的指令？它覆盖了哪些页面结构？
2. TADD 的迭代域由哪个操作数决定？三个操作数的运行时有效区域必须满足什么关系？
3. "架构接受集合""实现检查""后端画像"三者是什么关系？各去哪里查？
4. LIB 页面缺了手册附录 B 模板中的哪三节？这会带来什么后果？
5. §7A.8 的完整流程里，为什么"没写 `set_flag`/`wait_flag`"不能推出"不需要同步"？

#### 代码阅读

阅读 7A.5.1 的 Auto 示例：

1. `TileT` 的元素类型和物理形状是什么？
2. `TADD(dst, src0, src1)` 的迭代域由谁决定？
3. 如果 `src1` 的运行时有效区域是 15×16，而 `dst` 是 16×16，在 A2/A3 上会发生什么？依据哪条材料？

#### 代码阅读（Manual 示例）

阅读 7A.5.3 的 Manual 示例：

1. 三次 `TASSIGN` 分别做了什么？它们改变 TADD 的语义了吗？
2. 如果这段代码在定义了 `__PTO_AUTO__` 的环境下编译，三次 `TASSIGN` 会怎样？
3. 形式 1 与形式 2 的 `TASSIGN` 有什么区别？哪一种有编译时检查？

#### 纸面实验

一个 FP32 Tile 的物理形状是 8×64，有效区域是 7×60：

1. 有效区域内有多少个元素会被 TADD 计算？
2. 物理 Tile 一共有多少个元素？
3. 有效区域外有多少个元素？
4. 有效区域外的元素一定被写成 0 吗？本章能回答这个问题吗？（提示：见 → 第 7B 章）

#### 约束核对

根据 LIB 的 TADD 页面，判断下列组合在对应目标上是否通过实现检查：

1. Atlas A2/A3，`bfloat16_t`，行主序，三个操作数有效区域一致。
2. Ascend 950PR，`bfloat16_t`，行主序，三个操作数有效区域一致。
3. CPU_SIM，`float`，列主序，三个操作数有效区域一致。
4. Atlas A2/A3，`float`，行主序，但 `src1` 有效区域比 `dst` 少一列。

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/isa/TADD_zh.md`：

1. 标出哪些内容是"实现检查"、哪些是语义、哪些是示例。
2. 找出该页面**没有**覆盖、但手册附录 B 模板要求覆盖的章节。
3. 打开手册 `appendix-b-instruction-contract-template_zh.md`，把模板的 10 个必需章节与 TADD 实际页面的章节列成对照表。

### 本章小结

- 读一条 LIB 指令页的顺序：简介—数学语义—C++ 接口—约束—示例。
- TADD 以 `dst` 的有效区域为迭代域，要求三个操作数运行时有效行列一致。
- 三个层次必须分清：架构接受集合（[SPEC]/[MIRROR]）⊇ 实现检查（[LIB] 分代际）⊇ 后端画像（[MANUAL] 11）。
- LIB 页面缺 `Diagnostics` / `Implementation-defined behavior` / `Compatibility`；"没写"不等于"没规定"。
- `TASSIGN` 在 Auto 模式下是空操作；`SYNCALL` 在 auto 构建路径下是 no-op。
- CPU_SIM 是仿真器路径，不能反推硬件代际。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 内建接口 | Intrinsic | 实现库提供的、可在 C++ 中直接调用的指令接口 | 第 7A 章 |
| 迭代域 | Iteration Domain | 指令逐元素计算所覆盖的索引范围，TADD 取 `dst` 的有效行列 | 第 7A 章 |
| 架构接受集合 | Architecture-Accepted Set | [SPEC]/[MIRROR] 规定的完整类型/形状/布局集合 | 第 7A 章 |
| 实现检查 | Implementation Check | [LIB] 页面按代际列出的实际检查范围 | 第 7A 章 |
| 后端画像 | Backend Profile | [MANUAL] 11 描述的后端能力子集与一致性等级 | 第 7A 章 |
| 资源绑定 | Resource Binding | 把 Tile 绑定到实现定义的片上地址（`TASSIGN`） | 第 7A 章 |

### 本章来源与版本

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

---

## 第 7B 章 第一次溯源：从 LIB 到 MIRROR 与 ASL

### 学习目标

读完本章，你应该能够：

1. 说明 MIRROR 页面各小节的作用，区分 `Reader guide`（非规范）与契约小节（规范摘要）。
2. 说出 TADD 的编码类、block 组成、接受的数据类型集合、布局、填充、故障、别名与内存效果。
3. 解释 `BSTART` / `B.DATR` / `B.DIM` / `B.IOT` / `BSTOP` 各自在 block 里做什么。
4. 说出 PTO 主要数据格式的位宽与位域布局，知道"类型被接受"与"该类型有定义的元素结果"为什么不是一回事。
5. 指出 LIB 与 MIRROR 之间至少三处层次差异，并说明它们为什么不矛盾。
6. 在 ASL 中找到 TADD 的一条规范性 MUST 语句。

### 先修知识

- 第 7A 章的 TADD 用法、实现检查、三个层次（架构接受集合 / 实现检查 / 后端画像）。
- 第 3 章的有效区域、物理/有效形状、填充。
- 不需要会写 ASL，只需要会定位和引用。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 90–120 分钟 |
| 难度 | ★★★（本书第一个"读规范"技能章） |
| 关键概念 | MIRROR 页面结构、`Reader guide`、selector 编码、block 组成、`PadValue`、故障、别名、ASL 的 NDF/DOC |
| 与前章的关系 | 第 7A 章讲了"怎么用、某代际允许什么"；本章讲"架构上到底定义了什么" |
| 与后章的关系 | 第 16 章把溯源方法系统化（NDF/DOC/编码细节）；第 8–11 章的"深入阅读"都复用本章的读法 |

本章的目的一句话：**让你能独立回答"这条指令在架构上保证什么"，并且知道去哪里找证据。**

### 概念图与类比

把三层材料想成三份地图：

- **LIB 页面**是"使用地图"：告诉你怎么调用、有哪些实现检查、示例怎么写。
- **MIRROR 页面**是"带注释的规范地图"：从 ASL 生成，给出可读的契约摘要，但注释部分不是规范。
- **ASL 文件**是"法律条文"：最终说什么算数。

使用地图方便，但不能替代法律条文；带注释的地图也可能把"解释"和"条文"混在一起，所以要看清楚哪一段是 `Reader guide`。

![规范溯源：LIB → MIRROR → ASL](figures/16-spec-trace.svg)

*图 7B-1：从使用页到镜像，再到 ASL 的溯源路径。示意图，非规范。*

> **中文规范页面**：`pto-spec-v0.59.1.0/docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/` 下有规范参考文档的中文版（`arch` 77 页、`block` 172 页、`scalar` 494 页、`tile` 217 页）。**读契约时优先用中文版**，本节给出的英文路径把 `docs/` 换成该前缀即可得到中文版。注意：中文版只翻译 `Reader guide` 等解释性段落，`Normative identity`、字段名、类型名仍为英文原文——这正好对应"解释可读、契约以 ASL 为准"。

### 7B.1 为什么要溯源

第 7A 章已经暴露了三个 LIB 覆盖缺口：

| 缺口 | 表现 | 只有 MIRROR/ASL 能回答 |
|---|---|---|
| 填充语义 | LIB 的 TADD 页面完全没提有效区域外写什么 | 省略 `B.DATR` → `PadValue=Null`（未定义） |
| 编码身份 | LIB 把 TADD 暴露成一个 C++ 函数，看不出它有没有独立操作码 | `Standalone opcode: no`，由 `BSTART.VEC` 选择 |
| 故障与别名 | LIB 只给运行时断言，不给架构故障与源/目的别名规则 | `Fault_TileLegality` 条件；源在首次目的写入前快照 |

**通用规则**：只要你的程序依赖"没写出来的那部分行为"，就必须回到 [MIRROR]/[SPEC]。**不要从"LIB 没提"推断"默认清零""默认有序""默认不检查"。**

### 7B.2 MIRROR 页面结构

以 TADD 为例，MIRROR 页面（`pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`）包含：

| 小节 | 作用 | 规范性 |
|---|---|---|
| `GENERATED FROM` | 指出生成来源 ASL 路径 | 元数据 |
| `Normative ASL source` | 规范 ASL 路径 | 元数据 |
| `Normative identity` | 指令身份锚点 | 规范身份 |
| `Reader guide` | 面向读者的解释 | **非规范** |
| `Classification and execution engine` | 指令类与执行引擎 | 契约摘要 |
| `Assembly` | 汇编形式 | 契约 |
| `Encoding` | 编码载体/selector/function/mode | 契约 |
| `Encoding class` | 是否 selector-encoded、是否有独立操作码 | 契约 |
| `Operands and results` | 操作数/结果角色 | 契约 |
| `Decode` / `Operation` | 从 ASL 生成的函数片段 | 规范片段 |
| `Block composition` | 指令的 block 组成 | 契约 |
| `Defaults and encoded zero` | 默认值与编码零的含义 | 契约 |
| `Legality` | 合法性约束 | 契约 |
| `State effects` | 状态效果（含填充） | 契约 |
| `Memory effects and ordering` | 内存效果与顺序 | 契约 |
| `Exceptions` | 故障条件 | 契约 |
| `Examples` | 示例 | 非规范示例 |

#### 7B.2.1 `Reader guide` 是非规范的

MIRROR 页面在 `Reader guide` 开头明确写着：

> **Non-normative explanation.** Exact behavior remains owned by the ASL source and generated contract on this page.

这句话的意思是：`Reader guide` 里的解释、设计意图、类比，都是帮助你理解的，不是最终契约。你不能用 `Reader guide` 推翻 `Legality`/`Exceptions`/ASL。

### 7B.3 架构层的关键事实

MIRROR 给出的架构事实包括：

1. **没有独立操作码**：TADD 是 `selector-encoded-block-operation`，由 `BSTART.VEC` Mode 0 Function 0（TEPL selector `0x000`）选择。
2. **Block 组成**：`BSTART.VEC TADD, DataType`、`B.DATR PadValue, Layout`、`B.DIM LB0=ValidCol`、`B.DIM LB1=ValidRow`、`B.DIM LB2=Col`、`B.IOT ...`、`BSTOP`。
3. **接受的数据类型集合**：`FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`、`S64`、`S32`、`S16`、`S8`、`U64`、`U32`、`U16`、`U8`。
   - 但 MIRROR 同时说明：TADD 触及的浮点逐元素算术 profile 只对 `FP64`、`FP32`、`FP16`、`BF16` 定义；对 `TF32`、`HF32`、`E4M3`、`E5M2`，ASL 不给出元素结果。**"数据类型被接受"与"该类型有定义的元素结果"不是同一件事。**
4. **布局**：默认 `RowMajor`；显式 Layout 可以选择 `CUBE_M16` 或 `CUBE_M32`；`CUBE_N8`、Shared、混合布局非法；64 位操作只有在 `CUBE_M32` 下合法，`CUBE_M16` 拒绝。
5. **填充**：省略 `B.DATR` 选择 `PadValue=Null`；显式 `00/01/10/11` 分别选择 `Zero/Max/Min/Null`。
6. **故障**：缺少 LB0、`B.IOT` 格式错误、出现 `B.IOR`/`B.IOS`、源形状或载体宽度不匹配、源元素未定义、不支持的 DataType、目的容量非法，都会在目的效果之前触发 `Fault_TileLegality`。
7. **排序**：两个源 payload 在第一次目的写入前快照，源/目的别名按先读后写处理。
8. **内存效果**：无。

### 7B.4 Block 字段最小解释

第 7B.3 节第 2 条列出了 TADD 的 block 组成，但没解释这些命令是什么。下面按 [MIRROR] `docs/block/` 下的页面给出最小解释——**只讲"它做什么"，不讲编码细节**。

| 命令 | 类别 | 做什么 | TADD 里的用法 | 依据 |
|---|---|---|---|---|
| `BSTART.VEC` | 块起始 | 开启一个 VEC 块，并通过 selector / mode / function 选定要执行的操作 | Mode 0 Function 0（TEPL selector `0x000`）= TADD | `block/encoding/C.BSTART*.md` |
| `B.DATR` | 头部属性 | 可选 32 位命令，**锁存**本块 Tile 操作要读的数据属性：`DataType`、`Layout`、`PadValueOrByteId`、`CMode`、`RMode`、`Sat`、`Canonicalize`，以及两个 ExecutionMask 控制 `PredInv`/`Zero`。它**不改变任何 Tile、寄存器或内存状态**，只记录值 | 承载 `PadValue` 与 `Layout`；省略时 `PadValue=Null`、`Layout=RowMajor` | `block/attributes/B.DATR.md` |
| `B.DIM` | 头部属性 | 写一个 bundle-local 维度寄存器 `LB0`/`LB1`/`LB2`（绝对 GPR + 17 位立即数的低 16 位，零扩展）。**`B.DIM` 本身不给寄存器含义**，由操作 schema 决定 | TADD 读 `LB0`=ValidCol、`LB1`=ValidRow、`LB2`=Col；`LB0` 必须提供且非零 | `block/attributes/B.DIM.md`、`block/model/schema/dimensions.md` |
| `B.IOT` | 头部操作数 | 把 Local Tile 绑定到当前块的操作：一条 `B.IOT` 最多命名两个源 Tile、一个可选新目的、一个 PE 参与模式，以及结束绑定序列的 `L` 标志。**它自身不执行任何东西**，只追加一条绑定记录；源在 stage-2 准备阶段解析，早于任何目的分配 | 恰好一条终止性 Local `B.IOT`，提供两个有序源 + 一个新分配的目的；`B.IOR`/`B.IOS` 不被接受 | `block/operands/B.IOT.md` |
| `BSTOP` | 块结束 | 结束当前块 | 收尾 | `block/encoding/C.BSTART.md` |

三条容易踩的规则：

1. **头部命令有位置约束**。`B.DATR` 只能在块活跃且仍在头部时出现（`BSTART` 之后、第一条主体指令之前），每块至多一次，且必须出现在任何 `B.IOR`/`B.IOT`/`B.IOS` 之前；违反会触发 `Fault_BundleControl`。
2. **相对选择器表示"第几代"**。`T#1` 是最新的 T 代，`T#2` 是次新的一代。所以 MIRROR 的 worked example 里写 `T#1`、`T#2` 是在说"两个源分别是最近两代 Local Tile"。
3. **源在目的分配之前解析**。这正是 TADD"源/目的别名按先读后写处理"的机制来源：`ResolveBundleRelativeTileSources` 在 stage-2 准备阶段把选择器映射到物理 Tile，早于任何目的分配。

> **不需要现在掌握编码**。`B.IOT` 的 6 位相对选择器、`funct3` 生命周期选择、`SizeCode` 检查顺序等细节属于第 16 章的进阶内容。本章只要能回答"这个命令在 block 里负责什么"。

### 7B.5 数据类型最小解释

第 7B.3 节第 3 条列了 16 个类型，但一个都没解释。下面按 [MIRROR] `docs/arch/data-types/formats/` 的逐格式页面给出位域布局（全部已核实）：

| 格式 | carrier | lane | lanes/carrier | 符号位 | 指数位 | 尾数位 | 指数偏置 | 备注 |
|---|---:|---:|---:|---|---|---|---:|---|
| `FP64` | 64 | 64 | 1 | 1 @ 63 | 11（62:52） | 52（51:0） | 1023 | |
| `FP32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 23（22:0） | 127 | |
| `TF32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 10（22:13） | 127 | 另有 13 个必须为 0 的低位 |
| `HF32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 11（22:12） | 127 | 另有 12 个必须为 0 的低位 |
| `FP16` | 16 | 16 | 1 | 1 @ 15 | 5（14:10） | 10（9:0） | 15 | |
| `BF16` | 16 | 16 | 1 | 1 @ 15 | 8（14:7） | 7（6:0） | 127 | 与 FP32 同指数宽度 |
| `E4M3` | 8 | 8 | 1 | 1 @ 7 | 4（6:3） | 3（2:0） | 7 | |
| `E5M2` | 8 | 8 | 1 | 1 @ 7 | 5（6:2） | 2（1:0） | 15 | |
| `E2M1X2` | 8 | 4 | 2 | 1 @ 3 | 2（2:1） | 1（0:0） | 1 | 4 位 lane，每 carrier 打包两个 |
| `E1M2X2` | 8 | 4 | 2 | 1 @ 3 | 0 | 3（2:0） | 0 | 无指数位 |
| `E8M0` | 8 | 8 | 1 | 无 | 8（7:0） | 无 | 127 | 缩放格式，不是普通浮点 |
| `HiF8` | 8 | 8 | 1 | — | 0–4 | 1–3 | 无固定偏置 | 点域解码 |

整数类型 `S64`/`S32`/`S16`/`S8`/`U64`/`U32`/`U16`/`U8` 见 `docs/arch/data-types/integer.md`。

**三条必须记住的结论：**

1. **"类型被接受"≠"该类型有定义的元素结果"**。TADD 的架构接受集合包含 `TF32`/`HF32`/`E4M3`/`E5M2`，但 TADD 触及的浮点逐元素算术 profile 只对 `FP64`/`FP32`/`FP16`/`BF16` 给出元素结果；对其余四种，ASL **不给出元素结果**。
2. **`TF32`/`HF32` 不是"32 位容器里放 32 位浮点"**。它们用 32 位 carrier，但只有 10/11 位尾数，低位必须为 0。`TF32` 页面明确说：这些必须为 0 的低位"正是更宽 carrier 必须丢弃的低位"，所以由窄化得到的 carrier 一定能通过编码检查。
3. **`E8M0` 不是数值类型**。它的 8 位全是指数，没有符号位和尾数位，用于 MX 类缩放（第 10 章 §10.5.1）。

> **完整速查表**见 → 附录 F（缩写与代号）中的"数据格式"一节。

### 7B.6 三处必须讲清楚的层次差异

#### 差异一：数据类型集合

- MIRROR 的架构接受集合包含 `FP64`、`TF32`、`HF32`、`E4M3`、`E5M2`、`S64`、`U64` 等 16 种。
- LIB 的 A2/A3 实现检查只允许 `int32_t`、`int16_t`、`half`、`float`；950 的实现检查允许更多，但仍不是 MIRROR 的全部集合。

**这不是矛盾，而是层次不同。** MIRROR 定义架构接受集合；LIB 的"实现检查"定义某一代实现实际检查/支持的范围。写程序时，如果你只查 LIB，可能会低估架构能力；如果你只查 MIRROR，可能会在某一代实现上失败。正确做法是：先用 LIB 确认目标代际的支持范围，再用 MIRROR 理解架构契约的完整集合。

#### 差异二：C++ 内建接口 vs 无独立操作码

- LIB 把 TADD 暴露为一个 C++ 模板函数。
- MIRROR 说 TADD 没有独立操作码，是被 `BSTART.VEC` 选择的块操作。

**这也不是矛盾。** C++ 内建接口是实现的编程接口；TADD 的架构编码仍然是 selector-encoded。不要把"有一个叫 TADD 的函数"误认为"有一条叫 TADD 的机器指令"。

#### 差异三：填充语义

- LIB 的 TADD 页面没有展开有效区域外的填充规则。
- MIRROR 明确规定：默认 `Null`（未定义），显式 `Zero/Max/Min` 才是已定义填充。

这是 LIB 的覆盖缺口，不是架构差异。写依赖填充值的程序时，必须回到 MIRROR/ASL，不能从 LIB 页面"没提"推断"默认清零"。

### 7B.7 ASL 中的一条规范性语句

ASL 的 NDF 契约中有一句：

> TADD MUST select VEC Mode 0 Function 0 and MUST consume exactly two ordered Local Tile sources plus one newly allocated Local Tile destination.

这句话把 TADD 的架构身份说得很清楚：它是 VEC 的一个块操作，恰好消费两个有序 Local Tile 源和一个新分配的 Local Tile 目的。C++ 签名里的三个引用参数，是这句话在实现库中的投影，而不是它的替代品。

### 7B.8 常见错误

> **常见错误 1：把 TADD 当成一条独立机器指令。**
> MIRROR 明确 `Standalone opcode: no`。TADD 是被 `BSTART.VEC` 选择的块操作。

> **常见错误 2：把 LIB 的 A2/A3 类型列表当成架构的全部类型集合。**
> MIRROR 的架构接受集合更大；LIB 只是某一代实现的检查范围。两者层次不同，不能互相替代。

> **常见错误 3：有效区域外默认是 0。**
> MIRROR 的默认是 `Null`（未定义）；要零填充必须显式选择 `Zero`。

> **常见错误 4：TADD 会写全局内存。**
> MIRROR 明确 TADD 的 memory effects 为 none；它只写目的 Tile。

> **常见错误 5：认为"类型被接受"就等于"该类型有定义的元素结果"。**
> `TF32`/`HF32`/`E4M3`/`E5M2` 在 TADD 的接受集合里，但 ASL 不给出它们的元素结果。

> **常见错误 6：把 `B.DIM` 的 `LB0`/`LB1`/`LB2` 当成固定含义。**
> `B.DIM` 本身不给寄存器含义；是操作 schema 决定。TADD 读作 `ValidCol`/`ValidRow`/`Col`，换一条指令含义可能不同。

> **常见错误 7：把 `Reader guide` 当成规范。**
> `Reader guide` 明确是非规范性解释；最终行为由 ASL 拥有。

### 练习

#### 概念题

1. 为什么"C++ 有 TADD 函数"不能推出"架构有一条 TADD 独立操作码"？
2. `B.DATR` 与 `B.DIM` 各自在 block 里做什么？它们改变 Tile 状态吗？
3. 为什么"类型被接受"与"该类型有定义的元素结果"必须分开看？举 TADD 的例子。
4. `TF32` 与 `FP32` 都用 32 位 carrier，为什么必须当作不同格式？

#### 代码阅读

打开 TADD 的 MIRROR 页面（`pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`，或中文版对应路径）：

1. 找到 `GENERATED FROM` 和 `Normative ASL source` 的路径。
2. 找到 `Standalone opcode` 的值。
3. 找到 `PadValue` 的默认值和显式编码。
4. 找到 `Exceptions` 中至少三条故障条件。
5. 确认 `Reader guide` 开头是否写着非规范声明。

#### 纸面实验

1. 一个 FP32 Tile 的物理形状是 8×64，有效区域是 7×60，填充为 `Zero`。执行 TADD 后，有多少个元素被计算？多少个被定义为 0？
2. 如果填充是 `Null`，有效区域外有多少个元素有定义？
3. 三个操作数中，`src1` 的有效区域是 7×59。按 A2/A3 的实现检查是否合法？按 MIRROR 的合法性要求呢？

#### 约束核对

判断下列说法属于哪一层（架构契约 / 实现约定 / 硬件代际约束），并指出依据路径：

1. TADD 的三个操作数运行时有效行列必须一致，不匹配触发断言。
2. TADD 省略 `B.DATR` 时 `PadValue=Null`。
3. A2/A3 上 TADD 只支持 `int32_t`、`int16_t`、`half`、`float`。
4. TADD 的两个源在第一次目的写入前快照。
5. TADD 没有全局内存副作用。

#### 规范溯源

打开 `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`，找到：

1. `standalone_opcode` 的值；
2. 接受的数据类型集合；
3. 一条以 `MUST` 开头的规范性语句；
4. `PadValue` 的默认值。

再打开 `pto-spec-v0.59.1.0/docs/block/attributes/B.DIM.md`，确认 `B.DIM` 是否给 `LB0`/`LB1`/`LB2` 赋予固定含义。

### 本章小结

- 溯源链是 LIB（怎么用）→ MIRROR（契约摘要）→ ASL（最终条文）；`Reader guide` 非规范。
- TADD 没有独立操作码，由 `BSTART.VEC` Mode 0 Function 0 选择；block 由 `BSTART`/`B.DATR`/`B.DIM`/`B.IOT`/`BSTOP` 组成。
- `B.DATR` 只锁存属性不改状态；`B.DIM` 只写 `LB` 寄存器不给含义；`B.IOT` 只追加绑定不执行。
- 有效区域外默认 `Null`（未定义），要零填充必须显式选择 `Zero`。
- 架构接受 16 种类型，但浮点逐元素 profile 只对 `FP64`/`FP32`/`FP16`/`BF16` 给出元素结果。
- "类型被接受"与"该类型有定义结果"、"C++ 有函数"与"架构有操作码"都是必须分开的两件事。
- 规范参考文档有中文版（`docs/site/i18n/zh-CN/...`），读契约时优先用中文版。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 选择器编码 | Selector-Encoded | 指令没有独立操作码，由 bundle 中的 selector/function/mode 选择 | 第 7B 章 |
| 块 | Block | 由 `BSTART` 开启、`BSTOP` 结束的指令束；TADD 是一个 block 操作 | 第 7B 章 |
| 块数据属性 | Block Data Attributes (`B.DATR`) | 锁存本块操作要读的数据属性的头部命令，不改变状态 | 第 7B 章 |
| 束内维度寄存器 | Bundle-local Dimension (`LB0`/`LB1`/`LB2`) | 由 `B.DIM` 写入、含义由操作 schema 决定的维度寄存器 | 第 7B 章 |
| 预检 | Preflight | 在产生目的效果之前完成的合法性检查 | 第 7B 章 |
| 填充值 | PadValue | 有效区域外物理元素的写入语义（Zero/Max/Min/Null） | 第 7B 章 |
| 别名 | Aliasing | 源和目的指向同一块 Tile/存储的情况 | 第 7B 章 |
| Tile 合法性故障 | Fault_TileLegality | 操作数/编码/形状/类型等不合法时触发的故障 | 第 7B 章 |
| 束控制故障 | Fault_BundleControl | 头部命令位置或次数违规时触发的故障 | 第 7B 章 |
| 载体 | Carrier | 存放一个或多个逻辑 lane 的物理位宽 | 第 7B 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| TADD 无独立操作码、selector 编码 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md` "Encoding class"/"Encoding" |
| 架构接受的数据类型集合、布局、填充、故障、别名、内存效果 | [MIRROR] | 同上 "Legality""State effects""Memory effects and ordering""Exceptions" |
| TADD MUST 语句 | [SPEC] | `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`（NDF 契约） |
| `B.DATR` 语义与位置约束 | [MIRROR] | `pto-spec-v0.59.1.0/docs/block/attributes/B.DATR.md` |
| `B.DIM` 语义、`LB` 寄存器无固定含义 | [MIRROR] | `pto-spec-v0.59.1.0/docs/block/attributes/B.DIM.md`、`docs/block/model/schema/dimensions.md` |
| `B.IOT` 语义、相对选择器、源解析时机 | [MIRROR] | `pto-spec-v0.59.1.0/docs/block/operands/B.IOT.md` |
| `BSTART` 编码类 | [MIRROR] | `pto-spec-v0.59.1.0/docs/block/encoding/C.BSTART.md`、`C.BSTART.STD.md` |
| 各数据格式的 carrier/lane/位域布局 | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/data-types/formats/{fp64,fp32,tf32,hf32,fp16,bf16,e4m3,e5m2,e2m1x2,e1m2x2,e8m0,hif8}.md` |
| 整数类型 | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/data-types/integer.md` |
| 规范参考文档中文版 | [MIRROR] | `pto-spec-v0.59.1.0/docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/` |
| LIB 页面的使用说明与实现检查 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md` |
| 分层模型与降层不变量 | [MANUAL] | `08-virtual-isa-and-ir_zh.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 8 章 逐元素与标量族：同一骨架，不同操作数

### 学习目标

读完本章，你应该能够：

1. 区分 Tile-Tile 逐元素、Tile-标量、Tile-立即数三类形式。
2. 解释 TADDS 与 TADD 的语义差异和接口差异。
3. 说明 TSHRS 的移位语义，以及 A2/A3、950、A6 的约束差异。
4. 用一张检查清单核对一个标量变体指令是否合法。
5. 识别“标量类型来自源 Tile 还是目的 Tile”这类容易忽略的细节。

### 先修知识

- 第 7A 章的 TADD 阅读方法。
- 第 3 章的类型、布局、有效区域。
- 基本的整数移位与标量运算。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | Tile-Tile / Tile-标量 / Tile-立即数、TADDS、TSHRS、标量类型来源、A6 代际语义差异 |
| 与前章的关系 | 第 7A 章建立了指令页读法；本章用它读两个标量变体 |
| 与后章的关系 | 第 14 章展开代际对照；第 15 章读对应的 IR 操作 `pto.tshrs` |

**本章有一个必须记住的细节**：TADDS 的标量类型来自**源** Tile，TSHRS 的标量类型来自**目的** Tile。两者不同，不能互相外推。

### 概念图与类比

逐元素家族像同一条装配线上的几种工位：

- **Tile-Tile**：两个托盘对应位置相加（TADD）。
- **Tile-标量**：一个托盘每个位置都加上同一个数（TADDS）。
- **Tile-立即数**：一个托盘每个位置按同一个编码值做运算（例如 TSHRS 的移位量）。

骨架相同：都在有效区域内逐元素计算；变化的是“第二个操作数”从哪里来，以及它带来哪些额外约束。

![PTO 指令族地图](figures/08-families.svg)

*图 8-1：PTO 指令族地图；本章聚焦 Tile-Tile 与 Tile-标量/立即数。示意图，非规范。*

### 8.1 三类逐元素形式

LIB 的指令族分类把逐元素运算分成：

- **Tile-Tile 逐元素运算**：两个 Tile 逐元素计算，例如 TADD、TSUB、TMUL、TMAX、TMIN。
- **Tile-标量 / Tile-立即数运算**：一个 Tile 与标量/立即数逐元素计算，例如 TADDS、TMULS、TMAXS、TSHRS。

第 7A 章的 TADD 是 Tile-Tile 的参考成员。本章看两个标量变体：TADDS 和 TSHRS。

### 8.2 TADDS：Tile 加标量

#### 8.2.1 语义

LIB 的 TADDS 页面给出的数学语义是：

```text
dst[i, j] = src[i, j] + scalar
```

对每个 `(i, j)` 在有效区域内成立。它把“第二个 Tile”换成了一个标量。

#### 8.2.2 C++ 接口

```cpp
template <typename TileDataDst, typename TileDataSrc, typename... WaitEvents>
PTO_INST RecordEvent TADDS(TileDataDst &dst, TileDataSrc &src0,
                           typename TileDataSrc::DType scalar,
                           WaitEvents &... events);
```

注意标量类型：`typename TileDataSrc::DType`，也就是**源 Tile 的元素类型**。这不是随便一个宿主标量类型；传参时要和源 Tile 的元素类型匹配。

#### 8.2.3 约束

LIB 的 TADDS 页面按代际给出实现检查：

| 检查项 | Atlas A2/A3 | Ascend 950PR/950DT |
|---|---|---|
| 元素类型 | `int32_t`、`int`、`int16_t`、`half`、`float16_t`、`float`、`float32_t` | `uint8_t`、`int8_t`、`uint16_t`、`int16_t`、`uint32_t`、`int32_t`、`int64_t`、`uint64_t`、`half`、`float`、`bfloat16_t` |
| Tile 位置 | 必须是 `TileType::Vec` | 必须是 `TileType::Vec` |
| 静态有效边界 | `ValidRow <= Rows` 且 `ValidCol <= Cols` | 同左 |
| 运行时有效区域 | `src0.GetValidRow() == dst.GetValidRow()` 且 `src0.GetValidCol() == dst.GetValidCol()` | 同左 |
| 布局 | 必须是行主序 | 必须是行主序 |

TADDS 页面**没有**给出 CPU_SIM 的实现检查段。因此“CPU_SIM 下 TADDS 支持哪些类型/布局”属于本地材料未覆盖，需要补充 LIB 的 CPU_SIM 材料，不能从 NPU 约束外推。

#### 8.2.4 示例

Auto 示例（逐字引自 LIB）：

```cpp
void example_auto() {
  using TileT = Tile<TileType::Vec, float, 16, 16>;
  TileT src, dst;
  TADDS(dst, src, 1.0f);
}
```

Manual 示例（逐字引自 LIB）：

```cpp
void example_manual() {
  using TileT = Tile<TileType::Vec, float, 16, 16>;
  TileT src, dst;
  TASSIGN(src, 0x1000);
  TASSIGN(dst, 0x2000);
  TADDS(dst, src, 1.0f);
}
```

Manual 示例通过 `TASSIGN` 显式绑定 Tile 的片上地址；TADDS 的语义不变。

### 8.3 TSHRS：Tile 按标量右移

#### 8.3.1 语义

LIB 的 TSHRS 页面给出的数学语义是：

```text
dst[i, j] = src[i, j] >> scalar
```

对每个 `(i, j)` 在有效区域内成立。它是按位右移，不是算术意义上的除法。

#### 8.3.2 C++ 接口

```cpp
template <typename TileDataDst, typename TileDataSrc, typename... WaitEvents>
PTO_INST RecordEvent TSHRS(TileDataDst &dst, TileDataSrc &src,
                           typename TileDataDst::DType scalar,
                           WaitEvents &... events);
```

注意这里的标量类型是 `typename TileDataDst::DType`，也就是**目的 Tile 的元素类型**；这与 TADDS 使用源 Tile 类型不同。读签名时要逐字看。

#### 8.3.3 约束与代际差异

LIB 的 TSHRS 页面给出的约束更丰富：

| 检查项 | Atlas A2/A3 | Ascend 950PR/950DT | A6 |
|---|---|---|---|
| 元素类型 | `int32_t`、`int`、`int16_t`、`uint32_t`、`unsigned int`、`uint16_t` | `int32_t`、`int16_t`、`int8_t`、`uint32_t`、`int64_t`、`uint64_t`、`uint16_t`、`uint8_t` | 同 950 |
| 相同元素类型 | `dst` 与 `src` 必须相同 | 同左 | 同左 |
| Tile 位置 | 必须是向量 Tile | 同左 | 同左 |
| 运行时有效区域 | 行列必须相等 | 同左 | 同左 |
| 标量取值 | 仅支持零和正值 | 仅支持零和正值 | **负值会使移位方向反转（按 `\|scalar\|` 左移）** |
| 64 位移位量 | 页面未说明 | 页面未说明 | `int64_t`/`uint64_t` 实际移位量为 `scalar & 63` |

这里有两个重要的“代际语义差异”，不是简单的支持/不支持：

1. A2/A3 和 950 的 TSHRS **只接受零和正标量**；A6 允许负标量，并把方向反转。
2. A6 对 64 位类型把移位量截为 `scalar & 63`。

如果把 A6 的负标量行为套到 A2/A3，或者把 A2/A3 的“仅正值”套到 A6，都会读错语义。遇到这种差异，必须按目标代际查 LIB/COMMUNITY，而不是用一个统一规则概括。

#### 8.3.4 示例

```cpp
void example() {
  using TileDst = Tile<TileType::Vec, uint16_t, 16, 16>;
  using TileSrc = Tile<TileType::Vec, uint16_t, 16, 16>;
  TileDst dst;
  TileSrc src;
  TSHRS(dst, src, 0x2);
}
```

这段示例把 `uint16_t` 源逐元素右移 2 位。

### 8.4 读标量变体的检查清单

读 TADDS、TSHRS 这类页面时，按以下顺序检查：

1. **标量类型**：来自源 Tile 还是目的 Tile？（TADDS 用源，TSHRS 用目的）
2. **标量取值域**：是否只允许零/正值？是否有负值方向反转？移位量是否截断？
3. **元素类型**：目标代际支持哪些？
4. **布局**：是否要求行主序？不同指令页面可能不同。
5. **有效区域**：运行时行列是否必须相等？静态有效边界是否必须落在物理形状内？
6. **代际**：当前结论属于哪个代际？有没有 A6 这类额外分支？
7. **CPU_SIM**：页面有没有给出 CPU_SIM 段？没有就写“本地材料未覆盖”。

### 8.5 常见错误

> **常见错误 1：把 TADDS 的标量类型当成目的 Tile 类型。**
> TADDS 签名的标量类型是 `TileDataSrc::DType`；TSHRS 是 `TileDataDst::DType`。两者不同。

> **常见错误 2：把 TSHRS 的负标量当成所有代际都支持。**
> A2/A3 和 950 只支持零和正值；A6 才允许负值并反转方向。

> **常见错误 3：把 TADDS 的“行主序”要求套到 TSHRS。**
> TADDS 页面明确要求行主序；TSHRS 页面列出的是向量 Tile、类型、有效区域等约束，没有给出同样的行主序断言。不要互相外推。

> **常见错误 4：从 NPU 支持推断 CPU_SIM 支持。**
> TADDS/TSHRS 页面没有 CPU_SIM 实现检查段；本地材料未覆盖 CPU_SIM 的支持范围。

> **常见错误 5：把 TADD 和 TADDS 混用而不检查操作数数量。**
> TADD 需要两个 Tile 源；TADDS 需要一个 Tile 源和一个标量。签名和语义都不同。

### 练习

#### 概念题

1. Tile-Tile、Tile-标量、Tile-立即数三类形式的共同点是什么？差异在哪里？
2. TADDS 与 TSHRS 的标量类型分别来自哪里？为什么这个细节重要？
3. 为什么 TSHRS 的 A6 行为不能直接套到 A2/A3？

#### 代码阅读

阅读 8.2.4 的 TADDS Auto 示例：

1. `TileT` 的元素类型和物理形状是什么？
2. 标量 `1.0f` 的类型是什么？它对应签名里的哪个模板参数？
3. 如果源 Tile 的元素类型是 `int16_t`，而标量传 `1.0f`，这个调用是否合理？应该查哪一层材料？

#### 纸面实验

1. 一个 4×4 的 Tile，有效区域 4×4，执行 `TADDS(dst, src, 2)`。写出 `dst(2,3)` 的表达式。
2. 一个 4×4 的 `uint16_t` Tile，有效区域 2×2，执行 `TSHRS(dst, src, 2)`。写出 `dst(1,1)` 的表达式。
3. 在 A6 上，如果 `scalar = -2`，`TSHRS` 的方向是什么？移位量是多少（以 `uint64_t` 为例）？

#### 约束核对

根据 LIB 页面判断：

1. Atlas A2/A3，`bfloat16_t` 的 TADDS 是否通过实现检查？
2. Ascend 950PR，`bfloat16_t` 的 TADDS 是否通过实现检查？
3. Atlas A2/A3，`int8_t` 的 TSHRS 是否通过实现检查？
4. Ascend 950PR，`int8_t` 的 TSHRS 是否通过实现检查？
5. A6，`scalar = -1` 的 TSHRS 是否合法？行为是什么？

#### 规范溯源

打开 `pto-spec-v0.59.1.0/docs/tile/tile-scalar-and-immediate/arithmetic/TADDS.md` 与 `.../logical/TSHRS.md`，找到：

1. 两类指令的规范身份；
2. 接受的数据类型集合；
3. 一条关于标量/立即数约束的规范性语句。

与 LIB 页面比较：LIB 的实现检查是否比 MIRROR 的接受集合更窄？如果是，说明这是层次差异，而不是矛盾。

### 本章小结

- Tile-Tile、Tile-标量、Tile-立即数共享逐元素骨架，差异在第二个操作数。
- TADDS 的标量类型来自源 Tile，要求向量 Tile、行主序、有效区域一致；TADDS 页面未给出 CPU_SIM 段。
- TSHRS 的标量类型来自目的 Tile；A2/A3/950 只支持零/正值，A6 允许负值并反转方向，64 位移位量按 `&63`。
- 读标量变体要逐项检查：标量类型、取值域、元素类型、布局、有效区域、代际、CPU_SIM。
- 不要从一条指令的约束外推到另一条，也不要把一个代际的语义套到另一个代际。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| Tile-标量运算 | Tile-Scalar Operation | 一个 Tile 与一个标量逐元素计算 | 第 8 章 |
| Tile-立即数运算 | Tile-Immediate Operation | 一个 Tile 与编码立即数逐元素计算 | 第 8 章 |
| 标量方向反转 | Scalar Direction Reversal | A6 的 TSHRS 中负标量使右移变为左移 | 第 8 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| TADDS 数学语义、接口、约束、示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADDS_zh.md` |
| TSHRS 数学语义、接口、约束、示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/TSHRS_zh.md` |
| TSHRS 的 A6 负标量与 64 位移位量 | [LIB] | 同上“实现检查 (A6)”段 |
| 逐元素/标量族分类 | [MANUAL] | `06-instructions_zh.md` §6.2、§6.5.2 |
| TADDS/TSHRS 镜像身份 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/tile-scalar-and-immediate/arithmetic/TADDS.md`、`.../logical/TSHRS.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 9 章 归约、广播与布局变换：轴决定语义

### 学习目标

读完本章，你应该能够：

1. 说明归约、广播、布局变换三类操作的共同点与差异。
2. 读懂 TROWSUM 的轴语义、接口和 `tmp` 要求。
3. 读懂 TROWEXPAND 的“每行第一个元素广播到整行”语义。
4. 说明 TCVT 的舍入/饱和参数与临时 Tile 行为。
5. 说明 TTRANS 的转置语义、源布局要求和 `tmp` 要求。
6. 用“轴—形状—布局—有效区域—临时空间”五步法检查这类指令。

### 先修知识

- 第 3 章的有效区域、物理/有效形状、步长。
- 第 7A 章的指令页阅读方法。
- 第 8 章的逐元素与标量族。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 75 分钟 |
| 难度 | ★★☆ |
| 关键概念 | 轴归约、轴广播、类型转换、转置、临时 Tile、CPU_SIM 双架构路径、五步检查法 |
| 与前章的关系 | 第 7A/8 章讲逐元素；本章讲"改变数据组织方式"的操作 |
| 与后章的关系 | 第 10 章讲矩阵与复杂运算；第 14 章展开代际对照 |

**本章的两个高频陷阱**：① TROWSUM 的"按行"是"每行一个结果"，不是"沿行求和"；② `tmp` 是接口必需参数，且是否被使用按代际不同。

### 概念图与类比

归约、广播、布局变换都在“改变数据的组织方式”：

- **归约**：把一行/一列压成一个值。像把一排数字加成一个总和。
- **广播**：把一个值/一行/一列复制到更大区域。像把一列标签贴到整行。
- **布局变换**：不改变元素集合，但改变元素的位置/顺序，例如转置、抽取、插入。

它们共同的陷阱是：**先问“沿哪个轴”，再问“有效区域是什么”，最后问“临时空间够不够”。**

![归约与广播：轴决定语义](figures/09-reduce-broadcast.svg)

*图 9-1：按行归约与按行广播。示意图，非规范。*

### 9.1 按行归约：TROWSUM

#### 9.1.1 语义

LIB 的 TROWSUM 页面给出的数学语义是：

```text
设 R = src.GetValidRow()，C = src.GetValidCol()
对 0 <= i < R：
  dst[i, 0] = sum_{j=0}^{C-1} src[i, j]
```

也就是说，它沿**列方向**把每一行加起来，结果写到目的 Tile 的第 0 列。

#### 9.1.2 C++ 接口

```cpp
template <typename TileDataOut, typename TileDataIn, typename TileDataTmp, typename... WaitEvents>
PTO_INST RecordEvent TROWSUM(TileDataOut &dst, TileDataIn &src,
                             TileDataTmp &tmp, WaitEvents &... events);
```

签名要求显式传入 `tmp`。`tmp` 不是可选装饰，而是接口的一部分；具体是否被使用、需要多大，按代际不同。

#### 9.1.3 约束

TROWSUM 的通用约束包括：

- `dst` 和 `src` 必须是 `TileType::Vec`；
- `src` 必须是标准 ND 布局：行主且非分形；
- `dst` 必须是非分形布局，且为 ND 布局，或列数严格为 1 的 DN 布局；
- `dst` 和 `src` 的元素类型必须一致；
- 运行时要求 `src.GetValidRow() != 0`、`src.GetValidCol() != 0`、`src.GetValidRow() == dst.GetValidRow()`。

代际类型支持：

| 代际 | 支持的元素类型 |
|---|---|
| Atlas A2/A3 | `half`、`float`、`int32_t`、`int16_t` |
| Ascend 950PR/950DT | `half`、`float`、`int32_t`、`int64_t`、`uint64_t`、`int16_t` |

对于 950 的 64 位类型，页面还有额外要求：输出有效列数应为 1（只写每个有效行的第 0 列）；ND 输出要求物理 `Cols % 4 == 0`；DN 输出要求物理 `Cols == 1` 且 `Rows % 4 == 0`；有效行数不必是 4 的倍数。

#### 9.1.4 CPU_SIM 的两条架构路径

`TROWSUM_zh.md` 的 CPU_SIM 实现检查不是一条统一规则，而是**按目标架构分成两条路径**。页面写明"目标架构取自调用线程的内存模型，不取决于宿主机硬件"：

| 路径 | 类型要求 | 运行时检查 | 数值行为 |
|---|---|---|---|
| **A5** | 输入输出类型必须相同；支持 `half`、`float`、`int16_t`、`int32_t`、`int64_t`、`uint64_t`；不支持原生 BF16 或混合输入输出类型 | Vec、ND/DN 布局、输入非空、有效行数相等均在运行时检查；**输入输出的物理行数可以不同** | 浮点用分组二叉树归约，每次加法转换回元素类型；整数按输出位宽回绕，不饱和 |
| **A2A3 兼容路径** | 支持的输入/输出类型组合：`half`/`half`、`half`/`float`、`bfloat16_t`/`bfloat16_t`、`bfloat16_t`/`float`、`float`/`float`、`int16_t`/`int16_t`、`int16_t`/`int32_t`、`int32_t`/`int32_t` | **物理行数必须相等**，但不执行 A5 专用的布局及有效区域断言 | 保留原累加循环；`half`/`bfloat16_t` 输出用 `float` 累加后转换，其他输出用自身类型 |

三条必须记住的边界：

1. **A2A3 兼容路径的行为不扩展 A2A3 NPU 的接口约束**（页面原文）。也就是说，CPU_SIM 的宽松行为不能反推硬件。
2. **两条路径的数值结果不保证逐位一致**。页面明确说 A2A3 行主序循环的向量化提示可能重排浮点加法，即使未启用 `-ffast-math`，也不保证严格从左到右累加。
3. **64 位整数在 CPU_SIM 上必须先选 A5 架构**。`TROWSUM_zh.md` 的 64 位 ND 输出示例下明确写："在 CPU_SIM 中使用 64 位整数的 `TROWSUM` 前，须选择 A5 架构"。

> **材料缺口**：LIB 页面把 CPU_SIM 的架构选择方式指向 `../coding/cpu_sim_zh.md#选择模拟目标架构`，但 `docs/coding/` 目录不在本地 LIB 快照内（与第 5 章提到的 `docs/coding/Event_zh.md` 是同一类缺口）。因此"如何在代码里选择 CPU_SIM 目标架构"属于**本地材料未覆盖**，需要补充 LIB 的 `docs/coding/` 材料。

#### 9.1.5 示例

```cpp
void example_auto() {
  using SrcT = Tile<TileType::Vec, float, 16, 16>;
  using DstT = Tile<TileType::Vec, float, 16, 1, BLayout::ColMajor>;
  using TmpT = Tile<TileType::Vec, float, 16, 16>;
  SrcT src;
  DstT dst;
  TmpT tmp;
  TROWSUM(dst, src, tmp);
}
```

注意目的 Tile 是 `16×1` 的 ColMajor Tile；它对应“每行一个结果”的形状。

### 9.2 按行广播：TROWEXPAND

#### 9.2.1 语义

LIB 的 TROWEXPAND 页面给出的数学语义是：

```text
设 R = dst.GetValidRow()，C = dst.GetValidCol()
对 0 <= i < R 且 0 <= j < C：
  dst[i, j] = src[i, 0]
```

它把每个源行的第一个元素广播到目的行的所有列。注意：**不是把整行复制过去**，而是取每行的第 0 列。

#### 9.2.2 C++ 接口

```cpp
template <typename TileDataDst, typename TileDataSrc, typename... WaitEvents>
PTO_INST RecordEvent TROWEXPAND(TileDataDst &dst, TileDataSrc &src, WaitEvents &... events);
```

#### 9.2.3 约束

TROWEXPAND 的实现检查包括：

- `dst` 和 `src` 必须是 `TileType::Vec`；
- `dst` 为非分形 RowMajor；`src` 可为非分形 RowMajor 或 ColMajor（`SLayout::NoneBox`）；
- 输入输出元素类型必须相同；
- A5 的源静态 `ValidCol` 必须为 1 或动态值 `-1`；单标量行广播应使用有效列数 1；
- 数据类型按代际不同：
  - A2/A3：`int8_t`、`uint8_t`、`int16_t`、`uint16_t`、`int32_t`、`uint32_t`、`half`、`bfloat16_t`、`float`；
  - 950：在 A2/A3 基础上增加 `int64_t`、`uint64_t`；
- 运行时：
  - A2/A3：若 `dstValidRow`、`dstValidCol`、`srcValidRow`、`srcValidCol` 中任意一个为零则提前返回；
  - 950：断言 `srcValidRow == dstValidRow`，且 `srcValidRow != 0 && srcValidCol != 0`。

#### 9.2.4 示例

```cpp
void example_auto() {
  using SrcT = Tile<TileType::Vec, float, 16, 8, BLayout::RowMajor, 16, 1>;
  using DstT = Tile<TileType::Vec, float, 16, 16>;
  SrcT src;
  DstT dst;
  TROWEXPAND(dst, src);
}
```

源 Tile 的物理形状是 16×8，但有效列是 1；目的 Tile 是 16×16。执行后，`dst(i, j) = src(i, 0)`。

### 9.3 类型转换：TCVT

#### 9.3.1 语义

LIB 的 TCVT 页面给出的数学语义是：

```text
dst[i, j] = cast_{rmode}(src[i, j])
```

`rmode` 是舍入策略（`pto::RoundMode`）。TCVT 是逐元素类型转换，不是布局变换。

#### 9.3.2 C++ 接口

页面给出四种重载，差别在于是否显式传入 `SaturationMode`、是否传入 `tmp`。核心形式包括：

```cpp
TCVT(dst, src, RoundMode mode, SaturationMode satMode, ...);
TCVT(dst, src, RoundMode mode, ...);
TCVT(dst, src, tmp, RoundMode mode, SaturationMode satMode, ...);
TCVT(dst, src, tmp, RoundMode mode, ...);
```

#### 9.3.3 约束与实现差异

- `dst` 和 `src` 必须在形状/有效区域方面兼容；
- 对给定 `RoundMode`，转换 `(src 元素类型) -> (dst 元素类型)` 必须被目标支持；
- 不显式给 `SaturationMode` 时，实现会按具体类型对选择目标定义的默认饱和行为；
- CPU_SIM 接受全部四种重载，默认饱和模式为 `SaturationMode::OFF`；
- 临时 Tile 的行为按代际不同：
  - CPU_SIM 接受 `tmp` 但不访问其存储；
  - A2/A3 在 `SaturationMode::OFF` 用于 `float -> int16`、`half -> int16`、`half -> int8` 时会使用临时 Tile；
  - 950 接受但不使用临时 Tile。

这说明：**“接口里有 `tmp`”不等于“所有代际都使用它”**。跨后端代码仍要按目标 NPU 的要求声明并分配。

#### 9.3.4 示例

Manual 示例（逐字引自 LIB）：

```cpp
void example_manual() {
  using SrcT = Tile<TileType::Vec, float, 16, 16>;
  using DstT = Tile<TileType::Vec, half, 16, 16>;
  SrcT src;
  DstT dst;
  TASSIGN(src, 0x1000);
  TASSIGN(dst, 0x2000);
  TCVT(dst, src, RoundMode::CAST_RINT);
}
```

### 9.4 转置：TTRANS

#### 9.4.1 语义

LIB 的 TTRANS 页面给出的数学语义是：

```text
dst[i, j] = src[j, i]
```

在有效转置域上成立。确切的形状/布局及转置域取决于目标硬件。

#### 9.4.2 C++ 接口

```cpp
template <typename TileDataDst, typename TileDataSrc, typename TileDataTmp, typename... WaitEvents>
PTO_INST RecordEvent TTRANS(TileDataDst &dst, TileDataSrc &src,
                            TileDataTmp &tmp, WaitEvents &... events);
```

#### 9.4.3 约束

- A2/A3：
  - `sizeof(TileDataSrc::DType) == sizeof(TileDataDst::DType)`；
  - 源布局必须是行主序；
  - 元素大小必须是 1、2 或 4 字节；
  - 支持的元素类型按宽度限制：4 字节 `uint32_t`/`int32_t`/`float`；2 字节 `uint16_t`/`int16_t`/`half`/`bfloat16_t`；1 字节 `uint8_t`/`int8_t`；
  - 转置大小取自 `src.GetValidRow()`/`src.GetValidCol()`。
- 950：
  - 同样要求源/目的元素大小一致；
  - 对输入输出的主维度强制执行 32 字节对齐；
  - 支持的元素类型按宽度同上。
- `tmp` 是接口要求；页面给出了按元素宽度、形状、路径计算最小 `tmp` 大小的公式。

#### 9.4.4 示例

```cpp
void example_auto() {
  using SrcT = Tile<TileType::Vec, float, 16, 16>;
  using DstT = Tile<TileType::Vec, float, 16, 16>;
  using TmpT = Tile<TileType::Vec, float, 16, 16>;
  SrcT src;
  DstT dst;
  TmpT tmp;
  TTRANS(dst, src, tmp);
}
```

### 9.5 五步检查法

读归约/广播/布局变换指令时，按以下顺序检查：

1. **轴**：沿行还是沿列？目的形状是什么？
2. **形状**：源/目的物理形状与有效区域是否兼容？
3. **布局**：源/目的是 ND、DN、RowMajor、ColMajor 还是分形布局？
4. **有效区域**：运行时哪些行列必须相等/非零？
5. **临时空间**：接口是否要求 `tmp`？目标代际是否真的使用它？需要多大？

### 9.6 常见错误

> **常见错误 1：把 TROWSUM 的“按行”理解成“沿行方向求和”。**
> 数学语义是 `dst[i,0] = sum_j src[i,j]`：固定行、沿列求和。

> **常见错误 2：把 TROWEXPAND 当成整行复制。**
> 它取的是 `src[i,0]`，把每行第一个元素广播到整行，不是复制整行。

> **常见错误 3：忘记 TROWSUM/TTRANS 的 `tmp`。**
> 签名要求显式传入 `tmp`；TROWSUM 的 A2/A3 路径会使用它，950 可能接受但不使用；TTRANS 的 `tmp` 大小按路径计算。

> **常见错误 4：认为 TCVT 的 `tmp` 在所有代际都生效。**
> CPU_SIM 接受但不访问；950 接受但不使用；A2/A3 只在特定转换中使用。

> **常见错误 5：忽略 TTRANS 的源布局要求。**
> A2/A3 明确要求源布局为行主序；不是任意布局都能直接转置。

> **常见错误 6：把 CPU_SIM 的 A2A3 兼容路径当成 A2/A3 NPU 的约束。**
> `TROWSUM_zh.md` 明确写"这些兼容行为不扩展 A2A3 NPU 的接口约束"。CPU_SIM 允许的混合输入输出类型（如 `half`→`float`）在 A2/A3 NPU 上并不因此合法。

> **常见错误 7：认为 CPU_SIM 的归约结果与硬件逐位一致。**
> 两条 CPU 路径的累加顺序不同；A2A3 路径的向量化提示可能重排浮点加法，页面明确不保证严格从左到右累加，也不保证不同编译器结果逐位一致。

### 练习

#### 概念题

1. TROWSUM 和 TROWEXPAND 的轴语义分别是什么？各举一个形状例子。
2. 为什么归约/广播/布局变换类指令经常需要 `tmp`？
3. TCVT 的 `RoundMode` 与 `SaturationMode` 分别控制什么？

#### 代码阅读

阅读 9.1.5 的 TROWSUM 示例：

1. `SrcT`、`DstT`、`TmpT` 的形状和布局分别是什么？
2. 如果 `src` 的有效区域是 16×16，`dst` 的有效区域应该满足什么关系？
3. 如果去掉 `tmp` 参数，这个调用还能编译吗？为什么？

#### 纸面实验

1. 一个 4×5 的源 Tile，有效区域 4×5，执行 TROWSUM。写出 `dst(2,0)` 的表达式。
2. 一个 4×5 的源 Tile，有效区域 4×5，执行 TROWEXPAND。写出 `dst(2,3)` 的表达式。
3. 一个 4×4 的源 Tile，有效区域 4×4，执行 TTRANS。写出 `dst(1,2)` 对应的源坐标。

#### 约束核对

根据 LIB 页面判断：

1. A2/A3 上 TROWSUM 支持 `int64_t` 吗？
2. 950 上 TROWSUM 支持 `int64_t` 吗？
3. A2/A3 上 TROWEXPAND 支持 `int64_t` 吗？
4. 950 上 TROWEXPAND 支持 `int64_t` 吗？
5. A2/A3 上 TTRANS 的源布局必须是什么？

#### 规范溯源

打开以下 MIRROR 页面，找到规范身份和数据类型/形状约束：

- `pto-spec-v0.59.1.0/docs/tile/reduce-and-expand/row-reduction/TROWSUM.md`
- `pto-spec-v0.59.1.0/docs/tile/reduce-and-expand/row-expansion/TROWEXPAND.md`
- `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/format-conversion/TCVT.md`

与 LIB 页面比较：哪些约束是架构接受集合，哪些是实现检查？

### 本章小结

- 归约/广播/布局变换的共同问题是轴、形状、布局、有效区域、临时空间。
- TROWSUM 沿列求和，结果写到第 0 列；TROWEXPAND 取每行第 0 列广播到整行。
- TCVT 是带舍入/饱和的逐元素类型转换；`tmp` 的使用按代际不同。
- TTRANS 是有效转置域上的 `dst[i,j]=src[j,i]`；A2/A3 要求源行主序，并要求 `tmp`。
- 读这类指令时，先把“轴”说清楚，再检查形状/布局/有效区域/临时空间。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 轴归约 | Axis Reduction | 沿某一轴把多个元素归约成一个结果 | 第 9 章 |
| 轴广播 | Axis Expansion | 把一个值/一行/一列复制到更大区域 | 第 9 章 |
| 类型转换 | Type Conversion | 带舍入/饱和策略的元素类型转换 | 第 9 章 |
| 转置 | Transpose | 在有效转置域上交换行列索引 | 第 9 章 |
| 临时 Tile | Temporary Tile | 指令执行所需的暂存 Tile，接口通常显式传入 | 第 9 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| TROWSUM 语义、接口、约束、示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/TROWSUM_zh.md` |
| TROWSUM 的 CPU_SIM 双架构路径与数值差异 | [LIB] | 同上 §CPU_SIM 实现检查 |
| CPU_SIM 架构选择方式（材料缺口） | [LIB] | 页面指向 `../coding/cpu_sim_zh.md`，该目录不在本地快照内 |
| TROWEXPAND 语义、接口、约束、示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/TROWEXPAND_zh.md` |
| TCVT 语义、重载、约束、示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/TCVT_zh.md` |
| TTRANS 语义、接口、约束、示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/TTRANS_zh.md` |
| 归约/扩展/布局族分类 | [MANUAL] | `06-instructions_zh.md` §6.5.3、§6.5.6 |
| TROWSUM/TROWEXPAND/TCVT 镜像 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/reduce-and-expand/...`、`.../elementwise-tile-tile/format-conversion/TCVT.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 10 章 数据搬运、矩阵与复杂运算：从数据流到计算引擎

### 学习目标

读完本章，你应该能够：

1. 把搬运、矩阵、复杂运算三类指令放回机器模型的数据流中。
2. 说明 TMATMUL 的形状语义、操作数角色和累加器步幅约束。
3. 说明 MGATHER 的索引访存语义与越界策略。
4. 说明 TQUANT 的两类量化流程及其代际差异。
5. 说明 TSORT32 的 32 元素块排序语义与对齐要求。
6. 用"数据层—角色—形状—布局—代际"五步法检查一条复杂指令。
7. 说出 `mx-formats.md` 实际定义了什么、**没有**定义什么，并知道"32 元素分组"属于哪一层。
8. 说出 `TileNumericEncodingValid` 对哪四种格式可能返回 FALSE，以及这意味着什么。

### 先修知识

- 第 4 章的 GM↔Tile 搬运与 GlobalTensor。
- 第 9 章的归约/广播/布局变换。
- 第 2 章的 cube/vector 执行域与存储域。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 75 分钟 |
| 难度 | ★★★ |
| 关键概念 | 搬运约束要点、TMATMUL 形状与角色、累加器步幅、MGATHER 索引访存、TQUANT 量化、TSORT32 排序 |
| 与前章的关系 | 第 4 章讲搬运契约，第 9 章讲归约/布局；本章讲矩阵与复杂运算 |
| 与后章的关系 | 第 11B 章讲 NPU 间通信；第 14 章展开代际对照 |

**本章是全书约束最密集的一章**。建议先读 §10.1 的分工表建立地图，再按需查具体指令；不要试图一次记住所有代际约束。

### 概念图与类比

把一次矩阵计算想成一条完整的物流线：

- **TLOAD** 把原料从仓库（GM）搬到暂存区（MAT/Tile）。
- **TMATMUL** 在 cube 工位把原料加工成结果，结果进入累加器（ACC）。
- **TSTORE** 把成品运回仓库（GM）。
- **MGATHER** 像按订单号从仓库里挑货；**TQUANT** 像把高精度原料压缩成低精度包装；**TSORT32** 像把每 32 件货物按大小排序并保留原编号。

这些指令不是孤立的“算子”，它们都嵌在机器模型的数据流里。

![矩阵计算的数据流](figures/10-matrix-flow.svg)

*图 10-1：GM → MAT → LEFT/RIGHT → CUBE → ACC → GM/VEC。示意图，非规范。*

### 10.1 三类指令的分工

| 类别 | 代表指令 | 主要问题 |
|---|---|---|
| 数据搬运 | `TLOAD`、`TSTORE`、`MGATHER`、`MSCATTER` | 数据在 GM 与 Tile 之间怎么映射 |
| 矩阵运算 | `TMATMUL`、`TGEMV` | 矩阵形状、操作数角色、累加器布局 |
| 复杂运算 | `TQUANT`、`TSORT32`、`TPART*` | 量化、排序、部分归约等特殊语义 |

### 10.2 搬运指令回顾：TLOAD/TSTORE

第 4 章 §4.6–§4.7 已经给出 TLOAD/TSTORE 的四层数据模型、数学语义与 C++ 接口。这里只列"读约束时最容易漏的四条"：

| 检查项 | 为什么容易漏 |
|---|---|
| `sizeof(TileData::DType) == sizeof(GlobalData::DType)` | 元素**大小**相等不等于元素**类型**相等 |
| 目标/源 Tile 的位置必须是支持的 `TileType` | Vec/Mat/Acc 的支持范围各不相同 |
| 布局必须匹配 ND/DN/NZ 或特定的跨布局路径 | 布局对是 TLOAD/TSTORE 最常见的失败点 |
| 运行时有效行列必须大于 0 | 零有效区域会提前返回或断言 |

**不要把"TLOAD 能编译"当成"所有布局都支持"。** 代际差异见 → 第 14 章 §14.3.3。

### 10.3 矩阵乘：TMATMUL

#### 10.3.1 语义

LIB 的 TMATMUL 页面给出的数学语义是：

```text
M = aMatrix.GetValidRow()
K = aMatrix.GetValidCol()
N = bMatrix.GetValidCol()

对 0 <= i < M，0 <= j < N：
  C[i, j] = sum_{k=0}^{K-1} A[i, k] * B[k, j]
```

页面同时说明：精确的累加器行为和数据类型提升由目标/实现定义。这句话很重要：数学式子只定义了“乘加”的骨架，精度/累加细节不是一句话能概括的。

#### 10.3.2 C++ 接口

```cpp
template <typename TileRes, typename TileLeft, typename TileRight, typename... WaitEvents>
PTO_INST RecordEvent TMATMUL(TileRes &cMatrix, TileLeft &aMatrix, TileRight &bMatrix,
                             WaitEvents &... events);

template <AccPhase Phase, typename TileRes, typename TileLeft, typename TileRight, typename... WaitEvents>
PTO_INST RecordEvent TMATMUL(TileRes &cMatrix, TileLeft &aMatrix, TileRight &bMatrix,
                             WaitEvents &... events);
```

第二个重载带 `AccPhase` 模板参数，用于表达累加阶段。具体语义要以对应页面和目标后端为准。

#### 10.3.3 累加器步幅约束

TMATMUL 页面给出了一条很容易被忽略的约束：

```text
((m + 15) / 16) * 16 == TileRes::Rows
```

其中：

- `TMATMUL` 的 `m = TileLeft::ValidRow`；
- `TGEMV` 的 `m = 1`；
- 非 TGEMV 路径下 `m == 1` 会被提升为 16；
- 当 `TileRes::Cols <= 16`、`TileRes::Compact != CompactMode::Null`，或任一值为 `DYNAMIC` 时不做校验。

这条约束的直觉是：`mad` 写回累加器块列时的间距与读取方按 `TileRes::Rows` 推导的间距必须一致。条件中不涉及 `TileRes::ValidRow`；只要间距对得上，`ValidRow` 小于 `Rows` 的 Tile 是合法的。

#### 10.3.4 代际约束

**Atlas A2/A3** 支持的 `(CType, AType, BType)` 三元组：

- `(int32_t, int8_t, int8_t)`
- `(float, half, half)`
- `(float, float, float)`
- `(float, bfloat16_t, bfloat16_t)`

静态形状要求：

- `TileLeft::Rows == TileRes::Rows`
- `TileLeft::Cols == TileRight::Rows`
- `TileRight::Cols == TileRes::Cols`

Tile 位置要求：

- `TileLeft::Loc == Left`
- `TileRight::Loc == Right`
- `TileRes::Loc == Acc`

运行时 `m/k/n` 必须在 `[1, 4095]` 范围内。

**Ascend 950PR/950DT**：

- 累加器类型必须是 `int32_t` 或 `float`；
- `int32_t` 时：`AType == int8_t` 且 `BType == int8_t`；
- `float` 时：支持 `half`/`bfloat16_t`/`float`、选定的 fp8 对以及 `hifloat8_t`/`hifloat8_t`（目标定义）；
- 静态形状要求同 A2/A3；
- 布局要求更严格：
  - Left：`Loc == Left`、`!isRowMajor`、`SFractal == RowMajor`
  - Right：`Loc == Right`、`isRowMajor`、`SFractal == ColMajor`
  - Acc：`Loc == Acc`、`!isRowMajor`、`SFractal == RowMajor`
- 运行时 `m/k/n` 同样在 `[1, 4095]`。

#### 10.3.5 示例

```cpp
void example_auto() {
  using A = TileLeft<half, 16, 16>;
  using B = TileRight<half, 16, 16>;
  using C = TileAcc<float, 16, 16>;
  A a;
  B b;
  C c;
  TMATMUL(c, a, b);
}
```

这个例子使用 `TileLeft`、`TileRight`、`TileAcc` 三种角色类型，正好对应 A/B/C 的位置-意图。

### 10.4 索引访存：MGATHER

MGATHER 从全局表（table）按索引取值，写入目的 Tile。LIB 页面区分两种合并方式：

- **Row Coalesce**：按行合并访问；
- **Element Coalesce**：按元素随机访问。

越界行为有 `Clamp`、`Wrap`、`Undefined` 等策略。第 5 章的 embedding lookup 示例就是一个 Row Coalesce 场景：

```cpp
TLOAD(idx, idxGM);
set_flag(PIPE_MTE2, PIPE_V, EVENT_ID0);
wait_flag(PIPE_MTE2, PIPE_V, EVENT_ID0);
MGATHER<Coalesce::Row, GatherOOB::Clamp>(dst, tableGM, idx);
```

MGATHER 的 C++ 形式按 CPU、A2/A3、950 分别定义，参数和约束不完全相同。读它时先确认目标平台形式，再看 Tile 约束和越界策略。

### 10.5 量化：TQUANT

TQUANT 把高精度 Tile（`FP32`/`BF16`/`FP16`）量化为低精度格式，同时生成辅助的指数/最大值/缩放 Tile。

#### 10.5.1 MX 格式

MX 格式每 32 个元素共享一个指数，流程分三阶段：

1. 组内最大绝对值；
2. 计算指数与缩放；
3. 缩放并转换到目标格式（MXFP8 e4m3 / MXFP4 e2m1）。

#### 10.5.2 INT8 仿射量化

INT8 使用仿射公式：

```text
q_i = round(x_i / scale) + offset,  q_i ∈ [-128, 127]
```

没有分组结构；`scale` 和可选的 `offset` 是每 Tile 的标量/向量。输入必须是 `FP32`。

#### 10.5.3 代际差异

- A2/A3 的 INT8 转换链是 `FP32 → S32 → FP32 → FP16 → INT8`（5 阶段，通过 `tmp` Tile）；
- 950 使用原生广播 + 类型转换，无需 `tmp`。

这是“同一条指令、不同后端实现路径”的典型例子：数学目标相同，但中间步骤和临时空间要求不同。

### 10.6 排序：TSORT32

TSORT32 对 `src` 的每个 32 元素块与 `idx` 中对应索引一起排序，把排序后的值-索引对写入 `dst`。底层 SFU 指令是 VBS32（`vbitsort`）。

排序规则（LIB 页面）：

- 按值**降序**；
- 相同值时索引小者优先；
- `dst` 存储的是值-索引对，不是仅排序后的值；
- 3 参数形式要求 `validCol % 32 == 0`；
- 4 参数形式通过 `tmp` 支持非 32 对齐尾部；
- `dst` 的大小按类型扩展：float 为 `R × 2C`，half 为 `R × 4C`。

读 TSORT32 时，先确认 `src`、`idx`、`dst` 三者的形状/类型，再检查对齐和 `tmp`。

### 10.8 规范层的数值与量化模型（深入阅读）

本章的 TQUANT/TSORT32 涉及大量数值语义。这些语义在规范层的归属需要说清楚，否则容易把 LIB 的实现描述当成架构契约。

#### 10.8.1 `arch/features/mx-formats.md` 的实际范围

[MIRROR] `pto-spec-v0.59.1.0/docs/arch/features/mx-formats.md`（中文版同路径前缀）是 **Tile 数据类型的硬件数值 profile**，包含 17 个 `pure func` 声明，**没有状态变量、没有指令体、没有故障、没有队列**。它固定的是：

- 该 profile 的**次正规数（subnormal）规则**；
- **四个格式的编码有效性**；
- 值分类（value classification）；
- 规范特殊值（canonical special values）；
- 不经算术判定的**比较与 min/max 情形**。

**关键边界（必须记住）**：页面明确说明——该单元虽然被分类为 `mx-formats`，但它的可执行 ASL **没有定义 MX block size、没有定义 scale word、没有定义 scale-sharing rule**。原始 scale word 由 `asl/arch/data-types/formats/hif4-scale.asl` 拥有；这里唯一与 scale 相关的类型 `TileDataType_E8M0` 只是被"分类"了一下。

> **因此**：§10.5.1 中"MX 格式每 32 个元素共享一个指数"这一说法，**依据是 [LIB] `TQUANT_zh.md`，不是 [MIRROR] 的 `mx-formats.md`**。写审查结论时必须标清层级：这是实现约定，不是该规范单元的架构定义。
>
> 需要 MX 分块与 scale 共享规则的架构依据时，应查 `docs/arch/data-types/formats/hif4-scale.md`、`e8m0.md` 与 `docs/tile/model/numeric/`。

#### 10.8.2 编码有效性：四种格式

`TileNumericEncodingValid` **只对四种格式可能返回 FALSE**：

| 格式 | 非法条件 |
|---|---|
| `TF32` | `value[12:0]` 非零 |
| `HF32` | `value[11:0]` 非零 |
| `E3M2` | `value[7:6]` 非零 |
| `E2M3` | `value[7:6]` 非零 |

这与第 7B 章 §7B.5 的位域表一致：`TF32` 有 13 个必须为 0 的低位、`HF32` 有 12 个。

`TileNumericValueClass` 先测编码有效性，非法则回答 `NumericValue_InvalidEncoding`；否则用一个覆盖全部 27 个声明类型的 27 分支 case 调用各格式分类器或 `ClassifySignedInteger`/`ClassifyUnsignedInteger`。

#### 10.8.3 次正规数与特殊值

- `HardwareNumericTypeHasSubnormals` 对 **27 个 `TileDataType` 成员中的 12 个**回答 TRUE（包含 `FP64`、`FP32`、`FP16`、`BF16`、`E4M3`），其余为 FALSE。
- `HardwareNumericSubnormalConfigurationValid` **仅当** `flush_to_zero`、`denormals_are_zero`、`operation_override` 三者**全为 false** 时为 TRUE；任一为 TRUE 则为 FALSE。
- `HardwareNumericSubnormalBoundaries` 对同样 12 个类型给出可用性 TRUE（11 个 case 分支，因为 `E5M2` 与 `E3M2` 共用一个）；例如 `FP32` 的三个边界编码是 `0x1`、`0x007fffff`、`0x00800000`。

#### 10.8.4 比较与 min/max 的特殊情形

这些是"不经算术判定"的情形，直接由分类决定：

**比较（`HardwareNumericComparisonSpecial`）**：

- 操作数类别为 `NumericValue_InvalidEncoding` → helper 回答 handled FALSE；
- 操作数是 NaN → `TileComparison_NE` 回答 `1`，其他所有比较回答 `0`；invalid 标志仅对 signaling NaN 为 TRUE；
- 两个零 → `TileComparison_EQ`、`LE`、`GE` 回答 `1`，其余回答 `0`。

**min/max（`HardwareNumericMinMaxSpecial`）**：

- 一个 NaN → 选择**另一个操作数**的载体（不变）；
- 两个 NaN → 取**规范 NaN**；
- 两个零 → MIN 在存在 `-0` 时返回 `-0`、否则返回 `0`；MAX 返回 `0`，**除非两个都是 `-0`，此时返回左操作数的载体**；
- signaling NaN 的 invalid 标志会随 handled 结果一起返回。

**边界声明**：该单元不声明架构状态、不触发故障、不触碰队列或寄存器；所有声明都是 `pure func`，文件里没有 `NDF-BEGIN` 子句。唯一的 `assert` 是双 NaN min/max 分支里的规范 NaN 检查，它不会失败。

#### 10.8.5 其他相关规范页面

| 页面 | 内容 |
|---|---|
| `arch/features/minmax.md` | min/max 特性 |
| `arch/features/predication.md` | 谓词化 |
| `arch/features/shared-tile-state.md` | 共享 Tile 状态 |
| `arch/features/tile-allocation.md` | Tile 分配（→ 第 11A 章） |
| `arch/data-types/numeric-classification.md` | 数值分类 |
| `arch/data-types/numeric-formats.md` | 数值格式总览 |
| `arch/data-types/rounding.md` | 舍入 |
| `tile/model/numeric/formats.md` | Tile 数值格式 |
| `tile/model/numeric/rounding.md` | Tile 舍入 |
| `tile/model/numeric/exceptions.md` | 数值异常 |
| `tile/model/numeric/tcvt-conversion.md` | TCVT 转换 |
| `tile/model/numeric/e8m0-conversion.md` | E8M0 转换 |
| `tile/model/numeric/packed-conversion.md` | 打包类型转换 |
| `tile/model/ordering/sorting.md` | 排序语义（→ §10.6 TSORT32） |
| `tile/model/memory/atomics.md` | 原子语义 |

### 10.9 常见错误

> **常见错误 1：只看 TMATMUL 的数学式子，不看操作数角色。**
> A/B/C 分别要求 Left/Right/Acc 位置；角色不匹配会失败。

> **常见错误 2：忽略累加器步幅约束。**
> `TileRes::Rows` 与 `ceil16(m)` 的对应关系不对，即使形状“看起来对”也会失败。

> **常见错误 3：把 MGATHER 的越界策略当成统一行为。**
> `Clamp`、`Wrap`、`Undefined` 是不同策略；必须按页面选择。

> **常见错误 4：把 TQUANT 的 A2/A3 五阶段路径套到 950。**
> 950 使用原生广播 + 类型转换，不需要 `tmp`；代际路径不同。

> **常见错误 5：TSORT32 的 `dst` 只分配 `R × C`。**
> `dst` 存储值-索引对，大小会按类型扩展（float 2 倍、half 4 倍）。

> **常见错误 6：把"MX 每 32 个元素共享一个指数"当成 [MIRROR] `mx-formats.md` 的架构定义。**
> 该规范单元明确**没有定义 MX block size、scale word 和 scale-sharing rule**（见 §10.8.1）。"32 元素分组"的依据是 [LIB] `TQUANT_zh.md`，属实现约定。

> **常见错误 7：认为 `TF32`/`HF32` 的低位非零只是"精度损失"。**
> `TileNumericEncodingValid` 对 `TF32`（`value[12:0]` 非零）与 `HF32`（`value[11:0]` 非零）回答 **FALSE**，值类别为 `NumericValue_InvalidEncoding`。这是编码非法，不是精度问题（见 §10.8.2）。

### 练习

#### 概念题

1. TMATMUL 的 `M/K/N` 分别取自哪个操作数的哪个有效维度？
2. 为什么 TMATMUL 需要累加器步幅约束？它解决什么问题？
3. MGATHER 的 Row Coalesce 与 Element Coalesce 有什么区别？
4. TQUANT 的 MX 与 INT8 两条路径在分组方式上有什么不同？

#### 代码阅读

阅读 10.3.5 的 TMATMUL 示例：

1. `A`、`B`、`C` 分别是什么角色类型？
2. 如果 `A` 的有效行是 16、有效列是 16，`B` 的有效列是 16，`C` 的形状应该满足什么关系？
3. 在 A2/A3 上，`half/half -> float` 是否在支持的三元组里？

#### 纸面实验

1. 一个 16×16 的 A、16×16 的 B，执行 TMATMUL。写出 `C(2,3)` 的求和表达式。
2. 一个 `TileRes::Rows = 32` 的累加器，`TileLeft::ValidRow = 16`。累加器步幅约束是否满足？
3. TSORT32 的 `src` 是 4×32 的 float，3 参数形式。`dst` 至少需要多少个元素？

#### 约束核对

根据 LIB 页面判断：

1. A2/A3 上 `(float, bfloat16_t, bfloat16_t)` 的 TMATMUL 是否支持？
2. 950 上 `(int32_t, int8_t, int8_t)` 的 TMATMUL 是否支持？
3. A2/A3 上 TMATMUL 的 `m/k/n` 允许范围是多少？
4. TQUANT 的 INT8 路径输入必须是什么类型？

#### 规范溯源

打开以下 MIRROR 页面，找到规范身份与操作数/类型约束：

- `pto-spec-v0.59.1.0/docs/tile/matrix-and-matrix-vector/matrix-matrix/TMATMUL.md`
- `pto-spec-v0.59.1.0/docs/tile/memory-and-data-movement/irregular/MGATHER.md`

与 LIB 页面比较：哪些是架构契约，哪些是实现检查？

### 本章小结

- 搬运、矩阵、复杂运算都嵌在机器模型的数据流中；先看数据层和角色，再看形状/布局/代际。
- TMATMUL 的 `M/K/N` 来自 A 的有效行、A 的有效列、B 的有效列；累加器步幅和操作数角色是关键约束。
- MGATHER 按索引从全局表取值，合并方式和越界策略必须显式选择。
- TQUANT 的 MX 路径按 32 元素分组；INT8 是仿射量化；A2/A3 与 950 的转换路径不同。
- TSORT32 按 32 元素块降序排序，`dst` 存储值-索引对，大小会扩展。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 矩阵乘 | GEMM | 矩阵乘矩阵并产生累加器/输出 Tile | 第 10 章 |
| 累加器步幅 | Accumulator Stride | 累加器块列写回/读取必须一致的间距 | 第 10 章 |
| 索引访存 | Indexed Access | 按索引从全局表取值的访存方式 | 第 10 章 |
| 微缩放 | Microscaling (MX) | 每 32 个元素共享指数的量化格式族 | 第 10 章 |
| 仿射量化 | Affine Quantization | `round(x/scale)+offset` 的 INT8 量化 | 第 10 章 |
| 值-索引对 | Value-Index Pair | 排序后同时保留值与原始索引的输出形式 | 第 10 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| TMATMUL 语义、接口、累加器步幅、代际约束、示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/TMATMUL_zh.md` |
| MGATHER 的合并方式、越界策略、形式与约束 | [LIB] | `pto-isa-v9.2.2/docs/isa/MGATHER_zh.md` |
| TQUANT 的 MX/INT8 流程与代际差异 | [LIB] | `pto-isa-v9.2.2/docs/isa/TQUANT_zh.md` |
| TSORT32 的块排序、对齐与 `dst` 扩展 | [LIB] | `pto-isa-v9.2.2/docs/isa/TSORT32_zh.md` |
| TLOAD/TSTORE 搬运契约 | [MANUAL] | `04-tiles-and-globaltensor_zh.md` §4.4 |
| 矩阵/搬运族分类 | [MANUAL] | `06-instructions_zh.md` §6.5.4–§6.5.5 |
| TMATMUL/MGATHER 镜像 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/matrix-and-matrix-vector/matrix-matrix/TMATMUL.md`、`.../memory-and-data-movement/irregular/MGATHER.md` |
| 硬件数值 profile（次正规数、编码有效性、特殊值、比较/min-max） | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/features/mx-formats.md` |
| 数值分类、格式、舍入 | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/data-types/{numeric-classification,numeric-formats,rounding}.md` |
| Tile 数值模型与转换 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/numeric/` |
| 排序语义 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/ordering/sorting.md` |
| MX scale word（`mx-formats.md` 未定义） | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/data-types/formats/hif4-scale.md`、`e8m0.md` |
| 硬件数值 profile（次正规数、编码有效性、特殊值、比较/min-max） | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/features/mx-formats.md` |
| 数值分类、格式、舍入 | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/data-types/{numeric-classification,numeric-formats,rounding}.md` |
| Tile 数值模型与转换 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/numeric/` |
| 排序语义 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/ordering/sorting.md` |
| MX scale word（`mx-formats.md` 未定义） | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/data-types/formats/hif4-scale.md`、`e8m0.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 11A 章 核内与核间：CV Pipe、TASSIGN、SYNCALL

### 学习目标

读完本章，你应该能够：

1. 区分核内、核间、NPU 间三个层次的通信/同步，并说出各自适合的原语。
2. 说明 CV Pipe 的 push/pop/free 流程与五条约束。
3. 说明 `TASSIGN` 的两种形式、四个静态检查，以及自动模式下的空操作行为。
4. 说明 `SYNCALL` 的参与者集合、实现路径和"只保证 barrier 到达"的边界。
5. 判断什么时候不需要 CV Pipe、什么时候不能用 `SYNCALL` 替代数据可见性同步。

### 先修知识

- 第 2 章的 Host/Device/Core 与执行域。
- 第 5 章的事件同步与冒险类别。
- 第 7A 章 §7A.6 的 `TASSIGN` 速览。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60–90 分钟 |
| 难度 | ★★☆ |
| 关键概念 | 通信三层次、CV Pipe、`TASSIGN`、`SYNCALL`、barrier 与可见性的区别 |
| 与前章的关系 | 第 5 章讲了"顺序从哪来"；本章讲"跨执行单元的顺序与数据交换用什么原语" |
| 与后章的关系 | 第 11B 章讲 NPU 间通信（选读）；第 12 章把 Auto/Manual 与空操作陷阱系统化 |

**本章只讲"同一个 NPU 内部"的两类问题**：核内（Cube↔Vector）与核间（Core↔Core）。跨 NPU 的事在第 11B 章。

### 概念图与类比

把通信分成三个距离：

- **核内**：同一个 Core 里的 Cube 与 Vector 交换数据，用 CV Pipe。
- **核间**：同一个 NPU 上的多个 Core 汇合，用 `SYNCALL`。
- **NPU 间**：跨设备读写/广播/归约，用 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`，异步版本再加 `AsyncSession`（→ 第 11B 章）。

距离越远，越要问：这是"搬数据"还是"建立顺序"？是同步还是异步？是点对点还是集合通信？

![核间通信与核内 CV Pipe](figures/11-communication.svg)

*图 11A-1：核内 CV Pipe、核间屏障、NPU 间读写/集合通信。示意图，非规范。*

### 11A.1 核内：CV Pipe

#### 11A.1.1 它解决什么问题

CV Pipe 描述 Cube（AIC）与 Vector（AIV）之间的**核内数据通道**。它不是所有 PTO 程序的必需品，但在 Cube 与 Vector 需要结构化交换数据时非常有用。

CV Pipe 关注的问题：

- 哪一侧是生产者，哪一侧是消费者；
- 数据按 C2V 还是 V2C 方向流动；
- 同一个 pipe 的两侧如何通过 `id` 对齐；
- 一个条目如何经历 `push -> pop -> free`；
- 条目传递的是本地 tile，还是张量视图描述。

#### 11A.1.2 接口对照

| 语义 | C++ 内建接口 | IR 操作 |
|---|---|---|
| 初始化 pipe | （由 `TPipe` 模板参数声明） | `pto.aic_initialize_pipe` / `pto.aiv_initialize_pipe` |
| 生产者推送 | `TPUSH(Pipe&, ...)` | `pto.tpush_to_aiv` / `pto.tpush_to_aic` |
| 消费者弹出 | `TPOP(Pipe&, ...)` | `pto.tpop_from_aic` / `pto.tpop_from_aiv` |
| 消费后释放 | `TFREE(Pipe&, ...)` | `pto.tfree_from_aic` / `pto.tfree_from_aiv` |
| 分配全局槽位 | `TALLOC(Pipe&, GlobalData&)` | — |

> **命名提示**：C++ 侧是一个多态接口 `TPUSH`/`TPOP`，IR 侧把方向烘焙进操作名（`pto.tpush_to_aiv` / `pto.tpush_to_aic`）。它们不是两条不同指令，而是同一条指令的方向特化（→ 第 13 章 §13.3.3）。

#### 11A.1.3 最小使用流程

1. 在 Cube 侧和 Vector 侧分别初始化同一个 `id` 的 pipe；
2. 生产者侧执行 `push`；
3. 消费者侧执行 `pop`；
4. 消费完成后执行对应的 `free`。

#### 11A.1.4 必须遵守的约束

- 两侧 `id` 必须一致；
- 两侧方向必须一致（C2V 或 V2C）；
- 条目类型必须一致；
- `pop` 后必须有匹配的 `free`；
- `split` / `nosplit` 语义必须一致。

#### 11A.1.5 什么时候不需要它

COMMUNITY 明确说明：如果只是普通的全局内存读写、本地 tile 计算或常规 `TLOAD`/`TSTORE` 流程，**通常不需要使用 CV Pipe**。不要为了"看起来高级"而引入不必要的通道。

### 11A.2 资源绑定：TASSIGN

#### 11A.2.1 作用

`TASSIGN` 把 Tile 对象绑定到实现定义的片上地址，用于手动放置。它不做计算。

#### 11A.2.2 两种形式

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

#### 11A.2.3 内存空间、容量与对齐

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

#### 11A.2.4 自动模式下的行为

如果 `obj` 是 Tile（含 ConvTile）：

- 手动模式（未定义 `__PTO_AUTO__`）：`addr` 必须是整数类型，并被重新解释为 Tile 的存储地址；
- 自动模式（定义了 `__PTO_AUTO__`）：`TASSIGN(tile, addr)` 是**空操作**。

如果 `obj` 是 `GlobalTensor`：`addr` 必须是指针类型，且指向的元素类型必须匹配 `GlobalTensor::DType`。

#### 11A.2.5 示例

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

### 11A.3 核间屏障：SYNCALL

#### 11A.3.1 语义

`SYNCALL` 是跨核同步屏障。两个模板参数各自独立：

- `SyncCoreType` 选参与者集合：`AIVOnly`（默认）、`AICOnly`、`Mix`（AIC+AIV）；
- `SyncAllMode` 选实现路径：`Hard`（FFTS 硬件旗标，无 workspace 重载）、`Soft`（GM 共享原子计数器，带 workspace 重载）。

数学语义不是逐元素运算，而是 **barrier 到达关系**：属于当前参与者集合的每个 Core 都执行过该 `SYNCALL` 之后，任一 Core 方可继续。Hard 与 Soft 的语义相同，只是实现路径不同。

#### 11A.3.2 接口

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

#### 11A.3.3 最关键的边界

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

#### 11A.3.4 示例

```cpp
void example_hard_aiv() { SYNCALL(); }                         // 全 AIV 核
void example_hard_aic() { SYNCALL<SyncCoreType::AICOnly>(); } // 全 AIC 核
void example_hard_mix() { SYNCALL<SyncCoreType::Mix>(); }     // AIC+AIV
```

### 11A.4 常见错误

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

### 练习

#### 概念题

1. 核内与核间分别适合用什么原语？`SYNCALL` 属于哪一层？
2. `TASSIGN` 的两种形式有什么区别？自动模式下 Tile 的 `TASSIGN` 行为是什么？
3. `SYNCALL` 的 Hard 与 Soft 语义相同吗？实现路径有什么区别？
4. 为什么 `SYNCALL` 不能替代数据可见性同步？它的架构依据定义的是什么？
5. 什么情况下不需要 CV Pipe？

#### 代码阅读

阅读 11A.2.5 的 `TASSIGN` 示例：

1. `TASSIGN(a, 0x1000)` 属于哪种形式？有没有编译时边界检查？
2. 如果这段代码在 `__PTO_AUTO__` 下编译，三次 `TASSIGN` 会做什么？
3. `TADD(c, a, b)` 依赖 `TASSIGN` 的什么效果？
4. 如果改用形式 2 `TASSIGN<0x1000>(a)`，会多出哪四项检查？

#### 纸面实验

1. 一个 Vec Tile 在 A2/A3 上需要 200KB 空间，`TASSIGN<0x0>(tile)` 是否能通过静态检查？为什么？
2. 一个 Soft `SYNCALL` 使用 4 个核，但某个核只调用了 3 次，其他核调用了 4 次。可能发生什么？
3. 一个 CV Pipe 的 Cube 侧用 `id=0`、方向 C2V，Vector 侧用 `id=1`、方向 C2V。哪几条约束被违反？

#### 约束核对

根据 LIB 页面判断：

1. `TASSIGN` 形式 2 的四个静态检查分别是什么？
2. Soft `SYNCALL` 的 `gmWorkspace` 首次使用前必须做什么？
3. A2/A3 上 `Acc` 类型 Tile 的容量是多少？950 上呢？
4. `SYNCALL` 在 auto 构建路径下的行为是什么？CPU_SIM 下呢？

#### 规范溯源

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

### 本章小结

- 通信/同步分三个距离：核内 CV Pipe、核间 `SYNCALL`、NPU 间 `TPUT`/`TGET`/集合通信（第 11B 章）。
- CV Pipe 的流程是初始化同 `id` → `push` → `pop` → `free`；两侧 `id`、方向、条目类型、`split`/`nosplit` 必须一致；普通 GM 读写不需要它。
- `TASSIGN` 用于手动资源绑定；形式 2 有四个 `static_assert` 检查；自动模式下 Tile 的 `TASSIGN` 是空操作。
- `SYNCALL` 只保证 barrier 到达；数据顺序与可见性要调用方自己保证；auto 构建路径与 CPU_SIM 下是空操作。
- 参与者集合由 kernel 的编译与启动方式决定，不由 `SYNCALL` 决定。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 资源绑定 | Resource Binding | 把 Tile 绑定到实现定义的片上地址（`TASSIGN`） | 第 7A 章 |
| 核内数据通道 | CV Pipe (Cube-Vector Pipe) | Cube（AIC）与 Vector（AIV）之间的核内数据通道 | 第 2 章 |
| 跨核屏障 | Cross-Core Barrier | 参与者汇合后再继续的同步原语（`SYNCALL`） | 第 11A 章 |
| 参与者集合 | Participant Set | 由 kernel 编译与启动方式决定的、参与 barrier 的核集合 | 第 11A 章 |
| 硬件屏障路径 | Hard Mode | 用 FFTS 硬件旗标实现的 `SYNCALL` 路径 | 第 11A 章 |
| 软件屏障路径 | Soft Mode | 用 GM 共享原子计数器实现的 `SYNCALL` 路径 | 第 11A 章 |

### 本章来源与版本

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

---

## 第 11B 章 NPU 间通信（选读）

> **本章为选读**。如果你的目标只是理解单卡上的 Tile 编程与同步，可以跳过本章，直接读第 12 章。
> 本章涉及多卡通信、异步 DMA 引擎与集合通信原语，属于分布式执行范畴。

### 学习目标

读完本章，你应该能够：

1. 说明 `TPUT`/`TGET` 的方向语义、UB staging 机制与二维滑动分块。
2. 说明 `TGET_ASYNC` 的 `AsyncSession` 模型与 SDMA/URMA/RDMA 的支持范围。
3. 说明 `TBROADCAST`/`TREDUCE` 的语义与"只有根节点执行"的约束。
4. 根据"距离 / 同步性 / 数据方向"选择正确的通信原语。

### 先修知识

- 第 11A 章的通信三层次与 CV Pipe。
- 第 4 章的 GlobalTensor 与 GM↔Tile 搬运。
- 第 5 章的事件同步。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 45–60 分钟 |
| 难度 | ★★★（选读） |
| 关键概念 | 远程读写、UB staging、二维滑动、AsyncSession、集合通信、根节点语义 |
| 与前章的关系 | 第 11A 章讲同一个 NPU 内部；本章把距离拉到跨设备 |
| 与后章的关系 | 第 12 章的 Auto/Manual 规则同样适用于通信指令 |

### 概念图与类比

跨 NPU 通信像跨仓库调货：

- **`TPUT`**：把本地货物**写**到远端仓库（本地 → 远端）。
- **`TGET`**：把远端货物**读**到本地仓库（远端 → 本地）。
- **UB staging**：货必须先装上本地工作台（UB Tile）才能转运，不能直接从仓库飞过去。
- **二维滑动**：货太大装不进一个托盘时，按行和列分块搬运，并遍历外层维度。
- **集合通信**：一个人广播、所有人接收；或者所有人交货、一个人归约。

### 11B.1 TPUT/TGET

#### 11B.1.1 语义

- **`TPUT`**：远程写，把本地数据写入远端 NPU 内存；数据经 UB Tile 作为中间暂存。
- **`TGET`**：远程读，把远端 NPU 数据读到本地内存；同样经 UB Tile。

当 GlobalTensor 超出 UB Tile 容量时，`TPUT`/`TGET` 会自动执行**二维滑动**，沿行和列分块，并遍历外层维度。

#### 11B.1.2 约束

- 源/目的 `RawDType` 必须一致；
- `TileData::DType` 必须等于源 `GlobalTensor::RawDType`；
- 源/目的 `layout` 必须一致；
- `dstGlobalData`/`srcGlobalData` 的本地/远端方向必须正确；
- staging Tile 必须预先在 UB 中分配；
- `TPUT` 的 `atomicType` 支持 `AtomicNone` 和 `AtomicAdd`；
- 乒乓形式要求 ping/pong Tile 类型和维度相同，且位于不重叠的 UB 偏移。

> **原子语义的规范依据**：`AtomicNone`/`AtomicAdd` 的架构定义见 [MIRROR] `pto-spec-v0.59.1.0/docs/tile/model/memory/atomics.md` 与 `docs/tile/model/memory/atomic-tstore.md`。

#### 11B.1.3 乒乓形式

乒乓（ping/pong）形式用两块不重叠的 UB Tile 交替做 staging：一块在搬运时，另一块可以参与计算。要求两块 Tile 的类型和维度相同，且位于不重叠的 UB 偏移（否则会互相踩）。

### 11B.2 异步远程传输

`TGET_ASYNC` 启动一次从远端 GM 到本地 GM 的传输，并**立即返回** `AsyncEvent`。它使用引擎无关的 `AsyncSession`：用 `BuildAsyncSession<engine>()` 构建一次，再传给所有异步调用和事件等待。

#### 11B.2.1 引擎支持范围

| 引擎 | 支持范围 | 关键限制 |
|---|---|---|
| `DmaEngine::SDMA`（默认） | 通用 | **仅支持扁平连续的一维 tensor**；非一维或非连续布局不支持 |
| `DmaEngine::URMA` | 仅 Ascend 950PR/950DT（NPU_ARCH 3510） | 要求 CANN Toolkit `>= 9.1.0` |
| `DmaEngine::RDMA` | 仅 Ascend 950PR/950DT（NPU_ARCH 3510） | 平台/网卡限制以 LIB 页面为准 |

#### 11B.2.2 使用要点

1. `AsyncSession` 构建一次，复用于所有异步调用与事件等待。
2. 异步调用立即返回 `AsyncEvent`；必须显式等待该事件后才能认为数据到达。
3. 选引擎前先确认目标代际是否支持，以及布局是否满足引擎限制。

### 11B.3 集合通信：TBROADCAST / TREDUCE

#### 11B.3.1 语义

- **`TBROADCAST`**：把根节点数据广播到并行组所有 rank。
- **`TREDUCE`**：从多个远端 NPU 收集数据并在本地做逐元素归约。

#### 11B.3.2 共同约束

- **只有根节点需要执行；非根节点调用属于未定义行为**；
- `ParallelGroup` 中的 tensor 指向各 rank 的远端缓冲区；
- 所有源/目的 tensor 假定形状和步幅相同；
- 当数据超出单个 UB Tile 时，通过二维滑动分块；若 Tile 具有静态 `ValidRow`/`ValidCol`，则对应 shape 必须能被整除；
- 引擎可选 `CollEngine::AIV`（默认）或 `CollEngine::CCU`（950，NPU_ARCH 3510）；CCU 路径需要宿主侧注册/启动 CCU kernel。

### 11B.4 选型表

| 需求 | 原语 | 关键约束 |
|---|---|---|
| 本地 → 远端写 | `TPUT` | 经 UB staging；方向不能写反 |
| 远端 → 本地读 | `TGET` | 同上 |
| 远端读且不想阻塞 | `TGET_ASYNC` + `AsyncSession` | SDMA 只支持扁平连续一维 |
| 一对多广播 | `TBROADCAST` | 只有根节点执行 |
| 多对一归约 | `TREDUCE` | 只有根节点执行 |
| 同核 Cube↔Vector | CV Pipe（→ 第 11A 章） | 两侧 `id`/方向/类型一致 |
| 同卡多核汇合 | `SYNCALL`（→ 第 11A 章） | 只保证 barrier 到达，不保证可见性 |

### 11B.5 常见错误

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

### 练习

#### 概念题

1. `TPUT` 与 `TGET` 的方向分别是什么？为什么需要 UB staging？
2. 什么是二维滑动？什么时候会触发？
3. `AsyncSession` 的作用是什么？为什么构建一次就可以复用？
4. 为什么"只有根节点执行"是 `TBROADCAST`/`TREDUCE` 的硬约束？

#### 代码阅读

对照 §11B.4 的选型表，判断下列需求应该用哪个原语，并说明关键约束：

1. 把本地 32×32 的 float Tile 写到另一张卡的 GM。
2. 从另一张卡读回 1×1024 的连续 float 数组，且不想阻塞当前核。
3. 把根节点的权重广播到 8 张卡。
4. 把 8 张卡的梯度收集到一张卡上做求和。

#### 纸面实验

1. 一个 `TPUT` 的源 `GlobalTensor` 在本地、目的在远端；如果把方向反过来，语义变成什么？
2. 一个 64×64 的 `GlobalTensor` 要经 16×16 的 UB Tile 做 `TGET`。大致需要多少个分块？
3. 如果源/目的 tensor 的步幅不同，`TBROADCAST` 会怎样？应该先查什么？

#### 约束核对

根据 LIB 页面判断：

1. `TGET_ASYNC` 的 SDMA 路径支持二维布局吗？
2. `TPUT` 的 `atomicType` 支持哪些取值？规范依据在哪里？
3. URMA/RDMA 需要什么代际与工具链版本？
4. `TBROADCAST` 在非根节点上调用是什么行为？

#### 规范溯源

1. 打开 [MIRROR] `pto-spec-v0.59.1.0/docs/tile/model/memory/atomics.md`，找出 `AtomicNone`/`AtomicAdd` 的规范依据。
2. 打开 [MIRROR] `pto-spec-v0.59.1.0/docs/tile/model/memory/load-store.md` 与 `restart.md`，说明 GM↔Tile 搬运与重启语义。
3. 对 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`：记录"**本地镜像未覆盖**"，并说明需要补充哪一层材料（COMMUNITY，或 LIB `docs/isa/comm/` 之外的规范材料）。

### 本章小结

- `TPUT` 是本地写远端、`TGET` 是远端读本地；两者都经 UB staging，超容量时自动二维滑动。
- `TGET_ASYNC` 立即返回 `AsyncEvent`，用 `AsyncSession` 复用会话；SDMA 只支持扁平连续一维，URMA/RDMA 仅 950 且有工具链要求。
- `TBROADCAST`/`TREDUCE` 只有根节点执行；非根节点调用是未定义行为。
- 选原语先问三件事：距离（核内/核间/NPU 间）、同步性（同步/异步）、方向（点对点/集合）。

### 术语增量表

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

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| `TPUT`/`TGET` 语义、约束、乒乓 | [LIB] | `pto-isa-v9.2.2/docs/isa/comm/TPUT_zh.md`、`TGET_zh.md` |
| `TGET_ASYNC` 的 SDMA/URMA/RDMA 约束 | [LIB] | `pto-isa-v9.2.2/docs/isa/comm/TGET_ASYNC_zh.md` |
| `TBROADCAST`/`TREDUCE` 语义与约束 | [LIB] | `pto-isa-v9.2.2/docs/isa/comm/TBROADCAST_zh.md`、`TREDUCE_zh.md` |
| 原子语义（`AtomicNone`/`AtomicAdd`） | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/memory/atomics.md`、`docs/tile/model/memory/atomic-tstore.md` |
| GM↔Tile 搬运与重启语义 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/model/memory/load-store.md`、`docs/tile/model/memory/restart.md` |
| `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE` 的镜像缺口 | — | 本地镜像未覆盖；需补充 COMMUNITY 或 LIB `docs/isa/comm/` 之外的规范材料 |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 12 章 Auto 与 Manual 编程：两种风格，同一套规则

### 学习目标

读完本章，你应该能够：

1. 说明 Auto 与 Manual 各自的职责边界。
2. 用 TADD 的 Auto/Manual 示例解释两种风格的差异。
3. 说明为什么 Auto 模式下 `TASSIGN` 和 `SYNCALL` 可能是空操作。
4. 列出一条可移植程序的四条规则。
5. 识别四种常见反模式。
6. 按五步流程调试一个 PTO 程序。

### 先修知识

- 第 2 章的执行模型与 Auto/Manual 职责。
- 第 5 章的同步与事件。
- 第 7A 章的 TADD 示例。
- 第 11A 章的 TASSIGN/SYNCALL。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | 契约分工、空操作陷阱、四条可移植规则、可移植模式、四种反模式、五步调试流程 |
| 与前章的关系 | 第 1/2/5/7A/11A 章都提到 Auto/Manual；本章把它系统化 |
| 与后章的关系 | 第 14 章的代际约束是"可移植"的边界；第 17 章的后端画像是"可移植"的机制；第 18 章做综合审查 |

**本章最重要的结论**：`TASSIGN` 与 `SYNCALL` 在 Auto 路径下是空操作。跨模式复用代码时必须确认目标模式。

### 概念图与类比

Auto 与 Manual 不是两种语言，而是同一执行模型下的两种使用方式：

- **Auto** 像“把设计图和约束交给施工队”，施工队负责排工序、选位置、安排交接。
- **Manual** 像“自己画施工图、自己定位置、自己排交接”，工具链只负责把你的显式意图落实。

![Auto 与 Manual：两种风格，同一套规则](figures/12-auto-manual.svg)

*图 12-1：Auto 与 Manual 的职责分工。示意图，非规范。*

两者都要遵守同一套建筑规范（虚拟 ISA 语义）。Auto 不是“没有规则”，Manual 也不是“绕过规则”。

### 12.1 契约分工

MANUAL 第 7 章 §7.2 给出了架构层的分工：

| 模式 | 工具链职责 | 程序员职责 |
|---|---|---|
| **Auto** | 自动推导合法放置、顺序与调度；生成代码保持虚拟 ISA 语义；等价源码/选项下用户可见行为保持确定性 | 表达清楚数据流、Tile、view、输入输出关系 |
| **Manual** | 保留用户显式编写的依赖与顺序点；非法手工配置以可执行诊断失败 | 显式控制放置、同步、流水线安全调度 |

第 2 章的执行模型补充：两种风格不是两套语言，最终都必须满足数据依赖清晰、资源位置清晰、同步边界清晰。

### 12.2 用 TADD 看两种风格

第 7A 章 §7A.5 已经给出 TADD 的 Auto 与 Manual 两段示例（逐字引自 LIB）。这里不重复代码，只列差异：

| 维度 | Auto 示例（`example_auto`） | Manual 示例（`example_manual`） |
|---|---|---|
| Tile 声明 | `Tile<TileType::Vec, float, 16, 16>` × 3 | 同左 |
| 显式放置 | 无 | 三次 `TASSIGN(..., 0x1000/0x2000/0x3000)` |
| 显式事件 | 无 | 无 |
| TADD 语义 | `dst[i,j] = src0[i,j] + src1[i,j]` | **完全相同** |
| 迭代域 | `dst` 的运行时有效行列 | 同左 |
| 放置由谁决定 | 工具链 | 程序员 |
| 顺序由谁保证 | 工具链推导 | 程序员显式同步（若依赖无法自然保证） |

**关键结论**：Manual 版本只多了"放置"，没有改变 TADD 的任何语义。Auto 与 Manual 的差异在**职责归属**，不在**指令语义**。

#### 12.2.1 两个关键的"空操作"

LIB 的 TASSIGN 页面明确：在自动模式（定义了 `__PTO_AUTO__`）下，`TASSIGN(tile, addr)` 是**空操作**。LIB 的 SYNCALL 页面也明确：auto 构建路径（`__PTO_AUTO__`）下 `SYNCALL` 为 **no-op**。

这意味着：

- 同一段带 `TASSIGN`/`SYNCALL` 的代码，在 Auto 与 Manual 下的实际行为可能不同；
- 不能因为代码“写了 TASSIGN/SYNCALL”就认为放置/同步一定生效；
- 跨模式复用时，要确认目标模式是否支持这些显式操作。

### 12.3 可移植安全编程规则

MANUAL 第 7 章 §7.3 给出四条规则：

1. **保持在文档定义的指令族合法域内**：不要使用未文档化的类型/布局/位置组合。
2. **避免依赖实现定义副作用**：实现细节可能随代际/后端变化。
3. **在数据流无法保证顺序时显式使用同步**：不要假设隐式全局顺序。
4. **将 dtype/layout/location 组合限制在后端交集画像内**：跨后端代码要落在共同支持集合里。

这四条可以当作“可移植性检查清单”。

### 12.4 性能导向但可移植的模式

MANUAL 第 7 章 §7.4 列出一些可移植模式：

- 显式且域安全的 tiling 与有效区域管理；
- 通过事件/event synchronization 建立清晰的生产者/消费者边界；
- 使用能力检查进行后端受控特化；
- 对不支持组合提供确定性回退路径。

注意“受控特化”：不是禁止针对后端优化，而是要求先检查能力、再走特化路径，并为不支持的情况准备回退。

### 12.5 反模式

MANUAL 第 7 章 §7.5 列出四种不具可移植性的做法：

1. **将有效域外值当作有意义数据读取**；
2. **依赖未文档化流水线时序行为**；
3. **在无依赖定义时假设隐式顺序**；
4. **未经画像门控直接编码后端特定假设**。

这四种做法在单机上可能“碰巧能跑”，但跨代际/跨后端时很容易失效。

### 12.6 调试与验证流程

MANUAL 第 7 章 §7.6 建议五步：

1. **结构正确性检查**：类型、元数、属性；
2. **合法域检查**：shape/layout/location 组合；
3. **同步检查**：依赖完备性；
4. **后端一致性检查**：画像约束；
5. **跨代表目标差分行为检查**：同一程序在不同目标上的行为差异。

这个顺序很重要：先查“结构对不对”，再查“合不合法”，再查“顺序对不对”，最后查“后端/代际差异”。

#### 12.6.1 五步与诊断类别的对应

手册附录 C（`appendix-c-diagnostics-taxonomy_zh.md`）把诊断分成五类，与五步调试流程天然对应：

| 调试步骤 | 对应诊断类别 | 手册附录 C 位置 |
|---|---|---|
| 1 结构正确性检查 | `PARSE_*`（解析）+ `STRUCT_*`（结构） | §C.3.1、§C.3.2 |
| 2 合法域检查 | `LEGAL_*`（后端/画像合法性） | §C.3.3 |
| 3 同步检查 | `ORDER_*`（顺序） | §C.3.4 |
| 4 后端一致性检查 | `LEGAL_*` + 后端画像（第 17 章 §17.6） | §C.3.3；[MANUAL] 11 |
| 5 跨代差分检查 | 一致性等级与测试矩阵 | [MANUAL] 11 §11.4–§11.5 |

**另有一类不在五步里**：`BCODE_*`（字节码诊断，§C.3.5），用于交换/序列化失败——版本不支持、section/record 畸形、未知必需字段/操作码。它属于工具链层（→ 第 17 章 §17.5）。

**手册对诊断质量的要求**（§C.2）：确定性错误类别、确定性主消息形态、可执行上下文（期望 vs 实际）、可用时提供源码定位。**稳定性策略**（§C.5）：错误类别标识在补丁版本内 MUST 稳定；消息文案在 CI 快照中 SHOULD 尽量稳定。

> **实操建议**：按错误类别写自动化处理，不要按消息文案写（文案可能变，类别标识稳定）。完整排查路径见 → 附录 H。

### 12.7 常见错误

> **常见错误 1：把 Auto 当成“什么都不用管”。**
> Auto 只是把放置/顺序/调度更多交给工具链；生成代码仍必须保持虚拟 ISA 语义。

> **常见错误 2：在 Auto 模式下指望 TASSIGN 生效。**
> `__PTO_AUTO__` 下 Tile 的 TASSIGN 是空操作。

> **常见错误 3：在 Auto 模式下指望 SYNCALL 生效。**
> `__PTO_AUTO__` 下 SYNCALL 是 no-op；真实同步只在 manual kernel 中发生（LIB SYNCALL 页面）。

> **常见错误 4：Manual 模式可以绕过合法性检查。**
> Manual 只是让你显式控制放置/同步；非法配置仍必须以可执行诊断失败。

> **常见错误 5：用单后端验证结果推断跨后端可移植。**
> 需要按画像检查 dtype/layout/location 交集，并做跨代差分。

### 练习

#### 概念题

1. Auto 与 Manual 的职责边界分别是什么？
2. 为什么 Auto 模式下 `TASSIGN`/`SYNCALL` 可能是空操作？这对跨模式复用有什么影响？
3. 四条可移植安全编程规则分别针对什么问题？

#### 代码阅读

对照 §12.2 的差异表与第 7A 章 §7A.5 的两段示例：

1. 两段代码的 TADD 语义是否相同？依据是什么？
2. Manual 版本多了哪些操作？这些操作在 Auto 模式下会怎样？
3. 如果这段代码要在 Auto/Manual 两种模式下都正确，应该怎么处理显式放置/同步？

#### 纸面实验

1. 一个程序依赖 `TASSIGN` 把两个 Tile 放在不重叠的地址；如果在 `__PTO_AUTO__` 下编译，这个依赖还成立吗？
2. 一个程序依赖 `SYNCALL` 建立跨核顺序；如果在 Auto 路径下编译，顺序还成立吗？应该查哪一层材料确认？
3. 一个后端特化使用了某代际独有的布局；按四条可移植规则，应该先做什么？

#### 约束核对

根据 MANUAL 07 与 LIB 页面判断：

1. Auto 模式下工具链是否必须保留用户显式编写的同步？
2. Manual 模式下非法手工配置应该怎样失败？
3. `TASSIGN` 在手动模式和自动模式下的行为分别是什么？
4. `SYNCALL` 在 auto 构建路径下的行为是什么？

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/07-programming_zh.md`，整理出：

1. Auto/Manual 的分工；
2. 四条可移植规则；
3. 四种反模式；
4. 五步调试流程。

再打开 LIB 的 TASSIGN/SYNCALL 页面，找到“自动模式空操作”的原文。

### 本章小结

- Auto 与 Manual 是同一执行模型下的两种风格；前者更多依赖工具链，后者由程序员显式控制。
- Auto 模式仍必须保持虚拟 ISA 语义；Manual 模式仍必须通过合法性检查。
- `TASSIGN` 和 `SYNCALL` 在 Auto 路径下可能是空操作；跨模式复用要特别小心。
- 可移植程序要留在合法域内、避免实现定义副作用、显式同步、限制在后端交集画像内。
- 调试按结构、合法域、同步、后端一致性、跨代差分五步走。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 自动模式 | Auto Mode | 工具链承担更多放置/顺序/调度推导的编程风格 | 第 12 章 |
| 手动模式 | Manual Mode | 程序员显式控制放置/同步/顺序的编程风格 | 第 12 章 |
| 能力门控 | Capability Gating | 基于后端画像检查特性是否可用的做法 | 第 12 章 |
| 回退路径 | Fallback Path | 后端不支持某特性时显式定义的替代路径 | 第 12 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| Auto/Manual 契约分工 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/07-programming_zh.md` §7.2 |
| 可移植安全规则 | [MANUAL] | 同上 §7.3 |
| 性能导向可移植模式 | [MANUAL] | 同上 §7.4 |
| 反模式 | [MANUAL] | 同上 §7.5 |
| 调试与验证流程 | [MANUAL] | 同上 §7.6 |
| 诊断分类体系（`PARSE_*`/`STRUCT_*`/`LEGAL_*`/`ORDER_*`/`BCODE_*`） | [MANUAL] | `appendix-c-diagnostics-taxonomy_zh.md` §C.2–§C.5 |
| 指令文档模板（解释 LIB 页面缺哪些章节） | [MANUAL] | `appendix-b-instruction-contract-template_zh.md` §B.2 |
| 指令族矩阵 | [MANUAL] | `appendix-d-instruction-family-matrix_zh.md` |
| TADD Auto/Manual 示例 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md` |
| TASSIGN 自动模式空操作 | [LIB] | `pto-isa-v9.2.2/docs/isa/TASSIGN_zh.md` §约束 |
| SYNCALL auto 路径 no-op | [LIB] | `pto-isa-v9.2.2/docs/isa/SYNCALL_zh.md` §约束 |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 13 章 C++ 与 IR 两个接口面：同一条指令的两种写法

### 学习目标

读完本章，你应该能够：

1. 说明 C++ 接口与 IR 接口的定位差异。
2. 把一条 C++ 指令名映射到对应的 `pto.*` 操作名。
3. 读懂同一指令的 C++ 与 IR 两种写法。
4. 说明 C++ 类型与 IR 类型之间的对应关系。
5. 说明 C++ 的 `RecordEvent`/`WaitEvents` 与 IR 的 DPS 结果传递差异。
6. 避免把两种接口的差异误当成架构语义差异。

### 先修知识

- 第 7A 章的 TADD 与 LIB 页面。
- 第 10 章的 TMATMUL。
- 第 11A/11B 章的通信指令。
- 基本的 MLIR 语法（`%value`、类型、属性）即可。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | 接口面定位差异、命名映射、类型系统对照、参数/属性/可选操作数、DPS 与事件 |
| 与前章的关系 | 第 2 章 §2.4.1 给了 IR 片段最小读法；本章把两个接口面完整对照 |
| 与后章的关系 | 第 15 章讲"怎么实际读一个 IR 页面"；第 16 章讲规范溯源 |

**本章的核心结论**：两个接口面描述同一套架构语义，差异只在接口形态与承载方式。**不要把接口差异误当成语义差异。**

### 概念图与类比

同一条指令可以用两种“记谱法”写出来：

- **C++ 接口**像乐谱的“演奏版”：面向写 kernel 的开发者，用模板函数、出参和事件表达。
- **IR 接口**像乐谱的“分析版”：面向编译器/IR 工程师，用 `pto.*` 操作、`!pto.tile_buf<...>` 类型和 DPS（目标传递风格）表达。

两种记谱法描述的是同一段音乐。差异在记谱方式，不在旋律本身。

![C++ 与 IR：同一指令的两个接口面](figures/13-cpp-ir.svg)

*图 13-1：C++ 接口与 IR 操作的对应关系。示意图，非规范。*

### 13.1 定位差异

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

### 13.2 同一条指令的两种写法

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

### 13.3 命名映射规则

#### 13.3.1 基本规则

C++ 为 PascalCase，IR 为小写并带 `pto.` 前缀：

```text
TMUL  <->  pto.tmul
TLOAD <->  pto.tload
```

在另一章查找同一条指令时，直接变换大小写并加/去前缀即可。

#### 13.3.2 变体后缀

C++ 用下划线后缀，IR 用点号后缀：

| C++ | IR |
|---|---|
| `TMATMUL` | `pto.tmatmul` |
| `TMATMUL_ACC` | `pto.tmatmul.acc` |
| `TMATMUL_BIAS` | `pto.tmatmul.bias` |
| `TMATMUL_MX` | `pto.tmatmul.mx` |

#### 13.3.3 方向特化

C++ 用一个多态接口配合方向模板参数，IR 将方向烘焙进操作名：

| C++ | IR |
|---|---|
| `TPUSH` | `pto.tpush_to_aiv` / `pto.tpush_to_aic` |
| `TPOP` | `pto.tpop_from_aiv` / `pto.tpop_from_aic` |
| `TALLOC` | `pto.talloc_to_aiv` / `pto.talloc_to_aic` |
| `TFREE` | `pto.tfree_from_aiv` / `pto.tfree_from_aic` |

这解释了一个常见困惑：C++ 里看到的是一个 `TPUSH`，IR 里却看到两个方向名。它们不是两条不同指令，而是同一条指令的方向特化。

### 13.4 类型系统对照

#### 13.4.1 Tile 类型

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

#### 13.4.2 全局内存与指针

| C++ | IR |
|---|---|
| `GlobalTensor<>` | `!pto.partition_tensor_view<MxNxdtype>` |
| 由 C++ 对象封装的地址能力 | `!pto.ptr<T, space>`、memref |

#### 13.4.3 动态有效形状

- C++：模板参数传 `-1`，运行期通过构造参数指定。
- IR：类型中写 `v_row=?` / `v_col=?`，由 `pto.alloc_tile` 的 `valid_row` / `valid_col` 操作数在创建处提供：

```mlir
%t1 = pto.alloc_tile valid_row = %c16 valid_col = %c256
    : !pto.tile_buf<loc=acc, dtype=f32, rows=16, cols=256,
                    v_row=?, v_col=?, blayout=col_major, ...>
```

### 13.5 参数、属性与可选操作数

C++ 的编译期模板参数与运行时枚举参数，在 IR 侧统一为操作属性：

| C++ | IR |
|---|---|
| `TMATMUL_MX<AccPhase::Final>(...)` | `pto.tmatmul.mx ... {accPhase = #pto<acc_phase final>}` |
| `TCVT(dst, src, RoundMode, SaturationMode)` | `pto.tcvt ... {rmode = #pto<round_mode RINT>, satmode = ...}` |

C++ 的重载族在 IR 侧常用可选操作数表达：

| C++ 重载 | IR |
|---|---|
| `TCVT(dst, src, tmp, mode, ...)` | `pto.tcvt ins(<src>[, <tmp>] ...)`，`tmp` 可选 |

### 13.6 结果传递与同步

- C++ 的计算/搬运接口通常返回 `RecordEvent`，结果写入出参 `dst`；通过 `WaitEvents&&...` 可变尾参建立与先前操作的依赖关系。TASSIGN/SYNCALL 等控制类接口返回 `void`，属于例外。
- IR 计算与搬运类操作均为 DPS，无 SSA 返回值；产生句柄或做查询的操作返回 SSA 值（如 `pto.alloc_tile`、`pto.load`、`pto.tpop_from_*`、`pto.get_block_idx`）。
- IR 侧缓冲区生命周期相关的同步令牌由 `pto.get_buf` / `pto.rls_buf` 管理（见“指针与视图操作”）。

这三条解释了为什么两种接口的“同步表达”看起来不同：C++ 用返回值 + 事件参数，IR 用 DPS + 显式 SSA 句柄/令牌。架构上的顺序要求仍然一致。

### 13.7 常见错误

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

### 练习

#### 概念题

1. C++ 与 IR 的定位差异是什么？各自面向谁？
2. 为什么 IR 使用 DPS，而 C++ 使用出参 + `RecordEvent`？
3. `TPUSH` 在 IR 中为什么有两个方向名？

#### 代码阅读

阅读 13.2 的 TMUL 示例：

1. C++ 例子中三个 Tile 的类型是什么？
2. IR 例子中 `ins(...)` 有几个输入？`outs(...)` 的结果类型是什么？
3. 两侧的数学语义是否相同？依据是什么？

#### 纸面实验

1. 把 `TMATMUL_ACC` 映射到 IR 操作名。
2. 把 `pto.tmatmul.mx` 映射回 C++ 名称。
3. 把 `TLOAD` 映射到 IR 操作名。
4. 把 `pto.tpop_from_aic` 映射回 C++ 接口名（提示：方向特化）。

#### 约束核对

根据 COMMUNITY 接口页判断：

1. C++ 的 `TileType::Vec` 对应 IR 的哪个 `loc` 值？
2. C++ 的 `ValidRow`/`ValidCol` 对应 IR 的哪些参数？
3. C++ 的动态有效形状 `-1` 在 IR 中如何表达？
4. `TCVT` 的可选 `tmp` 在 IR 中如何表达？

#### 规范溯源

打开 `cann-920-pto-isa/docs/menu/interface_comparison_zh.md`，找到：

1. 定位差异表；
2. TMUL 的两种写法；
3. 命名映射规则；
4. 结果传递与同步的差异。

再打开 `cann-920-pto-isa/docs/PTO-ISA-Header-and-Library-Description_zh.md`，找到 C++ 接口的总体说明。

### 本章小结

- C++ 与 IR 是同一套架构语义的两个接口面；差异在接口形态与承载方式。
- C++ 用模板函数、出参 `dst`、`RecordEvent`、`WaitEvents`；IR 用 `pto.*`、`!pto.tile_buf`、DPS `outs()`。
- 命名映射：PascalCase ↔ `pto.` 小写；`_ACC` ↔ `.acc`；方向特化会拆成多个 IR 名。
- 类型映射：Tile 参数 ↔ tile_buf 参数；GlobalTensor ↔ partition_tensor_view；动态有效形状用 `v_row=?`/`v_col=?` + alloc_tile 操作数。
- 不要把接口差异误当成架构语义差异。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 接口面 | Interface Surface | C++ 或 IR 呈现同一套指令语义的方式 | 第 13 章 |
| 目标传递风格 | Destination-Passing Style (DPS) | 结果写入 `outs()`、不产生 SSA 返回值的 IR 风格 | 第 13 章 |
| 方向特化 | Direction Specialization | 把方向烘焙进 IR 操作名的做法 | 第 13 章 |
| 执行域标记 | Execution Domain Marker | IR 中显式标记 cube/vector 的机制 | 第 13 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| C++/IR 定位差异、TMUL 两种写法、命名映射、类型对照、结果传递 | [COMMUNITY] | `cann-920-pto-isa/docs/menu/interface_comparison_zh.md` |
| C++ 头文件与库文件总体说明 | [COMMUNITY] | `cann-920-pto-isa/docs/PTO-ISA-Header-and-Library-Description_zh.md` |
| C++ 接口的 `RecordEvent`/`WaitEvents` 形态 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md`、`TLOAD_zh.md` 等 |
| IR `pto.*` 操作与 `!pto.tile_buf` 类型 | [COMMUNITY] | `cann-920-pto-isa/docs/ir/resource_binding_ops.md`、`elementwise_binary_ops.md` 等 |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 14 章 硬件代际约束：同一指令，不同边界

### 学习目标

读完本章，你应该能够：

1. 说清"架构接受集合""实现检查""后端画像"三者的区别与包含关系。
2. 列出本地材料覆盖的硬件代际条目，并说明 `A5`/`A6`/`kirin*` 这类代号为什么不能外推型号。
3. 比较 TADD、TSHRS、TLOAD、TMATMUL 在 A2/A3 与 950 上的约束差异。
4. 说明 A6 的 TSHRS 语义差异。
5. 判断一条代际断言是否有本地材料依据，还是"本地材料未覆盖"。
6. 说出后端画像必须记录的五类内容，以及它与实现检查的关系。

### 先修知识

- 第 7A/7B 章的 TADD 实现约定 vs 架构契约。
- 第 8 章的 TADDS/TSHRS。
- 第 10 章的 TMATMUL。
- 第 13 章的 C++/IR 接口对照。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | 架构接受集合 / 实现检查 / 后端画像、代际代号对照表、`A5` 的两种用法、TADD/TSHRS/TLOAD/TMATMUL 代际对比 |
| 与前章的关系 | 第 7A 章 §7A.7.1 引入三个层次；本章展开代际维度 |
| 与后章的关系 | 第 17 章讲后端画像的完整机制；第 18 章做综合审查 |

**本章 §14.2 是全书最重要的查证表之一**：`A5`/`A6`/`kirin*` 在本地材料中没有型号对应，必须按原代号引用，不能外推。

**本章没有独立的"概念图与类比"小节**：图 14-1 直接放在 §14.1 内，因为本章内容本身是"三层关系 + 对照表"，类比会分散注意力。模板偏离已登记在 `00-导读.md` §0.5.2。

### 14.1 为什么代际约束不能混写

同一条指令在不同代际上可能有不同的：

- 支持的元素类型；
- 布局/对齐要求；
- 临时空间要求；
- 甚至语义细节（例如 A6 的 TSHRS 负标量方向反转）。

这些差异不是“架构契约变了”，而是**具体实现对架构接受集合的合法子集选择**。读材料时必须区分：

1. **架构接受集合**：MIRROR/ASL 规定的完整集合；
2. **实现检查**：LIB 页面按代际列出的实际检查范围；
3. **后端画像**：MANUAL 第 11 章描述的能力子集与一致性等级。

![硬件代际约束：架构集合与实现检查](figures/14-generations.svg)

*图 14-1：架构接受集合、实现检查与代际差异。示意图，非规范。*

把三者混成一句话，就会写出"在 A2/A3 上能跑，就以为架构保证所有类型"的错误结论。

#### 14.1.1 后端画像最小定义

"后端画像"在第 17 章才完整展开（§17.6），但本章会反复用到，这里先给最小定义：

**后端画像（Backend Profile）** 是一个后端对外声明的**能力契约**，记录：

1. 支持的指令族与操作形式；
2. 支持的 dtype / layout / location / shape 组合；
3. 同步与内存顺序限制；
4. 实现定义行为边界；
5. 对不支持特性的诊断策略。

它可以对应具体目标（例如 A2/A3、A5、CPU 仿真器）。工具链必须基于画像做**能力门控**：请求超出画像时，要么确定性失败，要么走显式定义的回退路径。

**三者的包含关系**：

```text
架构接受集合（[SPEC]/[MIRROR]）
  ⊇ 某一代的实现检查（[LIB] 页面"实现检查"段）
    ⊇ 该后端画像声明的子集（[MANUAL] 11）
```

**实操含义**：写跨后端代码时，你的 dtype/layout/location 组合必须落在**目标后端画像的交集**里，而不是落在架构接受集合里。

### 14.2 代际代号对照表

读 LIB 页面时会遇到一串代号：`A2A3`、`A5`、`A6`、`950`、`CPU_SIM`、`NPU`、`Costmodel`、`kirin9030`/`kirin9050`。**本地材料没有给出这些代号与产品型号的完整对应关系**，本节把"能确认的"和"不能确认的"分开列清楚，避免读者自行猜测。

#### 14.2.1 COMMUNITY 文档覆盖条目（6 条）

COMMUNITY 快照的 `META/doc_version_920.json` 记录了 CANN 920 文档列出的硬件代际条目：

| 标题 | 型号 | 代码 | 支持状态 |
|---|---|---|---|
| Ascend 950PR&950DT 系列产品 | Ascend950PR/DT | 950 | 支持 |
| Atlas A3 系列产品 | Ascend 910C | A3 | 支持 |
| Atlas A2 系列产品 | Ascend 910B | A2 | 支持 |
| Atlas 训练系列产品 | Ascend 910 | 910 | 支持 |
| Atlas 推理系列产品 | Ascend 310P | 310p | 支持 |
| Atlas 200I/500 A2 推理产品 | Ascend 310B | 310b | 支持 |

这是一份"**文档覆盖条目**"，不是完整的指令支持矩阵。它告诉我们哪些代际在本地材料中被提到，不告诉我们每条指令在每个代际上的全部约束。**注意：这张表里没有 `A5`、`A6`、`CPU_SIM`、`kirin*`。**

#### 14.2.2 LIB 页面实际使用的目标标签

对 `pto-isa-v9.2.2/docs/isa/` 的 139 个指令页做标签统计，结果如下（"实现检查标题"指作为小节标题出现；"正文提及"指在条目或散文中出现）：

| 代号 | 出现形式 | 覆盖页面 | 本地材料是否给出型号对应 | 本书处理 |
|---|---|---:|---|---|
| `Atlas A2/A3 训练系列产品 / 推理系列产品` | 实现检查标题 | 47 | 是 → Atlas A2（Ascend 910B）/ Atlas A3（Ascend 910C），见 §14.2.1 | 可直接使用 |
| `Ascend 950PR / Ascend 950DT` | 实现检查标题 | 51 | 是 → `950`，见 §14.2.1 | 可直接使用 |
| `A2A3` | 实现检查标题（5 页）+ 正文（与 `A5`、`CPU_SIM` 并列） | 37（含 `A5` 同句） | 部分 → 显然是 A2/A3 的合写，但材料未明文定义 | 按 A2/A3 理解，引用时写全称 |
| `A5` | 实现检查标题（5 页：`TFMODS`/`TLRELU`/`TMOV_FP`/`TPRELU`/`TSTORE_FP`）+ 正文（37 页） | 37 | **否** → 无型号对应；`COMMUNITY` 6 条目不含 `A5`；手册 11 §11.2 仅写"画像可对应具体目标（例如 A2/A3/A5/CPU 仿真器）" | **按原代号引用，不外推型号**；注意 `A5` 在 LIB 中至少有两种用法，见 §14.2.4 |
| `A6` | 实现检查标题（4 页：`TSHLS`/`TSHL`/`TSHR`/`TSHRS`） | 4 | **否** → 无型号对应；`COMMUNITY` 6 条目不含 `A6`；手册未提及 | **按原代号引用，不外推型号** |
| `CPU_SIM` / `CPU sim` / `CPU 模拟器` | 实现检查标题 + 正文 | 31 | 是 → CPU 仿真器路径，不是硬件代际 | 单独一类，不可与 NPU 代际互相外推 |
| `NPU` | 实现检查标题（7 页） | 7 | 部分 → 泛指 NPU 目标，未细分代际 | 按"未细分代际的 NPU 约束"理解 |
| `Costmodel` | 实现检查标题（1 页） | 1 | **否** | 按原代号引用 |
| `kirin9030` / `kirin9050` | 正文中的目标列表成员（如 `TSTORE_FP`："A2A3、A5、kirin9030、kirin9050 和 CPU 模拟器"） | 9 | **否** | **按原代号引用，不外推** |

#### 14.2.3 `A5` 的两种用法（重要）

已核实 `A5` 在 LIB 中至少以两种不同方式出现，**材料没有说明它们是否指同一事物**：

| 用法 | 出处 | 上下文 |
|---|---|---|
| (a) 与 `A2A3` 并列的实现检查标签 | `TFMODS_zh.md`、`TLRELU_zh.md`、`TMOV_FP_zh.md`、`TPRELU_zh.md`、`TSTORE_FP_zh.md` | 同一页面内同时有"实现检查 (A2A3)"与"实现检查 (A5)"两个小节，约束内容不同（例如 `TLRELU` 的 A2A3 允许 `float16_t`/`float32_t`，A5 只允许 `half`/`float`） |
| (b) CPU_SIM 可选的目标架构之一 | `TROWSUM_zh.md` §CPU_SIM 实现检查 | 明确写"目标架构取自调用线程的内存模型"，并分"A5"与"A2A3 兼容路径"两条路径给出不同类型集合与数值行为；同页还写"在 CPU_SIM 中使用 64 位整数的 `TROWSUM` 前，须选择 A5 架构" |

`TADD_zh.md` 的"有效区域"段写"A2A3、A5 和 CPU_SIM 都要求 `src0`、`src1` 和 `dst` 的运行时有效行列数完全相同"——这句话里的 `A5` 属于哪种用法，材料未说明。**本书不对此做判断**：引用时保留原代号，并在需要精确语义时回到对应页面的实现检查小节。

#### 14.2.4 三条使用规则

1. **不要把 `A5`/`A6` 当成 `A2/A3`/`950` 的同义词**。它们在 LIB 中是并列的目标标签（`TFMODS` 页面同时有"实现检查 (A2A3)"和"实现检查 (A5)"两个小节），约束内容不同。
2. **不要为 `A5`/`A6`/`kirin*` 猜测产品型号**。本地材料未覆盖；需要型号对应时，应补充 CANN 官方代际文档。
3. **引用代际断言时写清原始代号**。例如写"`TSHRS` 在 `A6` 上允许负标量并反转方向（[LIB] `TSHRS_zh.md` 实现检查 (A6)）"，而不是写"在最新一代上"。


### 14.3 从 LIB 页面读代际约束

#### 14.3.1 TADD

| 检查项 | A2/A3 | 950 |
|---|---|---|
| 元素类型 | `int32_t`、`int16_t`、`half`、`float` | `int32_t`、`uint32_t`、`int64_t`、`uint64_t`、`float`、`int16_t`、`uint16_t`、`half`、`bfloat16_t`、`uint8_t`、`int8_t` |
| 布局 | 行主序 | 行主序 |
| CPU_SIM | 不额外限制行主序；按各 Tile 布局计算偏移 | 同左（CPU_SIM 不是硬件代际，但页面单列） |

#### 14.3.2 TSHRS

| 检查项 | A2/A3 | 950 | A6 |
|---|---|---|---|
| 元素类型 | `int32_t`、`int`、`int16_t`、`uint32_t`、`unsigned int`、`uint16_t` | `int32_t`、`int16_t`、`int8_t`、`uint32_t`、`int64_t`、`uint64_t`、`uint16_t`、`uint8_t` | 同 950 |
| 标量取值 | 零和正值 | 零和正值 | 负值反转方向（按 `\|scalar\|` 左移） |
| 64 位移位量 | 页面未说明 | 页面未说明 | `scalar & 63` |

A6 的差异是**语义差异**，不只是支持范围差异。写跨代代码时，不能把 A6 的负标量行为当成通用规则。

#### 14.3.3 TLOAD

| 检查项 | A2/A3 | 950 |
|---|---|---|
| 元素大小 | `sizeof(TileData::DType) == sizeof(GlobalData::DType)` | 必须为 1/2/4/8 字节且匹配 `sizeof(GlobalData::DType)` |
| 目标 Tile 位置 | `TileType::Vec` 或 `TileType::Mat` | Vec/Mat，布局约束不同 |
| 布局对 | Vec：ND→ND、DN→DN、NZ→NZ；Mat 还支持 ND→NZ、DN→ZN | Vec：ND/行主序 + NoneBox、DN/列主序 + NoneBox、NZ/RowMajor；Mat 还受 `TLoadCubeCheck` 等约束 |
| 64 位特殊要求 | 仅支持 ND→ND 或 DN→DN | `PadVal` 必须是 `Null` 或 `Zero` |

#### 14.3.4 TMATMUL

| 检查项 | A2/A3 | 950 |
|---|---|---|
| 支持三元组 | `(int32_t, int8_t, int8_t)`、`(float, half, half)`、`(float, float, float)`、`(float, bfloat16_t, bfloat16_t)` | 累加器 `int32_t` 或 `float`；`int32_t` 配 `int8_t`；`float` 配 `half`/`bfloat16_t`/`float`、选定 fp8 对、`hifloat8_t`/`hifloat8_t` |
| 静态形状 | `TileLeft::Rows == TileRes::Rows` 等 | 同左 |
| 位置/布局 | Left/Right/Acc 角色 | 还要求 Left `!isRowMajor`、`SFractal==RowMajor`；Right `isRowMajor`、`SFractal==ColMajor`；Acc `!isRowMajor`、`SFractal==RowMajor` |
| 运行时 m/k/n | `[1, 4095]` | `[1, 4095]` |

### 14.4 架构集合 vs 实现检查：TADD 的例子

MIRROR 的 TADD 接受集合是：

`FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`、`S64`、`S32`、`S16`、`S8`、`U64`、`U32`、`U16`、`U8`。

LIB 的 A2/A3 实现检查只允许：

`int32_t`、`int16_t`、`half`、`float`。

这不是矛盾，而是层次不同：

- MIRROR 说“架构接受这些类型”；
- LIB 说“A2/A3 的实现实际检查这些类型”。

如果你只读 LIB，会低估架构能力；如果你只读 MIRROR，可能在某一代实现上失败。正确做法是：**先用 LIB 确认目标代际支持范围，再用 MIRROR 理解架构完整契约。**

还要注意 MIRROR 的一个细节：TADD 触及的浮点逐元素算术 profile 只对 `FP64`、`FP32`、`FP16`、`BF16` 定义；对 `TF32`、`HF32`、`E4M3`、`E5M2`，ASL 不给出元素结果。**“类型被接受”与“该类型有定义结果”不是同一件事。**

### 14.5 读代际约束的检查清单

1. 这条断言来自哪一层？MIRROR/ASL 是架构集合；LIB 是实现检查；COMMUNITY 是文档快照/代际条目。
2. 目标代际是哪一个？A2/A3、950、A6、CPU_SIM 不能互相外推。
3. 是“支持/不支持”，还是“语义不同”？TSHRS 的 A6 负标量是语义差异。
4. 有没有临时空间/布局/对齐的额外要求？
5. 本地材料有没有覆盖？没有就写“本地材料未覆盖，需要补充 X 层级材料”。

### 14.6 常见错误

> **常见错误 1：把 A2/A3 的类型列表当成架构全集。**
> MIRROR 的接受集合更大；LIB 只是实现检查。

> **常见错误 2：把 950 的约束套到 A2/A3。**
> 类型、布局、64 位要求都可能不同。

> **常见错误 3：把 A6 的 TSHRS 负标量行为当成通用规则。**
> A2/A3 和 950 只支持零/正值。

> **常见错误 4：把 CPU_SIM 的行为当成硬件行为。**
> CPU_SIM 是模拟器路径，布局/类型/数值细节可能与硬件不同。

> **常见错误 5：从 COMMUNITY 的代际列表推断完整支持矩阵。**
> 该列表只说明文档覆盖了哪些代际，不给出每条指令的完整支持矩阵。

### 练习

#### 概念题

1. 架构接受集合、实现检查、后端画像三者有什么区别？
2. 为什么 MIRROR 的 TADD 类型集合比 LIB 的 A2/A3 列表大？
3. A6 的 TSHRS 与 A2/A3 的差异属于“支持范围”还是“语义”？

#### 代码阅读

阅读 14.3.2 的 TSHRS 表：

1. 在 A2/A3 上，`scalar = -1` 是否合法？
2. 在 A6 上，`scalar = -1` 的行为是什么？
3. 在 950 上，`int8_t` 是否支持？

#### 纸面实验

1. 一个 A2/A3 程序使用 TADD 的 `bfloat16_t`。按 LIB 实现检查，它是否合法？按 MIRROR 架构集合呢？
2. 一个 950 程序使用 TMATMUL 的 `(int32_t, int8_t, int8_t)`。是否合法？
3. 一个 A2/A3 程序使用 TLOAD 的 64 位元素、ND→NZ 路径。是否合法？

#### 约束核对

根据 LIB 页面判断：

1. A2/A3 的 TADD 支持 `bfloat16_t` 吗？
2. 950 的 TADD 支持 `bfloat16_t` 吗？
3. A2/A3 的 TMATMUL 支持 `(float, bfloat16_t, bfloat16_t)` 吗？
4. 950 的 TMATMUL 支持 `int32_t` 累加器配 `int8_t` 吗？

#### 规范溯源

打开以下材料，找出至少一条“架构接受集合”与“实现检查”不同的断言：

- `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`
- `pto-isa-v9.2.2/docs/isa/TADD_zh.md`
- `pto-isa-v9.2.2/docs/isa/TSHRS_zh.md`

记录：差异是什么、属于哪一层、在哪个代际成立。

### 本章小结

- 代际约束不是架构契约；它是具体实现对架构接受集合的合法子集选择。
- 本地材料覆盖 6 个 COMMUNITY 代际条目；具体指令约束要逐页查 LIB 的“实现检查”。
- TADD/TSHRS/TLOAD/TMATMUL 在 A2/A3、950、A6 上存在类型、布局、临时空间甚至语义差异。
- 读到“支持/不支持”时，先问它是哪一层、哪个代际、是支持范围还是语义。
- 本地材料未覆盖的代际/组合，直接声明缺口，不要外推。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 架构接受集合 | Architecture-Accepted Set | MIRROR/ASL 规定的完整类型/形状集合 | 第 14 章 |
| 实现检查 | Implementation Check | LIB 页面按代际列出的实际检查范围 | 第 14 章 |
| 后端画像 | Backend Profile | 描述后端能力子集与一致性等级的契约 | 第 14 章 |
| 代际语义差异 | Generation Semantic Difference | 同一指令在不同代际上语义细节不同（如 A6 TSHRS） | 第 14 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| 6 个代际条目 | [COMMUNITY] | `cann-920-pto-isa/META/doc_version_920.json`、`SNAPSHOT.json` |
| LIB 目标标签统计（`A5` 37 页 / `A6` 4 页 / `CPU_SIM` 31 页 / `kirin*` 9 页） | [LIB] | 对 `pto-isa-v9.2.2/docs/isa/*_zh.md` 的标签统计（可复现） |
| `A5` 作为画像目标示例 | [MANUAL] | `11-backend-profiles-and-conformance_zh.md` §11.2 |
| TADD 代际类型/布局 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md` |
| TSHRS 代际类型、A6 语义 | [LIB] | `pto-isa-v9.2.2/docs/isa/TSHRS_zh.md` |
| TLOAD 代际类型/布局 | [LIB] | `pto-isa-v9.2.2/docs/isa/TLOAD_zh.md` |
| TMATMUL 代际三元组/布局 | [LIB] | `pto-isa-v9.2.2/docs/isa/TMATMUL_zh.md` |
| 后端画像与一致性等级 | [MANUAL] | `11-backend-profiles-and-conformance_zh.md` |
| TADD 架构接受集合 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 15 章 IR 页面怎么读

### 学习目标

读完本章，你应该能够：

1. 说出 IR 层的三个基本特征：DPS、显式类型、显式执行域。
2. 按"语法—语义—参数表—约束—示例"的顺序读一个 IR 操作。
3. 读懂 `pto.alloc_tile` 的语法、参数与动态有效形状约束。
4. 读懂 `pto.tshrs` 的 DPS 形式与代际类型约束。
5. 把 IR 操作映射回 C++ 接口名。
6. 区分"IR 页面的操作清单"与"完整支持矩阵"。

### 先修知识

- 第 2 章 §2.4.1 的"IR 片段最小读法"。
- 第 13 章的 C++/IR 接口对照与命名映射。
- 第 8 章的 TSHRS。
- 第 11A 章的 CV Pipe。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 45–60 分钟 |
| 难度 | ★★☆ |
| 关键概念 | DPS、`!pto.tile_buf`、`pto.alloc_tile`、动态有效形状、IR 页面的代际覆盖 |
| 与前章的关系 | 第 13 章讲"两个接口面的对应关系"；本章讲"怎么实际读一个 IR 页面" |
| 与后章的关系 | 附录 B.4 给出 17 个 IR 页面的完整地图；第 16 章讲规范溯源 |

> **17 个 IR 页面的完整地图（主题 + 代表操作 + 操作数量）已移入 → 附录 B.4**，由脚本生成。本章不再重复那张表，只讲读法。

### 概念图与类比

IR 页面像一份"接口契约清单"：

- **语法**告诉你这个操作长什么样（`ins`/`outs`/属性）；
- **语义**给出逐元素公式；
- **参数表**说明每个操作数/属性的类型与含义；
- **约束**按代际分小节，给出实现检查；
- **示例**给出可直接对照的写法。

![IR 页面读法：从 pto.* 操作到语义地图](figures/15-ir-reading.svg)

*图 15-1：IR 层的三个特征、读页顺序与两类常见错误。示意图，非规范。*

### 15.1 IR 层的三个基本特征

COMMUNITY 的 IR 页面有三个共同特征：

1. **DPS（目标传递风格）**：计算/搬运类操作把结果写入 `outs(...)`，不产生 SSA 返回值。
2. **显式类型**：操作数类型写成 `!pto.tile_buf<loc=..., dtype=..., rows=..., cols=..., v_row=..., v_col=..., blayout=..., slayout=..., fractal=..., pad=...>`。
3. **显式执行域**：IR 通过 `pto.section.cube` / `pto.section.vector` 或 `kernel_kind` 标记执行域（第 13 章）。

这三条决定了读 IR 页面时的三个必看位置：**`outs(...)`（结果在哪）、操作数类型串（约束是什么）、所在 section（谁执行）**。

### 15.2 读页顺序

| 步骤 | 看什么 | 常见误读 |
|---:|---|---|
| 1 | **语法**：操作名、`ins(...)`、`outs(...)`、属性 `{...}` | 把 `outs(...)` 当成"可选输出" |
| 2 | **语义**：逐元素公式或操作描述 | 忽略"在有效区域内"这个前提 |
| 3 | **参数表**：每个操作数/属性的类型与含义 | 把 `AnySignlessInteger` 当成"任意整数" |
| 4 | **约束**：按代际分小节 | 只读一个代际就推广到全部 |
| 5 | **示例**：对照语法逐项核对 | 只抄示例不读约束 |

**记录方式建议**：把"操作清单""类型约束""代际约束"分开记三列，不要混在一句话里。

### 15.3 读一个资源绑定操作：`pto.alloc_tile`

`resource_binding_ops.md` 只讲一个操作：

```mlir
pto.alloc_tile (valid_row = <vr>)? (valid_col = <vc>)?
               : <result_type>
```

语义是：

```text
result = allocate_tile_buffer(valid_row?, valid_col?)
// 创建一个逻辑 tile buffer handle，可选指定动态有效维度
```

参数：

| 参数 | 类型 | 说明 |
|---|---|---|
| `valid_row` | `index`（可选） | 运行时有效行数；结果类型的 `v_row` 为动态（`?`）时必须提供 |
| `valid_col` | `index`（可选） | 运行时有效列数；结果类型的 `v_col` 为动态（`?`）时必须提供 |

返回值是 `!pto.tile_buf<...>`。

约束（实现检查，A2/A3/950）：

- 结果 `tile_buf` 必须具有 rank-2 的 validShape；
- `v_row` 为动态时必须提供 `valid_row`，静态时不得提供；
- `v_col` 为动态时必须提供 `valid_col`，静态时不得提供；
- 结果 `tile_buf` 的 layout 约束必须合法（通过 `verifyTileBufLayoutConstraints` 验证）。

示例（静态与动态有效形状）：

```mlir
// 静态 valid shape，无需 valid_row/valid_col
%t0 = pto.alloc_tile
    : !pto.tile_buf<loc=vec, dtype=f32, rows=16, cols=32,
                    v_row=16, v_col=32, blayout=row_major,
                    slayout=none_box, fractal=512, pad=0>

// 动态 valid shape，需提供 valid_row 和 valid_col
%t1 = pto.alloc_tile
                     valid_row = %c16 valid_col = %c256
    : !pto.tile_buf<loc=acc, dtype=f32, rows=16, cols=256,
                    v_row=?, v_col=?, blayout=col_major,
                    slayout=row_major, fractal=1024, pad=0>
```

这两个例子展示了第 13 章的动态有效形状规则：C++ 的 `-1` 对应 IR 的 `v_row=?`/`v_col=?`，并由 `alloc_tile` 操作数提供实际值。

> **"必须提供"与"不得提供"是双向约束**。静态 `v_row` 还传 `valid_row` 会被拒绝，这比"忘了传"更容易被忽略。

### 15.4 读一个标量操作：`pto.tshrs`

`tile_scalar_immediate_ops.md` 中的 `pto.tshrs`：

```mlir
pto.tshrs ins(<src>, <scalar> : <src_type>, <scalar_type>)
          outs(<dst> : <dst_type>)
```

语义：

```text
For each element (i, j):
    dst[i, j] = src[i, j] >> scalar
```

参数：

| 参数 | 类型 | 说明 |
|---|---|---|
| `src` | `pto.tile_buf` | 源 tile buffer |
| `scalar` | `AnySignlessInteger` | 移位计数 |
| `dst` | `pto.tile_buf` | 目标 tile buffer |

返回值：无；以 DPS 形式写入 `dst`。

约束：

- **A2/A3**：
  - `src` 和 `dst` 元素类型相同；
  - 元素类型必须是 `i16`、`i32`；
  - 必须 `loc=vec`；
  - 必须 `blayout=row_major`；
  - 有效区域必须相同。
- **950**：
  - 元素类型必须是 `i8`、`i16`、`i32`；
  - 其余约束同 A2/A3。

示例：

```mlir
pto.tshrs ins(%a, %s : !pto.tile_buf<loc=vec, dtype=i32, rows=16, cols=16,
             v_row=16, v_col=16, blayout=row_major, slayout=none_box,
             fractal=512, pad=0>, i32)
          outs(%c : !pto.tile_buf<loc=vec, dtype=i32, rows=16, cols=16,
             v_row=16, v_col=16, blayout=row_major, slayout=none_box,
             fractal=512, pad=0>)
```

这段 IR 与第 8 章的 C++ `TSHRS(dst, src, 0x2)` 语义相同；差异在接口形态。

> **代际覆盖差异（重要）**：IR 页面给出的是 A2/A3 的 `i16/i32` 与 950 的 `i8/i16/i32` 约束，而 LIB 的 C++ 页面还包含 **A6 的负标量语义**（→ 第 8 章 §8.3.3）。**IR 页面没列 A6，不等于 A6 不存在**，只说明该 IR 页面没有覆盖 A6 分支。读到不同页面时，要按各自覆盖的代际范围理解。

### 15.5 IR 页面与代际约束

17 个 IR 页面中，16 个包含"实现检查"段落；`runtime_and_debug_ops.md` 没有这个标题，需按页面正文判断。即使有实现检查，也不意味着它们构成完整支持矩阵：

- 页面只覆盖该页所列操作；
- 每个操作的约束可能因变体/类型/布局不同；
- 页面没有列出的代际/组合，不能从"页面提到了 A2/A3/950"推断支持；
- C++ 页面可能包含 IR 页面没有的代际分支（例如 TSHRS 的 A6 语义）。

**判断某条 IR 断言的代际覆盖时，先问：这个页面的实现检查列了哪几个代际？** 只列 A2/A3/950 的页面，对 A6 就是"未覆盖"，不是"不支持"。

### 15.6 常见错误

> **常见错误 1：把 `pto.*` 操作当成 SSA 返回值。**
> 计算/搬运类是 DPS，结果在 `outs()`；只有 `alloc_tile`、`load`、`tpop_from_*`、`get_block_idx` 等产生句柄/查询的操作返回 SSA 值。

> **常见错误 2：静态 `v_row`/`v_col` 还传 `valid_row`/`valid_col`。**
> `alloc_tile` 要求静态时不得提供，动态时必须提供。

> **常见错误 3：把 IR 的 `i8/i16/i32` 约束直接套到 C++ 的所有代际。**
> IR 页面只列 A2/A3/950；LIB 的 C++ 页面可能有 A6 等额外分支。

> **常见错误 4：把 17 个页面当成完整指令集。**
> 页面是"章节地图"；具体操作/变体以页内正文和附录 B.4 的索引为准。

> **常见错误 5：忽略 `blayout`/`slayout`/`loc`。**
> IR 类型把这些属性写进类型本身；它们参与合法性检查，不是注释。

> **常见错误 6：把 `AnySignlessInteger` 当成"任意整数"。**
> 它是 MLIR 的无符号整型类别（`i8`/`i16`/`i32`/`i64` 等），具体可用宽度仍受该操作的代际约束限制。

### 练习

#### 概念题

1. IR 的 DPS 与 C++ 的出参 + `RecordEvent` 有什么区别？
2. `pto.alloc_tile` 的静态/动态有效形状规则是什么？为什么是双向约束？
3. 为什么 17 个 IR 页面不等于完整支持矩阵？
4. IR 页面没列 A6，是否说明 A6 不支持该操作？

#### 代码阅读

阅读 15.4 的 `pto.tshrs` 示例：

1. `src` 和 `dst` 的 `loc`、`dtype`、`blayout` 分别是什么？
2. 这个例子在 A2/A3 上是否合法？在 950 上呢？
3. 如果把 `dtype=i32` 改成 `i8`，在 A2/A3 上是否合法？为什么？
4. `scalar` 的类型是 `i32`；它对应 C++ 签名里的哪个模板参数？（提示：→ 第 8 章 §8.3.2）

#### 纸面实验

1. 把 `pto.tadds` 映射回 C++ 接口名。
2. 把 `pto.tmatmul.acc` 映射回 C++ 接口名。
3. 把 `pto.tpop_from_aic` 映射回 C++ 接口名。
4. 写出一个动态有效形状的 `pto.alloc_tile` 类型（`v_row=?`、`v_col=?`）。

#### 约束核对

根据附录 B.4 的页面地图，回答：

1. 哪个页面讲 `pto.trowsum`？该页面共列了多少个操作？
2. 哪个页面讲 `pto.tsort32`？
3. 哪个页面讲 `pto.aic_initialize_pipe`？
4. 哪个页面讲 `pto.get_block_idx`？该页面有没有"实现检查"小节？

#### 规范溯源

打开 `cann-920-pto-isa/docs/ir/resource_binding_ops.md` 与 `.../tile_scalar_immediate_ops.md`，找到：

1. `pto.alloc_tile` 的静态/动态示例；
2. `pto.tshrs` 的 A2/A3 与 950 约束；
3. 至少一条 `valid row == dst valid row` 的约束；
4. 两个页面各自的"实现检查"小节覆盖了哪些代际。

### 本章小结

- IR 层用 `pto.*` 操作、`!pto.tile_buf` 类型和 DPS 表达指令；读页顺序是语法—语义—参数—约束—示例。
- `pto.alloc_tile` 创建 tile buffer handle；动态 `v_row`/`v_col` 必须提供操作数，静态时不得提供。
- `pto.tshrs` 是 DPS 形式；A2/A3 支持 `i16/i32`，950 支持 `i8/i16/i32`，均要求 `loc=vec`、`blayout=row_major`、有效区域相同。
- 页面地图不等于完整支持矩阵；IR 页面没列的代际是"未覆盖"，不是"不支持"。
- 把 IR 操作映射回 C++ 时，注意方向特化与变体后缀（→ 第 13 章 §13.3）。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 操作地图 | Operation Map | 按 IR 页面组织的一组操作清单（完整版见附录 B.4） | 第 15 章 |
| Tile 缓冲句柄 | Tile Buffer Handle | `pto.alloc_tile` 返回的 `!pto.tile_buf<...>` 值 | 第 15 章 |
| 动态有效形状 | Dynamic Valid Shape | IR 中用 `v_row=?`/`v_col=?` 表示、运行时提供 | 第 15 章 |
| 无符号整型 | Signless Integer | IR 中 `i8/i16/i32` 等整型类型（MLIR 类别 `AnySignlessInteger`） | 第 15 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| 17 个 IR 页面与操作清单 | [COMMUNITY] | `cann-920-pto-isa/docs/ir/` 下 17 个页面（地图见附录 B.4） |
| `pto.alloc_tile` 语义、参数、约束、示例 | [COMMUNITY] | `cann-920-pto-isa/docs/ir/resource_binding_ops.md` |
| `pto.tshrs` 语义、参数、约束、示例 | [COMMUNITY] | `cann-920-pto-isa/docs/ir/tile_scalar_immediate_ops.md` |
| C++/IR 命名与类型映射 | [COMMUNITY] | `cann-920-pto-isa/docs/menu/interface_comparison_zh.md` |
| 多数 IR 页面含 A2/A3/950 实现检查 | [COMMUNITY] | 17 个 IR 页面中的 16 个；`runtime_and_debug_ops.md` 例外 |
| TSHRS 的 A6 负标量语义（IR 页面未覆盖） | [LIB] | `pto-isa-v9.2.2/docs/isa/TSHRS_zh.md` 实现检查 (A6) |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 16 章 如何读规范（进阶）：从 MIRROR 到 ASL

> **本章是第 7B 章的进阶版**。第 7B 章已经完成了一次完整的 LIB → MIRROR → ASL 溯源（以 TADD 为例），并解释了 block 字段与数据格式。本章不再重复"怎么读一次"，而是系统化三件事：
> 1. MIRROR 的 `tile/model/` 共享模型层（98 页）怎么用；
> 2. ASL 文件的内部结构（NDF 契约块、DOC 函数块）怎么定位；
> 3. 什么情况下必须回到 ASL，什么情况下 MIRROR 就够了。

### 学习目标

读完本章，你应该能够：

1. 说明 MIRROR 页面各小节的作用，并区分 `Reader guide`（非规范）与 `Normative ASL source`（规范）。
2. 在 `tile/model/` 的共享模型页面中定位某条通用约束。
3. 读懂 ASL 文件中的指令头、NDF 契约块和 DOC 函数块。
4. 从 LIB 的一个断言追溯到 MIRROR，再到 ASL 的 MUST 语句。
5. 判断什么时候 MIRROR 够用、什么时候必须读 ASL。

### 先修知识

- 第 7B 章的 TADD 溯源、MIRROR 页面结构、block 字段。
- 第 13 章的 C++/IR 接口对照。
- 不需要会写 ASL，只需要会定位和引用。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 60 分钟 |
| 难度 | ★★★ |
| 关键概念 | `tile/model/` 共享模型、NDF 契约块、DOC 函数块、溯源深度判断 |
| 与前章的关系 | 第 7B 章做了第一次溯源；本章把它系统化并扩展到共享模型层 |
| 与后章的关系 | 第 17 章讲工具链如何验证这些契约；第 18 章做综合审查 |

### 概念图与类比

把三层材料想成三份地图：

- **LIB 页面**是“使用地图”：告诉你怎么调用、有哪些实现检查、示例怎么写。
- **MIRROR 页面**是“带注释的规范地图”：从 ASL 生成，给出可读的契约摘要，但注释部分不是规范。
- **ASL 文件**是“法律条文”：最终说什么算数。

使用地图方便，但不能替代法律条文；带注释的地图也可能把“解释”和“条文”混在一起，所以要看清楚哪一段是 `Reader guide`。

![规范溯源：LIB → MIRROR → ASL](figures/16-spec-trace.svg)

*图 16-1：从使用页到镜像，再到 ASL 的溯源路径。示意图，非规范。*

### 16.1 为什么不能从 ASL 入门

ASL 是形式化定义，面向实现、验证和规范维护者。它包含：

- 指令头 JSON（编码、操作数、默认值、故障等）；
- NDF 契约块（MUST/MUST NOT 语句）；
- DOC 函数块（decode/operation 等）。

对初学者来说，直接读 ASL 会遇到三个问题：

1. 不知道这条指令“用来干什么”；
2. 不知道哪些字段是实现细节、哪些是架构契约；
3. 不知道当前读的函数是否真的参与执行。

正确顺序是：先用 LIB 学会用，再用 MIRROR 看契约摘要，最后用 ASL 确认关键 MUST。

### 16.2 MIRROR 页面的结构（回顾与补充）

第 7B 章 §7B.2 已经用 TADD 走过一遍 MIRROR 页面结构。这里不重复那张表，只补充两点：

1. **页面结构是稳定的**：任何 MIRROR 页面都有 `GENERATED FROM`、`Normative ASL source`、`Normative identity`、`Reader guide`（非规范），以及一组契约小节（`Encoding` / `Encoding class` / `Operands and results` / `Block composition` / `Defaults and encoded zero` / `Legality` / `State effects` / `Memory effects and ordering` / `Exceptions` / `Examples`）。**换一条指令，页面骨架不变。**
2. **`tile/model/` 下有大量共享模型页面**（98 页），它们不是"某条指令的页面"，而是**多条指令共用的契约**。查证时经常需要跳过去：

| 目录 | 内容 | 什么时候去查 |
|---|---|---|
| `tile/model/shape/` | `valid-region`、`rows-columns`、`cube-cell`、`cube-double-cell` | 形状与有效区域合法性 |
| `tile/model/definedness/` | `elements`、`packed-boundary` | "元素是否已定义"、打包边界 |
| `tile/model/legality/` | 24 页：dtype-layout、descriptor-shape、operand-schema、matrix-*、pe-mask 等 | 某类合法性约束的通用规则 |
| `tile/model/execution/` | 25 页：elementwise、reduction、expansion、cube、minmax 等 | 某类执行语义的通用定义 |
| `tile/model/memory/` | 18 页：load-store、atomics、stride、addressing、gather-scatter、restart 等 | GM↔Tile 搬运、原子、寻址 |
| `tile/model/numeric/` | formats、rounding、exceptions、tcvt-conversion、e8m0-conversion 等 | 数值格式与舍入 |
| `tile/model/state/` | allocation、descriptors、local-registers、shared-registers、types | 架构状态 |
| `tile/model/capacity/` | `local`、`shared` | 容量模型 |
| `tile/model/dispatch/` | 10 页，按族分派 | 某族指令的分派规则 |
| `tile/model/ordering/` | `sorting` | 排序语义 |

> **中文版**：`pto-spec-v0.59.1.0/docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/` 下有全部这些页面的中文版。

#### 16.2.1 `Reader guide` 是非规范的

MIRROR 页面在 `Reader guide` 开头明确写着：

> **Non-normative explanation.** Exact behavior remains owned by the ASL source and generated contract on this page.

这句话的意思是：`Reader guide` 里的解释、设计意图、类比，都是帮助你理解的，不是最终契约。你不能用 `Reader guide` 推翻 `Legality`/`Exceptions`/ASL。

#### 16.2.2 TADD 的关键契约摘要

从 MIRROR 页面可以直接读到：

- TADD 是 `selector-encoded-block-operation`，`Standalone opcode: no`；
- 由 `BSTART.VEC` Mode 0 Function 0（TEPL selector `0x000`）选择；
- Block 组成为 `BSTART.VEC TADD, DataType`、`B.DATR PadValue, Layout`、`B.DIM LB0=ValidCol`、`B.DIM LB1=ValidRow`、`B.DIM LB2=Col`、`B.IOT ...`、`BSTOP`；
- 默认 `PadValue=Null`、`Layout=NORM (RowMajor)`；显式 `00/01/10/11` 对应 `Zero/Max/Min/Null`；
- 缺少 LB0、B.IOT 格式错误、出现 B.IOR/B.IOS、源形状/载体宽度不匹配、源元素未定义、不支持的 DataType、目的容量非法，都会触发 `Fault_TileLegality`；
- 两个源 payload 在第一次目的写入前快照，源/目的别名按先读后写处理；
- Memory effects: none。

这些是“契约摘要”，比 LIB 页面更接近架构层。

### 16.3 ASL 文件的结构

以 TADD ASL（`pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`）为例，文件大致包含：

1. **指令头 JSON**：`PTO-INSTRUCTION: {...}`，描述汇编、block 组成、操作数、编码、默认值、故障等。
2. **审查记录**：`PTO-REVIEW: {...}`，记录审查方法和结果。
3. **NDF 契约块**：`NDF-BEGIN ... NDF-END`，用 MUST/MUST NOT 语句写规范要求。
4. **DOC 函数块**：`DOC-BEGIN: decode`、`DOC-BEGIN: operation` 等，定义 decode/operation 函数。

#### 16.3.1 NDF 契约中的 MUST

TADD 的 NDF 块包含（逐字摘录）：

> TADD MUST select VEC Mode 0 Function 0 and MUST consume exactly two ordered Local Tile sources plus one newly allocated Local Tile destination.

> LB0 MUST provide nonzero ValidCol; omitted LB1 MUST select ValidRow=1; omitted LB2 MUST select Col=ValidCol. Omitted B.DATR MUST select Null padding; explicit PadValue 00, 01, 10, and 11 MUST select Zero, Max, Min, and Null respectively.

> Both sources MUST be completely defined and match the destination shape, selected layout, and one supported arithmetic type.

> Complete legality and allocation preflight MUST precede source snapshots; the valid result and padding MUST publish together after elementwise add.

这些 MUST 语句就是“架构必须满足”的条文。它们比 MIRROR 的 `Reader guide` 更权威，也比 LIB 的 C++ 约束更根本。

#### 16.3.2 DOC 函数块

TADD 的 DOC 块定义了：

- `TADDOperation()`：返回 `TileOperation_TADD`；
- `TADDDataTypeLegal(...)`：调用 `TileVecArithmeticDataTypeSupported`；
- `TADDOperandsLegal(...)`：调用 `TileOperandsLegal_ExecuteTileBinary`；
- `TADDHandler()`：返回 `TileHandler_ExecuteTileBinary`；
- `ExecuteTADD(...)`：调用 `ExecuteTileBinary`。

这些函数告诉你“这条指令在 ASL 里如何被识别、检查、执行”。你不需要会写它们，但要能定位到它们，知道某个断言来自哪个函数/契约块。

### 16.4 一次完整的溯源：TADD 的填充

以“TADD 有效区域外默认是什么”为例：

1. **LIB 页面**：TADD 页面没有展开填充规则。它只说有效区域、类型/布局约束和示例。
2. **MIRROR 页面**：`Defaults and encoded zero` 明确“Omitted B.DATR selects PadValue=Null”；`State effects` 明确“Null padding remains undefined while Zero, Max, and Min padding are defined”。
3. **ASL 文件**：NDF 契约块用 MUST 语句重复了同一规则：“Omitted B.DATR MUST select Null padding; explicit PadValue 00, 01, 10, and 11 MUST select Zero, Max, Min, and Null respectively.”

溯源结论：**有效区域外默认 `Null`（未定义）**。这个结论不能只从 LIB 页面推出，因为 LIB 页面没有覆盖；必须到 MIRROR/ASL。

### 16.5 读规范的方法与深度判断

#### 16.5.1 五步法

1. **先用 LIB 学会行为/用法**：这条指令做什么、怎么调用、有哪些示例。
2. **到 MIRROR 找契约摘要**：编码、操作数角色、默认值、合法性、故障、内存效果。
3. **判断是否需要跳到 `tile/model/`**：如果断言是"通用规则"（形状合法性、元素已定义、原子语义、舍入），去共享模型页找；如果是"这条指令特有"，留在指令页。
4. **找到 owning ASL 单元**：看 `Normative ASL source` 路径。
5. **只读相关段落**：先读 NDF 契约块的 MUST，再按需读 decode/operation 函数。

**每一步都要记录层级与路径**：写清"这个断言来自 [MIRROR] 的哪个小节"或"[SPEC] 的哪条 MUST"。

不要试图一次读完整个 ASL 文件；它是给实现/验证用的，不是教材。

#### 16.5.2 什么时候 MIRROR 够用，什么时候必须读 ASL

| 场景 | 够用 | 理由 |
|---|---|---|
| 查"默认值是什么"（如 `PadValue` 省略时） | MIRROR | `Defaults and encoded zero` 已给出 |
| 查"哪些组合非法、报什么故障" | MIRROR | `Legality` + `Exceptions` 已给出 |
| 查"接受哪些数据类型" | MIRROR | `Legality` 已给出 |
| 查"有没有独立操作码" | MIRROR | `Encoding class` 已给出 |
| 查"内存副作用/顺序" | MIRROR | `Memory effects and ordering` 已给出 |
| 查"这条 MUST 的原文措辞" | **ASL** | MIRROR 是摘要，措辞以 ASL 为准 |
| 查"某条约束由哪个函数检查" | **ASL** | 需要看 DOC 函数块 |
| 查"两个 MIRROR 页面说法不一致" | **ASL** | 只有 ASL 是单一事实源 |
| 查"某约束的完整条件链" | **ASL** | MIRROR 可能只给结论 |
| 做实现/验证工作 | **ASL** | MIRROR 是派生文档 |

**经验法则**：如果你要写的是"程序"或"审查结论"，MIRROR 通常够用；如果你要写的是"实现"或"判定某个争议"，必须读 ASL。

### 16.6 常见错误

> **常见错误 1：把 `Reader guide` 当成规范。**
> `Reader guide` 明确是非规范解释；最终行为由 ASL 拥有。

> **常见错误 2：把 MIRROR 当成源。**
> MIRROR 是从 ASL 生成的派生文档；最高权威是 ASL。

> **常见错误 3：读 ASL 时不看指令头/契约块，直接读函数。**
> 先读 NDF 的 MUST，能快速抓住规范要求；函数是实现细节的展开。

> **常见错误 4：把 DOC 函数当成“架构必须这样实现”。**
> DOC 函数是 ASL 中的定义方式；架构契约以 MUST 语句和整体语义为准。

> **常见错误 5：只查 LIB 就下结论。**
> LIB 可能不覆盖填充、编码、故障等架构细节；必须回到 MIRROR/ASL。

### 练习

#### 概念题

1. MIRROR 页面中哪些小节是规范性的，哪些是非规范性的？
2. 为什么不能从 ASL 入门？
3. NDF 契约块与 DOC 函数块各起什么作用？

#### 代码阅读

打开 TADD 的 MIRROR 页面：

1. 找到 `GENERATED FROM` 和 `Normative ASL source` 的路径。
2. 找到 `Standalone opcode` 的值。
3. 找到 `PadValue` 的默认值和显式编码。
4. 找到 `Exceptions` 中至少三条故障条件。

#### 纸面实验

1. 从 LIB 的 TADD 页面找出 A2/A3 支持的元素类型。
2. 从 MIRROR 的 TADD 页面找出架构接受的数据类型集合。
3. 从 ASL 的 NDF 契约块找出关于 LB0/LB1/LB2 的 MUST 语句。
4. 把这三条信息写成一张“层次—来源—结论”表。

#### 规范溯源

打开 `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`，完成：

1. 摘录一条以 `MUST` 开头的语句；
2. 找到 `TADDDataTypeLegal` 调用的函数名；
3. 找到 `ExecuteTADD` 调用的函数名；
4. 说明 `Reader guide` 与这些 MUST 的关系。

### 本章小结

- MIRROR 是 ASL 的生成镜像；`Reader guide` 非规范，`Normative ASL source` 才是最终权威。
- ASL 文件由指令头 JSON、NDF 契约块、DOC 函数块组成；NDF 的 MUST 语句是架构要求的核心。
- 溯源方法：LIB 学用法 → MIRROR 看契约摘要 → ASL 找 MUST。
- 填充、编码、故障、别名等细节，LIB 可能不覆盖，必须回到 MIRROR/ASL。
- 不要把 Reader guide 当规范，也不要把 DOC 函数当成唯一实现方式。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 生成镜像 | Generated Mirror | 从 ASL 生成的可读派生文档 | 第 16 章 |
| 规范性 ASL 源 | Normative ASL Source | 拥有最终语义的 ASL 文件 | 第 16 章 |
| 读者指南 | Reader Guide | MIRROR 中的非规范性解释 | 第 16 章 |
| NDF 契约块 | NDF Contract Block | ASL 中用 MUST/MUST NOT 写规范要求的块 | 第 16 章 |
| DOC 函数块 | DOC Function Block | ASL 中定义 decode/operation 等函数的块 | 第 16 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| MIRROR 页面结构、Reader guide 非规范 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md` |
| TADD 编码、默认值、合法性、故障、别名、内存效果 | [MIRROR] | 同上 |
| NDF MUST 语句、DOC 函数 | [SPEC] | `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl` |
| LIB 页面的使用说明 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md` |
| 分层模型与降层不变量 | [MANUAL] | `08-virtual-isa-and-ir_zh.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 17 章 字节码、工具链与后端画像（选读）

### 学习目标

读完本章，你应该能够：

1. 说出虚拟 ISA、AS、后端降层三层契约。
2. 说明结构验证器与目标合法性验证器的分工。
3. 说明 PTO IR 与字节码之间的往返契约。
4. 说明后端画像必须记录哪些能力。
5. 说出四个一致性维度与四个一致性等级。
6. 解释"在单后端能跑"为什么不等于"可移植"。
7. 说出形式化内存顺序用到的四个关系名称，以及它们各自对应本书哪一章的直觉。

### 先修知识

- 第 12 章的 Auto/Manual 与可移植规则。
- 第 13 章的 C++/IR 接口对照。
- 第 14 章的代际约束。
- 基本的编译流水线概念（前端、IR、验证、代码生成）。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 90 分钟 |
| 难度 | ★★★（选读） |
| 关键概念 | 三层契约、AS 对象模型、两层验证器、降层不变量、字节码 v1、后端画像、一致性维度与等级、形式化内存顺序 |
| 与前章的关系 | 第 12 章的可移植规则、第 14 章的代际约束，最终都落在本章的"画像 + 验证 + 降层不变量"上 |
| 与后章的关系 | 第 18 章做综合审查；附录 H 用本章的两层验证器组织排查路径 |

**本章是选读**，但 §17.7 解释了三个日常问题（为什么单后端能跑不等于可移植、为什么结构合法但编译失败、为什么字节码往返测试重要），建议至少读这一节。

**本章无代码示例**：本地材料未提供可运行的工具链代码。模板偏离已登记在 `00-导读.md` §0.5.2。

### 17.1 三层契约

MANUAL 第 8 章 §8.2 把 PTO 的契约分成三层：

1. **虚拟 ISA 层**：架构可见语义。
2. **AS 层**：用于验证与变换的结构化强类型表示。
3. **后端降层层**：目标相关合法化与代码生成。

![从虚拟 ISA 到后端：表示、验证与画像](figures/17-toolchain.svg)

*图 17-1：虚拟 ISA、IR/AS、字节码、后端降层与验证器。示意图，非规范。*

后端特化必须保持虚拟 ISA 可观察行为。这句话是整章的底线：后端可以改变实现方式，但不能改变架构语义。

### 17.2 AS 对象模型

MANUAL 第 8 章 §8.3 说，一致性 PTO AS 模型应当定义：

- 模块与符号契约；
- 函数/基本块结构及顺序；
- SSA 值拓扑；
- 操作 schema（名称、操作数、结果、属性、副作用）；
- 显式同步与内存副作用。

这告诉你：AS 不只是“语法树”，它还携带验证所需的结构信息（SSA、schema、同步、副作用）。

### 17.3 验证边界

MANUAL 第 8 章 §8.4 把验证分成两层：

| 验证器 | 负责什么 | 是否目标相关 |
|---|---|---|
| 结构验证器（IR 层） | 操作 schema、元数、类型类别、必需属性 | 必须与目标无关 |
| 目标合法性验证器（后端层） | 选定后端画像下的 dtype/layout/location/shape 组合 | 目标相关；对不支持组合输出确定性诊断 |

这解释了一个常见现象：一段 IR 可能“结构合法”，但在某个后端上“目标不合法”。两者不是同一层检查。

#### 17.3.1 与诊断类别的对应

手册附录 C 把这两层映射到具体诊断类别：

| 验证器 | 诊断类别 | 手册附录 C |
|---|---|---|
| 结构验证器（IR 层，目标无关） | `STRUCT_*`：操作数/结果元数错误、必需属性缺失、类型类别不兼容 | §C.3.2 |
| 目标合法性验证器（后端层，目标相关） | `LEGAL_*`：不支持的 dtype/layout/location/shape 组合、不支持的模式组合、选定画像中不支持的指令变体 | §C.3.3 |
| （解析器） | `PARSE_*`：token 形态错误、文法违规、字面量/属性语法非法 | §C.3.1 |
| （顺序检查） | `ORDER_*`：缺失必需依赖边、非法同步形式、顺序契约违反 | §C.3.4 |
| （序列化） | `BCODE_*`：不支持的字节码版本、section/record 畸形、未知必需字段/操作码 | §C.3.5 |

**手册给的诊断示例格式**（§C.6）：

```text
LEGAL_UNSUPPORTED_TUPLE: tmatmul operand src1 has unsupported tuple
  expected: layout in {fractal_a, fractal_b}, dtype in {fp16, bf16}
  actual: layout=row_major, dtype=int8
  context: backend_profile=A3, op_loc=line 42
```

读报错的顺序：`expected`（合法集合）→ `actual`（越界值）→ `context`（哪个后端画像）。`context` 里的 `backend_profile` 特别重要——**换画像可能就合法了**。

### 17.4 降层不变量

MANUAL 第 8 章 §8.5 要求降层必须保持：

- 有效区域语义；
- 显式顺序依赖（`event`、event synchronization、内存顺序点）；
- 架构定义域内的操作语义。

同时，降层**不得**将实现定义行为静默改写为架构定义行为。也就是说，后端不能把“某个实现的巧合”包装成“架构保证”。

### 17.5 表示层次与字节码

MANUAL 第 9 章 §9.2 把 PTO 表示层次分为：

1. 虚拟 ISA 语义；
2. PTO IR 结构化形态；
3. 字节码序列化交换形态。

层间转换必须保持架构可观察语义。

#### 17.5.1 字节码模块契约（v1）

一致性 v1 模块必须保留：

- 操作/基本块/函数顺序；
- SSA 定义-使用拓扑；
- 操作数/结果类型信息；
- 必需属性与模式元数据；
- 符号与入口身份。

如果无法无损保留，序列化必须确定性失败。这是“宁可不写，也不写错”的 fail-closed 策略。

#### 17.5.2 验证流水

MANUAL 第 9 章 §9.4 建议的流水是：

1. 前端生成 PTO IR；
2. 运行结构验证器；
3. IR 序列化为字节码；
4. 字节码反序列化为 IR；
5. 再次运行结构验证器；
6. 可选运行目标合法性验证器。

CI 应当覆盖前 1–5 步。

#### 17.5.3 诊断、兼容与往返

- 诊断必须包含定位信息、确定性、期望与实际约束差异；
- 最小错误类别包括解析错误、结构验证错误、字节码格式/兼容错误、目标合法性错误；
- 兼容策略必须定义 schema 版本字段、向后兼容窗口、未知字段/未知操作处理规则；
- 默认策略：未知必需字段拒绝；未知可选字段除非兼容模式显式允许，否则拒绝；未知操作以确定性“未支持操作”诊断拒绝；
- 往返 `text -> IR -> bytecode -> IR -> text` 应当保持语义、验证相关结构和必需元数据；不要求文本逐字节一致。

### 17.6 后端画像

MANUAL 第 11 章 §11.2 要求后端画像必须记录：

- 支持的指令族与操作形式；
- 支持的 dtype/layout/location/shape 组合；
- 同步与内存顺序限制；
- 实现定义行为边界；
- 对不支持特性的诊断策略。

画像可以对应具体目标（例如 A2/A3/A5/CPU 仿真器）。

#### 17.6.1 能力门控

工具链必须基于画像能力门控后端特化。当请求行为超出画像支持时：

- 编译/合法化必须确定性失败，或
- 选择显式定义的回退路径。

#### 17.6.2 一致性维度与等级

MANUAL 第 11 章 §11.4 列出四个维度：

1. 语义一致性（指令行为）；
2. 合法性一致性（契约验证）；
3. 顺序一致性（同步与内存可见性）；
4. 诊断一致性（确定性且可执行错误）。

§11.5 建议四个等级：

| 等级 | 名称 | 含义 |
|---|---|---|
| Level 0 | 解析/形态 | 仅结构工具链正确性 |
| Level 1 | 指令族合法性 | 具备文档化指令族合法性与诊断 |
| Level 2 | 指令语义 | 代表性样例验证逐条语义 |
| Level 3 | 跨层稳定性 | AS/字节码/后端转换后语义、顺序、诊断保持稳定 |

后端应当公布最高已验证等级及已知缺口。

#### 17.6.3 测试矩阵与变更管理

一致性套件应当包含：

- 按指令族划分的合法/非法组合测试；
- 同步与内存顺序场景测试；
- 精度/模式交互测试（含混合精度路径）；
- 文本/AS/字节码往返工具链测试；
- 诊断稳定性快照测试。

后端行为变更时：

- 画像文档必须在同一变更集中更新；
- 必须说明一致性影响；
- 对已发布等级的回归必须视为发布阻断，除非有明确豁免和理由。

### 17.7 为什么初学者也要知道这些

这些内容看起来像编译器工程师的事，但它解释了三个日常问题：

1. **为什么“在 A2/A3 上能跑”不等于“在 950 上也能跑”**：画像/后端合法性不同。
2. **为什么 IR 结构合法但编译失败**：结构验证器通过，目标合法性验证器拒绝。
3. **为什么字节码往返测试重要**：序列化/反序列化丢失顺序、SSA、类型或属性，会改变语义。

第 12 章的可移植规则、第 14 章的代际约束，最终都落在“画像 + 验证 + 降层不变量”这套机制上。

### 17.9 形式化内存顺序：候选执行如何被判定

第 6 章讲了内存顺序的**直觉**（依赖有序一致性、同步点之后可见）。规范层用一套形式化关系把这件事写死，位置在：

- [MIRROR] `pto-spec-v0.59.1.0/docs/arch/memory-model/ordering.md`
- [SPEC] `pto-spec-v0.59.1.0/asl/arch/memory-model/ordering.asl`

#### 17.9.1 它解决什么问题

给定一个程序的**候选执行**（candidate execution），规范要回答：这个执行是否被 PTO-RC 允许？判断方式不是"逐条指令模拟"，而是用一组**关系**描述执行图，再检查这些关系是否满足约束。

#### 17.9.2 关键关系名称

| 关系 | 大致含义 | 为什么与本书内容相关 |
|---|---|---|
| `coherence` | 同一内存位置上的读写顺序关系 | 对应第 6 章"同一份 GM 上的读写顺序" |
| `reads-from` | 某个读从哪一次写取值 | 对应第 6 章"消费者读到的是哪一次写入" |
| `synchronizes-with` | 同步操作之间建立的顺序关系 | 对应第 5 章的事件同步与第 11A 章的 barrier |
| `preserved program order` | 程序顺序中被保留的部分 | 对应第 2 章"文本顺序不等于执行顺序，但有一部分必须保留" |

#### 17.9.3 为什么它对工具链重要

17.3 节把验证分成结构验证器与目标合法性验证器。形式化内存顺序是**顺序一致性维度**（17.6.2 的四个维度之一）的判定基础：一致性套件里的"同步与内存顺序场景测试"本质上是在构造候选执行并检查它是否被允许。

> **不要在这里陷入细节**。`ordering.md` 面向实现者与验证者，符号密集。本章的目标是让你知道：第 6 章那条"同步点之后必须可见"的直觉，在规范层有对应的形式化判定；如果你的程序行为与直觉不符，可以回到这一页找判定依据。

### 17.10 常见错误

> **常见错误 1：把结构验证通过当成目标合法。**
> 结构验证器与目标合法性验证器是两层；后者才检查具体后端的 dtype/layout/location/shape。

> **常见错误 2：认为字节码可以随意丢弃顺序/SSA。**
> v1 模块要求保留顺序、SSA 拓扑、类型、属性、符号；无法无损保留时必须确定性失败。

> **常见错误 3：把实现定义行为写进架构契约。**
> 降层不得把实现定义行为静默改写为架构定义行为。

> **常见错误 4：能力门控缺失。**
> 工具链必须基于画像门控；超出支持时必须确定性失败或走显式回退。

> **常见错误 5：后端行为变更不更新画像。**
> 画像文档必须与变更同集更新，并说明一致性影响。

### 练习

#### 概念题

1. 虚拟 ISA、AS、后端降层三层各自负责什么？
2. 结构验证器与目标合法性验证器的区别是什么？
3. 降层必须保持哪三个不变量？

#### 代码阅读

阅读 17.5.2 的验证流水：

1. 哪些步骤属于结构验证？
2. 哪一步是可选的？
3. CI 应覆盖哪几步？

#### 纸面实验

1. 一段 IR 通过了结构验证，但使用了某后端不支持的 layout。它会在哪一层被拒绝？
2. 字节码序列化无法保留 SSA 拓扑时，按 v1 契约应该怎么做？
3. 一个后端从 Level 2 退化到 Level 1，按变更管理应该怎么处理？

#### 约束核对

根据 MANUAL 08/09/11 判断：

1. 后端画像必须记录哪五类内容？
2. 四个一致性维度是什么？
3. Level 3 的含义是什么？
4. 未知必需字段/未知可选字段/未知操作的默认处理策略分别是什么？

#### 规范溯源

打开以下 MANUAL 章节，整理出：

- `08-virtual-isa-and-ir_zh.md`：三层契约、验证边界、降层不变量；
- `09-bytecode-and-toolchain_zh.md`：表示层次、v1 模块契约、验证流水、兼容策略；
- `11-backend-profiles-and-conformance_zh.md`：画像、能力门控、一致性维度/等级、测试矩阵、变更管理。

### 本章小结

- PTO 的契约分三层：虚拟 ISA、AS、后端降层；后端特化不得改变架构可观察行为。
- 结构验证器与目标合法性验证器分工不同；前者目标无关，后者目标相关。
- 字节码 v1 必须保留顺序、SSA、类型、属性、符号；无法无损保留时确定性失败。
- 后端画像记录能力子集、同步/内存限制、实现定义边界和诊断策略；能力门控决定特化/回退。
- 一致性分四个维度、四个等级；画像变更必须同集更新并说明影响。
- “单后端能跑”不等于“可移植”；可移植性最终落在画像与验证上。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 结构化表示 | AS | 用于验证与变换的强类型表示 | 第 17 章 |
| 结构验证器 | Structural Verifier | 目标无关的 schema/类型/属性验证 | 第 17 章 |
| 目标合法性验证器 | Target Legality Verifier | 按后端画像检查 dtype/layout/location/shape | 第 17 章 |
| 字节码模块 | Bytecode Module | IR 的序列化交换形态 | 第 17 章 |
| 能力门控 | Capability Gating | 按画像决定是否允许某特化 | 第 17 章 |
| 一致性等级 | Conformance Level | 后端验证覆盖程度的等级（0–3） | 第 17 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| 三层契约、AS 对象模型、验证边界、降层不变量 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/08-virtual-isa-and-ir_zh.md` |
| 诊断分类体系与示例格式 | [MANUAL] | `appendix-c-diagnostics-taxonomy_zh.md` §C.1–§C.6 |
| 表示层次、v1 模块契约、验证流水、诊断/兼容/往返 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/09-bytecode-and-toolchain_zh.md` |
| 后端画像、能力门控、一致性维度/等级、测试矩阵、变更管理 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/11-backend-profiles-and-conformance_zh.md` |
| 可移植规则与反模式 | [MANUAL] | `07-programming_zh.md` §7.3–§7.5 |
| 形式化内存顺序（coherence / reads-from / synchronizes-with / preserved program order） | [MIRROR] | `pto-spec-v0.59.1.0/docs/arch/memory-model/ordering.md`（中文版同路径前缀） |
| 形式化内存顺序的 ASL 源 | [SPEC] | `pto-spec-v0.59.1.0/asl/arch/memory-model/ordering.asl` |
| 依赖有序一致性的直觉模型 | [MANUAL] | `10-memory-ordering-and-consistency_zh.md` §10.3–§10.4（第 6 章） |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 第 18 章 综合案例工作坊：从片段到设计审查

### 学习目标

读完本章，你应该能够：

1. 用一张知识图谱把全书概念串起来。
2. 对一个“GM → Tile → 计算 → GM”的片段做分层审查。
3. 从数据层、有效区域、类型/布局、同步、代际、规范六个角度提出问题。
4. 区分“这段代码能编译”和“这段代码在架构/代际上正确”。
5. 写出一份可追溯的设计审查清单。

### 先修知识

- 第 2–17 章的核心概念。
- 特别是第 4 章的数据流、第 7A/7B 章的 TADD、第 12 章的 Auto/Manual、第 14 章的代际约束、第 16 章的规范溯源。

### 本章路线图

| 项 | 内容 |
|---|---|
| 预计用时 | 90 分钟 |
| 难度 | ★★★ |
| 关键概念 | 知识图谱、十项设计审查清单、找问题练习、断言溯源 |
| 与前章的关系 | 本章不引入新概念，只把第 2–17 章的知识用于一次完整审查 |
| 与后章的关系 | 附录 C 的综合实验是本章审查方法的扩展训练；附录 G 有本章练习的答案 |

**本章用"知识图谱"替代"概念图与类比"**：因为本章本身就是综合，图比类比更有用。模板偏离已登记在 `00-导读.md` §0.5.2。

### 知识图谱

![PTO ISA 知识图谱](figures/knowledge-graph.svg)

*图 18-1：PTO ISA 概念与学习依赖图。示意图，非规范。*

知识图谱的三个读法：

- **从左到右**：基础/执行 → 数据/顺序 → 指令/接口。
- **从下到上**：材料层（SPEC/MIRROR/LIB/MANUAL/COMMUNITY）为上层概念提供依据。
- **按章节**：第 1–6 章建立左侧与中间；第 7A–15 章展开右侧；第 16–17 章讲底部治理。

### 18.1 审查对象：两个 Tile 相加并写回

本章的审查对象是第 7A 章 §7A.8 的"第一个完整程序（纸面）"。为方便起见，这里复述它的骨架（**完整逐步拆解见 → 第 7A 章 §7A.8.1**）：

```cpp
GT gin(in);            // ① 全局地址 → 全局张量视图
TileT src0, src1;      // ② 本地 Tile（已分配，位置待定）
TLOAD(src0, gin);      // ③ GM → Tile
TLOAD(src1, gin);      // ③ GM → Tile
TileT dst;
TADD(dst, src0, src1); // ④ 逐元素相加
TSTORE(gout, dst);     // ⑤ Tile → GM
```

它**不是**完整可运行程序：没有展示 `gout` 的构造、没有事件、没有 kernel 入口。

**本章与第 7A 章的分工**：

| | 第 7A 章 §7A.8 | 本章 |
|---|---|---|
| 目的 | 第一次把前六章的零件装起来 | 用完整清单审查它 |
| 深度 | 逐步拆解"每一步在做什么、该查什么" | 逐项判断"是否合法、依据在哪" |
| 已知缺口 | 列出三问并前向引用 | 逐项给出结论或标注未覆盖 |

**建议做法**：先不看 §18.2，自己按 §18.3 的十项清单走一遍，再对照。这样能暴露真实缺口。

### 18.2 六层审查

#### 18.2.1 数据层

- `in`/`gout` 是全局地址/全局张量视图；`src0`、`src1`、`dst` 是本地 Tile。
- TLOAD 的源是 GlobalTensor，目的是 Tile；TSTORE 的源是 Tile，目的是 GlobalTensor。
- 不要把 `__gm__` 指针直接当成 Tile；中间需要全局视图/Tile 的构造。

#### 18.2.2 有效区域

- TADD 以 `dst.GetValidRow()`/`dst.GetValidCol()` 为迭代域。
- TADD 要求三个操作数的运行时有效行列一致（A2A3/A5/CPU_SIM）。
- TLOAD/TSTORE 也各有自己的有效区域/形状约束；不能只看 TADD 一个。

#### 18.2.3 类型与布局

- TADD 在 A2/A3 上要求 `float` 等支持类型、行主序、三个操作数类型一致（元素类型）。
- TLOAD 要求 Tile 与 GlobalTensor 的元素大小匹配，并匹配布局对。
- TSTORE 要求源 Tile 位置/布局/类型满足其实现检查。
- 如果 `src0`/`src1`/`dst` 的 C++ Tile 类型不同，TADD 允许不同 C++ 类型，但要求元素类型相同、运行时有效区域一致。

#### 18.2.4 同步

- TLOAD → TADD → TSTORE 之间存在 RAW 依赖。
- Auto 模式下，工具链可以承担同步推导；Manual 模式下，需要显式事件/同步。
- 如果 TSTORE 之后还有别的代理读取 GM，需要按第 6 章的内存顺序要求建立可见性。
- 示例没有写 `set_flag`/`wait_flag`，这不等于“不需要顺序”；它只是省略了 Auto/Manual 的同步细节。

#### 18.2.5 代际

- A2/A3 的 TADD 支持 `float`、行主序；950 支持更多类型，但仍要求行主序。
- TLOAD/TSTORE 的布局对、元素大小、64 位要求按代际不同。
- 如果目标代际不在本地材料覆盖范围内，写“本地材料未覆盖”，不要外推。

#### 18.2.6 规范

- TADD 的 C++ 接口/实现检查来自 LIB；编码、默认填充、故障、别名来自 MIRROR/ASL。
- 例如“有效区域外默认 Null”必须查 MIRROR/ASL，不能从 LIB 页面“没提”推断“默认清零”。
- 如果 LIB 与 MIRROR 的类型集合不同，按“架构接受集合 vs 实现检查”解释，不把 LIB 写成架构契约。

### 18.3 设计审查清单

§18.2 用六层走了一遍案例。把它和"每层要问什么"合并成一张可复用的清单——**对任何 PTO 片段都按这十项提问**：

| # | 层 | 提问 | 依据 |
|---:|---|---|---|
| 1 | 数据层 | 每个对象是全局地址、全局视图、分区，还是本地 Tile？ | 第 4 章 |
| 2 | 数据层 | 搬运的源/目的层是否配对？（`TLOAD`：GlobalTensor→Tile；`TSTORE`：Tile→GlobalTensor） | 第 4 章 |
| 3 | 有效区域 | 每条指令的迭代域是什么？运行时行列是否满足约束？ | 第 3 章 |
| 4 | 有效区域 | 域外元素是填充还是未指定？程序有没有依赖域外值？ | 第 3、7B 章 |
| 5 | 类型 | 元素类型是否一致？目标代际是否支持？ | 第 7A、14 章 |
| 6 | 布局/位置 | Tile 位置、`blayout`/`slayout`、对齐是否满足？布局对是否匹配？ | 第 3、7A、10 章 |
| 7 | 同步 | RAW/WAR/WAW 在哪里？Auto 还是 Manual？有没有显式事件？ | 第 5、12 章 |
| 8 | 同步 | 跨代理可见性是否建立了？`SYNCALL` 只给 barrier，不给可见性 | 第 6、11A 章 |
| 9 | 临时空间 | 归约/转置/量化等是否需要 `tmp`？大小与代际是否满足？ | 第 9、10 章 |
| 10 | 规范与可移植 | 关键断言来自 LIB 还是 MIRROR/ASL？是否落在后端交集画像内？失败应在哪一层报错？ | 第 7B、14、16、17 章 |

**使用建议**：审查时按 1→10 顺序走，不要跳项。跳项的代价通常是"编译过了、跑起来结果不对"，而这类问题的根因往往在第 3、4、7、8 项。

### 18.4 一个“找问题”的练习

假设有人给出如下审查意见（这些是常见错误，不是正确结论）：

1. “TADD 的数学语义是逐元素加法，所以只要三个 Tile 形状一样就一定合法。”
2. “TADD 在 A2/A3 上支持 MIRROR 列出的所有数据类型。”
3. “示例没写事件，所以 TLOAD → TADD 不需要同步。”
4. “TSTORE 写完 GM，其他 Core 立刻就能看到。”
5. “TASSIGN 在 Auto 模式下也会生效。”

请逐条反驳，并指出应该查哪一层材料、哪条路径。

参考思路：

1. 还要检查类型、布局、有效区域、位置角色；形状一样不够。
2. MIRROR 是架构接受集合；LIB 的 A2/A3 实现检查只允许 `int32_t`、`int16_t`、`half`、`float`。
3. 示例可能处于 Auto 模式；依赖是否存在、是否需要显式同步，要看生产者/消费者边界。
4. GM 可见性受内存顺序与同步约束；不是自动全局可见。
5. `__PTO_AUTO__` 下 Tile 的 `TASSIGN` 是空操作。

### 18.5 常见错误

> **常见错误 1：把“片段能拼起来”当成“程序正确”。**
> 需要逐层检查数据、有效区域、类型/布局、同步、代际、规范。

> **常见错误 2：只查 LIB，不查 MIRROR/ASL。**
> 填充、编码、故障、别名等架构细节可能不在 LIB 页面。

> **常见错误 3：把 Auto 当成“自动正确”。**
> Auto 只是把放置/顺序/调度更多交给工具链；语义仍必须满足。

> **常见错误 4：忽略 `tmp` 和代际差异。**
> 归约/转置/量化等指令的临时空间和转换路径按代际不同。

> **常见错误 5：把实现检查当成架构全集。**
> 先查目标代际支持范围，再查架构接受集合；两者层次不同。

### 练习

#### 概念题

1. 用知识图谱解释“Tile → 有效区域 → TADD → 同步 → 内存顺序”的学习依赖。
2. 为什么设计审查要按“数据层—有效区域—类型/布局—同步—代际—规范”的顺序？
3. 如果 LIB 与 MIRROR 对 TADD 的类型集合不同，应该怎样写结论？

#### 代码阅读

阅读 §18.1 的审查对象（完整逐步拆解见第 7A 章 §7A.8）：

1. `gin`/`gout` 与 `src0`/`src1`/`dst` 分别属于哪一层？
2. TLOAD 的源/目的分别是什么？TSTORE 呢？
3. TADD 的迭代域由谁决定？三个操作数的运行时有效区域应满足什么关系？
4. 这段代码缺少哪些同步信息？在 Auto/Manual 下分别意味着什么？

#### 纸面实验

1. 假设 `dst` 的有效区域是 32×32，`src0` 是 32×32，`src1` 是 31×32。TADD 在 A2/A3 上是否合法？为什么？
2. 假设 `src0`/`src1`/`dst` 都是 `float` 行主序，但 `src1` 的布局是列主序。TADD 在 A2/A3 上是否合法？
3. 假设目标代际是 A6，TSHRS 使用 `scalar=-1`。行为是什么？如果目标换成 A2/A3 呢？

#### 规范溯源

选择本案例中的一条断言（例如“TADD 有效区域外默认 Null”），完成：

1. LIB 页面有没有直接说明？
2. MIRROR 页面在哪一小节说明？
3. ASL 的哪条 MUST 语句说明？
4. 写出“断言—层级—路径”的三行记录。

### 本章小结

- 知识图谱把基础/执行、数据/顺序、指令/接口、材料/治理串成一张图。
- 设计审查按数据层、有效区域、类型/布局、同步、代际、规范六层进行。
- 片段能拼起来不等于程序正确；要逐层检查，并记录每条断言的来源。
- LIB 是实现使用说明；MIRROR/ASL 是架构契约；代际约束是具体实现的选择。
- 遇到本地材料未覆盖的问题，明确写“未覆盖”，不要外推。

### 术语增量表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 设计审查 | Design Review | 按数据、区域、类型/布局、同步、代际、规范逐层检查 | 第 18 章 |
| 断言溯源 | Claim Tracing | 为每条实质性断言记录层级与路径 | 第 18 章 |

### 本章来源与版本

| 关键断言 | 层级 | 路径 |
|---|---|---|
| 四层数据对象、TLOAD/TSTORE 示例 | [COMMUNITY] | `cann-920-pto-isa/docs/programming_model/tile_and_tensor_view.md` |
| TADD 语义、有效区域、类型/布局约束 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md` |
| TADD 编码、填充、故障、别名 | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md` |
| TADD MUST 语句 | [SPEC] | `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl` |
| Auto/Manual 职责、可移植规则 | [MANUAL] | `07-programming_zh.md` |
| 内存顺序与可见性 | [MANUAL] | `10-memory-ordering-and-consistency_zh.md` |
| TASSIGN/SYNCALL 自动模式行为 | [LIB] | `TASSIGN_zh.md`、`SYNCALL_zh.md` |

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## PTO ISA 知识图谱

本文件把全书概念组织成一张可查、可讲的图。节点是概念，边是学习依赖；材料层（SPEC/MIRROR/LIB/MANUAL/COMMUNITY）在底部提供依据。

![PTO ISA 知识图谱](figures/knowledge-graph.svg)

*图 KG-1：PTO ISA 知识图谱。示意图，非规范。*

### 1. 图谱（Mermaid）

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

### 2. 节点表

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

### 3. 关键边与学习含义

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

### 4. 三条学习路径

#### 4.1 自学者（推荐顺序）

1. 第 0 章 → 第 1–6 章：建立心智模型。
2. 第 7A 章：学会读一条指令页，并看到第一个完整程序；第 7B 章：完成第一次溯源。
3. 第 8–10 章：按族学代表指令；第 11A 章：核内与核间；第 11B 章（选读）：NPU 间通信。
4. 第 12 章：Auto/Manual 与可移植规则。
5. 第 13–15 章：C++/IR 与代际。
6. 第 16 章：规范溯源。
7. 第 17 章（选读）→ 第 18 章：工具链与综合审查。
8. 附录按需查：F（缩写）、G（练习答案）、H（报错排查）、I（指令选择）。

#### 4.2 授课者

- 核心 9 讲：第 1–7B 章 + 第 12 章。
- 指令族专题：第 8–11A 章按需选讲；第 11B 章作为分布式专题。
- 接口/代际专题：第 13–15 章。
- 规范/工具链专题：第 16–17 章。
- 课程设计：第 18 章 + 附录 C 实验。

#### 4.3 查证者

1. 先在节点表找到概念 → 章节。
2. 打开该章“本章来源与版本”。
3. 按“LIB → MIRROR → ASL”顺序查证。
4. 若材料未覆盖，记录缺口，不用预训练知识补全。

### 5. 章节—图谱对照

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

### 6. 使用说明

- 本图谱是教学组织图，不是规范架构图；节点关系用于学习，不替代材料。
- 图中的“边”表示学习依赖，不表示硬件数据流或架构强制关系。
- 新增概念时，同步更新节点表、章节对照和 SVG 图。

---

## 附录 A 术语表（全书）

本表是全书术语的**唯一事实源**。定义均来自对应章节所引材料；首次出现章节指向教材中的解释位置。新增术语时只改本表，不要另建副本（历史副本 `GLOSSARY.md` 已归档到 `_archive/`）。

### A.0 本书译名与手册官方术语对照

[MANUAL] `appendix-a-glossary_zh.md` 给出的是**官方术语**（只 8 条）。本书为了教学需要引入了一些更细的译名。下表说明两者的对应关系，避免读者回查手册时对不上。

| 本书译名 | 手册附录 A 官方术语 | English | 说明 |
|---|---|---|---|
| Tile | Tile | Tile | 一致 |
| GlobalTensor | GlobalTensor | GlobalTensor | 一致 |
| 有效区域 | 有效区域（valid region） | Valid Region | 一致；手册写作 `[Rv, Cv]` |
| 位置-意图模型 | 位置（Location） | Position-Intent Model / Location | **本书译名更宽**：手册的"位置"指存储类别/意图（`Vec`/`Mat`/`Left`/`Right`/`Acc`）；本书的"位置-意图模型"还包含"该位置接受哪类 Tile"的合法性约束 |
| Tile 块 / Tile block | Block | Block | **本书译名不统一**：正文用"Tile block"，术语表用"Tile 块"。手册的 Block 是"并行工作的基本单元，通常由 `block_idx` 标识"；COMMUNITY 用 "tile block"。建议统一写作 **Block（Tile block）** |
| （无对应） | Sub-block | Sub-block | 手册：Block 内部的细分单元；COMMUNITY：C++ `get_subblockid()` / IR `pto.get_subblock_idx`。本书第 2 章直接用英文 |
| （本章未单列） | 流水线（Pipeline） | Pipeline | 手册：对 load/transform/compute/store 等阶段的重叠调度，并通过同步机制协调阶段间依赖。**本书第 5 章引入了 `PIPE_MTE2`/`PIPE_V` 但未定义"流水线"概念，现补入下表** |
| 事件同步 | event synchronization | Event Synchronization | 一致 |
| 宿主机 / 设备机 / 核心机 | （手册无对应） | Host / Device / Core machine | **本书自造译名**。手册与 COMMUNITY 都直接用 Host/Device/Core；建议正文优先用英文，自造译名仅作辅助 |
| 搬运契约 | （手册无对应） | Movement Contract | **本书自造译名**，指 GM↔Tile 的元素映射、顺序与属性行为 |
| 架构契约 | （手册无对应） | Architectural Contract | 本书自造，对应 MANUAL 01 §1.3 的"架构层定义" |
| 读后写 / 写后读 / 写后写 | （材料无中文标签） | WAR / RAW / WAW | **材料只给英文缩写**；本书按通行定义标注，顺序与英文缩写相反（见第 5 章 §5.2 的说明框） |

**使用建议**：写正式文档时优先用**手册官方术语**或**英文原词**；本书的自造译名只在教材内部使用。

### A.1 第一部分术语（第 0–6 章）

| 中文 | English | 定义 | 首次出现 |
|---|---|---|---|
| PTO | Parallel Tile Operation | Ascend CANN 定义的面向 Tile 编程的虚拟指令集架构 | 第 1 章 |
| 虚拟指令集架构 | Virtual ISA (VISA) | 由架构定义、可在不同实现上保持可观察语义的指令集契约 | 第 0 章 |
| 架构契约 | Architectural Contract | 架构保证的可观察行为、顺序与合法性边界 | 第 1 章 |
| 实现定义 | Implementation-Defined | 由具体后端决定、但不得改变架构可观察语义的行为 | 第 1 章 |
| Tile | Tile | 片上固定大小的数据块对象，带形状、有效区域、位置与布局属性 | 第 0 章 |
| 全局内存 | Global Memory (GM) | 片外可寻址内存，通过全局张量视图访问 | 第 0 章 |
| 有效区域 | Valid Region | 指令语义实际覆盖的行列范围，记作 `Rv × Cv` | 第 0 章 |
| 有效行 / 有效列 | `Rv` / `Cv` | 有效区域的行数 / 列数 | 第 3 章 |
| 物理形状 | Physical Shape | Tile 的实际存储行列数，决定步长与分配 | 第 3 章 |
| 有效形状 | Valid Shape | 本次计算真正覆盖的行列范围 | 第 3 章 |
| 步长 | Stride | 相邻行/列元素在存储中的间隔 | 第 3 章 |
| 填充 | Padding | 有效区域外物理元素的写入语义（Zero/Max/Min/Null） | 第 3 章 |
| 填充值 | PadValue | 有效区域外元素的填充选择 | 第 7B 章 |
| 位置-意图模型 | Position-Intent Model | 用 `Mat/Left/Right/Acc/Bias/Scale` 等角色参与 Tile 合法性约束的模型 | 第 1 章 |
| 自动模式 | Auto Mode | 工具链承担更多放置、顺序与调度推导的编程风格 | 第 0 章 |
| 手动模式 | Manual Mode | 程序员显式控制放置、同步与顺序的编程风格 | 第 0 章 |
| 宿主机 | Host machine | 准备负载、提交执行、管理全局资源的逻辑代理 | 第 2 章 |
| 设备机 | Device machine | 在执行资源间调度 Tile 程序的逻辑代理 | 第 2 章 |
| 核心机 | Core machine | 执行 Tile/标量指令和同步原语的最小逻辑执行代理 | 第 2 章 |
| Tile 块 | Tile block | Device 上处理一部分输入/输出区域的工作单元 | 第 2 章 |
| 单程序多数据 | SPMD | 所有 block 运行同一入口、处理不同数据分片 | 第 2 章 |
| 多程序多数据 | MPMD | 不同执行资源执行不同程序阶段/职责 | 第 2 章 |
| 执行域 | Execution Domain | cube/vector 等逻辑执行范围 | 第 2 章 |
| CV Pipe | Cube-Vector Pipe | Cube（AIC）与 Vector（AIV）之间的核内数据通道 | 第 2 章 |
| 架构状态 | Architectural State | 架构可见的 Tile、标量、全局内存视图、同步/事件状态 | 第 3 章 |
| 类型类别 | Type Class | 架构层对操作数/结果可接受类型的分类 | 第 3 章 |
| 全局地址入口 | Global Address Entry | 只表达全局地址、不携带 shape/stride 的入口 | 第 4 章 |
| 全局张量视图 | Global Tensor View | 按 shape/stride 解释全局内存的对象 | 第 4 章 |
| 张量分区 | Tensor Partition | 从全局视图中切出的局部子区域 | 第 4 章 |
| 本地 Tile | Local Tile | 已进入片上、可直接参与计算的 Tile | 第 4 章 |
| 搬运契约 | Movement Contract | GM↔Tile 的元素映射、顺序与属性行为 | 第 4 章 |
| 写后读 | RAW (Read After Write) | 后面的读依赖前面的写（真依赖） | 第 5 章 |
| 读后写 | WAR (Write After Read) | 后面的写不能覆盖前面未读完的数据（反依赖） | 第 5 章 |
| 写后写 | WAW | 两次写之间的顺序必须确定 | 第 5 章 |
| 顺序点 | Ordering Point | 事件/同步建立的架构可见顺序边界 | 第 5 章 |
| 事件同步 | Event Synchronization | 用事件在生产者和消费者之间建立顺序点 | 第 5 章 |
| 握手 | Handshake | 生产者发出完成信号、消费者等待该信号的同步模式 | 第 5 章 |
| 内存顺序 | Memory Ordering | 多个代理对同一内存对象读写时的可见顺序规则 | 第 6 章 |
| 依赖有序一致性 | Dependency-Ordered Consistency | 依赖和显式同步定义必须满足的可见顺序模型 | 第 6 章 |
| 可见性 | Visibility | 一个代理的写入何时能被另一个代理观察到 | 第 6 章 |
| 未指定行为 | Unspecified Behavior | 架构没有规定、程序不应依赖的行为 | 第 6 章 |
| 实现定义行为 | Implementation-Defined Behavior | 由后端决定但必须记录的行为 | 第 6 章 |
| 内建接口 | Intrinsic | 实现库提供的、可在 C++ 中直接调用的指令接口 | 第 7A 章 |
| 选择器编码 | Selector-Encoded | 指令没有独立操作码，由 bundle 中的 selector/function/mode 选择 | 第 7B 章 |
| 预检 | Preflight | 在产生目的效果之前完成的合法性检查 | 第 7B 章 |
| 别名 | Aliasing | 源和目的指向同一块 Tile/存储的情况 | 第 7B 章 |
| Tile 合法性故障 | Fault_TileLegality | 操作数/编码/形状/类型等不合法时触发的故障 | 第 7B 章 |
| 束控制故障 | Fault_BundleControl | 头部命令位置或次数违规时触发的故障 | 第 7B 章 |
| 块 | Block | 由 `BSTART` 开启、`BSTOP` 结束的指令束；TADD 是一个 block 操作 | 第 7B 章 |
| 块数据属性 | Block Data Attributes (`B.DATR`) | 锁存本块操作要读的数据属性的头部命令，不改变状态 | 第 7B 章 |
| 束内维度寄存器 | Bundle-local Dimension (`LB0`/`LB1`/`LB2`) | 由 `B.DIM` 写入、含义由操作 schema 决定的维度寄存器 | 第 7B 章 |
| 载体 | Carrier | 存放一个或多个逻辑 lane 的物理位宽 | 第 7B 章 |
| 迭代域 | Iteration Domain | 指令逐元素计算所覆盖的索引范围，TADD 取 `dst` 的有效行列 | 第 7A 章 |
| 后备类型 | Backing Type | Tile 描述符里存的 `data_type` | 第 3 章 |
| 操作类型 | Operation Type | 指令用来解释元素的类型；bundle 操作通常来自 `BSTART` 的 `DataType` | 第 3 章 |
| 已定义元素位图 | Defined Elements Bitmap | 每元素一位、跟踪"哪些元素已定义"的状态；`contents_defined` 表示有效区域是否全部已定义 | 第 3 章 |
| 流水线 | Pipeline | 对 load/transform/compute/store 等阶段的重叠调度，并通过同步机制协调阶段间依赖 | 第 5 章 |
| Block（Tile block） | Block | 并行工作的基本单元，通常由 `block_idx` 标识 | 第 2 章 |
| Sub-block | Sub-block | Block 内部的细分单元；C++ `get_subblockid()` / IR `pto.get_subblock_idx` | 第 2 章 |

### 第二批、第三批术语

| 中文 | English | 定义 | 首次出现 |
|---|---|---|---|
| Tile-标量运算 | Tile-Scalar Operation | 一个 Tile 与一个标量逐元素计算 | 第 8 章 |
| Tile-立即数运算 | Tile-Immediate Operation | 一个 Tile 与编码立即数逐元素计算 | 第 8 章 |
| 标量方向反转 | Scalar Direction Reversal | A6 的 TSHRS 中负标量使右移变为左移 | 第 8 章 |
| 轴归约 | Axis Reduction | 沿某一轴把多个元素归约成一个结果 | 第 9 章 |
| 轴广播 | Axis Expansion | 把一个值/一行/一列复制到更大区域 | 第 9 章 |
| 类型转换 | Type Conversion | 带舍入/饱和策略的元素类型转换 | 第 9 章 |
| 转置 | Transpose | 在有效转置域上交换行列索引 | 第 9 章 |
| 临时 Tile | Temporary Tile | 指令执行所需的暂存 Tile | 第 9 章 |
| 矩阵乘 | GEMM | 矩阵乘矩阵并产生累加器/输出 Tile | 第 10 章 |
| 累加器步幅 | Accumulator Stride | 累加器块列写回/读取必须一致的间距 | 第 10 章 |
| 索引访存 | Indexed Access | 按索引从全局表取值的访存方式 | 第 10 章 |
| 微缩放 | Microscaling (MX) | 每 32 个元素共享指数的量化格式族 | 第 10 章 |
| 仿射量化 | Affine Quantization | `round(x/scale)+offset` 的 INT8 量化 | 第 10 章 |
| 值-索引对 | Value-Index Pair | 排序后同时保留值与原始索引的输出形式 | 第 10 章 |
| 资源绑定 | Resource Binding | 把 Tile 绑定到实现定义的片上地址 | 第 7A、11A 章 |
| 参与者集合 | Participant Set | 由 kernel 编译与启动方式决定的、参与 barrier 的核集合 | 第 11A 章 |
| 硬件屏障路径 | Hard Mode | 用 FFTS 硬件旗标实现的 `SYNCALL` 路径 | 第 11A 章 |
| 软件屏障路径 | Soft Mode | 用 GM 共享原子计数器实现的 `SYNCALL` 路径 | 第 11A 章 |
| 核内数据通道 | CV Pipe | Cube（AIC）与 Vector（AIV）之间的核内数据通道 | 第 2、11A 章 |
| 二维滑动 | 2D Sliding | 数据超出单个 UB Tile 容量时，沿行和列分块并遍历外层维度 | 第 11B 章 |
| 暂存 Tile | Staging Tile | 远程传输时预先在 UB 中分配的中间 Tile | 第 11B 章 |
| 根节点 | Root Rank | 集合通信中唯一需要执行指令的参与者 | 第 11B 章 |
| 乒乓 | Ping-Pong | 用两块不重叠 UB Tile 交替做 staging 的形式 | 第 11B 章 |
| 异步会话 | AsyncSession | 异步 DMA 调用共享的引擎无关会话对象 | 第 11B 章 |
| 跨核屏障 | Cross-Core Barrier | 参与者汇合后再继续的同步原语 | 第 11A 章 |
| 远程写/读 | Remote Write/Read | 经 UB staging 在 NPU 间搬运数据 | 第 11B 章 |
| 异步会话 | AsyncSession | 异步 DMA 调用共享的引擎无关会话对象 | 第 11B 章 |
| 集合通信 | Collective Communication | 广播、归约等多参与者通信 | 第 11B 章 |
| 接口面 | Interface Surface | C++ 或 IR 呈现同一套指令语义的方式 | 第 13 章 |
| 目标传递风格 | Destination-Passing Style (DPS) | 结果写入 `outs()`、不产生 SSA 返回值的 IR 风格 | 第 13 章 |
| 方向特化 | Direction Specialization | 把方向烘焙进 IR 操作名的做法 | 第 13 章 |
| 执行域标记 | Execution Domain Marker | IR 中显式标记 cube/vector 的机制 | 第 13 章 |
| 架构接受集合 | Architecture-Accepted Set | MIRROR/ASL 规定的完整类型/形状集合 | 第 14 章 |
| 实现检查 | Implementation Check | LIB 页面按代际列出的实际检查范围 | 第 14 章 |
| 后端画像 | Backend Profile | 描述后端能力子集与一致性等级的契约 | 第 14 章 |
| 代际语义差异 | Generation Semantic Difference | 同一指令在不同代际上语义细节不同 | 第 14 章 |
| 操作地图 | Operation Map | 按 IR 页面组织的一组操作清单 | 第 15 章 |
| Tile 缓冲句柄 | Tile Buffer Handle | `pto.alloc_tile` 返回的 `!pto.tile_buf<...>` 值 | 第 15 章 |
| 动态有效形状 | Dynamic Valid Shape | IR 中用 `v_row=?`/`v_col=?` 表示、运行时提供 | 第 15 章 |
| 无符号整型 | Signless Integer | IR 中 `i8/i16/i32` 等整型类型 | 第 15 章 |
| 结构化表示 | AS | 用于验证与变换的强类型表示 | 第 17 章 |
| 结构验证器 | Structural Verifier | 目标无关的 schema/类型/属性验证 | 第 17 章 |
| 目标合法性验证器 | Target Legality Verifier | 按后端画像检查 dtype/layout/location/shape | 第 17 章 |
| 字节码模块 | Bytecode Module | IR 的序列化交换形态 | 第 17 章 |
| 能力门控 | Capability Gating | 按画像决定是否允许某特化 | 第 17 章 |
| 一致性等级 | Conformance Level | 后端验证覆盖程度的等级（0–3） | 第 17 章 |
| 生成镜像 | Generated Mirror | 从 ASL 生成的可读派生文档 | 第 16 章 |
| 规范性 ASL 源 | Normative ASL Source | 拥有最终语义的 ASL 文件 | 第 16 章 |
| 读者指南 | Reader Guide | MIRROR 中的非规范性解释 | 第 16 章 |
| NDF 契约块 | NDF Contract Block | ASL 中用 MUST/MUST NOT 写规范要求的块 | 第 16 章 |
| DOC 函数块 | DOC Function Block | ASL 中定义 decode/operation 等函数的块 | 第 16 章 |
| 设计审查 | Design Review | 按数据、区域、类型/布局、同步、代际、规范逐层检查 | 第 18 章 |
| 断言溯源 | Claim Tracing | 为每条实质性断言记录层级与路径 | 第 18 章 |

### 维护说明

全书术语已汇总到本表。新增术语时，保持“中文—英文—定义—首次出现章节”的格式，并确保定义能回溯到具体材料。

---

## 附录 B 指令索引（LIB 顶层 141 个中文页）

> 本文件由 `tools/gen_appendix_b.py` 自动生成，请勿手工编辑。
> 重新生成：在 `textbook/` 下运行 `python tools/gen_appendix_b.py`。

### B.1 计数口径

本地材料里有四个容易混淆的数字，本附录统一说明如下：

| 数字 | 含义 | 来源 |
|---:|---|---|
| 141 | `docs/isa/` 顶层 `*_zh.md` 页面总数（不含 `comm/` 子目录） | `pto-isa-v9.2.2/docs/isa/` |
| 139 | 其中指令页数量（= 141 − 2 个参考页） | 同上；参考页为 `README_zh.md`、`conventions_zh.md` |
| 138 | `manifest.yaml` 登记的指令条数 | `pto-isa-v9.2.2/docs/isa/manifest.yaml` |
| 134 | 头文件中的唯一指令 API 数量 | 手册 `appendix-d-instruction-family-matrix_zh.md` §D.3 |

**差异说明**：`139` 与 `138` 的差值为 1，来自以下页面——它们有 `*_zh.md` 文件，但不在 `manifest.yaml` 与手册附录 D 中：

- `TPARTSEL`：`页面存在但不在 manifest.yaml / 手册附录 D 中；按其简介（掩码 Tile 在两个源 Tile 间逐元素选择，接口复用 TSEL）归入逐元素族`

本附录按页面文件集合收录，因此包含它们；引用“指令条数”时请注明口径。

“示例”表示页面含 `## 示例` 小节；“实现检查”表示页面正文出现“实现检查”字样。
**这两个标记不代表硬件支持矩阵**，具体代际约束以页面正文为准。

### B.2 族统计

| 族 | 页面数 |
|---|---:|
| 同步 | 1 |
| 手动 / 资源绑定 | 6 |
| 逐元素（Tile-Tile） | 30 |
| Tile-标量 / Tile-立即数 | 19 |
| 轴归约 / 扩展 | 28 |
| 内存（GM <-> Tile） | 7 |
| 矩阵乘 | 9 |
| 数据搬运 / 布局 | 15 |
| 复杂指令 | 20 |
| 核间通信 | 4 |
| 参考页（README / conventions） | 2 |
| **合计** | **141** |

### B.3 分族索引

#### 同步（1）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| SYNCALL | `SYNCALL_zh.md` | 是 | — |

#### 手动 / 资源绑定（6）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| SETFMATRIX | `SETFMATRIX_zh.md` | 是 | — |
| SET_IMG2COL_PADDING | `SET_IMG2COL_PADDING_zh.md` | 是 | — |
| SET_IMG2COL_RPT | `SET_IMG2COL_RPT_zh.md` | 是 | — |
| SET_QUANT_SCALAR | `SET_QUANT_SCALAR_zh.md` | 是 | — |
| SET_QUANT_VECTOR | `SET_QUANT_VECTOR_zh.md` | 是 | — |
| TASSIGN | `TASSIGN_zh.md` | 是 | 是 |

#### 逐元素（Tile-Tile）（30）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TABS | `TABS_zh.md` | 是 | 是 |
| TADD | `TADD_zh.md` | 是 | 是 |
| TAND | `TAND_zh.md` | 是 | 是 |
| TCMP | `TCMP_zh.md` | 是 | 是 |
| TCVT | `TCVT_zh.md` | 是 | — |
| TDIV | `TDIV_zh.md` | 是 | 是 |
| TEXP | `TEXP_zh.md` | 是 | 是 |
| TFMOD | `TFMOD_zh.md` | 是 | — |
| TLOG | `TLOG_zh.md` | 是 | 是 |
| TMADD | `TMADD_zh.md` | 是 | 是 |
| TMAX | `TMAX_zh.md` | 是 | 是 |
| TMIN | `TMIN_zh.md` | 是 | 是 |
| TMUL | `TMUL_zh.md` | 是 | 是 |
| TMULA | `TMULA_zh.md` | 是 | 是 |
| TNEG | `TNEG_zh.md` | 是 | 是 |
| TNOT | `TNOT_zh.md` | 是 | 是 |
| TOR | `TOR_zh.md` | 是 | 是 |
| TPARTSEL | `TPARTSEL_zh.md` | 是 | 是 |
| TPOW | `TPOW_zh.md` | 是 | 是 |
| TPRELU | `TPRELU_zh.md` | 是 | 是 |
| TRECIP | `TRECIP_zh.md` | 是 | 是 |
| TRELU | `TRELU_zh.md` | 是 | 是 |
| TREM | `TREM_zh.md` | 是 | 是 |
| TRSQRT | `TRSQRT_zh.md` | 是 | 是 |
| TSEL | `TSEL_zh.md` | 是 | 是 |
| TSHL | `TSHL_zh.md` | 是 | 是 |
| TSHR | `TSHR_zh.md` | 是 | 是 |
| TSQRT | `TSQRT_zh.md` | 是 | 是 |
| TSUB | `TSUB_zh.md` | 是 | 是 |
| TXOR | `TXOR_zh.md` | 是 | 是 |

#### Tile-标量 / Tile-立即数（19）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TADDS | `TADDS_zh.md` | 是 | 是 |
| TANDS | `TANDS_zh.md` | 是 | 是 |
| TAXPY | `TAXPY_zh.md` | 是 | — |
| TCMPS | `TCMPS_zh.md` | 是 | 是 |
| TDIVS | `TDIVS_zh.md` | 是 | 是 |
| TEXPANDS | `TEXPANDS_zh.md` | 是 | 是 |
| TFMODS | `TFMODS_zh.md` | 是 | 是 |
| TLRELU | `TLRELU_zh.md` | 是 | 是 |
| TMAXS | `TMAXS_zh.md` | 是 | 是 |
| TMINS | `TMINS_zh.md` | 是 | 是 |
| TMULS | `TMULS_zh.md` | 是 | 是 |
| TORS | `TORS_zh.md` | 是 | 是 |
| TPOWS | `TPOWS_zh.md` | 是 | 是 |
| TREMS | `TREMS_zh.md` | 是 | 是 |
| TSELS | `TSELS_zh.md` | 是 | 是 |
| TSHLS | `TSHLS_zh.md` | 是 | 是 |
| TSHRS | `TSHRS_zh.md` | 是 | 是 |
| TSUBS | `TSUBS_zh.md` | 是 | 是 |
| TXORS | `TXORS_zh.md` | 是 | 是 |

#### 轴归约 / 扩展（28）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TCOLARGMAX | `TCOLARGMAX_zh.md` | 是 | 是 |
| TCOLARGMIN | `TCOLARGMIN_zh.md` | 是 | 是 |
| TCOLEXPAND | `TCOLEXPAND_zh.md` | 是 | 是 |
| TCOLEXPANDADD | `TCOLEXPANDADD_zh.md` | 是 | — |
| TCOLEXPANDDIV | `TCOLEXPANDDIV_zh.md` | 是 | — |
| TCOLEXPANDEXPDIF | `TCOLEXPANDEXPDIF_zh.md` | 是 | — |
| TCOLEXPANDMAX | `TCOLEXPANDMAX_zh.md` | 是 | — |
| TCOLEXPANDMIN | `TCOLEXPANDMIN_zh.md` | 是 | — |
| TCOLEXPANDMUL | `TCOLEXPANDMUL_zh.md` | 是 | — |
| TCOLEXPANDSUB | `TCOLEXPANDSUB_zh.md` | 是 | — |
| TCOLMAX | `TCOLMAX_zh.md` | 是 | 是 |
| TCOLMIN | `TCOLMIN_zh.md` | 是 | 是 |
| TCOLPROD | `TCOLPROD_zh.md` | 是 | 是 |
| TCOLSUM | `TCOLSUM_zh.md` | 是 | 是 |
| TROWARGMAX | `TROWARGMAX_zh.md` | 是 | 是 |
| TROWARGMIN | `TROWARGMIN_zh.md` | 是 | 是 |
| TROWEXPAND | `TROWEXPAND_zh.md` | 是 | 是 |
| TROWEXPANDADD | `TROWEXPANDADD_zh.md` | 是 | — |
| TROWEXPANDDIV | `TROWEXPANDDIV_zh.md` | 是 | — |
| TROWEXPANDEXPDIF | `TROWEXPANDEXPDIF_zh.md` | 是 | — |
| TROWEXPANDMAX | `TROWEXPANDMAX_zh.md` | 是 | — |
| TROWEXPANDMIN | `TROWEXPANDMIN_zh.md` | 是 | — |
| TROWEXPANDMUL | `TROWEXPANDMUL_zh.md` | 是 | — |
| TROWEXPANDSUB | `TROWEXPANDSUB_zh.md` | 是 | — |
| TROWMAX | `TROWMAX_zh.md` | 是 | 是 |
| TROWMIN | `TROWMIN_zh.md` | 是 | 是 |
| TROWPROD | `TROWPROD_zh.md` | 是 | 是 |
| TROWSUM | `TROWSUM_zh.md` | 是 | 是 |

#### 内存（GM <-> Tile）（7）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| MGATHER | `MGATHER_zh.md` | 是 | — |
| MSCATTER | `MSCATTER_zh.md` | 是 | — |
| TLOAD | `TLOAD_zh.md` | 是 | 是 |
| TPREFETCH | `TPREFETCH_zh.md` | 是 | — |
| TPREFETCH_ASYNC | `TPREFETCH_ASYNC_zh.md` | 是 | — |
| TSTORE | `TSTORE_zh.md` | 是 | 是 |
| TSTORE_FP | `TSTORE_FP_zh.md` | 是 | 是 |

#### 矩阵乘（9）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TGEMV | `TGEMV_zh.md` | 是 | 是 |
| TGEMV_ACC | `TGEMV_ACC_zh.md` | 是 | 是 |
| TGEMV_BIAS | `TGEMV_BIAS_zh.md` | 是 | 是 |
| TGEMV_MX | `TGEMV_MX_zh.md` | 是 | — |
| TMATMUL | `TMATMUL_zh.md` | 是 | 是 |
| TMATMUL_ACC | `TMATMUL_ACC_zh.md` | 是 | — |
| TMATMUL_BIAS | `TMATMUL_BIAS_zh.md` | 是 | — |
| TMATMUL_MX | `TMATMUL_MX_zh.md` | 是 | 是 |
| TMATMUL_MX_HIF4 | `TMATMUL_MX_HIF4_zh.md` | — | — |

#### 数据搬运 / 布局（15）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TCONCAT | `TCONCAT_zh.md` | 是 | 是 |
| TDEINTERLEAVE | `TDEINTERLEAVE_zh.md` | 是 | 是 |
| TEXTRACT | `TEXTRACT_zh.md` | 是 | 是 |
| TEXTRACT_FP | `TEXTRACT_FP_zh.md` | 是 | 是 |
| TFILLPAD | `TFILLPAD_zh.md` | 是 | — |
| TFILLPAD_EXPAND | `TFILLPAD_EXPAND_zh.md` | 是 | — |
| TFILLPAD_INPLACE | `TFILLPAD_INPLACE_zh.md` | 是 | — |
| TIMG2COL | `TIMG2COL_zh.md` | 是 | 是 |
| TINSERT | `TINSERT_zh.md` | 是 | 是 |
| TINSERT_FP | `TINSERT_FP_zh.md` | 是 | 是 |
| TINTERLEAVE | `TINTERLEAVE_zh.md` | 是 | 是 |
| TMOV | `TMOV_zh.md` | 是 | 是 |
| TMOV_FP | `TMOV_FP_zh.md` | 是 | 是 |
| TRESHAPE | `TRESHAPE_zh.md` | 是 | — |
| TTRANS | `TTRANS_zh.md` | 是 | 是 |

#### 复杂指令（20）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TCI | `TCI_zh.md` | 是 | 是 |
| TDEQUANT | `TDEQUANT_zh.md` | 是 | — |
| TGATHER | `TGATHER_zh.md` | 是 | 是 |
| TGATHERB | `TGATHERB_zh.md` | 是 | 是 |
| THISTOGRAM | `THISTOGRAM_zh.md` | 是 | — |
| TMRGSORT | `TMRGSORT_zh.md` | 是 | — |
| TPARTADD | `TPARTADD_zh.md` | 是 | 是 |
| TPARTARGMAX | `TPARTARGMAX_zh.md` | 是 | 是 |
| TPARTARGMIN | `TPARTARGMIN_zh.md` | 是 | 是 |
| TPARTMAX | `TPARTMAX_zh.md` | 是 | 是 |
| TPARTMIN | `TPARTMIN_zh.md` | 是 | 是 |
| TPARTMUL | `TPARTMUL_zh.md` | 是 | 是 |
| TPRINT | `TPRINT_zh.md` | 是 | — |
| TQUANT | `TQUANT_zh.md` | 是 | — |
| TQUANT_DN | `TQUANT_DN_zh.md` | 是 | — |
| TQUANT_HIF4 | `TQUANT_HIF4_zh.md` | — | — |
| TRANDOM | `TRANDOM_zh.md` | 是 | 是 |
| TSCATTER | `TSCATTER_zh.md` | 是 | 是 |
| TSORT32 | `TSORT32_zh.md` | 是 | — |
| TTRI | `TTRI_zh.md` | 是 | 是 |

#### 核间通信（4）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TALLOC | `TALLOC_zh.md` | 是 | — |
| TFREE | `TFREE_zh.md` | 是 | — |
| TPOP | `TPOP_zh.md` | 是 | — |
| TPUSH | `TPUSH_zh.md` | 是 | — |

#### 参考页（2）

| 页面 | 说明 |
|---|---|
| `README_zh.md` | LIB 指令参考的目录与族分类（10 类）；附录 B 的族分类以它为准 |
| `conventions_zh.md` | 物理形状 / 有效形状 / 步长 / 对齐 / 事件与同步等通用约定 |

### B.4 IR 页面地图（COMMUNITY 17 个页面）

本表由脚本扫描 `cann-920-pto-isa/docs/ir/` 生成，列出每个 IR 页面的主题与代表操作。
**这是“页面地图”，不是完整指令清单**：每个页面的操作数量、变体和代际约束，以页面正文为准。

| IR 页面 | 主题 | 代表操作 |
|---|---|---|
| `broadcast_ops.md` | 广播运算 | `pto.tcolexpand`、`pto.trowexpand`、`pto.trowexpandsub`、`pto.trowexpandmul`、`pto.trowexpanddiv`、`pto.tcolexpandmax` 等 16 个 |
| `complex_cast_ops.md` | 数据类型转换 | `pto.tcvt`、`pto.tquant`、`pto.tdequant` |
| `complex_init_ops.md` | 初始化 | `pto.tci`、`pto.trandom`、`pto.ttri`、`pto.tfillpad` |
| `complex_layout_ops.md` | 布局变换 | `pto.treshape`、`pto.tconcat`、`pto.tconcatidx`、`pto.textract`、`pto.tinsert`、`pto.tgather` 等 8 个 |
| `complex_sort_ops.md` | 排序 | `pto.tsort32`、`pto.tmrgsort`、`pto.thistogram` |
| `complex_union_ops.md` | Union 计算 | `pto.tpartadd`、`pto.tpartmul`、`pto.tpartmax`、`pto.tpartmin`、`pto.tpartargmax`、`pto.tpartargmin` |
| `cv_pipe_ops.md` | 核内 CV Pipe 通信操作 | `pto.aic_initialize_pipe`、`pto.aiv_initialize_pipe`、`pto.tpush_to_aiv`、`pto.tpush_to_aic`、`pto.tpop_from_aic`、`pto.tpop_from_aiv` 等 16 个 |
| `data_movement_ops.md` | 数据搬运操作 | `pto.tload`、`pto.tprefetch`、`pto.tprefetch_async`、`pto.tstore`、`pto.mgather`、`pto.mscatter` 等 10 个 |
| `elementwise_binary_ops.md` | 逐元素双目运算 | `pto.tadd`、`pto.tand`、`pto.tor`、`pto.tsub`、`pto.tmul`、`pto.tmin` 等 15 个 |
| `elementwise_transcendental_ops.md` | 逐元素算术与超越函数 | `pto.tdiv`、`pto.tlog`、`pto.trecip`、`pto.trsqrt`、`pto.tsqrt`、`pto.texp` 等 8 个 |
| `elementwise_unary_ops.md` | 逐元素单目运算 | `pto.tabs`、`pto.tnot`、`pto.trelu`、`pto.tneg` |
| `matrix_compute_ops.md` | 矩阵计算操作 | `pto.tmatmul`、`pto.tmatmul.acc`、`pto.tmatmul.bias`、`pto.tmatmul.mx`、`pto.tmatmul.mx.acc`、`pto.tmatmul.mx.bias` 等 12 个 |
| `pointer_and_view_ops.md` | 指针与视图操作 | `pto.addptr`、`pto.castptr`、`pto.make_tensor_view`、`pto.get_tensor_view_dim`、`pto.partition_view`、`pto.subview` 等 12 个 |
| `reduction_ops.md` | 归约运算 | `pto.trowsum`、`pto.trowprod`、`pto.trowmax`、`pto.trowmin`、`pto.trowargmax`、`pto.trowargmin` 等 12 个 |
| `resource_binding_ops.md` | 资源绑定操作 | `pto.alloc_tile` |
| `runtime_and_debug_ops.md` | 运行时与调试操作 | `pto.get_block_idx`、`pto.get_subblock_idx`、`pto.get_block_num`、`pto.get_subblock_num`、`pto.tsetval`、`pto.tgetval` 等 9 个 |
| `tile_scalar_immediate_ops.md` | Tile-标量 / Tile-立即数操作 | `pto.tadds`、`pto.taddsc`、`pto.tands`、`pto.tcmps`、`pto.tdivs`、`pto.texpands` 等 20 个 |

### B.5 `comm/` 子目录（13 个中文页）

**重要**：`docs/isa/comm/` 下的页面**不在 §B.1–§B.3 的 141 个顶层页之内**（那三节按约定不含 `comm/` 子目录）。NPU 间通信指令全部位于这里，所以在 §B.2/B.3 的族表里找不到 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`。

| 页面 | 说明 |
|---|---|
| `comm/README_zh.md` | `comm/` 子目录的说明页 |
| `comm/TBROADCAST_zh.md` | 集合通信：把根节点数据广播到并行组所有 rank |
| `comm/TGATHER_zh.md` | 通信侧 gather |
| `comm/TGET_zh.md` | 远程读：把远端 NPU 数据读到本地内存（经 UB staging） |
| `comm/TGET_ASYNC_zh.md` | 异步远程读：立即返回 `AsyncEvent`，用 `AsyncSession` |
| `comm/TNOTIFY_zh.md` | 通知类通信操作 |
| `comm/TPUT_zh.md` | 远程写：把本地数据写入远端 NPU 内存（经 UB staging） |
| `comm/TPUT_ASYNC_zh.md` | 异步远程写 |
| `comm/TPUT_ASYNC_NOTIFY_zh.md` | 异步远程写 + 通知 |
| `comm/TREDUCE_zh.md` | 集合通信：从多个远端 NPU 收集数据并在本地做逐元素归约 |
| `comm/TSCATTER_zh.md` | 通信侧 scatter |
| `comm/TTEST_zh.md` | 测试类通信操作 |
| `comm/TWAIT_zh.md` | 等待类通信操作 |

**命名澄清**：§B.3 的“核间通信”族（`TALLOC`/`TFREE`/`TPOP`/`TPUSH`）是 **CV Pipe 的核内通道操作**（第 11A 章 §11A.1），**不是** NPU 间通信。真正的跨 NPU 通信是本节的 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE` 等（第 11B 章）。

---

## 附录 C 实验手册（可提交的综合实验）

### C.1 本附录的定位

本附录**不是**章节练习的重复。两者分工如下：

| | 章节练习 | 本附录实验 |
|---|---|---|
| 位置 | 每章末尾 | 本附录 |
| 粒度 | 单章知识点 | 跨章综合 |
| 形式 | 自测题，附录 G 有参考答案 | 需要提交的报告，有评分标准 |
| 目的 | 确认"这一章读懂了" | 训练"把多章知识用于一个真实任务" |
| 是否需要材料 | 部分需要 | 全部需要，且必须写来源路径 |

**如果你只做章节练习**：能确认概念掌握，但不会训练"独立完成一次完整审查"。
**如果你只做本附录实验**：能训练综合能力，但可能漏掉单章细节。建议先做章节练习，再做本附录。

本书不依赖编译环境。所有实验都是纸面/代码阅读/规范溯源任务。

### C.2 实验报告模板

每个实验按以下格式提交：

```text
实验编号：
姓名 / 日期：

一、目标
（用一两句话说明这个实验要验证什么）

二、使用材料（路径）
（列出实际打开过的文件；写全相对路径）

三、任务与步骤
（按实验要求的子任务编号，逐条写你的做法）

四、结论
（每条结论后面必须附「层级 + 路径」，例如：
  「TADD 有效区域外默认为未定义」— [MIRROR] pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md §State effects）

五、未覆盖的问题
（材料里找不到依据的问题，明确写"本地材料未覆盖"，并说明需要补充哪一层）

六、遇到的概念障碍
（哪些概念你觉得没讲清、哪些缩写没查到；这部分反馈会用于改进教材）
```

### C.3 评分标准

每个实验满分 100 分，按五个维度评分：

| 维度 | 分值 | 评分要点 |
|---|---:|---|
| **结论正确性** | 40 | 结论是否与材料一致；有无编造；有无把实现约定当架构契约 |
| **溯源完整性** | 25 | 每条实质性结论是否都带层级与路径；路径是否真实存在 |
| **层次区分** | 15 | 是否正确区分架构契约 / 实现约定 / 硬件代际约束；有无混写 |
| **缺口标注** | 10 | 材料未覆盖时是否明确写出，而不是外推或用常识补全 |
| **表述清晰** | 10 | 结构是否清楚；表格/图是否可读；有无冗余 |

**扣分项（直接扣分，不受上面维度上限约束）**：

- 编造材料中不存在的 API、指令名、参数或路径：**每处 −10**
- 用"通常""可能""一般来说"抹平层次差异：**每处 −5**
- 把 LIB 的实现检查写成架构契约：**每处 −5**
- 结论无来源路径：**每条 −3**

**加分项**：

- 主动指出教材或材料中的一处不一致并给出证据：**+10**
- 补充了材料缺口清单（说明需要补哪一层、为什么）：**+5**

### C.4 综合实验

#### 实验 1：材料层级与权威冲突分析

- **目标**：能独立说清五层材料的权威关系，并处理本地材料之间的真实冲突。
- **涉及章节**：第 0 章、第 1 章 §1.4、第 7A 章 §7A.7.1、第 7B 章 §7B.6、第 16 章。
- **材料**：`PTO ISA/README.md`、各层 `SNAPSHOT.json`、`pto-isa-v9.2.2/docs/mkdocs/src/manual/01-overview_zh.md` §1.4/§1.5、`06-instructions_zh.md` §6.1、`appendix-d-instruction-family-matrix_zh.md` §D.5、`pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`。
- **任务**：
  1. 把五层材料按"权威从高到低"和"学习顺序"各排一次，说明两次排序为什么不同。
  2. 找出本地材料中关于"逐条指令语义权威"的两处冲突陈述，逐字引用原文。
  3. 给出你的取舍与三条理由。
  4. 说明这个冲突对"读一条指令页"的具体影响（举一个 TADD 的例子）。
- **产出**：两张排序表 + 冲突引用 + 取舍论证（800–1200 字）。

#### 实验 2：一条指令的完整溯源报告

- **目标**：完成一次 LIB → MIRROR → ASL 的完整追溯，并识别 LIB 的覆盖缺口。
- **涉及章节**：第 7A 章、第 7B 章、第 16 章。
- **材料**：自选一条**非 TADD** 的指令（建议从附录 B 的"逐元素（Tile-Tile）"或"Tile-标量 / Tile-立即数"族中选）。
- **任务**：
  1. 按"简介—数学语义—C++ 接口—约束—示例"读 LIB 页面，列出页面实际章节。
  2. 与手册 `appendix-b-instruction-contract-template_zh.md` 的 10 个必需章节对照，列出 LIB 页面缺哪些。
  3. 到 MIRROR 找编码类、block 组成、接受的数据类型集合、布局、填充、故障、内存效果。
  4. 到 ASL 摘录至少两条 MUST 语句。
  5. 列出至少三处"LIB 未覆盖但 MIRROR/ASL 有规定"的内容。
- **产出**：溯源报告 + "断言—层级—路径"三列表（不少于 15 行）。

#### 实验 3：最小完整程序的六层审查

- **目标**：把第 3/4/5/6/7A/12 章的知识用于一次完整审查。
- **涉及章节**：第 7A 章 §7A.8、第 18 章 §18.3。
- **材料**：第 7A 章 §7A.8 的教学场景；`pto-isa-v9.2.2/docs/isa/{TLOAD,TADD,TSTORE}_zh.md`；`pto-spec-v0.59.1.0/docs/tile/model/shape/valid-region.md`。
- **任务**：
  1. 按第 18 章 §18.3 的十项清单逐项审查该片段，每项写结论与依据。
  2. 明确指出：哪些项现在无法回答（因为章节未到），哪些项材料未覆盖。
  3. 说明该片段在 Auto 与 Manual 下分别缺什么。
  4. 写出一条"如果这段代码结果不对，最可能的原因排序"（不少于 5 条，按可能性排序）。
- **产出**：十项审查表 + 缺口清单 + 排查优先级。

#### 实验 4：代际可移植性审计

- **目标**：判断一段代码能否跨代际移植，并识别"支持范围差异"与"语义差异"。
- **涉及章节**：第 7A 章 §7A.7、第 8 章、第 10 章、第 14 章。
- **材料**：从附录 B 中选 3 条指令（建议覆盖逐元素、归约、矩阵三类）；各自的 LIB 页面与 MIRROR 页面；第 14 章 §14.2 的代号对照表。
- **任务**：
  1. 为每条指令列出"架构接受集合"与"A2/A3、950（以及页面出现的其他代号）的实现检查"。
  2. 找出一处**语义差异**（不是支持范围差异），说明它为什么不能靠"类型交集"解决。
  3. 给出一个"在 A2/A3 与 950 上都能跑"的最小公共子集（dtype/layout/location 组合）。
  4. 说明你选用的代号（如 `A5`/`A6`）在本地材料中是否有型号对应；没有就写"未覆盖"。
- **产出**：三张对照表 + 语义差异说明 + 最小公共子集。

#### 实验 5：诊断与排查演练

- **目标**：把"看到报错"变成"知道去哪一层、查什么"。
- **涉及章节**：第 12 章 §12.6、第 17 章 §17.3、附录 H。
- **材料**：手册 `appendix-c-diagnostics-taxonomy_zh.md`；第 17 章 §17.3 的两层验证器；附录 H。
- **任务**：
  1. 列出手册附录 C 的主诊断类别及其触发条件。
  2. 对下列五个场景，判断它应该在哪一层被拒绝（解析 / 结构验证 / 目标合法性 / 运行时断言），并说明依据：
     - IR 操作缺少必需属性。
     - 用了某后端不支持的 `layout`。
     - `TADD` 三个操作数运行时有效行列不一致。
     - `pto.alloc_tile` 静态 `v_row` 却传了 `valid_row`。
     - 字节码反序列化时丢失 SSA 拓扑。
  3. 为每个场景写一条"最小修复方向"。
  4. 指出哪些场景在本地材料中找不到判定依据。
- **产出**：诊断类别表 + 五场景判定表 + 修复方向。

#### 实验 6：概念依赖图自建

- **目标**：检验你是否真的建立了可迁移的心智模型，而不是记住了章节顺序。
- **涉及章节**：全书。
- **材料**：`KNOWLEDGE_GRAPH.md`、`figures/knowledge-graph.svg`。
- **任务**：
  1. **不看** `KNOWLEDGE_GRAPH.md`，自己画一张概念依赖图（至少 20 个节点、30 条边）。
  2. 标出每个节点的"首次讲解章节"。
  3. 与 `KNOWLEDGE_GRAPH.md` 对比，列出三处差异并说明你的理由。
  4. 找出你的图里"讲解顺序晚于使用顺序"的节点（前置断裂），提出调整建议。
- **产出**：你的依赖图（Mermaid 或手绘拍照）+ 差异说明 + 前置断裂清单。

### C.5 与章节练习的对应关系

原附录 C 的 16 个单章实验已并入对应章节的练习与附录 G 的参考答案，不再单独保留。对应关系如下：

| 原实验 | 现位置 |
|---|---|
| 1 材料层级排序 | 本附录实验 1 |
| 2 读一条 LIB 指令页 | 第 7A 章练习 + 本附录实验 2 |
| 3 物理形状 vs 有效形状 | 第 3 章纸面实验 |
| 4 四层数据对象标注 | 第 4 章代码阅读 |
| 5 冒险识别 | 第 5 章纸面实验 |
| 6 内存可见性时间线 | 第 6 章纸面实验 |
| 7 TADD 约束核对 | 第 7A 章约束核对 |
| 8 TADDS/TSHRS 代际对比 | 第 8 章约束核对 |
| 9 归约/广播轴实验 | 第 9 章纸面实验 |
| 10 TMATMUL 形状/角色检查 | 第 10 章纸面实验 |
| 11 TASSIGN/SYNCALL 边界 | 第 11A 章约束核对 |
| 12 Auto/Manual 对比 | 第 12 章代码阅读 |
| 13 C++/IR 映射 | 第 13 章纸面实验 |
| 14 代际约束审计 | 本附录实验 4 |
| 15 IR 页面阅读 | 第 15 章代码阅读 |
| 16 规范溯源 | 本附录实验 2 |

### C.6 说明

- 所有实验都可在没有编译环境的情况下完成。
- 代码阅读实验中的代码块来自本地材料；**不要自行补全未给出的 API**。
- 若某项结论在本地材料中找不到依据，写"本地材料未覆盖"，并说明需要补充哪一层。
- 规范参考文档有中文版（`pto-spec-v0.59.1.0/docs/site/i18n/zh-CN/docusaurus-plugin-content-docs-reference/current/`），读契约时优先用中文版。

---

## 附录 D 来源映射（全书）

本附录给出章节级来源总览。每章末尾还有更细的“本章来源与版本”表；本表用于快速定位主源。

### 版本基线

| 层级 | 快照 | 路径 |
|---|---|---|
| [SPEC] | pto-spec v0.59.1.0 | `pto-spec-v0.59.1.0/asl/` |
| [MIRROR] | pto-spec v0.59.1.0 | `pto-spec-v0.59.1.0/docs/`（12 个子目录：`arch`、`block`、`scalar`、`tile`、`virtual-isa`、`ndf`、`status`、`governance`、`development`、`releases`、`site`、`mkdocs`；清单见第 0 章 §0.3.1） |
| [LIB] | pto-isa v9.2.2 | `pto-isa-v9.2.2/docs/isa/`、`include/` |
| [MANUAL] | pto-isa v9.2.2 | `pto-isa-v9.2.2/docs/mkdocs/src/manual/` |
| [COMMUNITY] | CANN 9.2.X（920） | `cann-920-pto-isa/` |

### 章节映射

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

### 代码块来源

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

### 重要边界与差异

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

### 版本

SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。

---

## 附录 E 常见误解集

本附录汇总全书反复出现的误解。每条给出“误解—纠正—依据”。依据使用章节号与材料路径，便于回查。

| # | 常见误解 | 纠正 | 依据 |
|---|---|---|---|
| 1 | PTO 是一种硬件 ISA。 | PTO 是虚拟指令集架构（Virtual ISA）；微架构调度、片上布局实现、后端优化不属于架构定义。 | 第 1 章；MANUAL 01 §1.3 |
| 2 | Tile 就是一个大寄存器。 | Tile 带元素类型、物理形状、有效区域、位置-意图角色、布局/对齐等属性，合法性是多维度的。 | 第 1、3 章；MANUAL 03 §3.4 |
| 3 | Auto 模式没有规则。 | Auto 只是把放置/顺序/调度更多交给工具链；生成代码仍必须保持虚拟 ISA 语义。 | 第 1、12 章；MANUAL 01 §1.2、07 §7.2 |
| 4 | C++ 接口就是架构契约。 | C++ 接口是实现库的暴露方式；架构契约在 SPEC/MIRROR。 | 第 1、7 章；MANUAL 01 §1.4 |
| 5 | 代码里相邻就是有序。 | PTO 只保证数据依赖、事件依赖和显式同步定义的顺序。 | 第 2、5 章；MANUAL 02 §2.5 |
| 6 | 所有 block 按固定编号顺序执行。 | 独立 block 可以并行、乱序、映射到不同资源；PTO 承诺可观察语义不被破坏。 | 第 2 章；COMMUNITY machine_model |
| 7 | `block_idx` 与 `subblock_idx` 是一回事。 | `block_idx` 是逻辑 block 编号；`subblock_idx` 是 block 内更细粒度的执行参与者编号。 | 第 2 章；COMMUNITY machine_model |
| 8 | 所有数据交换都要用 CV Pipe。 | 普通 GM 读写、本地 Tile 计算或常规 TLOAD/TSTORE 通常不需要 CV Pipe。 | 第 2、11A 章；COMMUNITY cv_pipe |
| 9 | 物理形状就是有效形状。 | `Rows/Cols` 是物理存储形状；`GetValidRow()/GetValidCol()` 是有效区域；改变有效形状不改变物理步长。 | 第 3 章；LIB conventions_zh |
| 10 | 有效区域外一定是 0 或被保留。 | 默认未指定；TADD 默认 `Null`，显式 `Zero/Max/Min` 才是已定义填充。 | 第 3、7 章；MIRROR TADD |
| 11 | TADD 三个操作数必须使用完全相同的 C++ Tile 类型。 | TADD 允许不同 C++ Tile 类型，只要元素类型相同、运行时有效行列一致。 | 第 3、7 章；LIB TADD_zh |
| 12 | 合法类型在所有代际都一样。 | 类型支持分“架构接受集合”和“实现检查”；A2/A3、950、A6、CPU_SIM 可能不同。 | 第 7、14 章；LIB TADD_zh、TSHRS_zh |
| 13 | TADD 是一条独立机器指令。 | MIRROR 明确 `Standalone opcode: no`；TADD 由 `BSTART.VEC` 选择。 | 第 7、16 章；MIRROR TADD |
| 14 | MIRROR 的 `Reader guide` 是规范。 | `Reader guide` 明确是非规范性解释；最终行为由 ASL 拥有。 | 第 16 章；MIRROR TADD |
| 15 | TADD 会写全局内存。 | MIRROR 明确 TADD 的 memory effects 为 none；它只写目的 Tile。 | 第 7B 章；MIRROR TADD |
| 16 | 示例没写事件，就说明不需要同步。 | 示例可能是 Auto 风格；依赖是否存在、是否需要显式同步，要看生产者/消费者边界。 | 第 5、7、12 章；LIB TADD_zh、MANUAL 05/07 |
| 17 | `SYNCALL` 能保证数据可见性。 | `SYNCALL` 只保证 barrier 到达；业务数据的顺序与可见性要调用方自己保证（含 `dcci`/`dsb`）。 | 第 11A 章；LIB SYNCALL_zh |
| 18 | `TASSIGN` 在任何模式下都生效。 | 自动模式（`__PTO_AUTO__`）下 Tile 的 `TASSIGN` 是空操作。 | 第 11、12 章；LIB TASSIGN_zh |
| 19 | Auto 与 Manual 是两种语言。 | 它们是同一执行模型下的两种使用方式，最终都必须满足数据依赖、资源位置、同步边界清晰。 | 第 2、12 章；COMMUNITY execution_model |
| 20 | `docs/isa/` 的 141 个中文页都是指令页。 | 141 个顶层中文页 = 139 个指令页 + `README_zh.md`/`conventions_zh.md` 两个参考页。 | 附录 B；本地 `docs/isa/` |
| 21 | 在单后端能跑就代表可移植。 | 可移植性要求落在后端交集画像内，并做能力门控/回退；单后端结果不够。 | 第 12、14、17 章；MANUAL 07/11 |
| 22 | 本地材料没写就可以用预训练知识补全。 | 本地材料未覆盖就写“本地材料未覆盖”，并说明需要补充哪一层。 | 第 0 章；本书约定 |

### 使用建议

- 读完一章后，回到本表找对应条目，用自己的话复述“误解—纠正—依据”。
- 做设计审查时，把本表当作检查清单：如果代码/文档出现表中说法，先停下来查材料。
- 发现新的常见误解，补充到本表，并写明依据路径。

---

## 附录 F 缩写与代号速查

本附录解决一个具体问题：**读教材时遇到不认识的大写代号，查这里。**

使用规则：

1. 每条给出"代号 — 含义 — 出处"。**出处为空的条目表示本地材料未给出全称或定义**，只按原代号引用，不要猜测。
2. 代号在材料中的含义可能随上下文变化（例如 `A5`），本附录会标出多种用法。
3. 想查"这条指令是什么"请用附录 B；想查"这个概念是什么"请用附录 A。

### F.1 材料层级与文档标记

| 代号 | 含义 | 出处 |
|---|---|---|
| `[SPEC]` | 最高语义权威：`pto-spec-v0.59.1.0/asl/` | 本书约定；第 0 章 §0.3 |
| `[MIRROR]` | ASL 的生成镜像：`pto-spec-v0.59.1.0/docs/` | 同上 |
| `[LIB]` | 实现库文档与头文件：`pto-isa-v9.2.2/docs/isa/`、`include/` | 同上 |
| `[MANUAL]` | 手册：`pto-isa-v9.2.2/docs/mkdocs/src/manual/` | 同上 |
| `[COMMUNITY]` | 社区文档：`cann-920-pto-isa/` | 同上 |
| `ASL` | 规范的形式化定义语言；一个 `.asl` 文件包含指令头 JSON、NDF 契约块、DOC 函数块 | [SPEC]；第 16 章 §16.3 |
| `NDF` | ASL 中的契约块，用 MUST / MUST NOT 写规范要求 | [SPEC] `TADD.asl`；第 16 章 §16.3.1 |
| `DOC` | ASL 中的函数块，定义 `decode` / `operation` 等函数 | 同上；第 16 章 §16.3.2 |
| `ADR` | Architecture Decision Record，设计决策记录 | [MIRROR] `docs/status/decisions/` |
| `META` | COMMUNITY 快照的元数据目录（含 `doc_version_920.json`） | `cann-920-pto-isa/META/` |
| `SNAPSHOT.json` | 各层快照的版本与 commit 记录 | 各层根目录 |
| `AGENT_PROMPT.md` | 本地材料的写作约定（层级标记、回答契约） | `PTO ISA/AGENT_PROMPT.md` |
| `PTO_INST` | LIB 接口的宏修饰符，标记"这是一个 PTO 指令接口" | [LIB] 各指令页签名 |

### F.2 硬件代际与目标代号

**完整对照表与使用规则见 → 第 14 章 §14.2。** 这里只列代号。

| 代号 | 含义 | 是否有型号对应 |
|---|---|---|
| `A2` | Atlas A2 系列产品（Ascend 910B） | 是（COMMUNITY `doc_version_920.json`） |
| `A3` | Atlas A3 系列产品（Ascend 910C） | 是（同上） |
| `A2A3` | A2/A3 的合写，LIB 中常见 | 部分（材料未明文定义，按 A2/A3 理解） |
| `950` | Ascend 950PR / 950DT | 是（同上） |
| `910` | Atlas 训练系列产品（Ascend 910） | 是（同上） |
| `310p` | Atlas 推理系列产品（Ascend 310P） | 是（同上） |
| `310b` | Atlas 200I/500 A2 推理产品（Ascend 310B） | 是（同上） |
| `A5` | LIB 使用的目标代号；有**两种用法**（实现检查标签 / CPU_SIM 目标架构） | **否**（见第 14 章 §14.2.3） |
| `A6` | LIB 使用的目标代号（`TSHLS`/`TSHL`/`TSHR`/`TSHRS` 的实现检查） | **否** |
| `CPU_SIM` / `CPU sim` / `CPU 模拟器` | CPU 仿真器路径，**不是硬件代际** | 是（是仿真器） |
| `NPU` | 泛指 NPU 目标，未细分代际（7 个页面用作实现检查标题） | 部分 |
| `Costmodel` | LIB 中出现的一个实现检查标签（1 个页面） | **否** |
| `kirin9030` / `kirin9050` | LIB 中出现的目标代号（9 个页面） | **否** |
| `NPU_ARCH 3510` | URMA/RDMA/CCU 要求的架构号 | 部分（材料只给数字） |
| `dav-c310-cube` | A5 上编译纯 cube kernel 用的编译目标名 | **否**（材料只给名字） |

### F.3 片上存储空间与 Tile 位置

| 代号 | 含义 | 出处 |
|---|---|---|
| `GM` | Global Memory，全局内存（片外可寻址） | 第 0 章 §0.8；[MANUAL] 04 |
| `UB` | Unified Buffer；LIB 中也写作"UB（向量流水线）" | [LIB] `TASSIGN_zh.md`；材料中有 "Unified Buffer" 全称 |
| `L1` | Mat Tile 所在的片上存储空间 | [LIB] `TASSIGN_zh.md` |
| `L0A` | Left Tile 所在的片上存储空间 | 同上 |
| `L0B` | Right Tile 所在的片上存储空间 | 同上 |
| `L0C` | Acc Tile（累加器）所在的片上存储空间 | 同上 |
| `Bias` | Bias Tile 所在的存储空间 | 同上 |
| `FBuffer` | Scaling Tile 所在的存储空间 | 同上 |
| `Vec` / `Mat` / `Left` / `Right` / `Acc` / `Bias` / `Scaling` / `Ctrl` | Tile 的位置-意图角色（`TileType` 枚举值） | [LIB] `TASSIGN_zh.md`；第 1 章 §1.2.1 |
| `loc=` | IR 类型中表示位置空间的属性 | [COMMUNITY] IR 页面；第 13 章 §13.4.1 |

**容量与对齐**见 → 第 11A 章 §11A.2.3。

### F.4 执行单元与流水线

| 代号 | 含义 | 出处 |
|---|---|---|
| `Cube` / `AIC` | 矩阵计算执行部件；COMMUNITY 写作"Cube（AIC）" | [COMMUNITY] `cv_pipe.md`；第 1 章 §1.6 |
| `Vector` / `AIV` | 逐元素/归约/搬运执行部件；COMMUNITY 写作"Vector（AIV）" | 同上 |
| `scalar` / `fix` | 控制、地址计算、辅助计算、部分同步 | 第 1 章 §1.6 |
| `memory` | 全局与片上搬运 | 同上 |
| `MTE` / `MTE1` / `MTE2` | 搬运流水线名。LIB 中出现 `MTE (copy_gm_to_ubuf)`、`PIPE_MTE2`、`MTE1 同步` | [LIB] 多页；第 5 章 §5.6 |
| `PIPE_MTE2` | 搬运流水线（GM→UB）的具体名字，出现在 MGATHER 显式握手示例 | [LIB] `MGATHER_zh.md` |
| `PIPE_V` | 向量流水线的具体名字 | 同上 |
| `EVENT_ID0` | 事件编号；具体可用编号由实现定义 | 同上 |
| `PE` | Processing Element，参与块执行的逻辑处理单元 | [MIRROR] `docs/block/operands/B.IOT.md` |
| `PE_MASK` | PE 参与模式；`B.IOT` 的一条记录里所有 Tile 共用一个 PE_MASK，零 mask 是严格 no-op | [MIRROR] `B.IOT.md`；`TADD.md` |
| `FFTS` | `SYNCALL` Hard 模式使用的硬件旗标机制 | [LIB] `SYNCALL_zh.md`（材料未给全称） |
| `SFU` | 特殊功能单元；`TSORT32` 的底层 SFU 指令是 `VBS32`（`vbitsort`） | [LIB] `TSORT32_zh.md` |
| `VBS32` | `vbitsort`，32 元素块排序的底层指令 | 同上 |
| `dcci` / `dsb` | barrier 前后跨核读写 GM 时需要自行执行的指令；`SYNCALL` 不替代它们 | [LIB] `SYNCALL_zh.md`（材料未给全称） |

### F.5 布局与编码

| 代号 | 含义 | 出处 |
|---|---|---|
| `ND` | 一种张量布局（LIB 的 TLOAD/TSTORE 布局对中出现） | [LIB] `TLOAD_zh.md`、`TSTORE_zh.md` |
| `DN` | 另一种张量布局 | 同上 |
| `NZ` | 分形相关的布局 | 同上 |
| `ZN` | 布局对中出现的变体（Mat 路径 ND→NZ、DN→ZN） | [LIB] `TLOAD_zh.md` |
| `NC1HWC0` / `NDC1HWC0` / `NHWC` / `NCHW` / `NCDHW` | `TSTORE_FP` 等页面出现的布局名 | [LIB] `TSTORE_FP_zh.md` |
| `RowMajor` / `ColMajor` | 块布局（`BLayout` 枚举值）；IR 中为 `blayout=row_major`/`col_major` | 第 3 章 §3.5；第 13 章 §13.4.1 |
| `NoneBox` | 存储布局（`SLayout` 枚举值）；IR 中为 `slayout=none_box` | 第 13 章 §13.4.1 |
| `SFractal` | 分形布局属性；TMATMUL 950 约束中出现 `SFractal == RowMajor`/`ColMajor` | [LIB] `TMATMUL_zh.md` |
| `fractal=` | IR 类型中的分形粒度属性（`512`/`1024`） | 第 13 章 §13.4.1 |
| `CUBE_M16` / `CUBE_M32` | TADD 显式 Layout 的两个合法选择 | [MIRROR] `TADD.md` |
| `CUBE_N8` | TADD 的非法布局 | 同上 |
| `NORM` | TADD 省略 `B.DATR` 时的默认 Layout（= RowMajor） | 同上 |
| `pad=` | IR 类型中的填充值属性 | 第 13 章 §13.4.1 |

### F.6 Block 与 bundle 字段

**完整解释见 → 第 7B 章 §7B.4。**

| 代号 | 含义 | 出处 |
|---|---|---|
| `BSTART` | 块起始命令；`BSTART.VEC` 开启一个 VEC 块并选定操作 | [MIRROR] `docs/block/encoding/C.BSTART*.md` |
| `BSTOP` | 块结束命令 | 同上 |
| `B.DATR` | Block Data Attributes：锁存本块操作要读的数据属性，不改变状态 | [MIRROR] `docs/block/attributes/B.DATR.md` |
| `B.DIM` | 写一个 bundle-local 维度寄存器 `LB0`/`LB1`/`LB2` | [MIRROR] `docs/block/attributes/B.DIM.md` |
| `B.IOT` | 把 Local Tile 绑定到当前块的操作；自身不执行 | [MIRROR] `docs/block/operands/B.IOT.md` |
| `B.IOR` / `B.IOS` | 另外两类操作数绑定命令；TADD 不接受（出现即 `Fault_TileLegality`） | [MIRROR] `TADD.md` |
| `B.ASSEMBLE` / `B.SUBVIEW` | 修改范围组的头部命令 | [MIRROR] `docs/block/operands/` |
| `LB0` / `LB1` / `LB2` | bundle-local 维度寄存器；**含义由操作 schema 决定**（TADD 读作 ValidCol/ValidRow/Col） | [MIRROR] `B.DIM.md`、`docs/block/model/schema/dimensions.md` |
| `TSize` | 目的 Tile 的容量编码；TADD 的目的物理 Rows 由 `TSize`、`Col`、`DataType` 推导 | [MIRROR] `TADD.asl` |
| `TEPL` | TADD 所属的编码族；`BSTART.VEC` Mode 0 Function 0（TEPL selector `0x000`） | [MIRROR] `TADD.md`、`TADD.asl` |
| `selector` / `mode` / `function` | 选择器编码的三个字段，共同选定一个块操作 | [MIRROR] `TADD.md` |
| `funct3` | `B.IOT` 中选择源生命周期（reuse / last-use）的字段 | [MIRROR] `B.IOT.md` |
| `T#1` / `T#2` | 相对选择器：`T#1` 是最新 T 代，`T#2` 是次新 | [MIRROR] `B.IOT.md` |
| `SizeCode` | 容量编码；`B.IOT` 处理器先检查 SizeCode 编码 | 同上 |

### F.7 数据格式

#### F.7.1 位域布局（已核实）

来源：[MIRROR] `pto-spec-v0.59.1.0/docs/arch/data-types/formats/*.md`（中文版同路径前缀）。

| 格式 | carrier | lane | lanes/carrier | 符号位 | 指数位 | 尾数位 | 指数偏置 | 备注 |
|---|---:|---:|---:|---|---|---|---:|---|
| `FP64` | 64 | 64 | 1 | 1 @ 63 | 11（62:52） | 52（51:0） | 1023 | |
| `FP32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 23（22:0） | 127 | |
| `TF32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 10（22:13） | 127 | 另有 13 个必须为 0 的低位 |
| `HF32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 11（22:12） | 127 | 另有 12 个必须为 0 的低位 |
| `FP16` | 16 | 16 | 1 | 1 @ 15 | 5（14:10） | 10（9:0） | 15 | |
| `BF16` | 16 | 16 | 1 | 1 @ 15 | 8（14:7） | 7（6:0） | 127 | 与 FP32 同指数宽度 |
| `E4M3` | 8 | 8 | 1 | 1 @ 7 | 4（6:3） | 3（2:0） | 7 | |
| `E5M2` | 8 | 8 | 1 | 1 @ 7 | 5（6:2） | 2（1:0） | 15 | |
| `E2M1X2` | 8 | 4 | 2 | 1 @ 3 | 2（2:1） | 1（0:0） | 1 | 4 位 lane，每 carrier 打包两个 |
| `E1M2X2` | 8 | 4 | 2 | 1 @ 3 | 0 | 3（2:0） | 0 | 无指数位 |
| `E8M0` | 8 | 8 | 1 | 无 | 8（7:0） | 无 | 127 | 缩放格式，不是普通浮点 |
| `HiF8` | 8 | 8 | 1 | — | 0–4 | 1–3 | 无固定偏置 | 点域解码 |

整数类型 `S64`/`S32`/`S16`/`S8`/`U64`/`U32`/`U16`/`U8` 见 [MIRROR] `docs/arch/data-types/integer.md`。

#### F.7.2 术语

| 代号 | 含义 | 出处 |
|---|---|---|
| `carrier` | 存放一个或多个逻辑 lane 的物理位宽 | [MIRROR] 各格式页面 |
| `lane` | 逻辑元素位宽 | 同上 |
| `MX` | Microscaling，每 32 个元素共享一个指数的量化格式族 | 第 10 章 §10.5.1；[MIRROR] `docs/arch/features/mx-formats.md` |
| `MXFP8` / `MXFP4` | MX 格式的两个具体目标格式（`e4m3` / `e2m1`） | 第 10 章 §10.5.1 |
| `INT8` | 8 位整数；`TQUANT` 的仿射量化目标 | 第 10 章 §10.5.2 |

#### F.7.3 三条容易踩的结论

1. **"类型被接受"≠"该类型有定义的元素结果"**。TADD 接受 `TF32`/`HF32`/`E4M3`/`E5M2`，但其浮点逐元素算术 profile 只对 `FP64`/`FP32`/`FP16`/`BF16` 给出元素结果。
2. **`TF32`/`HF32` 不是"32 位容器里的 32 位浮点"**。它们用 32 位 carrier 但只有 10/11 位尾数，低位必须为 0。
3. **`E8M0` 不是数值类型**。8 位全是指数，无符号位与尾数位，用于缩放。

### F.8 同步、顺序与内存

| 代号 | 含义 | 出处 |
|---|---|---|
| `RAW` | Read After Write = **写后读**：后面的读依赖前面的写（真依赖） | 第 5 章 §5.2 |
| `WAR` | Write After Read = **读后写**：后面的写不能覆盖前面未读完的数据（反依赖） | 同上 |
| `WAW` | Write After Write = **写后写**：两次写之间的顺序必须确定 | 同上 |
| `C2V` / `V2C` | CV Pipe 的两个数据流方向（Cube→Vector / Vector→Cube） | [COMMUNITY] `cv_pipe.md` |
| `split` / `nosplit` | CV Pipe 条目的两种语义；两侧必须一致 | 同上 |
| `push` / `pop` / `free` | CV Pipe 条目的三个生命周期动作 | 同上；第 11A 章 §11A.1.3 |
| `PTO-RC` | 形式化内存顺序模型的名称；候选执行是否被"允许"由它判定 | [MIRROR] `docs/arch/memory-model/ordering.md`；第 17 章 §17.9 |
| `coherence` | 同一内存位置上的读写顺序关系 | 同上 |
| `reads-from` | 某个读从哪一次写取值 | 同上 |
| `synchronizes-with` | 同步操作之间建立的顺序关系 | 同上 |
| `preserved program order` | 程序顺序中被保留的部分 | 同上 |

### F.9 通信与引擎

| 代号 | 含义 | 出处 |
|---|---|---|
| `TPUT` / `TGET` | 远程写 / 远程读，经 UB staging | [LIB] `docs/isa/comm/`；第 11B 章 |
| `TGET_ASYNC` | 异步远程读，立即返回 `AsyncEvent` | [LIB] `TGET_ASYNC_zh.md` |
| `AsyncSession` | 异步 DMA 调用共享的引擎无关会话对象；`BuildAsyncSession<engine>()` 构建一次 | 同上 |
| `AsyncEvent` | 异步调用返回的事件句柄；必须显式等待 | 同上 |
| `DMA` | Direct Memory Access，异步传输引擎类别；`DmaEngine` 是其枚举 | [LIB] `TGET_ASYNC_zh.md`（材料未给 `DMA` 全称） |
| `DmaEngine` | 异步 DMA 引擎枚举：`SDMA`（默认）/ `URMA` / `RDMA` | 同上 |
| `SDMA` | 默认 DMA 引擎；**仅支持扁平连续的一维 tensor** | 同上（材料未给全称） |
| `URMA` / `RDMA` | 仅 Ascend 950PR/950DT（NPU_ARCH 3510）；URMA 要求 CANN Toolkit ≥ 9.1.0 | 同上（材料未给全称） |
| `CollEngine` | 集合通信引擎枚举：`AIV`（默认）/ `CCU` | [LIB] `TBROADCAST_zh.md`、`TREDUCE_zh.md` |
| `CCU` | 集合通信引擎之一（950，NPU_ARCH 3510）；需要宿主侧注册/启动 CCU kernel | 同上（材料未给全称） |
| `TBROADCAST` / `TREDUCE` | 广播 / 归约集合通信；**只有根节点执行** | 同上 |
| `ParallelGroup` | 集合通信中指向各 rank 远端缓冲区的张量组 | 同上 |
| `AtomicNone` / `AtomicAdd` | `TPUT`/`TSTORE` 的原子类型取值 | [LIB] `TPUT_zh.md`；规范依据 [MIRROR] `docs/tile/model/memory/atomics.md` |

### F.10 编程模型与接口

| 代号 | 含义 | 出处 |
|---|---|---|
| `SPMD` | Single Program, Multiple Data：所有 block 运行同一入口 | 第 2 章 §2.4.2 |
| `MPMD` | Multiple Program, Multiple Data：不同执行资源执行不同程序阶段 | 第 2 章 §2.4.3 |
| `block_idx` / `subblock_idx` | 逻辑 block 编号 / block 内更细粒度的执行参与者编号 | 第 2 章；[COMMUNITY] `execution_model.md` |
| `get_block_idx()` / `get_subblockid()` / `get_subblockdim()` | C++ 侧取 block/subblock 身份的接口 | [COMMUNITY] `execution_model.md` |
| `pto.get_block_idx` / `pto.get_subblock_idx` / `pto.get_subblock_num` / `pto.get_block_num` | 对应的 IR 操作 | [COMMUNITY] `ir/runtime_and_debug_ops.md` |
| `DPS` | Destination-Passing Style：结果写入 `outs(...)`，不产生 SSA 返回值 | 第 13 章 §13.6 |
| `SSA` | Static Single Assignment：每个值只定义一次 | 第 13 章；第 17 章 §17.2 |
| `MLIR` | IR 的文本装配语法载体 | 第 13 章 |
| `ins(...)` / `outs(...)` | IR 操作的输入 / 输出操作数列表 | 第 2 章 §2.4.1；第 13 章 |
| `!pto.tile_buf<...>` | Tile 的 IR 类型 | 第 13 章 §13.4.1 |
| `!pto.tensor_view<...>` | 全局张量视图的 IR 类型 | 第 4 章 §4.2 |
| `!pto.partition_tensor_view<...>` | 张量分区的 IR 类型 | 同上 |
| `!pto.ptr<T>` | 全局地址入口的 IR 类型 | 同上 |
| `__gm__` | C++ 中标记全局内存指针的修饰符 | 第 4 章 §4.2.1 |
| `Auto` / `Manual` | 两种编程风格 | 第 1 章 §1.2；第 12 章 |
| `__PTO_AUTO__` | 编译宏；定义后 `TASSIGN(tile, addr)` 与 `SYNCALL` 变为空操作 | [LIB] `TASSIGN_zh.md`、`SYNCALL_zh.md` |
| `RecordEvent` | C++ 计算/搬运接口的返回类型 | 第 7A 章 §7A.4 |
| `WaitEvents...` | C++ 接口的可变尾参，用于传入等待事件 | 同上 |
| `kernel_kind` | IR 中标记执行域的函数属性 | 第 2 章 §2.4.1 |
| `pto.section.cube` / `pto.section.vector` | IR 中显式标记执行域的操作 | 同上 |

### F.11 Tile 类型参数与指令参数

| 代号 | 含义 | 出处 |
|---|---|---|
| `TileType` | Tile 位置枚举：`Vec`/`Mat`/`Left`/`Right`/`Acc`/`Bias`/`Scaling`/`Ctrl` | 第 11A 章 §11A.2.3 |
| `BLayout` | 块布局枚举：`RowMajor`/`ColMajor` | 第 3 章 §3.5 |
| `SLayout` | 存储布局枚举：`NoneBox`/`RowMajor`/… | 第 13 章 §13.4.1 |
| `SFractalSize` | 分形粒度模板参数 | 同上 |
| `PadVal` / `PadValue` | 填充值：`Zero`/`Max`/`Min`/`Null` | 第 3 章；第 7B 章 §7B.3 |
| `Rows` / `Cols` | 物理形状 | 第 3 章 §3.5 |
| `ValidRow` / `ValidCol` | 有效形状模板参数；`-1` 表示动态 | 第 3 章 §3.5；第 7A 章 §7A.5.2 |
| `GetValidRow()` / `GetValidCol()` | 运行时取有效行列 | 第 3 章 §3.5 |
| `Rv` / `Cv` | 有效行数 / 有效列数的标准记号 | 第 3 章 §3.6 |
| `CompactMode` | TMATMUL 累加器步幅约束中的条件项（`CompactMode::Null`） | [LIB] `TMATMUL_zh.md` |
| `AccPhase` | TMATMUL 的累加阶段模板参数 | 同上 |
| `Coalesce` | MGATHER 的合并方式：`Row` / `Element` | [LIB] `MGATHER_zh.md` |
| `GatherOOB` | MGATHER 的越界策略：`Clamp` / `Wrap` / `Undefined` | 同上 |
| `RoundMode` | TCVT 的舍入模式（如 `CAST_RINT`） | [LIB] `TCVT_zh.md` |
| `SaturationMode` | TCVT 的饱和模式（`OFF` 等） | 同上 |
| `SyncCoreType` | SYNCALL 的参与者集合：`AIVOnly`/`AICOnly`/`Mix` | [LIB] `SYNCALL_zh.md` |
| `SyncAllMode` | SYNCALL 的实现路径：`Hard`/`Soft` | 同上 |
| `ConvTile` | Tile 的一种（含卷积相关配置） | [LIB] `TASSIGN_zh.md` |

### F.12 工具链、验证与诊断

| 代号 | 含义 | 出处 |
|---|---|---|
| `AS` | 用于验证与变换的强类型结构化表示 | [MANUAL] 08 §8.3；第 17 章 §17.2 |
| `结构验证器` | 目标无关的 schema/类型/属性验证 | [MANUAL] 08 §8.4；第 17 章 §17.3 |
| `目标合法性验证器` | 按后端画像检查 dtype/layout/location/shape | 同上 |
| `后端画像` | 后端对外声明的能力契约 | [MANUAL] 11 §11.2；第 14 章 §14.1.1 |
| `Level 0`–`Level 3` | 一致性等级：解析/形态、指令族合法性、指令语义、跨层稳定性 | [MANUAL] 11 §11.5；第 17 章 §17.6.2 |
| `PARSE_*` | 解析诊断类别（token 形态、文法、字面量/属性语法） | [MANUAL] 附录 C §C.3.1 |
| `STRUCT_*` | 结构诊断类别（元数、必需属性、类型类别） | [MANUAL] 附录 C §C.3.2 |
| `LEGAL_*` | 合法性诊断类别（不支持的 dtype/layout/location/shape、模式组合、指令变体） | [MANUAL] 附录 C §C.3.3 |
| `Fault_TileLegality` | Tile 合法性故障（操作数/编码/形状/类型不合法） | [MIRROR] `TADD.md`；第 7B 章 |
| `Fault_BundleControl` | 束控制故障（头部命令位置或次数违规） | [MIRROR] `B.DATR.md`；第 7B 章 |
| `SA-0351`–`SA-0354` | `TASSIGN` 形式 2 的四个 `static_assert` 断言 ID | [LIB] `TASSIGN_zh.md` |
| `Costmodel` | LIB 中的一个实现检查标签 | [LIB]（1 个页面） |

### F.13 指令族分类的三套说法

| 出处 | 分类数 | 分类 |
|---|---:|---|
| [MANUAL] `06-instructions_zh.md` §6.2 | 8 | 同步与资源绑定；Tile-Tile 逐元素；Tile-标量与 Tile-立即数；轴归约与扩展；内存操作；矩阵乘与 GEMV；数据搬运与布局变换；不规则/复杂操作 |
| [LIB] `docs/isa/README_zh.md`（附录 B 采用） | 10 | 同步；手动/资源绑定；逐元素（Tile-Tile）；Tile-标量/Tile-立即数；轴归约/扩展；内存（GM↔Tile）；矩阵乘；数据搬运/布局；复杂指令；核间通信 |
| [MANUAL] `01-overview_zh.md` §1.5 | 7 | 同步与资源绑定；逐元素与标量/Tile 运算；归约/扩展；内存搬运与索引内存操作；矩阵/向量矩阵运算；布局与数据搬运变换；不规则与复杂操作 |

**注意**：**核间通信（`TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`）只在 LIB 的 10 类中出现**，不在 MANUAL 的 8 族/7 类里。第 11B 章讲的就是这一族。

### F.14 本地材料未给出全称或定义的代号

以下代号在材料中作为**名字**使用，但没有给出英文全称或精确定义。**按原代号引用，不要猜测**：

`FFTS`、`dcci`、`dsb`、`SDMA`、`URMA`、`RDMA`、`CCU`、`SFU`、`MTE`/`MTE1`/`MTE2`、`A5`、`A6`、`kirin9030`、`kirin9050`、`Costmodel`、`NPU_ARCH 3510`、`dav-c310-cube`、`TEPL`、`GPR`、`HiF8`、`E1M2X2`

其中 `A5`/`A6`/`kirin*`/`Costmodel` 的型号对应关系同样缺失，详见 → 第 14 章 §14.2。

### F.16 补充代号与写法约定

以下代号在正文中出现，但不适合归入前面某一类；或属于"写法约定"而非实体代号。

#### F.16.1 工具链与版本

| 代号 | 含义 | 出处 |
|---|---|---|
| `CANN` | 昇腾计算架构；本地 COMMUNITY 快照为 CANN 9.2.X（版本码 920）；URMA 要求 CANN Toolkit `>= 9.1.0` | `cann-920-pto-isa/`；[LIB] `TGET_ASYNC_zh.md` |
| `NPU_ARCH` | 架构号；`NPU_ARCH 3510` 对应 Ascend 950PR/950DT，是 URMA/RDMA/CCU 的前置条件 | [LIB] `TGET_ASYNC_zh.md`、`TBROADCAST_zh.md` |
| `SVG` | 教材配图的文件格式；`figures/` 下全部为 SVG | 本书 |

#### F.16.2 指令名与变体后缀

| 代号 | 含义 | 出处 |
|---|---|---|
| `GEMM` | 矩阵乘矩阵并产生累加器/输出 Tile | 第 10 章；附录 A |
| `GEMV` | 矩阵乘向量 | 同上；指令名 `TGEMV` |
| `GPU` | 通用 GPU ISA；MANUAL 01 §1.2 用它作对比基准 | [MANUAL] `01-overview_zh.md` §1.2 |
| `MGATHER` / `MSCATTER` | 索引访存指令 | [LIB] `MGATHER_zh.md`、`MSCATTER_zh.md` |
| `MGATHER_<OP>` / `MSCATTER_<OP>` | 索引访存的原子/归约变体。`<OP>` 取值：`ADD`、`AND`、`CAS`、`DEC`、`EXCH`、`INC`、`MASK`、`MAX`、`MIN`、`OR`、`XOR`、`POPC`（MSCATTER 侧） | [MIRROR] `docs/tile/memory-and-data-movement/irregular/` |
| `FMATRIX` | 为类 IMG2COL 操作设置的寄存器；对应指令 `SETFMATRIX` | [LIB] `SETFMATRIX_zh.md` |
| `IMG2COL` | 图像到列的变换；对应指令 `TIMG2COL`、`SET_IMG2COL_PADDING`、`SET_IMG2COL_RPT` | [LIB] 对应页面 |
| `TCI` / `TTRI` / `TRANDOM` / `TPRINT` | 初始化（常量/三角）、随机数、调试打印 | [LIB] 对应页面；附录 B |
| `TOR` / `TAND` / `TXOR` / `TNOT` | 逐元素按位或/与/异或/取反 | [LIB] 对应页面；附录 B |
| `TABS` / `TNEG` / `TEXP` / `TLOG` / `TPOW` / `TREM` / `TSQRT` / `TRSQRT` / `TRECIP` | 单目与超越函数 | 同上 |

#### F.16.3 Tile 位置与布局的大写写法

正文中有时用大写形式指代 Tile 位置或布局，它们与 §F.3、§F.5 的枚举值是同一批东西，只是大小写不同：

| 大写写法 | 对应枚举值 | 含义 |
|---|---|---|
| `VEC` / `Vec` | `TileType::Vec` | 向量位置（UB） |
| `MAT` / `Mat` | `TileType::Mat` | 矩阵位置（L1） |
| `LEFT` / `Left` | `TileType::Left` | 左操作数位置（L0A） |
| `RIGHT` / `Right` | `TileType::Right` | 右操作数位置（L0B） |
| `ACC` / `Acc` | `TileType::Acc` | 累加器位置（L0C） |
| `BIAS` / `Bias` | `TileType::Bias` | 偏置位置 |
| `SCALAR` / `scalar` / `fix` | — | 标量/控制执行部件 |
| `CUBE` / `Cube` | — | 矩阵计算执行部件（AIC）；也指 `CUBE_M16`/`CUBE_M32`/`CUBE_N8` 一类布局 |
| `CV` | `CV Pipe` | Cube-Vector 核内通道的简称 |

#### F.16.4 Block 命令的片段写法

正文中常把 `B.DATR` 写成 `DATR`、把 `B.IOT` 写成 `IOT`。它们指同一个命令：

| 片段 | 完整命令 | 含义 |
|---|---|---|
| `DATR` | `B.DATR` | 块数据属性 |
| `DIM` | `B.DIM` | 写束内维度寄存器 |
| `IOT` | `B.IOT` | 绑定 Local Tile 操作数 |
| `IOR` | `B.IOR` | 另一类操作数绑定（TADD 不接受） |
| `IOS` | `B.IOS` | 另一类操作数绑定（TADD 不接受） |
| `ASSEMBLE` | `B.ASSEMBLE` | 修改范围组的头部命令 |
| `SUBVIEW` | `B.SUBVIEW` | 同上 |
| `LB` | `LB0`/`LB1`/`LB2` | 束内维度寄存器的泛称 |

#### F.16.5 数据格式补充

| 代号 | 含义 | 出处 |
|---|---|---|
| `E2M3` / `E3M2` | 8 位数值格式；`TileNumericEncodingValid` 对 `E3M2` 与 `E2M3` 在 `value[7:6]` 非零时返回 FALSE | [MIRROR] `docs/arch/data-types/formats/{e2m3,e3m2}.md`；`docs/arch/features/mx-formats.md` |
| `S4X2` / `U4X2` / `HiF4X2` | 打包类型：每字节两个四位元素 | [MIRROR] `docs/tile/model/legality/dtype-layout.md` |
| `HiF4X2` | 同上，HiF4 的打包形式 | 同上 |

#### F.16.6 指令参数与模式

| 代号 | 含义 | 出处 |
|---|---|---|
| `RINT` | 舍入模式 `RoundMode::CAST_RINT`（最近舍入，中点取偶数） | [LIB] `TCVT_zh.md`；[COMMUNITY] `interface_comparison_zh.md` |
| `MIX` | `SyncCoreType::Mix`（AIC+AIV 参与者集合） | [LIB] `SYNCALL_zh.md` |
| `DYNAMIC` | TMATMUL 累加器步幅约束中的取值之一；出现时不做步幅校验 | [LIB] `TMATMUL_zh.md` |
| `SYNC` | `SYNC.CORE` 标量指令的片段 | [MIRROR] `docs/scalar/sys/SYNC.CORE.md` |
| `SA` | `static_assert` 断言 ID 的前缀（`SA-0351`–`SA-0354`） | [LIB] `TASSIGN_zh.md` |
| `RC` | `PTO-RC` 的片段；形式化内存顺序模型的名称 | [MIRROR] `docs/arch/memory-model/ordering.md` |

#### F.16.7 规范关键字

| 代号 | 含义 | 出处 |
|---|---|---|
| `MUST` / `MUST NOT` | 规范性要求（强制） | [SPEC] NDF 契约块；[MANUAL] 各章 |
| `SHOULD` / `SHOULD NOT` | 建议性要求（非强制，但需理由） | [MANUAL] 附录 C §C.2、§C.5 |
| `TRUE` / `FALSE` | ASL 中的布尔字面量 | [SPEC] 各 `.asl` 文件 |
| `INSTR` | 指令文档模板中的占位符（`<INSTR>` = 指令名） | [MANUAL] `appendix-b-instruction-contract-template_zh.md` |

#### F.16.8 诊断类别前缀

§F.12 列出了五个诊断类别。**正文中有时省略末尾的 `*`**，例如写 `PARSE_` 而不是 `PARSE_*`。两者指同一类：

| 完整形式 | 简写 | 含义 |
|---|---|---|
| `PARSE_*` | `PARSE_` | 解析诊断 |
| `STRUCT_*` | `STRUCT_` | 结构诊断 |
| `LEGAL_*` | `LEGAL_` | 合法性诊断 |
| `ORDER_*` | `ORDER_` | 顺序诊断 |
| `BCODE_*` | `BCODE_` | 字节码诊断 |

#### F.16.9 非缩写（避免误查）

以下 token 会在正文出现，但**不是缩写**，不要来本附录查：

| token | 实际是什么 |
|---|---|
| `GT` | 第 4 章示例中的 C++ 类型别名（`using GT = pto::GlobalTensor<...>`） |
| `CN` | 路径 `zh-CN` 的一部分（中文语言代码） |
| `TileT` / `SrcT` / `DstT` / `TmpT` | 示例中的 C++ 类型别名 |

### F.17 维护说明

新增缩写时：
1. 先在本地材料中确认它的含义与出处；材料未给全称就写"本地材料未给出全称"。
2. 保持"代号—含义—出处"三列格式。
3. 如果同一个代号有多种用法（如 `A5`），必须把每种用法单列一行并注明差异。
4. 本附录与附录 A（术语表）分工：附录 A 收**概念**，本附录收**代号与缩写**。

---

## 附录 G 练习参考答案

### G.0 使用说明

1. **先自己做，再对照**。直接看答案会跳过最有价值的推理过程。
2. **答案给的是"要点 + 依据"，不是完整作文**。如果你的答案比这里更详细，说明你查得更深，是好事。
3. **每条都带依据路径**。如果你认为答案有误，先回到路径核对，再来挑战。
4. **"本地材料未覆盖"是合法答案**。材料没写就写没写，不要用常识补全。
5. **本附录覆盖全书 303 道编号练习题 + 6 道非编号练习题**。

答案标记约定：

- `[架构]` = 架构契约，来自 [SPEC]/[MIRROR]
- `[实现]` = 实现约定，来自 [LIB]
- `[代际]` = 硬件代际约束，来自 [LIB] 实现检查或 [COMMUNITY]
- `[未覆盖]` = 本地材料未覆盖

---

### 第 1 章 PTO 是什么

#### 概念题

**1. 用三句话解释 PTO 的四条设计目标。**

- 目标一与二：PTO 是虚拟 ISA，要在硬件代际演进中提供**稳定架构契约**，并**以 Tile 为中心定义语义、显式定义有效区域行为**。
- 目标三：PTO 明确区分**架构定义**与**实现定义**，避免把后端选择当成架构保证。
- 目标四：PTO 在**内建接口、IR 与后端代码生成之间建立可验证桥接**，让同一条指令在三个层次上语义对应。

依据：[MANUAL] `01-overview_zh.md` §1.1。

**2. 为什么"有效区域优先"对 Tile 编程特别重要？如果一条指令不说明有效区域，会带来什么问题？**

- Tile 是固定大小的数据块，但一次计算往往只覆盖其中一部分。如果不说明覆盖范围，"算出来的值"就没有定义边界。
- 不说明有效区域的后果：读者无法判断哪些元素有语义、哪些是填充；跨后端时填充行为可能不同，程序变成不可移植。
- 补充：PTO 的做法是"语义仅在有效域内定义，域外默认未指定"。

依据：[MANUAL] `03-state-and-types_zh.md` §3.5；[LIB] `conventions_zh.md`。

**3. 架构层定义什么、不定义什么？各举两个例子。**

- **定义**：① 有效区域内可观察的指令结果（例：TADD 在有效区域内逐元素相加）；② 必须满足的顺序与同步语义（例：事件建立的顺序点、内存可见性）。
- **不定义**：① 微架构调度细节（例：后端按什么启发式排流水线）；② 片上布局的具体实现（例：Tile 在 UB 里怎么摆）。

依据：[MANUAL] `01-overview_zh.md` §1.3。

#### 代码阅读

打开 `pto-isa-v9.2.2/docs/isa/TADD_zh.md`：

**1. 哪一部分是 C++ 内建接口？**

`## C++内建接口` 小节，给出 `TADD` 的模板函数签名。`[实现]`

**2. 哪一部分是"实现检查"，也就是硬件代际约束？**

`## 约束` 小节中按代际分组的"实现检查"段（Atlas A2/A3、Ascend 950PR/950DT、CPU_SIM）。`[代际]`

**3. 哪一部分是数学语义？**

`## 数学语义` 小节：`对每个元素 (i, j) 在有效区域内：dst[i,j] = src0[i,j] + src1[i,j]`。`[实现]`（LIB 的表述；架构层对应表述在 [MIRROR]）

#### 纸面实验

**一个 Tile 物理形状 16×16、有效区域 8×8。执行 TADD 后，哪些位置的 `dst` 有定义？哪些没有定义？如果指令没有声明有效区域外的填充行为，应该假设那些位置是什么？**

- 有效区域内（8×8 = 64 个元素）：有定义，等于对应源元素之和。
- 有效区域外（256 − 64 = 192 个元素）：**没有定义**。
- 如果指令没声明填充行为，**必须假设为未指定（unspecified）**，不能假设是 0、不能假设保留原值。

依据：[MANUAL] `03-state-and-types_zh.md` §3.5；[LIB] `conventions_zh.md`（"有效区域外的元素是未指定的，除非指令显式说明（不要假设它们被清零或保留）"）。完整填充语义见 → 第 7B 章 §7B.3。

#### 规范溯源

打开 `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`：

**1. `GENERATED FROM` 指向哪个 ASL 文件？**

`asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`。

**2. `Normative ASL source` 指向哪个路径？**

同一条路径：`asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`。两者一致说明这个镜像页面完整派生自该 ASL 单元。

**3. 页面中的 `Reader guide` 是规范性内容还是非规范性解释？**

**非规范性解释**。页面在 `Reader guide` 开头明确写："**Non-normative explanation.** Exact behavior remains owned by the ASL source and generated contract on this page."

依据：[MIRROR] `TADD.md` `Reader guide`。

---

### 第 2 章 执行模型

#### 概念题

**1. Host、Device、Core 各自负责什么？为什么 Host 不直接执行 Tile 计算？**

- **Host**：准备负载、提交执行、管理全局资源（构造/加载程序、触发编译/缓存、准备 kernel 参数与全局内存对象、提交任务并等待完成）。
- **Device**：在执行资源间调度 Tile 程序，把工作拆成多个 tile block，可以并行、乱序、映射到不同资源。
- **Core**：执行 Tile/标量指令和同步原语，是最小的逻辑执行代理。
- Host 不直接算 Tile，是因为 Tile 计算发生在片上执行资源上；Host 的职责边界是"送什么程序、带什么参数、什么时候提交"。三个代理是**逻辑概念**，不要求每个芯片都长成这三层。

依据：[MANUAL] `02-machine-model_zh.md` §2.2；[COMMUNITY] `programming_model/machine_model.md`。

**2. 为什么独立 block 可以乱序执行，但程序仍然能保持正确？**

因为 PTO 保证的是**可观察语义不被破坏**，而不是固定调度顺序。独立 block 之间没有数据依赖、没有事件依赖、没有显式同步，所以重排不改变任何可观察结果；只有存在依赖的地方才必须有序。

依据：[MANUAL] `02-machine-model_zh.md` §2.4；[COMMUNITY] `programming_model/execution_model.md`。

**3. 文本顺序、数据依赖顺序、同步顺序有什么区别？各举一个例子。**

- **文本顺序**：你写代码的顺序。例：`TADD(a,...); TADD(b,...)` 两行相邻。
- **数据依赖顺序**：值的使用关系、buffer 读写关系形成的顺序。例：`TLOAD(t, gm)` 写 `t`，`TADD(dst, t, s)` 读 `t` → 后者依赖前者。
- **同步顺序**：显式同步建立的更强顺序边界。例：`set_flag(PIPE_MTE2, PIPE_V, EVENT_ID0); wait_flag(...)` 在两条流水线之间建立顺序点。

关键：文本相邻 ≠ 执行有序。

依据：[COMMUNITY] `programming_model/execution_model.md`；第 2 章 §2.5。

#### 代码阅读

**1. 如果 `bid = 3`、`tile_rows = 16`，`base` 是多少？**

`base = 3 * 16 = 48`。

**2. 这段代码假设了 block 之间怎样的数据划分方式？**

假设**连续行分块**：block `i` 负责从第 `i * tile_rows` 行开始的连续 `tile_rows` 行。即每个 block 处理一块连续的、不重叠的行区间。

**3. 如果要进一步在一个 block 内区分 subblock，你会使用哪个接口？**

C++ 侧用 `get_subblockid()` / `get_subblockdim()`；IR 侧对应 `pto.get_subblock_idx` / `pto.get_subblock_num`。

依据：[COMMUNITY] `programming_model/execution_model.md`；`ir/runtime_and_debug_ops.md`。

#### 纸面实验

**4 个 tile block 彼此无数据依赖。Device 是否可以只先执行 block 2 和 block 3，再执行 block 0 和 block 1？为什么？如果 block 1 需要读取 block 0 的结果，这个重排还能发生吗？**

- **可以**。四个 block 之间没有数据依赖、没有事件依赖、没有显式同步，PTO 只承诺可观察语义不被破坏，不承诺调度顺序。
- **如果 block 1 需要读 block 0 的结果，则不能重排到 block 0 之前**。这形成了数据依赖（RAW），必须满足 happens-before 关系。

依据：[MANUAL] `02-machine-model_zh.md` §2.4；[COMMUNITY] `execution_model.md`。

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/02-machine-model_zh.md`：

**1. 三个概念代理的定义** → §2.2（Host machine / Device machine / Core machine）。

**2. 架构可见顺序域的三个层次** → §2.5：程序顺序域、事件/同步域、内存可见性域。

**3. 实现定义边界包含哪些内容** → §2.7：调度启发策略、流水线占用与发射细节、内部缓冲与临时放置、后端支持子集的合法性约束。

**再比较 `cann-920-pto-isa/docs/programming_model/machine_model.md` 对 Host 职责的描述与 MANUAL 的互补关系**：

- MANUAL 给出的是**架构层的抽象三分**（准备/调度/执行）；
- COMMUNITY 给出的是**更具体的职责清单**（构造或加载程序、触发编译/缓存、准备 kernel 参数与全局内存对象、组织 tile 图/任务图、向一个或多个设备实例提交任务并等待完成），并明确"Host 视角不要求文档规定统一的宿主 API；它强调的是职责边界"。
- 两者互补：MANUAL 定边界，COMMUNITY 列动作。

---

### 第 3 章 状态、类型与有效区域

#### 概念题

**1. 架构状态包含哪四类对象？为什么后端临时状态通常不在架构状态里？**

四类：① Tile 值及其元数据；② 标量值与立即数属性；③ 全局内存视图与地址；④ 同步/事件相关的可见顺序状态。

后端临时状态（如 C++ 临时变量、寄存器分配、缓存位置）不在架构状态里，因为它们不影响架构可观察行为；**但如果副作用影响可观察结果，就必须被架构语义约束**。

依据：[MANUAL] `03-state-and-types_zh.md` §3.2。

**2. Tile 合法性的四个维度是什么？各举一个可能导致非法的例子。**

| 维度 | 非法例子 |
|---|---|
| 元素类型（dtype） | TADD 的三个操作数元素类型不同 |
| 形状与有效区域兼容性 | `src1` 的运行时有效列比 `dst` 少一列 |
| 位置-意图角色 | TMATMUL 的 A 不是 `Left` 位置 |
| 布局与对齐约束 | A2/A3 上 TADD 用列主序 Tile |

依据：[MANUAL] `03-state-and-types_zh.md` §3.4；[LIB] `TADD_zh.md`、`TMATMUL_zh.md`。

**3. 为什么"有效区域外未指定"比"有效区域外清零"更常见？**

**本题在本地材料中找不到依据。**

材料只规定"语义定义仅作用于声明的有效域索引；有效域之外的值，在未明确说明时为未指定"，并说明 TADD 默认 `PadValue=Null`（未定义）、显式 `Zero/Max/Min` 才是已定义填充。**材料没有讨论"哪种更常见"，也没有给出统计或设计理由。**

正确处理：写"本地材料未覆盖'更常见'的判断"，并说明需要补充哪一层（设计文档或实现统计）。如果你想回答，可以从"未指定让后端自由优化"这一角度推测，但必须标注为推测而非材料结论。

依据缺口：[MANUAL] `03-state-and-types_zh.md` §3.5；[MIRROR] `TADD.md` `State effects`——两处都只给规则，不给频度。

#### 代码阅读

阅读 `pto-isa-v9.2.2/docs/isa/TADD_zh.md`：

**1. 迭代域用的是哪个 Tile 的有效行列？**

`dst.GetValidRow()` / `dst.GetValidCol()`。

**2. 三个操作数是否必须使用相同的 C++ Tile 类型？**

**不必须**。页面明确允许 `dst`、`src0`、`src1` 使用不同的 C++ Tile 类型，包括不同的静态或动态 `ValidRow`/`ValidCol` 模板参数；前提是三者元素类型相同。

**3. 运行时有效行列数不匹配会发生什么？**

A2A3、A5 和 CPU_SIM 都要求三个操作数的运行时有效行列数完全相同，**不匹配时触发断言失败**。

依据：[LIB] `TADD_zh.md` "有效区域"段。

#### 纸面实验

**1. 一个 RowMajor Tile 物理形状 `[64, 4]`、有效形状 `[64, 1]`、元素类型 64 位。第 3 行的结果元素偏移是多少？**

**索引约定：从 0 开始**（本章 §3.5.1 的例子用偏移 `0, 4, 8, ...` 说明第 0、1、2 行）。

- RowMajor 的步长是 `(Cols, 1) = (4, 1)`；
- `offset(i, j) = i * RowStride + j * ColStride = i * 4 + j * 1`；
- 第 3 行（`i = 3`）、第 0 列（`j = 0`）：`offset = 3 * 4 + 0 = 12`。

**易错点**：如果误把"有效列数 1"当成物理步长，会得到 `3 * 1 = 3`，导致结果写到相邻位置。

依据：[LIB] `conventions_zh.md`。

**2. 一个 8×64 的 FP32 Tile，有效区域 7×60，填充 `Zero`。执行 TADD 后，有多少个元素被定义为 0？如果填充是 `Null`，有多少个元素有定义？**

- 物理元素总数：`8 × 64 = 512`；
- 有效元素数：`7 × 60 = 420`；
- 有效区域外：`512 − 420 = 92` 个元素；
- 填充 `Zero`：**92 个元素被定义为 0**；
- 填充 `Null`：**只有 420 个有效元素有定义**，域外 92 个元素未定义。

依据：[MIRROR] `TADD.md` `State effects`；worked example（8×64 / 7×60 / FP32 / Zero）。

**3. 在上题中，如果 `src0` 的有效区域是 7×60，`src1` 的有效区域是 7×59，TADD 在 A2/A3 上是否合法？为什么？**

**不合法**。A2A3（以及 A5、CPU_SIM）要求三个操作数的运行时有效行列数完全相同；`src1` 的有效列是 59 而 `dst`/`src0` 是 60，触发断言失败。

依据：[LIB] `TADD_zh.md` "有效区域"段。

#### 规范溯源

打开 `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`：

**1. `ValidRow` / `ValidCol` 在 worked example 中如何取值？**

`ValidRow = 7`、`ValidCol = 60`（物理形状 8×64，FP32）。

**2. `PadValue` 的 `Zero`、`Max`、`Min`、`Null` 分别意味着什么？**

- `Zero`：域外元素被定义为 0；
- `Max`：域外元素被定义为该类型最大值；
- `Min`：域外元素被定义为该类型最小值；
- `Null`：**域外元素保持未定义**（这是省略 `B.DATR` 时的默认值）。

**3. 这段 worked example 是规范性内容还是非规范性解释？**

**非规范性解释**。它在 `Reader guide` 之内，而 `Reader guide` 明确声明非规范。真正的规范在 `State effects` / `Legality` 小节与 ASL。

依据：[MIRROR] `TADD.md`。

---

### 第 4 章 Tile 与 GlobalTensor

#### 概念题

**1. 四层数据对象分别是什么？为什么不能只用 `__gm__` 指针？**

四层：① 全局地址入口（`__gm__` 指针 / `!pto.ptr<T>`）；② 全局张量视图（`GlobalTensor` / `!pto.tensor_view`）；③ 张量局部分区（带偏移的 `GlobalTensor` / `!pto.partition_tensor_view`）；④ 本地 Tile（`Tile<...>` / `!pto.tile_buf`）。

不能只用指针，因为 `__gm__` 指针**只表达全局地址，不携带 shape、stride、切片或 tile 布局**；必须构造 `GlobalTensor`/`tensor_view` 才能表达"这是一块怎样的张量"。

依据：[COMMUNITY] `programming_model/tile_and_tensor_view.md`；第 4 章 §4.2.1。

**2. view 模型和 tile 模型各自关注什么？**

- **view 模型**：关注"全局数据如何被理解和切分"（shape、stride、逻辑分区）。
- **tile 模型**：关注"片上数据如何被放置和使用"（地址空间、元素类型、物理尺寸、有效尺寸、布局/pad/fractal）。

依据：[COMMUNITY] `tile_and_tensor_view.md`；第 4 章 §4.1。

**3. 为什么 TLOAD/TSTORE 的数学语义要写出基础偏移 `r_0`、`c_0`？**

因为搬运不是"整块 memcpy"，而是有明确元素映射：`dst[i,j] = src[r_0+i, c_0+j]`。写出基础偏移才能说明"这次搬的是全局张量的哪一块"，也才能判断多次搬运是否重叠、是否越界。

依据：[LIB] `TLOAD_zh.md`、`TSTORE_zh.md`；第 4 章 §4.6.1。

#### 代码阅读

**1. `GT` 和 `TileT` 分别是什么类型？**

- `GT` = `pto::GlobalTensor<float, pto::Shape<1,1,1,32,32>, pto::Stride<1,1,1,32,1>>`：元素类型 float、逻辑形状最后两维 32×32、行步长 32 列步长 1 的全局张量视图。
- `TileT` = `pto::Tile<pto::TileType::Vec, float, 32, 32>`：Vec 位置、float、32×32 的本地 Tile。

**2. `TLOAD(t, gin)` 的源和目标分别属于哪一层？**

源 `gin` 属于第 ② 层（全局张量视图）；目标 `t` 属于第 ④ 层（本地 Tile）。

**3. 示例中 `gout` 的声明被省略了；它应该是什么类型的对象？**

应该是一个 `GlobalTensor`（全局张量视图，第 ② 层），元素类型与 `TileT` 的元素大小兼容；示例片段省略了它的构造。**不要凭空补全具体模板参数**——原片段没给。

**4. 如果 `t` 的有效区域小于 32×32，TLOAD 会搬多少元素？以哪条材料为准？**

参与搬运的元素范围由 Tile 的有效区域和指令约束决定，**不是无条件整块复制**。具体搬多少要看 `TLOAD_zh.md` 的数学语义与约束段（有效区域如何参与搬运），以及目标代际的实现检查。

依据：[LIB] `TLOAD_zh.md`；第 4 章 §4.6.1、§4.7.1。

#### 纸面实验

**1. TLOAD 源视图基础偏移 `r_0=4, c_0=8`，Tile 有效区域 2×3。写出 `dst(1,2)` 对应的源坐标。**

`dst[i, j] = src[r_0 + i, c_0 + j]`，代入 `i=1, j=2`：`src[4+1, 8+2] = src[5, 10]`。

**2. TSTORE 源 Tile 有效区域 3×4，目标视图基础偏移 `r_0=0, c_0=2`。写出 `src(2,3)` 写到的目标坐标。**

`dst[r_0 + i, c_0 + j] = src[i, j]`，代入 `i=2, j=3`：`dst[0+2, 2+3] = dst[2, 5]`。

**3. 源 Tile 有效区域 3×4，但目标视图可用区域只有 2×4，这次 TSTORE 是否可能合法？应该先查哪一层材料？**

**可能不合法**。要先查：
1. [LIB] `TSTORE_zh.md` 的约束段（目标 shape、有效区域、布局对要求）——这是"实现约定/代际约束"层；
2. [MANUAL] `04-tiles-and-globaltensor_zh.md` §4.5 的"形状与域兼容性"——这是架构层要求（源域与目标域必须满足指令定义的兼容约束；域外行为必须显式定义或声明未指定）。

不能只凭"看起来会越界"下结论。

依据：[LIB] `TSTORE_zh.md`；[MANUAL] `04-...` §4.5。

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/04-tiles-and-globaltensor_zh.md`：

**1. GM↔Tile 搬运契约的三条要求**（§4.4）：
① 定义有效域内的元素映射语义；② 在事件/event synchronization 与内存模型约束下的顺序保证；③ 量化/缩放与模式属性的已记录行为。

**2. 形状与域兼容性的三条规则**（§4.5）：
① 源域与目标域必须满足指令定义的兼容约束；② 域外行为必须要么显式定义（如 pad/fill），要么声明为未指定；③ 后端合法性检查必须对不支持的 shape/layout 组合给出确定性拒绝。

**3. 布局变换类操作必须定义的四项内容**（§4.6）：
索引空间映射；有效域映射；部分覆盖域行为；存在硬件差异时的实现定义约束。

**再比较 TLOAD 的数学语义与 C++ 接口**：`TLOAD_zh.md` 的数学语义（`dst[i,j] = src[r_0+i, c_0+j]`）是**元素级映射**；C++ 接口（`TLOAD(dst, src, events...)`）是**调用形态**。前者回答"搬哪些元素、搬到哪"，后者回答"怎么传参、怎么参与事件"。两者不是同一层表述。

---

### 第 5 章 同步与事件

#### 概念题

**1. RAW、WAR、WAW 各是什么？各举一个 Tile 场景。**

| 冒险 | 中文标签 | 含义 | Tile 场景 |
|---|---|---|---|
| `RAW` | 写后读 | 后面的读依赖前面的写 | `TLOAD` 写入 Tile 后，`TADD` 读取该 Tile |
| `WAR` | 读后写 | 后面的写不能覆盖前面还没读完的数据 | 消费者还在读某个 Tile，生产者准备复用同一块存储 |
| `WAW` | 写后写 | 两次写之间的顺序必须确定 | 两个生产者先后写同一块 Tile 或同一段 GM |

另有"跨流水线交接冒险"：内存/向量/矩阵域之间的交接（如索引 Tile 从搬运流水线交给向量流水线消费）。

**注意中文标签顺序**：英文缩写是"后发生的操作 / 先发生的操作"，中文标签是"先发生的操作 + 后发生的操作"，两者顺序相反。

依据：[MANUAL] `05-synchronization_zh.md` §5.4。

**2. event synchronization 契约的三条要求是什么？**

① 顺序点之前的操作结果，按照内存模型对顺序点之后的消费者可见；② 优化与降层过程保持同步语义；③ 不支持的同步形式以确定性诊断拒绝。

这三条分别对应"语义""编译正确性""错误处理"。第 ① 条尤其重要：事件不只影响调度，还影响**可见性**。

依据：[MANUAL] `05-synchronization_zh.md` §5.3。

**3. 为什么"顺序点之前的写对之后的消费者可见"属于同步语义，而不只是调度问题？**

因为如果只影响调度，那么"谁先执行"确定了，但"消费者读到的是不是新值"仍取决于缓存/缓冲策略。架构要求的是**可见性**：顺序点之前的写必须在顺序点之后对依赖消费者可见。这把同步与内存顺序模型绑在一起（→ 第 6 章）。

依据：[MANUAL] `05-synchronization_zh.md` §5.3；`10-memory-ordering-and-consistency_zh.md` §10.4。

#### 代码阅读

**1. 哪条指令生产 `idx` Tile？哪条指令消费它？**

`TLOAD(idx, idxGM)` 生产；`MGATHER<Coalesce::Row, GatherOOB::Clamp>(dst, tableGM, idx)` 消费。

**2. `set_flag` / `wait_flag` 建立的是哪两个 pipe 之间的顺序？**

`PIPE_MTE2`（搬运流水线）与 `PIPE_V`（向量流水线）之间。

**3. 如果把这两条 flag 语句删掉，`MGATHER` 可能读到什么？这属于哪类冒险？**

可能读到 `idx` 的**旧值或半成品**（搬运尚未完成）。这属于 **RAW（写后读）** 冒险，且是跨流水线交接冒险。

依据：[LIB] `MGATHER_zh.md` §Row Coalesce—Embedding Lookup。

#### 纸面实验

**序列：① `TLOAD` 写入 Tile `A`；② `TADD` 读取 `A` 和 `B`，写入 `C`；③ `TSTORE` 把 `C` 写回 GM；④ 另一个生产者准备复用 `A` 的存储。**

| 位置 | 冒险类型 | 是否需要显式同步 |
|---|---|---|
| ① → ②（`A`） | **RAW**：②读 `A` 依赖①写 `A` | Auto 下由工具链推导；Manual 下需显式 |
| ② → ③（`C`） | **RAW**：③读 `C` 依赖②写 `C` | 同上 |
| ② 与 `B` | 无（`B` 的写入未在序列中给出） | — |
| ① → ④（`A` 的存储） | **WAR**：④写 `A` 的存储不能覆盖②还没读完的数据 | **必须显式同步**（Auto 模式也需保证） |
| ③ 之后其他代理读 GM | 可见性问题 | 需要事件/同步边界（→ 第 6 章） |

**可由数据依赖自然保证的**：② 读 `A` 依赖①写 `A`，这是值依赖，工具链可从依赖图推导。

**必须显式的**：④ 复用 `A` 的存储是**资源复用**，不是值依赖——工具链无法从"值"上看出"这块存储要复用"，必须显式表达。

依据：[MANUAL] `05-synchronization_zh.md` §5.4–§5.5。

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/05-synchronization_zh.md`：

**1. event synchronization 契约的三条要求** → §5.3（见上文概念题 2）。

**2. 冒险类别的四项** → §5.4：RAW、WAR、WAW、跨流水线交接冒险。

**3. Auto/Manual 同步职责的三条** → §5.6：Auto 模式编译器/运行时应当自动插入合法同步；Manual 模式当依赖无法自然保证时程序员必须提供显式同步；工具链必须不删除必要的用户显式同步，除非证明存在等价顺序保持。

**再打开 `MGATHER_zh.md` 找显式握手示例**：它保护的是 `TLOAD`（MTE2）与 `MGATHER`（V）之间的 **RAW / 跨流水线交接冒险**。

---

### 第 6 章 内存顺序与一致性

#### 概念题

**1. 什么是"依赖有序一致性"？它和"所有操作全局顺序一致"有什么区别？**

"依赖有序一致性"（Dependency-Ordered Consistency）是 PTO 的基线模型，三条内容：
① 数据依赖与显式同步定义必须满足的可见顺序；② 相互独立操作在内部可以重排；③ 必需同步点必须建立定义的可见性关系。

与"全局顺序一致"的区别：它**不是**所有操作全局顺序一致（那会禁止一切优化），也**不是**完全没有顺序（依赖处必须有序）。它把顺序放在真正需要的地方。

依据：[MANUAL] `10-memory-ordering-and-consistency_zh.md` §10.3。

**2. 内存可见性域包含哪几类对象？**

三类：① Tile 本地值（片上局部数据，通常不直接被其他代理看到）；② 全局内存视图（通过内存操作访问的全局内存）；③ 同步状态（影响可见性边界的 event/token 等）。

后端私有缓存/缓冲属于实现定义，但必须满足架构可见顺序结果。

依据：[MANUAL] `10-...` §10.2。

**3. 未指定行为与实现定义行为有什么区别？各举一个例子。**

| 类别 | 含义 | 例子 |
|---|---|---|
| 未指定（unspecified） | 架构没有规定结果，程序不应依赖 | 在定义域外访问或解释数据（如有效区域外的元素） |
| 实现定义（implementation-defined） | 由具体后端决定，但必须在后端画像中说明 | 时序/缓存策略细节 |

依据：[MANUAL] `10-...` §10.5。

#### 代码阅读

**1. 生产者的哪条操作产生数据？消费者的哪条操作读取数据？**

生产者 `TSTORE` 把结果写入 GM；消费者 `TLOAD` 从 GM 读取结果。

**2. 如果消费者在生产者发出信号之前就执行 TLOAD，可能读到什么？**

可能读到**旧值**（GM 上原来的内容），因为架构只保证"必需同步点之后"生产者写入对依赖消费者可见。

**3. 这个例子中，同步点保护的是 RAW、WAR 还是 WAW？**

**RAW（写后读）**：消费者读依赖生产者写。

依据：[MANUAL] `10-...` §10.4；第 6 章 §6.7。

#### 纸面实验

**Core A 执行 `TSTORE(gm, tileA)` 然后发出事件；Core B 等待事件后执行 `TLOAD(tileB, gm)`。**

**1. 在事件之前，Core B 读 GM 是否一定看到 `tileA`？为什么？**

**不一定**。架构只保证"在必需同步/顺序点之后，生产者写入对依赖消费者可见"。事件之前没有这个保证；后端私有缓存/缓冲属于实现定义，Core B 可能读到旧值。

**2. 在事件之后，Core B 读 GM 是否一定看到 `tileA`？依据哪条架构保证？**

**一定**（前提是这两个操作确实由该事件建立了依赖关系）。依据 [MANUAL] `10-...` §10.4："在必需同步/顺序点之后，生产者写入对依赖消费者可见"。

**3. 如果 Core A 和 Core B 访问的是不同的 GM 地址，是否还需要这个事件？这取决于什么？**

取决于**这两个地址之间是否存在依赖**：
- 如果 Core B 读的是另一个独立地址，且程序不依赖"先写后读"的顺序，则不需要该事件（独立操作可以重排）；
- 如果程序逻辑上要求"Core A 的写完成后 Core B 才开始"（例如用写完成作为进度信号），则仍需要同步，即使地址不同。

**判断标准**：看生产者/消费者依赖，而不是看地址是否相同。

依据：[MANUAL] `10-...` §10.3–§10.4、§10.6。

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/10-memory-ordering-and-consistency_zh.md`：

**1. 依赖有序一致性的三条内容** → §10.3（见概念题 1）。

**2. 顺序保证的三条内容** → §10.4：① 在必需同步/顺序点之后，生产者写入对依赖消费者可见；② 显式依赖链中的内存操作保持链路顺序；③ event synchronization 与事件依赖定义的顺序在内存可见性上得到体现。

**3. 未指定与实现定义行为的区别** → §10.5（见概念题 3）。

**再打开 `pto-spec-v0.59.1.0/docs/arch/memory-model/ordering.md`**：只读 `Purpose and scope` 与 `Boundaries` 两节，记录形式化关系名称（`coherence`、`reads-from`、`synchronizes-with`、`preserved program order`）。**不需要理解细节**；完整位置见 → 第 17 章 §17.9。

---

### 第 7A 章 读一条指令页：TADD 的用法与实现检查

#### 概念题

**1. 为什么 TADD 适合作为第一条学习的指令？它覆盖了哪些页面结构？**

- 数学语义简单（逐元素加法）；
- 页面结构完整（简介、数学语义、C++ 内建接口、约束、示例）；
- 约束足够丰富（数据类型、布局、有效区域、代际差异、运行时断言）；
- 在 MIRROR 中有清晰架构契约可直接对照；
- 是 VEC 逐元素算术族的参考成员（`TSUB`/`TMUL`/`TMAX`/`TMIN` 复用同一套 bundle schema，只改元素运算）。

依据：[LIB] `TADD_zh.md`；[MIRROR] `TADD.md`。

**2. TADD 的迭代域由哪个操作数决定？三个操作数的运行时有效区域必须满足什么关系？**

由**目的 Tile** `dst` 决定（`dst.GetValidRow()` / `dst.GetValidCol()`）。三个操作数的**运行时有效行列数必须完全相同**（A2A3、A5、CPU_SIM 都要求，不匹配触发断言）。

依据：[LIB] `TADD_zh.md` "有效区域"段。

**3. "架构接受集合""实现检查""后端画像"三者是什么关系？各去哪里查？**

**包含关系**：架构接受集合 ⊇ 某一代的实现检查 ⊇ 该后端画像声明的子集。

| 层次 | 查证位置 |
|---|---|
| 架构接受集合 | [SPEC] `asl/`、[MIRROR] `docs/` |
| 实现检查 | [LIB] `docs/isa/*_zh.md` 的"实现检查"段（按代际分小节） |
| 后端画像 | [MANUAL] `11-backend-profiles-and-conformance_zh.md` |

依据：第 7A 章 §7A.7.1；[MANUAL] 11 §11.2。

**4. LIB 页面缺了手册附录 B 模板中的哪三节？这会带来什么后果？**

缺 `Diagnostics`、`Implementation-defined behavior`、`Compatibility` 三节。

后果：**"LIB 没写"不等于"架构没规定"**。填充语义、编码类、故障条件、别名规则等都在 [MIRROR]/[SPEC] 里，必须回去查；不能从"LIB 没提"推断"默认清零""默认有序""默认不检查"。

依据：[MANUAL] `appendix-b-instruction-contract-template_zh.md` §B.2；[LIB] `TADD_zh.md`。

**5. §7A.8 的完整流程里，为什么"没写 `set_flag`/`wait_flag`"不能推出"不需要同步"？**

因为省略同步有两种可能：① 处于 Auto 模式，由工具链推导；② 教学片段省略了上下文。**判断是否需要同步要看生产者/消费者依赖，而不是看示例里有没有某个函数调用**。`TLOAD → TADD → TSTORE` 之间存在 RAW 依赖，这是不变的。

依据：第 5 章 §5.6；第 7A 章 §7A.8.3。

#### 代码阅读（Auto 示例）

**1. `TileT` 的元素类型和物理形状是什么？**

`float`，物理形状 16×16（`Tile<TileType::Vec, float, 16, 16>`）。

**2. `TADD(dst, src0, src1)` 的迭代域由谁决定？**

由 `dst` 的运行时有效行列决定。

**3. 如果 `src1` 的运行时有效区域是 15×16，而 `dst` 是 16×16，在 A2/A3 上会发生什么？依据哪条材料？**

**触发断言失败**。依据 [LIB] `TADD_zh.md` "有效区域"段："A2A3、A5 和 CPU_SIM 都要求 `src0`、`src1` 和 `dst` 的运行时有效行列数完全相同，不匹配时触发断言失败。"

#### 代码阅读（Manual 示例）

**1. 三次 `TASSIGN` 分别做了什么？它们改变 TADD 的语义了吗？**

分别把 `src0`、`src1`、`dst` 绑定到 `0x1000`、`0x2000`、`0x3000` 三个实现定义的片上地址。**没有改变 TADD 的语义**——只改变了 Tile 位于哪个片上位置。

**2. 如果这段代码在定义了 `__PTO_AUTO__` 的环境下编译，三次 `TASSIGN` 会怎样？**

**全部是空操作**。`TADD` 仍然执行，但 Tile 的放置由工具链决定。

**3. 形式 1 与形式 2 的 `TASSIGN` 有什么区别？哪一种有编译时检查？**

- 形式 1 `TASSIGN(obj, addr)`：运行时地址，**无编译时边界检查**；
- 形式 2 `TASSIGN<Addr>(obj)`：编译时地址（非类型模板参数），**含 `static_assert` 检查**（SA-0351 内存空间存在、SA-0352 Tile 可放入、SA-0353 地址未越界、SA-0354 地址对齐）。

示例用的是形式 1（`TASSIGN(src0, 0x1000)`），所以**没有编译时检查**。

依据：[LIB] `TASSIGN_zh.md`。

#### 纸面实验

**1. 有效区域内有多少个元素会被 TADD 计算？**

`7 × 60 = 420` 个。

**2. 物理 Tile 一共有多少个元素？**

`8 × 64 = 512` 个。

**3. 有效区域外有多少个元素？**

`512 − 420 = 92` 个。

**4. 有效区域外的元素一定被写成 0 吗？本章能回答这个问题吗？**

**不一定**。默认填充是 `Null`（未定义），要零填充必须显式选择 `Zero`。

**本章（第 7A 章）不能完整回答**——第 7A 章只讲"怎么用、某代际允许什么"，填充语义在第 7B 章 §7B.3。这是刻意的前向引用。

依据：[MIRROR] `TADD.md` `Defaults and encoded zero` / `State effects`。

#### 约束核对

| # | 组合 | 结论 | 依据 |
|---:|---|---|---|
| 1 | Atlas A2/A3，`bfloat16_t`，行主序，有效区域一致 | **不通过**。A2/A3 只允许 `int32_t`、`int16_t`、`half`、`float` | [LIB] `TADD_zh.md` 实现检查（Atlas A2/A3） |
| 2 | Ascend 950PR，`bfloat16_t`，行主序，有效区域一致 | **通过**。950 允许 `bfloat16_t` | 同上（Ascend 950PR/950DT） |
| 3 | CPU_SIM，`float`，列主序，有效区域一致 | **通过**。CPU_SIM 不额外限制为行主序 | 同上（CPU_SIM） |
| 4 | Atlas A2/A3，`float`，行主序，`src1` 有效区域比 `dst` 少一列 | **不通过**（运行时断言失败）。三个操作数运行时有效行列必须完全相同 | 同上"有效区域"段 |

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/isa/TADD_zh.md`：

**1. 标出哪些内容是"实现检查"、哪些是语义、哪些是示例。**

- 语义：`## 数学语义`（`dst[i,j] = src0[i,j] + src1[i,j]`，有效区域内）；
- C++ 接口：`## C++内建接口`；
- 实现检查：`## 约束` 下按代际分组的小节；
- 示例：`## 示例`（自动 / 自动混用静态动态有效形状 / 手动）。

**2. 找出该页面没有覆盖、但手册附录 B 模板要求覆盖的章节。**

缺 `Diagnostics`、`Implementation-defined behavior`、`Compatibility`（模板还要求 `Scope`/`Syntax`/`Operands`，LIB 页面用"简介""数学语义""C++内建接口"近似对应）。

**3. 打开手册 `appendix-b-instruction-contract-template_zh.md`，把模板的 10 个必需章节与 TADD 实际页面的章节列成对照表。**

| 模板必需章节 | TADD 页面是否具备 |
|---|---|
| `# <INSTR>` | 有（`# TADD`） |
| `## Scope` | 近似对应 `## 简介` |
| `## Syntax` | 近似对应 `## C++内建接口` |
| `## Operands` | 部分（签名中体现，无独立小节） |
| `## Semantics` | 有（`## 数学语义`） |
| `## Constraints` | 有（`## 约束`） |
| `## Diagnostics` | **缺** |
| `## Implementation-defined behavior` | **缺** |
| `## Compatibility` | **缺** |
| `## Examples` | 有（`## 示例`） |

---

### 第 7B 章 第一次溯源：LIB → MIRROR → ASL

#### 概念题

**1. 为什么"C++ 有 TADD 函数"不能推出"架构有一条 TADD 独立操作码"？**

C++ 内建接口是实现库暴露该操作的一种方式；架构层的身份由编码决定。[MIRROR] 明确 `Standalone opcode: no`，TADD 是被 `BSTART.VEC` Mode 0 Function 0 选择的块操作（selector-encoded-block-operation）。

依据：[MIRROR] `TADD.md` `Encoding class`；[LIB] `TADD_zh.md`。

**2. `B.DATR` 与 `B.DIM` 各自在 block 里做什么？它们改变 Tile 状态吗？**

| 命令 | 做什么 | 是否改变状态 |
|---|---|---|
| `B.DATR` | 锁存本块 Tile 操作要读的数据属性：`DataType`、`Layout`、`PadValueOrByteId`、`CMode`、`RMode`、`Sat`、`Canonicalize`，以及 `PredInv`/`Zero` | **否**。它只记录值，不改变任何 Tile、寄存器或内存状态 |
| `B.DIM` | 写一个 bundle-local 维度寄存器 `LB0`/`LB1`/`LB2`（绝对 GPR + 17 位立即数的低 16 位，零扩展） | 写的是**束内维度寄存器**，不是 Tile 状态；且 `B.DIM` 本身不给寄存器含义，含义由操作 schema 决定 |

依据：[MIRROR] `docs/block/attributes/B.DATR.md`、`B.DIM.md`、`docs/block/model/schema/dimensions.md`。

**3. 为什么"类型被接受"与"该类型有定义的元素结果"必须分开看？举 TADD 的例子。**

TADD 的架构接受集合包含 `FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`、`S64`、`S32`、`S16`、`S8`、`U64`、`U32`、`U16`、`U8`；但 TADD 触及的浮点逐元素算术 profile **只对 `FP64`、`FP32`、`FP16`、`BF16` 定义**，对 `TF32`、`HF32`、`E4M3`、`E5M2`，ASL **不给出元素结果**。

也就是说：一个类型可以"通过合法性检查"但"结果没有定义"。

依据：[MIRROR] `TADD.md` `Legality`。

**4. `TF32` 与 `FP32` 都用 32 位 carrier，为什么必须当作不同格式？**

- `FP32`：32 位 carrier，1 符号位（31）、8 指数位（30:23）、**23 尾数位（22:0）**，偏置 127；
- `TF32`：32 位 carrier，1 符号位（31）、8 指数位（30:23）、**10 尾数位（22:13）**，偏置 127，另有 **13 个必须为 0 的低位**。

`TF32` 页面明确说：这些必须为 0 的低位"正是更宽 carrier 必须丢弃的低位"，所以由窄化得到的 carrier 一定能通过编码检查，但两者是不同的格式。

依据：[MIRROR] `docs/arch/data-types/formats/tf32.md`、`fp32.md`。

#### 代码阅读

打开 TADD 的 MIRROR 页面：

**1. `GENERATED FROM` 和 `Normative ASL source` 的路径。**

均为 `asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`。

**2. `Standalone opcode` 的值。**

`no`（在 `Encoding class` 小节，值为 `standalone_opcode: false`）。

**3. `PadValue` 的默认值和显式编码。**

- 默认（省略 `B.DATR`）：`PadValue=Null`（未定义），`Layout=NORM (RowMajor)`；
- 显式 `00`/`01`/`10`/`11` → `Zero`/`Max`/`Min`/`Null`。

**4. `Exceptions` 中至少三条故障条件。**

任选三条（全部都会在目的效果之前触发 `Fault_TileLegality`）：
- 缺少 `LB0`；
- `B.IOT` 格式错误（malformed Local B.IOT）；
- 出现 `B.IOR` 或 `B.IOS`；
- 源形状或载体宽度不匹配；
- 源元素未定义（undefined source element）；
- 不支持的 `DataType`；
- 目的容量非法。

**5. 确认 `Reader guide` 开头是否写着非规范声明。**

是。原文："**Non-normative explanation.** Exact behavior remains owned by the ASL source and generated contract on this page."

#### 纸面实验

**1. FP32 Tile 物理 8×64、有效 7×60、填充 `Zero`。执行 TADD 后，有多少个元素被计算？多少个被定义为 0？**

- 被计算：`7 × 60 = 420` 个；
- 被定义为 0：`8 × 64 − 420 = 512 − 420 = 92` 个。

**2. 如果填充是 `Null`，有效区域外有多少个元素有定义？**

**0 个**。`Null` 填充保持未定义，所以只有 420 个有效元素有定义。

**3. `src1` 的有效区域是 7×59。按 A2/A3 的实现检查是否合法？按 MIRROR 的合法性要求呢？**

- **A2/A3 实现检查**：不合法（三个操作数运行时有效行列必须完全相同，不匹配触发断言）；
- **MIRROR 合法性要求**：MIRROR 的 `Legality` 要求"Both sources MUST be completely defined and match the destination shape, selected layout, and one supported arithmetic type"——源形状必须与目的形状匹配，7×59 与 7×60 不匹配，因此**同样不合法**，会触发 `Fault_TileLegality`。

两层结论一致，但**依据不同**：LIB 是运行时断言，MIRROR 是架构合法性。

依据：[LIB] `TADD_zh.md`；[MIRROR] `TADD.md` `Legality`；[SPEC] `TADD.asl` NDF。

#### 约束核对

判断下列说法属于哪一层：

| # | 说法 | 层次 | 依据路径 |
|---:|---|---|---|
| 1 | 三个操作数运行时有效行列必须一致，不匹配触发断言 | `[实现]` + `[代际]`（A2A3/A5/CPU_SIM 的运行时检查） | [LIB] `TADD_zh.md` "有效区域"段 |
| 2 | 省略 `B.DATR` 时 `PadValue=Null` | `[架构]` | [MIRROR] `TADD.md` `Defaults and encoded zero`；[SPEC] `TADD.asl` NDF |
| 3 | A2/A3 上 TADD 只支持 `int32_t`、`int16_t`、`half`、`float` | `[代际]` | [LIB] `TADD_zh.md` 实现检查（Atlas A2/A3） |
| 4 | 两个源在第一次目的写入前快照 | `[架构]` | [MIRROR] `TADD.md` `Memory effects and ordering`；[SPEC] `TADD.asl` NDF |
| 5 | TADD 没有全局内存副作用 | `[架构]` | [MIRROR] `TADD.md` `Memory effects and ordering`（memory_effects: none） |

#### 规范溯源

打开 `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`：

**1. `standalone_opcode` 的值。**

`false`（在 `PTO-INSTRUCTION` JSON 的 `catalog_records[0]` 中）。

**2. 接受的数据类型集合。**

`FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`、`S64`、`S32`、`S16`、`S8`、`U64`、`U32`、`U16`、`U8`。

**3. 一条以 `MUST` 开头的规范性语句。**

例如（NDF 契约块）：

> TADD MUST select VEC Mode 0 Function 0 and MUST consume exactly two ordered Local Tile sources plus one newly allocated Local Tile destination.

**4. `PadValue` 的默认值。**

`Null`（NDF 原文："Omitted B.DATR MUST select Null padding; explicit PadValue 00, 01, 10, and 11 MUST select Zero, Max, Min, and Null respectively."）

**再打开 `docs/block/attributes/B.DIM.md`，确认 `B.DIM` 是否给 `LB0`/`LB1`/`LB2` 赋予固定含义。**

**否**。原文："`B.DIM` gives the register no meaning of its own. The completed operation schema decides whether an `LB` register is a valid column count, a row count, a physical column count, or an M, N, or K extent. For example, `TADD` reads `LB0` as `ValidCol`, `LB1` as `ValidRow`, and `LB2` as `Col`."

---

### 第 8 章 逐元素与标量族

#### 概念题

**1. Tile-Tile、Tile-标量、Tile-立即数三类形式的共同点是什么？差异在哪里？**

- **共同点**：都在有效区域内逐元素计算；共享同一套骨架。
- **差异**：第二个操作数从哪里来，以及它带来哪些额外约束。
  - Tile-Tile：两个 Tile（如 TADD、TSUB、TMUL、TMAX、TMIN）；
  - Tile-标量：一个 Tile 与一个标量（如 TADDS、TMULS、TMAXS、TSHRS）；
  - Tile-立即数：一个 Tile 与编码立即数（如 TSHRS 的移位量）。

依据：[MANUAL] `06-instructions_zh.md` §6.2、§6.5.2；[LIB] `TADDS_zh.md`、`TSHRS_zh.md`。

**2. TADDS 与 TSHRS 的标量类型分别来自哪里？为什么这个细节重要？**

- **TADDS**：`typename TileDataSrc::DType` → **源 Tile** 的元素类型；
- **TSHRS**：`typename TileDataDst::DType` → **目的 Tile** 的元素类型。

重要因为：传参类型必须匹配对应 Tile 的元素类型；搞错会导致编译失败或隐式转换错误。而且两条指令的规则**不同**，不能互相外推。

依据：[LIB] `TADDS_zh.md`、`TSHRS_zh.md` 的 C++ 接口。

**3. 为什么 TSHRS 的 A6 行为不能直接套到 A2/A3？**

因为这是**代际语义差异**，不是支持范围差异：
- A2/A3 和 950 的 TSHRS **只接受零和正标量**；
- A6 允许负标量，并把方向反转（按 `|scalar|` 左移）；
- A6 对 64 位类型把移位量截为 `scalar & 63`。

把 A6 的行为套到 A2/A3 会读错语义；反过来把"仅正值"套到 A6 也会读错。

依据：[LIB] `TSHRS_zh.md` 实现检查 (A6)。

#### 代码阅读

**1. `TileT` 的元素类型和物理形状是什么？**

`float`，物理形状 16×16。

**2. 标量 `1.0f` 的类型是什么？它对应签名里的哪个模板参数？**

`1.0f` 是 `float`；它对应签名中的 `typename TileDataSrc::DType scalar`（源 Tile 的元素类型）。源 Tile 是 `Tile<TileType::Vec, float, 16, 16>`，所以 `DType = float`，匹配。

**3. 如果源 Tile 的元素类型是 `int16_t`，而标量传 `1.0f`，这个调用是否合理？应该查哪一层材料？**

**不合理**。签名要求标量类型是 `TileDataSrc::DType`（这里是 `int16_t`），传 `1.0f`（`float`）不匹配。

应该查：
- [LIB] `TADDS_zh.md` 的 C++ 接口与约束段（确认标量类型来源与是否允许隐式转换）；
- 目标代际的实现检查（确认 `int16_t` 是否在该代际的支持列表里）。

不要假设"编译器会帮我转"。

#### 纸面实验

**1. 4×4 Tile，有效区域 4×4，执行 `TADDS(dst, src, 2)`。写出 `dst(2,3)` 的表达式。**

`dst[i, j] = src[i, j] + scalar` → `dst(2,3) = src(2,3) + 2`。

**2. 4×4 `uint16_t` Tile，有效区域 2×2，执行 `TSHRS(dst, src, 2)`。写出 `dst(1,1)` 的表达式。**

`dst[i, j] = src[i, j] >> scalar` → `dst(1,1) = src(1,1) >> 2`。

**注意**：`(1,1)` 在有效区域 2×2 内（`0 <= i < 2`、`0 <= j < 2`），所以有定义。

**3. 在 A6 上，如果 `scalar = -2`，`TSHRS` 的方向是什么？移位量是多少（以 `uint64_t` 为例）？**

- 方向：**左移**（A6 的负标量使移位方向反转，按 `|scalar|` 左移）；
- 移位量：`|−2| = 2`，但对 64 位类型，A6 把实际移位量截为 `scalar & 63`。注意：页面给的是 `scalar & 63`；若按 `-2 & 63 = 62` 计算，与 `|scalar| = 2` 不同——**材料对"负标量时 `scalar & 63` 是对原值还是绝对值取"没有明确说明**，因此严格答案应写：方向为左移，移位量按 `|scalar| = 2`；64 位截断规则 `scalar & 63` 的具体适用对象材料未澄清，属**本地材料未覆盖的细节**。

依据：[LIB] `TSHRS_zh.md` 实现检查 (A6)。

#### 约束核对

| # | 组合 | 结论 | 依据 |
|---:|---|---|---|
| 1 | Atlas A2/A3，`bfloat16_t` 的 TADDS | **不通过**。A2/A3 允许 `int32_t`、`int`、`int16_t`、`half`、`float16_t`、`float`、`float32_t` | [LIB] `TADDS_zh.md` |
| 2 | Ascend 950PR，`bfloat16_t` 的 TADDS | **通过**。950 允许 `bfloat16_t` | 同上 |
| 3 | Atlas A2/A3，`int8_t` 的 TSHRS | **不通过**。A2/A3 只允许 `int32_t`、`int`、`int16_t`、`uint32_t`、`unsigned int`、`uint16_t` | [LIB] `TSHRS_zh.md` |
| 4 | Ascend 950PR，`int8_t` 的 TSHRS | **通过**。950 允许 `int8_t` | 同上 |
| 5 | A6，`scalar = -1` 的 TSHRS | **合法**。A6 允许负标量，方向反转为**左移**，移位量 `|-1| = 1` | 同上（实现检查 A6） |

#### 规范溯源

打开 `pto-spec-v0.59.1.0/docs/tile/tile-scalar-and-immediate/arithmetic/TADDS.md` 与 `.../logical/TSHRS.md`：

**1. 两类指令的规范身份** → 各自的 `Normative identity` / `Encoding class` / `Classification and execution engine` 小节。

**2. 接受的数据类型集合** → 各自 `Legality` 小节。

**3. 一条关于标量/立即数约束的规范性语句** → 各自 NDF 契约块中关于标量/立即数的 MUST 语句。

**与 LIB 页面比较**：如果 LIB 的实现检查比 MIRROR 的接受集合更窄，说明这是**层次差异**（架构接受集合 vs 某代实现检查），不是矛盾。

---

### 第 9 章 归约、广播与布局变换

#### 概念题

**1. TROWSUM 和 TROWEXPAND 的轴语义分别是什么？各举一个形状例子。**

- **TROWSUM**：`dst[i, 0] = sum_{j=0}^{C-1} src[i, j]`——**固定行、沿列求和**，结果写到目的 Tile 的第 0 列。
  - 例：源 4×5 → 目的 4×1（每行一个和）。
- **TROWEXPAND**：`dst[i, j] = src[i, 0]`——取每行第 0 列，广播到目的行的所有列。
  - 例：源 16×8（有效列 1）→ 目的 16×16，`dst(i,j) = src(i,0)`。

**关键**：TROWSUM 的"按行"是指"每行一个结果"，不是"沿行方向求和"。

依据：[LIB] `TROWSUM_zh.md`、`TROWEXPAND_zh.md`。

**2. 为什么归约/广播/布局变换类指令经常需要 `tmp`？**

**本题在本地材料中找不到依据。**

材料只给出：`TROWSUM`/`TTRANS` 的签名**要求**显式传入 `tmp`；`tmp` 是否被使用、需要多大**按代际不同**（TROWSUM 的 A2/A3 路径会使用，950 可能接受但不使用；TCVT 的 CPU_SIM 接受但不访问存储，950 接受但不使用，A2/A3 只在特定转换中使用；TTRANS 的 `tmp` 大小按元素宽度、形状、路径计算）。

**材料没有解释"为什么需要 tmp"**（例如是否因为中间精度、是否因为分块累加）。

正确处理：写"本地材料未覆盖 tmp 的设计原因"，说明需要补充哪一层（实现库的设计说明或后端文档）。可以观察到的事实是：`tmp` 的使用与代际实现路径强相关，说明它是**实现层需要**而非架构层语义。

依据：[LIB] `TROWSUM_zh.md`、`TTRANS_zh.md`、`TCVT_zh.md`。

**3. TCVT 的 `RoundMode` 与 `SaturationMode` 分别控制什么？**

- **`RoundMode`**：舍入策略（`pto::RoundMode`，如 `CAST_RINT`），决定非精确转换时如何取整；
- **`SaturationMode`**：饱和策略，决定溢出时是钳位到最大/最小有限值还是按其他规则处理。不显式给 `SaturationMode` 时，实现会按具体类型对选择目标定义的默认饱和行为；CPU_SIM 默认 `SaturationMode::OFF`。

依据：[LIB] `TCVT_zh.md`。

#### 代码阅读

阅读 §9.1.5 的 TROWSUM 示例：

**1. `SrcT`、`DstT`、`TmpT` 的形状和布局分别是什么？**

- `SrcT` = `Tile<TileType::Vec, float, 16, 16>`：16×16，默认行主序；
- `DstT` = `Tile<TileType::Vec, float, 16, 1, BLayout::ColMajor>`：16×1，**列主序**；
- `TmpT` = `Tile<TileType::Vec, float, 16, 16>`：16×16。

**2. 如果 `src` 的有效区域是 16×16，`dst` 的有效区域应该满足什么关系？**

`src.GetValidRow() == dst.GetValidRow()`（运行时要求），且 `src.GetValidRow() != 0`、`src.GetValidCol() != 0`。目的有效列应为 1（每行一个结果）。

**3. 如果去掉 `tmp` 参数，这个调用还能编译吗？为什么？**

**不能**。签名要求显式传入 `tmp`：

```cpp
template <typename TileDataOut, typename TileDataIn, typename TileDataTmp, typename... WaitEvents>
PTO_INST RecordEvent TROWSUM(TileDataOut &dst, TileDataIn &src, TileDataTmp &tmp, WaitEvents &... events);
```

`tmp` 是接口的一部分，不是可选装饰。

依据：[LIB] `TROWSUM_zh.md`。

#### 纸面实验

**1. 4×5 源 Tile，有效区域 4×5，执行 TROWSUM。写出 `dst(2,0)` 的表达式。**

`dst[i, 0] = sum_{j=0}^{C-1} src[i, j]`，`C = 5`，`i = 2`：
`dst(2,0) = src(2,0) + src(2,1) + src(2,2) + src(2,3) + src(2,4)`。

**2. 4×5 源 Tile，有效区域 4×5，执行 TROWEXPAND。写出 `dst(2,3)` 的表达式。**

`dst[i, j] = src[i, 0]` → `dst(2,3) = src(2,0)`。

**注意**：不是把整行复制过去，而是取每行第 0 列。

**3. 4×4 源 Tile，有效区域 4×4，执行 TTRANS。写出 `dst(1,2)` 对应的源坐标。**

`dst[i, j] = src[j, i]` → `dst(1,2) = src(2,1)`。

#### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | A2/A3 上 TROWSUM 支持 `int64_t` 吗？ | **不支持**。A2/A3 支持 `half`、`float`、`int32_t`、`int16_t` | [LIB] `TROWSUM_zh.md` |
| 2 | 950 上 TROWSUM 支持 `int64_t` 吗？ | **支持**。950 支持 `half`、`float`、`int32_t`、`int64_t`、`uint64_t`、`int16_t` | 同上 |
| 3 | A2/A3 上 TROWEXPAND 支持 `int64_t` 吗？ | **不支持**。A2/A3 支持 `int8_t`、`uint8_t`、`int16_t`、`uint16_t`、`int32_t`、`uint32_t`、`half`、`bfloat16_t`、`float` | [LIB] `TROWEXPAND_zh.md` |
| 4 | 950 上 TROWEXPAND 支持 `int64_t` 吗？ | **支持**。950 在 A2/A3 基础上增加 `int64_t`、`uint64_t` | 同上 |
| 5 | A2/A3 上 TTRANS 的源布局必须是什么？ | **行主序**。A2/A3 明确要求源布局必须是行主序 | [LIB] `TTRANS_zh.md` |

#### 规范溯源

打开以下 MIRROR 页面，找到规范身份和数据类型/形状约束：

- `pto-spec-v0.59.1.0/docs/tile/reduce-and-expand/row-reduction/TROWSUM.md`
- `pto-spec-v0.59.1.0/docs/tile/reduce-and-expand/row-expansion/TROWEXPAND.md`
- `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/format-conversion/TCVT.md`

**与 LIB 页面比较**：哪些约束是架构接受集合，哪些是实现检查？

判断方法：MIRROR 的 `Legality` 小节给的是**架构接受集合**；LIB 页面"实现检查"段按代际给的是**实现检查**。若某类型/布局在 MIRROR 中合法但不在某代际的 LIB 实现检查里，就是"架构接受但该代际不检查/不支持"。

---

### 第 10 章 数据搬运、矩阵与复杂运算

#### 概念题

**1. TMATMUL 的 `M/K/N` 分别取自哪个操作数的哪个有效维度？**

- `M = aMatrix.GetValidRow()`（A 的有效行）
- `K = aMatrix.GetValidCol()`（A 的有效列）
- `N = bMatrix.GetValidCol()`（B 的有效列）

依据：[LIB] `TMATMUL_zh.md` 数学语义。

**2. 为什么 TMATMUL 需要累加器步幅约束？它解决什么问题？**

约束是 `((m + 15) / 16) * 16 == TileRes::Rows`（`m = TileLeft::ValidRow`；TGEMV 的 `m = 1`；非 TGEMV 路径下 `m == 1` 会被提升为 16）。

**它解决的问题**：`mad` 写回累加器块列时的**间距**，必须与读取方按 `TileRes::Rows` 推导的间距一致。间距对不上，即使形状"看起来对"也会失败。

**注意**：条件中不涉及 `TileRes::ValidRow`；只要间距对得上，`ValidRow` 小于 `Rows` 的 Tile 是合法的。

依据：[LIB] `TMATMUL_zh.md`。

**3. MGATHER 的 Row Coalesce 与 Element Coalesce 有什么区别？**

- **Row Coalesce**：按行合并访问；
- **Element Coalesce**：按元素随机访问。

两者的 C++ 形式按 CPU、A2/A3、950 分别定义，参数和约束不完全相同；读它时先确认目标平台形式，再看 Tile 约束和越界策略。

依据：[LIB] `MGATHER_zh.md`。

**4. TQUANT 的 MX 与 INT8 两条路径在分组方式上有什么不同？**

- **MX**：每 **32 个元素**共享一个指数，分三阶段（组内最大绝对值 → 计算指数与缩放 → 缩放并转换到 MXFP8 e4m3 / MXFP4 e2m1）；
- **INT8 仿射量化**：`q_i = round(x_i / scale) + offset`，`q_i ∈ [-128, 127]`，**没有分组结构**；`scale` 和可选 `offset` 是每 Tile 的标量/向量，输入必须是 `FP32`。

依据：[LIB] `TQUANT_zh.md`。

#### 代码阅读

阅读 §10.3.5 的 TMATMUL 示例：

**1. `A`、`B`、`C` 分别是什么角色类型？**

- `A` = `TileLeft<half, 16, 16>` → **Left** 角色；
- `B` = `TileRight<half, 16, 16>` → **Right** 角色；
- `C` = `TileAcc<float, 16, 16>` → **Acc** 角色（累加器）。

**2. 如果 `A` 的有效行是 16、有效列是 16，`B` 的有效列是 16，`C` 的形状应该满足什么关系？**

- `M = 16`、`K = 16`、`N = 16`；
- 静态形状要求：`TileLeft::Rows == TileRes::Rows`（16 == 16 ✓）、`TileLeft::Cols == TileRight::Rows`（16 == 16 ✓）、`TileRight::Cols == TileRes::Cols`（16 == 16 ✓）；
- 累加器步幅：`((16 + 15) / 16) * 16 = 16 == TileRes::Rows = 16` ✓。

**3. 在 A2/A3 上，`half/half -> float` 是否在支持的三元组里？**

**是**。A2/A3 支持 `(float, half, half)`，即 C=float、A=half、B=half。

依据：[LIB] `TMATMUL_zh.md`。

#### 纸面实验

**1. 16×16 的 A、16×16 的 B，执行 TMATMUL。写出 `C(2,3)` 的求和表达式。**

`C[i, j] = sum_{k=0}^{K-1} A[i, k] * B[k, j]`，`K = 16`，`i = 2`、`j = 3`：
`C(2,3) = A(2,0)*B(0,3) + A(2,1)*B(1,3) + ... + A(2,15)*B(15,3)`。

**2. `TileRes::Rows = 32` 的累加器，`TileLeft::ValidRow = 16`。累加器步幅约束是否满足？**

`((m + 15) / 16) * 16 = ((16 + 15) / 16) * 16 = (31/16) * 16 = 1 * 16 = 16`。
需要 `== TileRes::Rows = 32`。**16 ≠ 32，不满足**。

（注意整数除法：`31 / 16 = 1`。）

**3. TSORT32 的 `src` 是 4×32 的 float，3 参数形式。`dst` 至少需要多少个元素？**

`dst` 存储**值-索引对**，大小按类型扩展：**float 为 `R × 2C`**。
`R = 4`、`C = 32` → `4 × 2 × 32 = 256` 个元素。

3 参数形式还要求 `validCol % 32 == 0`（`32 % 32 == 0` ✓）。

依据：[LIB] `TSORT32_zh.md`。

#### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | A2/A3 上 `(float, bfloat16_t, bfloat16_t)` 的 TMATMUL 是否支持？ | **支持**。A2/A3 的四组三元组之一 | [LIB] `TMATMUL_zh.md` |
| 2 | 950 上 `(int32_t, int8_t, int8_t)` 的 TMATMUL 是否支持？ | **支持**。950 要求累加器是 `int32_t` 或 `float`；`int32_t` 时要求 `AType == int8_t` 且 `BType == int8_t` | 同上 |
| 3 | A2/A3 上 TMATMUL 的 `m/k/n` 允许范围是多少？ | `[1, 4095]` | 同上 |
| 4 | TQUANT 的 INT8 路径输入必须是什么类型？ | **`FP32`** | [LIB] `TQUANT_zh.md` |

#### 规范溯源

打开以下 MIRROR 页面，找到规范身份与操作数/类型约束：

- `pto-spec-v0.59.1.0/docs/tile/matrix-and-matrix-vector/matrix-matrix/TMATMUL.md`
- `pto-spec-v0.59.1.0/docs/tile/memory-and-data-movement/irregular/MGATHER.md`

**与 LIB 页面比较**：MIRROR 的 `Legality` / `Operands and results` 给架构契约（操作数角色、接受类型集合）；LIB 的"实现检查"按代际给实现检查（具体三元组、布局、步幅、运行时范围）。

**补充**：`TMATMUL` 在 MIRROR 中有 6 个变体页面（`TMATMUL` / `TMATMUL_ACC` / `TMATMUL_BIAS` / `TMATMUL_MX` / `TMATMUL_MX_ACC` / `TMATMUL_MX_BIAS`），LIB 页面把它们合并在一页里按重载区分——这是"一页多指令"与"一页一指令"的组织差异。

---

### 第 11A 章 核内与核间：CV Pipe、TASSIGN、SYNCALL

#### 概念题

**1. 核内与核间分别适合用什么原语？`SYNCALL` 属于哪一层？**

- **核内**（同一个 Core 里的 Cube 与 Vector）：**CV Pipe**；
- **核间**（同一个 NPU 上的多个 Core）：**`SYNCALL`**；
- **NPU 间**：TPUT/TGET/TBROADCAST/TREDUCE（→ 第 11B 章）。

`SYNCALL` 属于**核间**层。

依据：第 11A 章 §11A.1、§11A.3；[COMMUNITY] `cv_pipe.md`。

**2. `TASSIGN` 的两种形式有什么区别？自动模式下 Tile 的 `TASSIGN` 行为是什么？**

- 形式 1 `TASSIGN(obj, addr)`：运行时地址，无编译时边界检查；
- 形式 2 `TASSIGN<Addr>(obj)`：编译时地址（非类型模板参数），含四个 `static_assert` 检查（SA-0351–SA-0354）。

**自动模式（定义了 `__PTO_AUTO__`）下 `TASSIGN(tile, addr)` 是空操作。**

依据：[LIB] `TASSIGN_zh.md`。

**3. `SYNCALL` 的 Hard 与 Soft 语义相同吗？实现路径有什么区别？**

**语义相同**（都是 barrier 到达关系），**实现路径不同**：
- `Hard`：FFTS 硬件旗标，无 workspace 重载；
- `Soft`：GM 共享原子计数器，带 workspace 重载（`gmWorkspace` 只用首个 `int32` 作为共享到达计数器，首次使用前必须清零）。

依据：[LIB] `SYNCALL_zh.md`。

**4. 为什么 `SYNCALL` 不能替代数据可见性同步？它的架构依据定义的是什么？**

- `SYNCALL` **只保证 barrier 到达**：它不参与 PTO 的 Event 自动依赖编排（不接受 `WaitEvents`，也不返回 `RecordEvent`）；不会等待本核前序数据指令（如 `TSTORE`）落地；Hard 与 Soft 都不刷业务数据的 cache；barrier 前后跨核读写 GM 需自行 `dcci`/`dsb`。
- 它的架构依据是 [MIRROR] `docs/arch/state/core-synchronization.md` 与 `docs/scalar/sys/SYNC.CORE.md`，定义的是**核级同步状态**与**集体相位屏障**，不是内存可见性边界。内存可见性由第 6 章的内存顺序模型与事件同步负责。

依据：[LIB] `SYNCALL_zh.md`；[MIRROR] `arch/state/core-synchronization.md`、`scalar/sys/SYNC.CORE.md`。

**5. 什么情况下不需要 CV Pipe？**

普通的全局内存读写、本地 Tile 计算或常规 `TLOAD`/`TSTORE` 流程**通常不需要** CV Pipe。COMMUNITY 明确说明不要为了"看起来高级"而引入不必要的通道。

依据：[COMMUNITY] `cv_pipe.md`。

#### 代码阅读

阅读 §11A.2.5 的 `TASSIGN` 示例：

**1. `TASSIGN(a, 0x1000)` 属于哪种形式？有没有编译时边界检查？**

**形式 1**（运行时地址），**没有编译时边界检查**。

**2. 如果这段代码在 `__PTO_AUTO__` 下编译，三次 `TASSIGN` 会做什么？**

**全部是空操作**。`TADD(c, a, b)` 仍然执行，但 Tile 的放置由工具链决定。

**3. `TADD(c, a, b)` 依赖 `TASSIGN` 的什么效果？**

依赖 `TASSIGN` 把 `a`、`b`、`c` 绑定到**确定的片上地址**（Manual 模式下）。TADD 的语义不依赖具体地址，但**正确性依赖"三个 Tile 位于不重叠的合法位置"**。

**4. 如果改用形式 2 `TASSIGN<0x1000>(a)`，会多出哪四项检查？**

SA-0351 内存空间存在（`capacity > 0`）；SA-0352 Tile 可放入内存（`tile_size <= capacity`）；SA-0353 地址未越界（`Addr + tile_size <= capacity`）；SA-0354 地址对齐（`Addr % alignment == 0`）。

#### 纸面实验

**1. 一个 Vec Tile 在 A2/A3 上需要 200KB 空间，`TASSIGN<0x0>(tile)` 是否能通过静态检查？为什么？**

**不能**。A2/A3 的 Vec（UB）容量是 **192KB**，而 Tile 需要 200KB：
- SA-0351（`capacity > 0`）：通过（192KB > 0）；
- **SA-0352（`tile_size <= capacity`）：失败**（200KB > 192KB）；
- SA-0353、SA-0354：因 SA-0352 已失败，不需再判。

**注意**：950 的 Vec 容量是 256KB，在 950 上这个 Tile 可以通过。

依据：[LIB] `TASSIGN_zh.md` 容量表。

**2. 一个 Soft `SYNCALL` 使用 4 个核，但某个核只调用了 3 次，其他核调用了 4 次。可能发生什么？**

**错轮并可能卡死**。Soft 模式按到达次数推算轮次；某个核多进或少进一次，后续 barrier 的轮次就会错位，参与核互相等待对方，可能永久卡住。

依据：[LIB] `SYNCALL_zh.md`。

**3. 一个 CV Pipe 的 Cube 侧用 `id=0`、方向 C2V，Vector 侧用 `id=1`、方向 C2V。哪几条约束被违反？**

违反 **1 条**：两侧 `id` 必须一致（`0 ≠ 1`）。
方向（C2V = C2V）、条目类型（未提及，假设一致）、`split`/`nosplit`（未提及）未违反。

依据：[COMMUNITY] `cv_pipe.md`。

#### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | `TASSIGN` 形式 2 的四个静态检查分别是什么？ | SA-0351 内存空间存在；SA-0352 Tile 可放入内存；SA-0353 地址未越界；SA-0354 地址对齐 | [LIB] `TASSIGN_zh.md` |
| 2 | Soft `SYNCALL` 的 `gmWorkspace` 首次使用前必须做什么？ | **必须清零**（它只用首个 `int32` 作为共享到达计数器） | [LIB] `SYNCALL_zh.md` |
| 3 | A2/A3 上 `Acc` 类型 Tile 的容量是多少？950 上呢？ | A2/A3：**128KB**；950：**256KB**（对齐均为 32B） | [LIB] `TASSIGN_zh.md` |
| 4 | `SYNCALL` 在 auto 构建路径下的行为是什么？CPU_SIM 下呢？ | auto 构建路径（`__PTO_AUTO__`）：**no-op**；CPU_SIM：所有 `SYNCALL` 重载当前都是**兼容性空操作** | [LIB] `SYNCALL_zh.md` |

#### 规范溯源

**1. 打开 `arch/features/tile-allocation.md`，找出 Tile 分配在架构层由谁定义、`TASSIGN` 的"实现定义地址"属于哪一类陈述。**

- Tile 分配在架构层由该单元定义（它是"Tile 分配"这个架构概念的 owner）；
- `TASSIGN` 把 Tile 绑定到"实现定义的片上地址"——这属于**实现约定**，不是架构契约。架构层定义"分配"这个概念与容量约束，具体地址由实现定义。

**2. 打开 `arch/state/core-synchronization.md` 与 `scalar/sys/SYNC.CORE.md`，说明 `SYNCALL` 的"barrier 到达"语义在规范中的位置，以及为什么它不涉及业务数据可见性。**

- `core-synchronization.md` 定义**核级同步状态**；`SYNC.CORE.md` 是对应的标量指令单元；设计意图见 `status/decisions/ADR-SCALAR-0007-sync-core-collective-phase-barrier.md`（集体相位屏障）。
- 它定义的是"核之间的到达关系"，**不涉及内存可见性**——可见性由 `docs/arch/memory-model/ordering.md` 与事件同步负责。因此 `SYNCALL` 不能替代数据可见性同步。

**3. 打开 `tile/model/capacity/local.md`，核对 §11A.2.3 容量表的架构依据。**

该页面给本地容量的架构模型；LIB 的 `TASSIGN_zh.md` 容量表是它在具体代际上的取值。两者是"架构模型 vs 实现取值"的关系。

---

### 第 11B 章 NPU 间通信（选读）

#### 概念题

**1. `TPUT` 与 `TGET` 的方向分别是什么？为什么需要 UB staging？**

- **`TPUT`**：远程写，把**本地**数据写入**远端** NPU 内存；
- **`TGET`**：远程读，把**远端** NPU 数据读到**本地**内存。

需要 UB staging，因为远程传输的实现路径是"先把数据放到本地 UB Tile，再由引擎搬运"；staging Tile 必须预先在 UB 中分配。

依据：[LIB] `docs/isa/comm/TPUT_zh.md`、`TGET_zh.md`。

**2. 什么是二维滑动？什么时候会触发？**

当 `GlobalTensor` 超出 UB Tile 容量时，`TPUT`/`TGET` 会自动执行**二维滑动**：沿行和列分块，并遍历外层维度。

**3. `AsyncSession` 的作用是什么？为什么构建一次就可以复用？**

`AsyncSession` 是引擎无关的会话对象，用 `BuildAsyncSession<engine>()` 构建一次，再传给所有异步调用和事件等待。复用是因为它承载的是与具体调用无关的引擎/会话配置，而不是每次传输的状态。

依据：[LIB] `TGET_ASYNC_zh.md`。

**4. 为什么"只有根节点执行"是 `TBROADCAST`/`TREDUCE` 的硬约束？**

LIB 页面明确：**只有根节点需要执行；非根节点调用属于未定义行为**。这是集合通信的语义约定（根节点负责发起并写出数据），非根节点参与会被视为未定义行为。

依据：[LIB] `TBROADCAST_zh.md`、`TREDUCE_zh.md`。

#### 代码阅读

对照 §11B.4 选型表：

**1. 把本地 32×32 的 float Tile 写到另一张卡的 GM。** → `TPUT`。关键约束：源/目的 `RawDType` 一致、`layout` 一致、方向正确、staging Tile 预先在 UB 分配。

**2. 从另一张卡读回 1×1024 的连续 float 数组，且不想阻塞当前核。** → `TGET_ASYNC` + `AsyncSession`。关键约束：SDMA 路径**仅支持扁平连续的一维 tensor**（1×1024 连续满足）；必须显式等待返回的 `AsyncEvent`。

**3. 把根节点的权重广播到 8 张卡。** → `TBROADCAST`。关键约束：**只有根节点执行**；`ParallelGroup` 中 tensor 指向各 rank 远端缓冲区；所有源/目的 tensor 形状与步幅相同。

**4. 把 8 张卡的梯度收集到一张卡上做求和。** → `TREDUCE`。关键约束同上；引擎可选 `CollEngine::AIV`（默认）或 `CollEngine::CCU`（950，NPU_ARCH 3510）。

#### 纸面实验

**1. 一个 `TPUT` 的源 `GlobalTensor` 在本地、目的在远端；如果把方向反过来，语义变成什么？**

方向写反会导致语义错误：变成"把远端地址当作本地源、把本地地址当作远端目的"，实际效果与 `TGET` 混淆。LIB 明确要求 `dstGlobalData`/`srcGlobalData` 的本地/远端方向必须正确。

**2. 一个 64×64 的 `GlobalTensor` 要经 16×16 的 UB Tile 做 `TGET`。大致需要多少个分块？**

沿行和列分块：行方向 `64 / 16 = 4` 块，列方向 `64 / 16 = 4` 块，**共 16 个分块**（假设整除）。

**注意**：LIB 只说"自动执行二维滑动，沿行和列分块，并遍历外层维度"，**没有给出具体分块算法与边界处理规则**；若尺寸不能整除，行为需查具体页面。属实现细节。

**3. 如果源/目的 tensor 的步幅不同，`TBROADCAST` 会怎样？应该先查什么？**

LIB 明确："所有源/目的 tensor 假定形状和步幅相同"。步幅不同属于违反前提，行为未在材料中定义 → 应先查 [LIB] `TBROADCAST_zh.md` 的约束段确认是否有显式检查，再判断是断言失败还是未定义行为。

#### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | `TGET_ASYNC` 的 SDMA 路径支持二维布局吗？ | **不支持**。SDMA 目前仅支持扁平连续的一维 tensor | [LIB] `TGET_ASYNC_zh.md` |
| 2 | `TPUT` 的 `atomicType` 支持哪些取值？规范依据在哪里？ | `AtomicNone` 和 `AtomicAdd`；规范依据 [MIRROR] `docs/tile/model/memory/atomics.md`、`atomic-tstore.md` | [LIB] `TPUT_zh.md`；[MIRROR] |
| 3 | URMA/RDMA 需要什么代际与工具链版本？ | 仅 Ascend 950PR/950DT（NPU_ARCH 3510）；URMA 要求 CANN Toolkit `>= 9.1.0`；RDMA 的平台/网卡限制以 LIB 页面为准 | [LIB] `TGET_ASYNC_zh.md` |
| 4 | `TBROADCAST` 在非根节点上调用是什么行为？ | **未定义行为**（只有根节点需要执行） | [LIB] `TBROADCAST_zh.md` |

#### 规范溯源

**1. 打开 [MIRROR] `docs/tile/model/memory/atomics.md`，找出 `AtomicNone`/`AtomicAdd` 的规范依据。**

该页面定义 Tile 内存操作的原子语义；`atomic-tstore.md` 是 `TSTORE` 的原子变体。`TPUT` 的 `atomicType` 取值在 LIB 侧给出，其架构依据在此。

**2. 打开 [MIRROR] `docs/tile/model/memory/load-store.md` 与 `restart.md`，说明 GM↔Tile 搬运与重启语义。**

`load-store.md` 给出 GM↔Tile 的架构层搬运契约（元素映射、顺序、属性行为）；`restart.md` 给出中断后如何重启（对应 `CompleteBundleAtWithAcceptedApplicabilityRules` 一类的重启契约）。

**3. 对 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`：记录"本地镜像未覆盖"，并说明需要补充哪一层材料。**

已核实：`pto-spec-v0.59.1.0/docs/` 下没有这些指令的独立镜像页面。需要补充 COMMUNITY 的通信编程模型文档，或 LIB `docs/isa/comm/` 之外的规范材料。

---

### 第 12 章 Auto 与 Manual 编程

#### 概念题

**1. Auto 与 Manual 的职责边界分别是什么？**

| 模式 | 工具链职责 | 程序员职责 |
|---|---|---|
| **Auto** | 自动推导合法放置、顺序与调度；生成代码保持虚拟 ISA 语义；等价源码/选项下用户可见行为保持确定性 | 表达清楚数据流、Tile、view、输入输出关系 |
| **Manual** | 保留用户显式编写的依赖与顺序点；非法手工配置以可执行诊断失败 | 显式控制放置、同步、流水线安全调度 |

依据：[MANUAL] `07-programming_zh.md` §7.2。

**2. 为什么 Auto 模式下 `TASSIGN`/`SYNCALL` 可能是空操作？这对跨模式复用有什么影响？**

- `__PTO_AUTO__` 下 `TASSIGN(tile, addr)` 是**空操作**；auto 构建路径下 `SYNCALL` 是 **no-op**。
- 影响：同一段带 `TASSIGN`/`SYNCALL` 的代码，在 Auto 与 Manual 下实际行为可能不同；不能因为"写了"就认为放置/同步一定生效；跨模式复用必须确认目标模式。

依据：[LIB] `TASSIGN_zh.md`、`SYNCALL_zh.md`。

**3. 四条可移植安全编程规则分别针对什么问题？**

| 规则 | 针对的问题 |
|---|---|
| 保持在文档定义的指令族合法域内 | 使用未文档化的类型/布局/位置组合 |
| 避免依赖实现定义副作用 | 实现细节随代际/后端变化 |
| 在数据流无法保证顺序时显式使用同步 | 假设隐式全局顺序 |
| 将 dtype/layout/location 组合限制在后端交集画像内 | 跨后端代码落在非共同支持集合里 |

依据：[MANUAL] `07-programming_zh.md` §7.3。

#### 代码阅读

对照 §12.2 差异表与第 7A 章 §7A.5：

**1. 两段代码的 TADD 语义是否相同？依据是什么？**

**相同**。两段都执行 `dst[i,j] = src0[i,j] + src1[i,j]`，迭代域都是 `dst` 的有效行列。Manual 版本只多了三次 `TASSIGN`（放置），不改变语义。依据 [LIB] `TADD_zh.md`（两段示例逐字引自该页）。

**2. Manual 版本多了哪些操作？这些操作在 Auto 模式下会怎样？**

多了三次 `TASSIGN(src0/src1/dst, 0x1000/0x2000/0x3000)`。在 `__PTO_AUTO__` 下这三次都是**空操作**。

**3. 如果这段代码要在 Auto/Manual 两种模式下都正确，应该怎么处理显式放置/同步？**

- **放置**：不要依赖 `TASSIGN` 在 Auto 下生效。若需要确定的放置，用条件编译（`#ifndef __PTO_AUTO__`）隔离，或确认目标模式后分别维护。
- **同步**：Auto 下由工具链推导；Manual 下必须显式提供。跨模式代码要保证"两种模式下依赖都被满足"，而不是"两种模式下都写了同一个函数"。

#### 纸面实验

**1. 一个程序依赖 `TASSIGN` 把两个 Tile 放在不重叠的地址；如果在 `__PTO_AUTO__` 下编译，这个依赖还成立吗？**

**不成立**。Auto 下 `TASSIGN(tile, addr)` 是空操作，Tile 放置由工具链决定，"不重叠"这个前提不再由你的代码保证。若程序正确性依赖不重叠，必须改用条件编译或在 Manual 模式下运行。

**2. 一个程序依赖 `SYNCALL` 建立跨核顺序；如果在 Auto 路径下编译，顺序还成立吗？应该查哪一层材料确认？**

**不成立**。auto 构建路径下 `SYNCALL` 是 no-op。应该查：
- [LIB] `SYNCALL_zh.md` 的约束段（确认 auto 路径行为）；
- [MIRROR] `docs/arch/state/core-synchronization.md` 与 `docs/scalar/sys/SYNC.CORE.md`（确认 barrier 的架构语义）；
- 若需要跨核顺序，改用事件同步（第 5 章）或内存顺序机制（第 6 章）。

**3. 一个后端特化使用了某代际独有的布局；按四条可移植规则，应该先做什么？**

先做**能力门控**：检查后端画像是否支持该布局（[MANUAL] 11 §11.2）；支持则走特化路径，不支持则走显式定义的回退路径。同时把 dtype/layout/location 组合限制在后端交集画像内（规则四），避免依赖实现定义副作用（规则二）。

依据：[MANUAL] `07-programming_zh.md` §7.3–§7.4。

#### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | Auto 模式下工具链是否必须保留用户显式编写的同步？ | **必须**。工具链必须不删除必要的用户显式同步，除非证明存在等价顺序保持 | [MANUAL] `05-synchronization_zh.md` §5.6；`07-programming_zh.md` §7.2 |
| 2 | Manual 模式下非法手工配置应该怎样失败？ | **以可执行诊断失败**（不是静默接受、不是未定义行为） | [MANUAL] `07-programming_zh.md` §7.2 |
| 3 | `TASSIGN` 在手动模式和自动模式下的行为分别是什么？ | 手动模式（未定义 `__PTO_AUTO__`）：`addr` 必须是整数类型并被重新解释为 Tile 的存储地址；自动模式：`TASSIGN(tile, addr)` 是**空操作** | [LIB] `TASSIGN_zh.md` |
| 4 | `SYNCALL` 在 auto 构建路径下的行为是什么？ | **no-op**（真实同步只在 manual kernel 中发生） | [LIB] `SYNCALL_zh.md` |

#### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/07-programming_zh.md`：

**1. Auto/Manual 的分工** → §7.2（见概念题 1）。

**2. 四条可移植规则** → §7.3（见概念题 3）。

**3. 四种反模式** → §7.5：
① 将有效域外值当作有意义数据读取；② 依赖未文档化流水线时序行为；③ 在无依赖定义时假设隐式顺序；④ 未经画像门控直接编码后端特定假设。

**4. 五步调试流程** → §7.6：结构正确性检查 → 合法域检查 → 同步检查 → 后端一致性检查 → 跨代表目标差分行为检查。

**再打开 LIB 的 `TASSIGN`/`SYNCALL` 页面找"自动模式空操作"原文**：`TASSIGN_zh.md` 约束段（自动模式下 `TASSIGN(tile, addr)` 是空操作）；`SYNCALL_zh.md` 约束段（auto 构建路径下 `SYNCALL` 为 no-op）。

---

### 第 13 章 C++ 与 IR 两个接口面

#### 概念题

**1. C++ 与 IR 的定位差异是什么？各自面向谁？**

| | C++ 接口 | IR 接口 |
|---|---|---|
| 形态 | C++ 模板函数，统一入口头文件 `<pto/pto-inst.hpp>` | `pto.*` 操作的文本装配形式 |
| 面向 | 编写 kernel/算子的开发者 | 编写或阅读编译器前端、查看指令汇编形态的工程师 |
| 结果传递 | 出参引用 `dst`，返回 `RecordEvent` | DPS，结果写入 `outs()` |
| 文档粒度 | 一条指令一页 | 一组操作一页，页内按 `pto.xxx` 分段 |

依据：[COMMUNITY] `menu/interface_comparison_zh.md`。

**2. 为什么 IR 使用 DPS，而 C++ 使用出参 + `RecordEvent`？**

- **IR 用 DPS**：计算/搬运类操作把结果写入 `outs(...)`，不产生 SSA 返回值；只有产生句柄或做查询的操作（`pto.alloc_tile`、`pto.load`、`pto.tpop_from_*`、`pto.get_block_idx`）返回 SSA 值。这符合 MLIR 的 SSA 约定。
- **C++ 用出参 + `RecordEvent`**：Tile 对象由调用者提供（引用参数），接口不负责分配；返回值用于回传事件句柄以参与依赖编排。

**关键**：两者是**接口形态差异**，不是语义差异。架构上的顺序要求仍然一致。

依据：[COMMUNITY] `interface_comparison_zh.md`；第 13 章 §13.6。

**3. `TPUSH` 在 IR 中为什么有两个方向名？**

因为 IR 把**方向烘焙进操作名**（方向特化）：C++ 的一个多态接口 `TPUSH` → IR 的 `pto.tpush_to_aiv` / `pto.tpush_to_aic`。它们不是两条不同指令，而是同一条指令的方向特化。`TPOP`/`TALLOC`/`TFREE` 同理。

依据：[COMMUNITY] `interface_comparison_zh.md`；第 13 章 §13.3.3。

#### 代码阅读

阅读 §13.2 的 TMUL 示例：

**1. C++ 例子中三个 Tile 的类型是什么？**

都是 `Tile<TileType::Vec, float, 16, 16>`（Vec 位置、float、16×16）。

**2. IR 例子中 `ins(...)` 有几个输入？`outs(...)` 的结果类型是什么？**

`ins(...)` 有 **2 个输入**（`%a`、`%b`），类型都是 `!pto.tile_buf<loc=vec, dtype=f32, rows=16, cols=16, v_row=16, v_col=16, blayout=row_major, slayout=none_box, fractal=512, pad=0>`；`outs(...)` 的结果类型相同（`%c`）。

**3. 两侧的数学语义是否相同？依据是什么？**

**相同**。COMMUNITY 页面明确："两章描述同一套架构语义；对有效区域内每个 `(i, j)` 的行为定义完全一致，差异只在接口形态与承载方式。" 两侧都是 `dst[i,j] = src0[i,j] * src1[i,j]`。

#### 纸面实验

**1. 把 `TMATMUL_ACC` 映射到 IR 操作名。**

`pto.tmatmul.acc`（C++ 用下划线后缀，IR 用点号后缀）。

**2. 把 `pto.tmatmul.mx` 映射回 C++ 名称。**

`TMATMUL_MX`。

**3. 把 `TLOAD` 映射到 IR 操作名。**

`pto.tload`（PascalCase → 小写 + `pto.` 前缀）。

**4. 把 `pto.tpop_from_aic` 映射回 C++ 接口名（提示：方向特化）。**

`TPOP`（方向特化：C++ 用一个多态接口配合方向模板参数，IR 把方向烘焙进操作名）。

#### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | C++ 的 `TileType::Vec` 对应 IR 的哪个 `loc` 值？ | `loc=vec` | [COMMUNITY] `interface_comparison_zh.md` |
| 2 | C++ 的 `ValidRow`/`ValidCol` 对应 IR 的哪些参数？ | `v_row` / `v_col` | 同上 |
| 3 | C++ 的动态有效形状 `-1` 在 IR 中如何表达？ | 类型中写 `v_row=?` / `v_col=?`，由 `pto.alloc_tile` 的 `valid_row` / `valid_col` 操作数在创建处提供实际值 | 同上；第 15 章 §15.3 |
| 4 | `TCVT` 的可选 `tmp` 在 IR 中如何表达？ | `pto.tcvt ins(<src>[, <tmp>] ...)`，`tmp` 作为可选操作数 | 同上 |

#### 规范溯源

打开 `cann-920-pto-isa/docs/menu/interface_comparison_zh.md`：

**1. 定位差异表** → 页面开头的对照表（见概念题 1）。

**2. TMUL 的两种写法** → 页面的 C++ 与 IR 示例（第 13 章 §13.2 逐字引用）。

**3. 命名映射规则** → 基本规则（PascalCase ↔ `pto.` 小写）、变体后缀（`_ACC` ↔ `.acc`）、方向特化（`TPUSH` ↔ `pto.tpush_to_aiv`/`pto.tpush_to_aic`）。

**4. 结果传递与同步的差异** → C++ 返回 `RecordEvent` + `WaitEvents&&...`；IR 为 DPS + 显式 SSA 句柄/令牌（`pto.get_buf`/`pto.rls_buf`）。

**再打开 `cann-920-pto-isa/docs/PTO-ISA-Header-and-Library-Description_zh.md`**：C++ 接口的总体说明（统一入口头文件 `<pto/pto-inst.hpp>`、声明位置 `include/pto/common/pto_instr.hpp`）。

---

### 第 14 章 硬件代际约束

#### 概念题

**1. 架构接受集合、实现检查、后端画像三者有什么区别？**

| 层次 | 谁定义 | 回答什么问题 | 查证位置 |
|---|---|---|---|
| 架构接受集合 | [SPEC]/[MIRROR] | 架构上允许哪些类型、形状、布局、编码 | `asl/`、`docs/` |
| 实现检查 | [LIB] 页面"实现检查"段 | 某一代实现实际检查/支持哪些子集 | `docs/isa/*_zh.md` |
| 后端画像 | [MANUAL] 11 | 一个后端整体支持哪些能力子集、一致性等级 | `11-backend-profiles-and-conformance_zh.md` |

**包含关系**：架构接受集合 ⊇ 某一代的实现检查 ⊇ 该后端画像声明的子集。

**2. 为什么 MIRROR 的 TADD 类型集合比 LIB 的 A2/A3 列表大？**

因为两者是不同层次：MIRROR 定义**架构接受集合**（16 种类型）；LIB 的"实现检查"定义**某一代实现实际检查/支持的范围**（A2/A3 只允许 4 种）。这是层次差异，不是矛盾。

**3. A6 的 TSHRS 与 A2/A3 的差异属于"支持范围"还是"语义"？**

属于**语义差异**。A2/A3 和 950 只接受零和正标量；A6 允许负标量并**反转移位方向**（按 `|scalar|` 左移），且对 64 位类型把移位量截为 `scalar & 63`。这改变了运算结果，不是"能不能跑"的问题。

#### 代码阅读

阅读 §14.3.2 的 TSHRS 表：

**1. 在 A2/A3 上，`scalar = -1` 是否合法？**

**不合法**。A2/A3（和 950）只支持零和正值。

**2. 在 A6 上，`scalar = -1` 的行为是什么？**

**合法**，方向反转为**左移**，移位量按 `|−1| = 1`；64 位类型的移位量按 `scalar & 63` 截断。

**3. 在 950 上，`int8_t` 是否支持？**

**支持**。950 的 TSHRS 元素类型包括 `int8_t`。

#### 纸面实验

**1. 一个 A2/A3 程序使用 TADD 的 `bfloat16_t`。按 LIB 实现检查，它是否合法？按 MIRROR 架构集合呢？**

- **LIB A2/A3 实现检查**：**不合法**（A2/A3 只允许 `int32_t`、`int16_t`、`half`、`float`）；
- **MIRROR 架构集合**：**合法**（`BF16` 在 TADD 的接受集合里，且 TADD 的浮点逐元素算术 profile 对 `BF16` 给出元素结果）。

**结论**：架构上允许，A2/A3 实现上不支持。写跨代代码时必须查目标代际。

**2. 一个 950 程序使用 TMATMUL 的 `(int32_t, int8_t, int8_t)`。是否合法？**

**合法**。950 要求累加器是 `int32_t` 或 `float`；`int32_t` 时要求 `AType == int8_t` 且 `BType == int8_t`。

**3. 一个 A2/A3 程序使用 TLOAD 的 64 位元素、ND→NZ 路径。是否合法？**

**不合法**。A2/A3 的 TLOAD 64 位特殊要求是"**仅支持 ND→ND 或 DN→DN**"，ND→NZ 不在其中。

依据：[LIB] `TLOAD_zh.md`；第 14 章 §14.3.3。

#### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | A2/A3 的 TADD 支持 `bfloat16_t` 吗？ | **不支持** | [LIB] `TADD_zh.md` |
| 2 | 950 的 TADD 支持 `bfloat16_t` 吗？ | **支持** | 同上 |
| 3 | A2/A3 的 TMATMUL 支持 `(float, bfloat16_t, bfloat16_t)` 吗？ | **支持**（四组三元组之一） | [LIB] `TMATMUL_zh.md` |
| 4 | 950 的 TMATMUL 支持 `int32_t` 累加器配 `int8_t` 吗？ | **支持**（`int32_t` 时要求 A、B 都是 `int8_t`） | 同上 |

#### 规范溯源

打开以下材料，找出至少一条"架构接受集合"与"实现检查"不同的断言：

- `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`
- `pto-isa-v9.2.2/docs/isa/TADD_zh.md`
- `pto-isa-v9.2.2/docs/isa/TSHRS_zh.md`

**记录格式**：差异是什么、属于哪一层、在哪个代际成立。

**示例（三条）**：

| # | 差异 | 层次 | 代际 |
|---:|---|---|---|
| 1 | `bfloat16_t`：MIRROR 接受（架构集合），LIB A2/A3 不允许（实现检查） | 架构 vs 实现 | A2/A3 |
| 2 | `PadValue` 默认值：LIB 页面未展开，MIRROR 明确省略 `B.DATR` → `Null` | LIB 覆盖缺口 | 全部 |
| 3 | `TSHRS` 负标量：LIB A6 允许并反转方向，A2/A3/950 只允许零和正值 | 代际语义差异 | A6 vs A2/A3/950 |

---

### 第 15 章 IR 页面怎么读

#### 概念题

**1. IR 的 DPS 与 C++ 的出参 + `RecordEvent` 有什么区别？**

- **IR（DPS）**：计算/搬运类操作把结果写入 `outs(...)`，**不产生 SSA 返回值**；只有 `alloc_tile`、`load`、`tpop_from_*`、`get_block_idx` 等产生句柄/查询的操作返回 SSA 值。
- **C++**：结果写入出参引用 `dst`，返回 `RecordEvent`；通过 `WaitEvents&&...` 可变尾参建立依赖。

**架构上的顺序要求一致**，差异只在承载方式。

**2. `pto.alloc_tile` 的静态/动态有效形状规则是什么？为什么是双向约束？**

- 结果类型的 `v_row` 为**动态（`?`）**时**必须**提供 `valid_row`；为**静态**时**不得**提供；
- `v_col` 同理。

**双向**是因为：动态不传就无法确定形状（编译/验证失败）；静态还传则与类型声明矛盾（验证失败）。两条都会报错，但错误方向不同。

依据：[COMMUNITY] `ir/resource_binding_ops.md`。

**3. 为什么 17 个 IR 页面不等于完整支持矩阵？**

- 页面只覆盖该页所列操作；
- 每个操作的约束可能因变体/类型/布局不同；
- 页面没有列出的代际/组合，不能从"页面提到了 A2/A3/950"推断支持；
- C++ 页面可能包含 IR 页面没有的代际分支（例如 `TSHRS` 的 A6 语义）。

**4. IR 页面没列 A6，是否说明 A6 不支持该操作？**

**否**。只说明该 IR 页面**没有覆盖 A6 分支**。IR 页面多只列 A2/A3 与 950；LIB 的 C++ 页面可能有 A6 等额外分支。"未覆盖"不等于"不支持"。

#### 代码阅读

阅读 §15.4 的 `pto.tshrs` 示例：

**1. `src` 和 `dst` 的 `loc`、`dtype`、`blayout` 分别是什么？**

都是 `loc=vec`、`dtype=i32`、`blayout=row_major`（另有 `slayout=none_box`、`fractal=512`、`pad=0`、`rows=16`、`cols=16`、`v_row=16`、`v_col=16`）。

**2. 这个例子在 A2/A3 上是否合法？在 950 上呢？**

- **A2/A3**：**合法**。A2/A3 要求元素类型是 `i16` 或 `i32`；这里是 `i32` ✓；`loc=vec` ✓；`blayout=row_major` ✓；有效区域相同 ✓。
- **950**：**合法**。950 允许 `i8`/`i16`/`i32`，其余约束同 A2/A3。

**3. 如果把 `dtype=i32` 改成 `i8`，在 A2/A3 上是否合法？为什么？**

**不合法**。A2/A3 的 `pto.tshrs` 只允许 `i16`、`i32`；`i8` 只在 950 的约束里出现。

**4. `scalar` 的类型是 `i32`；它对应 C++ 签名里的哪个模板参数？**

对应 `typename TileDataDst::DType scalar`——**目的 Tile** 的元素类型（`TSHRS` 用目的 Tile 类型，与 `TADDS` 用源 Tile 类型不同）。

依据：[LIB] `TSHRS_zh.md`；第 8 章 §8.3.2。

#### 纸面实验

**1. 把 `pto.tadds` 映射回 C++ 接口名。**

`TADDS`。

**2. 把 `pto.tmatmul.acc` 映射回 C++ 接口名。**

`TMATMUL_ACC`（IR 点号后缀 → C++ 下划线后缀）。

**3. 把 `pto.tpop_from_aic` 映射回 C++ 接口名。**

`TPOP`（方向特化：IR 把方向烘焙进操作名，C++ 用一个多态接口）。

**4. 写出一个动态有效形状的 `pto.alloc_tile` 类型（`v_row=?`、`v_col=?`）。**

```mlir
!pto.tile_buf<loc=vec, dtype=f32, rows=16, cols=256,
              v_row=?, v_col=?, blayout=row_major,
              slayout=none_box, fractal=512, pad=0>
```

（属性值可自选，但 `v_row`/`v_col` 必须是 `?`，且使用该类型时 `alloc_tile` 必须提供 `valid_row` 与 `valid_col` 操作数。）

#### 约束核对

根据附录 B.4 的页面地图：

**1. 哪个页面讲 `pto.trowsum`？该页面共列了多少个操作？**

`reduction_ops.md`；该页面共列 **12 个**操作（`pto.trowsum`、`pto.trowprod`、`pto.trowmax`、`pto.trowmin`、`pto.trowargmax`、`pto.trowargmin` 等）。

**2. 哪个页面讲 `pto.tsort32`？**

`complex_sort_ops.md`（该页列 `pto.tsort32`、`pto.tmrgsort`、`pto.thistogram`）。

**3. 哪个页面讲 `pto.aic_initialize_pipe`？**

`cv_pipe_ops.md`（该页共 16 个操作）。

**4. 哪个页面讲 `pto.get_block_idx`？该页面有没有"实现检查"小节？**

`runtime_and_debug_ops.md`（该页共 9 个操作）。**没有**"实现检查"小节——17 个 IR 页面中只有它例外，需按页面正文判断。

#### 规范溯源

打开 `cann-920-pto-isa/docs/ir/resource_binding_ops.md` 与 `.../tile_scalar_immediate_ops.md`：

**1. `pto.alloc_tile` 的静态/动态示例** → `resource_binding_ops.md` 的示例小节（静态无需 `valid_row`/`valid_col`；动态需提供）。

**2. `pto.tshrs` 的 A2/A3 与 950 约束** → `tile_scalar_immediate_ops.md` 的约束小节（A2/A3：`i16`/`i32`；950：`i8`/`i16`/`i32`；均要求 `loc=vec`、`blayout=row_major`、有效区域相同）。

**3. 至少一条 `valid row == dst valid row` 的约束** → 在 `tile_scalar_immediate_ops.md` 的 `pto.tshrs` 约束中（有效区域必须相同）。

**4. 两个页面各自的"实现检查"小节覆盖了哪些代际** → 均覆盖 **A2/A3 与 950**（不覆盖 A6）。

---

### 第 16 章 如何读规范（进阶）

#### 概念题

**1. MIRROR 页面中哪些小节是规范性的，哪些是非规范性的？**

- **非规范**：`Reader guide`、`Examples`；
- **元数据**：`GENERATED FROM`、`Normative ASL source`；
- **规范身份**：`Normative identity`；
- **契约（规范摘要）**：`Classification and execution engine`、`Assembly`、`Encoding`、`Encoding class`、`Operands and results`、`Block composition`、`Defaults and encoded zero`、`Legality`、`State effects`、`Memory effects and ordering`、`Exceptions`；
- **规范片段**：`Decode`、`Operation`（从 ASL 生成的函数片段）。

**最终权威仍是 ASL**（MIRROR 是派生文档）。

**2. 为什么不能从 ASL 入门？**

ASL 是形式化定义，面向实现、验证和规范维护者。直接读会遇到三个问题：
① 不知道这条指令"用来干什么"；
② 不知道哪些字段是实现细节、哪些是架构契约；
③ 不知道当前读的函数是否真的参与执行。

正确顺序：先用 LIB 学会用，再用 MIRROR 看契约摘要，最后用 ASL 确认关键 MUST。

**3. NDF 契约块与 DOC 函数块各起什么作用？**

- **NDF 契约块**（`NDF-BEGIN ... NDF-END`）：用 MUST/MUST NOT 语句写规范要求——这是"架构必须满足"的条文；
- **DOC 函数块**（`DOC-BEGIN: decode` / `operation` 等）：定义 decode/operation 函数，说明"这条指令在 ASL 里如何被识别、检查、执行"。

**注意**：DOC 函数是 ASL 中的定义方式，架构契约以 MUST 语句和整体语义为准；不要把 DOC 函数当成"架构必须这样实现"。

#### 代码阅读

打开 TADD 的 MIRROR 页面：

**1. `GENERATED FROM` 和 `Normative ASL source` 的路径。**

均为 `asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`。

**2. `Standalone opcode` 的值。**

`no`（`standalone_opcode: false`）。

**3. `PadValue` 的默认值和显式编码。**

默认 `Null`；显式 `00`/`01`/`10`/`11` → `Zero`/`Max`/`Min`/`Null`。

**4. `Exceptions` 中至少三条故障条件。**

任选三条：缺少 `LB0`；`B.IOT` 格式错误；出现 `B.IOR`/`B.IOS`；源形状或载体宽度不匹配；源元素未定义；不支持的 `DataType`；目的容量非法。

#### 纸面实验

**1. 从 LIB 的 TADD 页面找出 A2/A3 支持的元素类型。**

`int32_t`、`int16_t`、`half`、`float`。

**2. 从 MIRROR 的 TADD 页面找出架构接受的数据类型集合。**

`FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`、`S64`、`S32`、`S16`、`S8`、`U64`、`U32`、`U16`、`U8`（共 16 种）。

**3. 从 ASL 的 NDF 契约块找出关于 LB0/LB1/LB2 的 MUST 语句。**

> LB0 MUST provide nonzero ValidCol; omitted LB1 MUST select ValidRow=1; omitted LB2 MUST select Col=ValidCol. Omitted B.DATR MUST select Null padding; explicit PadValue 00, 01, 10, and 11 MUST select Zero, Max, Min, and Null respectively.

**4. 把这三条信息写成一张"层次—来源—结论"表。**

| 层次 | 来源 | 结论 |
|---|---|---|
| 实现约定（代际） | [LIB] `TADD_zh.md` 实现检查（Atlas A2/A3） | A2/A3 只允许 `int32_t`、`int16_t`、`half`、`float` |
| 架构契约 | [MIRROR] `TADD.md` `Legality` | 接受 16 种类型；但浮点逐元素 profile 只对 `FP64`/`FP32`/`FP16`/`BF16` 给出元素结果 |
| 架构契约（条文） | [SPEC] `TADD.asl` NDF | `LB0` 必须提供非零 `ValidCol`；省略 `LB1` → `ValidRow=1`；省略 `LB2` → `Col=ValidCol`；省略 `B.DATR` → `Null` 填充 |

#### 规范溯源

打开 `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`：

**1. 摘录一条以 `MUST` 开头的语句。**

例如：

> TADD MUST select VEC Mode 0 Function 0 and MUST consume exactly two ordered Local Tile sources plus one newly allocated Local Tile destination.

**2. 找到 `TADDDataTypeLegal` 调用的函数名。**

`TileVecArithmeticDataTypeSupported`。

**3. 找到 `ExecuteTADD` 调用的函数名。**

`ExecuteTileBinary`。

**4. 说明 `Reader guide` 与这些 MUST 的关系。**

`Reader guide` 是**非规范解释**，帮助理解设计意图；MUST 语句是**规范要求**。`Reader guide` 不能推翻 `Legality`/`Exceptions`/ASL 的 MUST；最终行为由 ASL 拥有。

---

### 第 17 章 字节码、工具链与后端画像（选读）

#### 概念题

**1. 虚拟 ISA、AS、后端降层三层各自负责什么？**

- **虚拟 ISA 层**：架构可见语义；
- **AS 层**：用于验证与变换的结构化强类型表示（模块与符号契约、函数/基本块结构及顺序、SSA 值拓扑、操作 schema、显式同步与内存副作用）；
- **后端降层层**：目标相关合法化与代码生成。

**底线**：后端特化必须保持虚拟 ISA 可观察行为。

依据：[MANUAL] `08-virtual-isa-and-ir_zh.md` §8.2–§8.3。

**2. 结构验证器与目标合法性验证器的区别是什么？**

| 验证器 | 负责什么 | 是否目标相关 |
|---|---|---|
| 结构验证器（IR 层） | 操作 schema、元数、类型类别、必需属性 | **必须与目标无关** |
| 目标合法性验证器（后端层） | 选定后端画像下的 dtype/layout/location/shape 组合 | **目标相关**；对不支持组合输出确定性诊断 |

**解释了一个常见现象**：一段 IR 可能"结构合法"但在某个后端上"目标不合法"。

**3. 降层必须保持哪三个不变量？**

① 有效区域语义；② 显式顺序依赖（`event`、event synchronization、内存顺序点）；③ 架构定义域内的操作语义。

**同时**：降层**不得**将实现定义行为静默改写为架构定义行为。

#### 代码阅读

阅读 §17.5.2 的验证流水：

**1. 哪些步骤属于结构验证？**

第 2 步（IR 序列化为字节码之前运行结构验证器）与第 5 步（字节码反序列化后再次运行结构验证器）。

**2. 哪一步是可选的？**

第 6 步（可选运行目标合法性验证器）。

**3. CI 应覆盖哪几步？**

**前 1–5 步**：前端生成 PTO IR → 运行结构验证器 → IR 序列化为字节码 → 字节码反序列化为 IR → 再次运行结构验证器。第 6 步（目标合法性验证器）不在 CI 必覆盖范围内。

#### 纸面实验

**1. 一段 IR 通过了结构验证，但使用了某后端不支持的 layout。它会在哪一层被拒绝？**

在**目标合法性验证器**（后端层）被拒绝，输出确定性诊断。结构验证器是目标无关的，不检查具体后端的 layout 支持。

**2. 字节码序列化无法保留 SSA 拓扑时，按 v1 契约应该怎么做？**

**必须确定性失败**（fail-closed）。v1 模块必须保留操作/基本块/函数顺序、SSA 定义-使用拓扑、操作数/结果类型信息、必需属性与模式元数据、符号与入口身份；**无法无损保留时序列化必须确定性失败**——"宁可不写，也不写错"。

**3. 一个后端从 Level 2 退化到 Level 1，按变更管理应该怎么处理？**

- 画像文档必须在**同一变更集**中更新；
- 必须说明一致性影响；
- **对已发布等级的回归必须视为发布阻断**，除非有明确豁免和理由。

#### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | 后端画像必须记录哪五类内容？ | ① 支持的指令族与操作形式；② 支持的 dtype/layout/location/shape 组合；③ 同步与内存顺序限制；④ 实现定义行为边界；⑤ 对不支持特性的诊断策略 | [MANUAL] `11-backend-profiles-and-conformance_zh.md` §11.2 |
| 2 | 四个一致性维度是什么？ | 语义一致性（指令行为）、合法性一致性（契约验证）、顺序一致性（同步与内存可见性）、诊断一致性（确定性且可执行错误） | 同上 §11.4 |
| 3 | Level 3 的含义是什么？ | **跨层稳定性**：AS/字节码/后端转换后语义、顺序、诊断保持稳定 | 同上 §11.5 |
| 4 | 未知必需字段/未知可选字段/未知操作的默认处理策略分别是什么？ | 未知**必需**字段：**拒绝**；未知**可选**字段：除非兼容模式显式允许，否则**拒绝**；未知**操作**：以确定性"未支持操作"诊断**拒绝** | [MANUAL] `09-bytecode-and-toolchain_zh.md` §9.4 |

#### 规范溯源

打开以下 MANUAL 章节整理：

- `08-virtual-isa-and-ir_zh.md`：三层契约（§8.2）、AS 对象模型（§8.3）、验证边界（§8.4）、降层不变量（§8.5）；
- `09-bytecode-and-toolchain_zh.md`：表示层次（§9.2）、v1 模块契约、验证流水（§9.4）、诊断/兼容/往返；
- `11-backend-profiles-and-conformance_zh.md`：画像（§11.2）、能力门控、四个一致性维度（§11.4）、四个等级（§11.5）、测试矩阵与变更管理。

**补充**：形式化内存顺序见 [MIRROR] `pto-spec-v0.59.1.0/docs/arch/memory-model/ordering.md` 与 [SPEC] `asl/arch/memory-model/ordering.asl`（第 17 章 §17.9）。

---

### 第 18 章 综合案例工作坊

#### 概念题

**1. 用知识图谱解释"Tile → 有效区域 → TADD → 同步 → 内存顺序"的学习依赖。**

- `Tile` 是计算对象；`有效区域` 定义 Tile 上"哪些元素有语义"；
- `TADD` 的语义建立在 Tile 与有效区域之上（迭代域取 `dst` 的有效行列）；
- `同步` 决定 TADD 与前后操作（`TLOAD`/`TSTORE`）之间的执行顺序与可见性；
- `内存顺序` 决定跨代理的可见性边界——同步点之前写 GM，同步点之后才能被依赖消费者看到。

**依赖方向**：Tile → 有效区域 → 指令族/TADD ← 同步 ← 内存顺序（同步与内存顺序是 TADD 的约束来源，不是它的前置）。

**注意**：知识图谱是**教学组织图**，边表示学习依赖，不表示硬件数据流或架构强制关系。

**2. 为什么设计审查要按"数据层—有效区域—类型/布局—同步—代际—规范"的顺序？**

因为这个顺序对应**成本递增、影响递减**的排查逻辑：
- 数据层错（把指针当 Tile、view 与 tile 混用）→ 后面全错；
- 有效区域错 → 结果错但编译过；
- 类型/布局错 → 通常编译期或验证期报错；
- 同步错 → 结果不稳定、跨后端不一致；
- 代际错 → 只在特定目标上失败；
- 规范层 → 只在 LIB 与 MIRROR 说法不一致时才需要。

先查前面的层，能避免在后面的层做无效排查。

**3. 如果 LIB 与 MIRROR 对 TADD 的类型集合不同，应该怎样写结论？**

写成**层次差异**，不写成矛盾：

> TADD 的**架构接受集合**（[MIRROR] `TADD.md` `Legality`）包含 `BF16`；但 **A2/A3 的实现检查**（[LIB] `TADD_zh.md`）只允许 `int32_t`、`int16_t`、`half`、`float`。因此 `bfloat16_t` 在架构上合法，在 A2/A3 上不通过实现检查。

**不要**写成"两个文档不一致"或"以 LIB 为准"。

#### 代码阅读

阅读 §18.1 的审查对象（完整逐步拆解见第 7A 章 §7A.8）：

**1. `gin`/`gout` 与 `src0`/`src1`/`dst` 分别属于哪一层？**

`gin`/`gout` 属于第 ② 层（全局张量视图）；`src0`/`src1`/`dst` 属于第 ④ 层（本地 Tile）。

**2. TLOAD 的源/目的分别是什么？TSTORE 呢？**

- `TLOAD(src0, gin)`：源 = GlobalTensor（全局视图），目的 = Tile；
- `TSTORE(gout, dst)`：源 = Tile，目的 = GlobalTensor。

**3. TADD 的迭代域由谁决定？三个操作数的运行时有效区域应满足什么关系？**

由 `dst` 的有效行列决定；三个操作数的**运行时有效行列数必须完全相同**（A2A3/A5/CPU_SIM）。

**4. 这段代码缺少哪些同步信息？在 Auto/Manual 下分别意味着什么？**

缺少：生产者/消费者之间的显式事件（`set_flag`/`wait_flag`）、跨代理可见性边界、`gout` 的构造。

- **Auto**：工具链可推导 `TLOAD → TADD → TSTORE` 之间的 RAW 依赖；但跨代理可见性仍需按第 6 章建立。
- **Manual**：程序员必须显式提供同步；`TASSIGN` 用于放置（Manual 下有效，Auto 下空操作）。

**关键**：示例没写同步 ≠ 不需要同步。

#### 纸面实验

**1. `dst` 有效区域 32×32，`src0` 32×32，`src1` 31×32。TADD 在 A2/A3 上是否合法？为什么？**

**不合法**。A2A3（以及 A5、CPU_SIM）要求三个操作数的运行时有效行列数完全相同；`src1` 的有效行是 31 而 `dst`/`src0` 是 32，触发断言失败。

**2. `src0`/`src1`/`dst` 都是 `float` 行主序，但 `src1` 的布局是列主序。TADD 在 A2/A3 上是否合法？**

**不合法**。A2/A3 的 TADD 实现检查要求三个 Tile 的布局都必须是行主序（`TileData::isRowMajor`）；`src1` 是列主序，不满足。

**注意**：CPU_SIM 不额外限制为行主序，所以同一段代码在 CPU_SIM 上可能通过——**这是 CPU_SIM 与硬件的差异，不能反推硬件合法**。

**3. 目标代际是 A6，`TSHRS` 使用 `scalar=-1`。行为是什么？如果目标换成 A2/A3 呢？**

- **A6**：**合法**，负标量使方向反转为**左移**，移位量 `|-1| = 1`；64 位类型移位量按 `scalar & 63` 截断。
- **A2/A3**：**不合法**。A2/A3 和 950 只支持零和正标量。

依据：[LIB] `TSHRS_zh.md` 实现检查 (A6)。

#### 规范溯源

选择本案例中的一条断言（例如"TADD 有效区域外默认 Null"），完成：

**1. LIB 页面有没有直接说明？**

**没有**。`TADD_zh.md` 完全没提填充规则（这正是 LIB 缺 `Implementation-defined behavior` 章节的表现）。

**2. MIRROR 页面在哪一小节说明？**

两处：
- `Defaults and encoded zero`："Omitted B.DATR selects PadValue=Null"；
- `State effects`："Null padding remains undefined while Zero, Max, and Min padding are defined"。

**3. ASL 的哪条 MUST 语句说明？**

NDF 契约块：

> Omitted B.DATR MUST select Null padding; explicit PadValue 00, 01, 10, and 11 MUST select Zero, Max, Min, and Null respectively.

**4. 写出"断言—层级—路径"的三行记录。**

| 断言 | 层级 | 路径 |
|---|---|---|
| TADD 省略 `B.DATR` 时有效区域外默认 `Null`（未定义） | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md` §`Defaults and encoded zero` / §`State effects` |
| 同上 | [SPEC] | `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl` NDF 契约块 |
| LIB 页面未覆盖该断言 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md`（无填充相关小节） |

---

### G.9 覆盖统计

| 章 | 概念题 | 代码阅读 | 纸面实验 | 约束核对 | 规范溯源 | 小计 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 3 | 1 | — | 3 | 10 |
| 2 | 3 | 3 | 1 | — | 3 | 10 |
| 3 | 3 | 3 | 3 | — | 3 | 12 |
| 4 | 3 | 4 | 3 | — | 3 | 13 |
| 5 | 3 | 3 | 4 | — | 3 | 13 |
| 6 | 3 | 3 | 3 | — | 3 | 12 |
| 7A | 5 | 6 | 4 | 4 | 3 | 22 |
| 7B | 4 | 5 | 3 | 5 | 4 | 21 |
| 8 | 3 | 3 | 3 | 5 | 3 | 17 |
| 9 | 3 | 3 | 3 | 5 | 3 | 17 |
| 10 | 4 | 3 | 3 | 4 | 3 | 17 |
| 11A | 5 | 4 | 3 | 4 | 3 | 19 |
| 11B | 4 | 4 | 3 | 4 | 3 | 18 |
| 12 | 3 | 3 | 3 | 4 | 4 | 17 |
| 13 | 3 | 3 | 4 | 4 | 4 | 18 |
| 14 | 3 | 3 | 3 | 4 | 3 | 16 |
| 15 | 4 | 4 | 4 | 4 | 4 | 20 |
| 16 | 3 | 4 | 4 | — | 4 | 15 |
| 17 | 3 | 3 | 3 | 4 | 3 | 16 |
| 18 | 3 | 4 | 3 | — | 4 | 14 |
| **合计** | | | | | | **309** |

**说明**：303 道编号题 + 6 道非编号题（第 1、2 章的纸面实验各 1 道；第 9、10、14、17 章的规范溯源各 1 组，本附录按组给出答案）。第 9 章规范溯源、第 14 章规范溯源、第 17 章规范溯源按"整组"作答，不逐条编号。

### G.10 维护说明

新增或修改练习题时：
1. 同步更新本附录对应章节的答案；
2. 保持"要点 + 依据"格式，依据必须是可核对的路径；
3. 材料未覆盖的题目，答案必须写"本地材料未覆盖"并说明需要补哪一层，不要编造；
4. 更新 §G.9 的覆盖统计。

---

## 附录 H 报错排查路径

本附录解决一个具体问题：**看到一条报错（或一个"结果不对"），该去哪一层、查什么、怎么改。**

### H.1 先判断你在哪一层

PTO 的失败发生在不同层，**层的错配是最大的时间浪费来源**。先对照下表定位：

| 层 | 谁在报错 | 典型症状 | 本书对应章节 |
|---|---|---|---|
| ① 解析层 | PTO-AS 文本解析器 | 语法错、token 不认识、属性写法不对 | 第 13 章 |
| ② 结构层 | 结构验证器（目标无关） | 元数不对、缺必需属性、类型类别不兼容 | 第 17 章 §17.3 |
| ③ 目标合法性层 | 目标合法性验证器（目标相关） | "这个后端不支持这个 dtype/layout/location/shape" | 第 14 章；第 17 章 §17.3 |
| ④ 顺序层 | 同步/顺序检查 | 缺依赖边、同步形式非法、顺序契约违反 | 第 5、6 章 |
| ⑤ 字节码层 | 序列化/反序列化 | 版本不支持、section 畸形、未知必需字段/操作码 | 第 17 章 §17.5 |
| ⑥ 运行时断言 | 指令运行时检查 | 有效行列不匹配、shape 不满足、越界 | 第 3、7A、9、10 章 |
| ⑦ 结果不对（无报错） | — | 编译通过、运行完成、但数值或位置不对 | 见 §H.5 |

**判断方法**：
- 报错里出现 `PARSE_*` / `STRUCT_*` / `LEGAL_*` / `ORDER_*` / `BCODE_*` → 直接对应手册附录 C 的类别（见 §H.2）。
- 报错里出现 `Fault_TileLegality` / `Fault_BundleControl` → 架构层故障，见 §H.3。
- 报错里出现 `SA-0351`–`SA-0354` → `TASSIGN` 形式 2 的静态断言，见 §H.4。
- 报错里出现 `static_assert` / `断言失败` / `assert` → 运行时断言，见 §H.4。
- 什么都没报但结果不对 → 见 §H.5。

### H.2 诊断类别速查

来源：[MANUAL] `appendix-c-diagnostics-taxonomy_zh.md`（附录 C，诊断分类体系）。

| 类别 | 用于 | 触发条件 | 第一步查什么 |
|---|---|---|---|
| `PARSE_*` | PTO-AS 文本错误 | token 形态错误；文法违规；字面量/属性语法非法 | 语法写错：操作名拼写、括号/逗号、属性格式 |
| `STRUCT_*` | IR 结构违规 | 操作数/结果元数错误；必需属性缺失；类型类别不兼容 | 该 IR 操作的语法定义（→ 附录 B.4 找页面） |
| `LEGAL_*` | 后端/画像合法性失败 | 不支持的 dtype/layout/location/shape 组合；不支持的模式组合；选定画像中不支持的指令变体 | **目标代际的实现检查**（[LIB] 页面）+ 后端画像（第 14 章） |
| `ORDER_*` | 同步/顺序错误 | 缺失必需依赖边；非法同步形式；顺序契约违反 | 生产者/消费者边界（第 5 章）+ 内存可见性（第 6 章） |
| `BCODE_*` | 交换/序列化失败 | 不支持的字节码版本；section/record 畸形；未知必需字段/操作码 | 字节码 v1 契约（第 17 章 §17.5.1） |

#### H.2.1 诊断质量契约

手册要求所有诊断 SHOULD 满足：确定性错误类别、确定性主消息形态、可执行上下文（期望 vs 实际）、可用时提供源码定位。

手册给的示例格式：

```text
LEGAL_UNSUPPORTED_TUPLE: tmatmul operand src1 has unsupported tuple
  expected: layout in {fractal_a, fractal_b}, dtype in {fp16, bf16}
  actual: layout=row_major, dtype=int8
  context: backend_profile=A3, op_loc=line 42
```

**读报错的顺序**：`expected` → `actual` → `context`。`expected` 告诉你合法集合，`actual` 告诉你哪里越界，`context` 告诉你是哪个后端画像（换画像可能就合法了）。

#### H.2.2 稳定性策略

- 错误类别标识在补丁版本内 MUST 稳定。
- 消息文案在 CI 快照中 SHOULD 尽量稳定。
- 若文案发生实质变化，发布说明 SHOULD 记录该变化。

**实践含义**：可以按错误类别写自动化处理；不要按消息文案写。

### H.3 架构层故障

| 故障 | 触发条件（以 TADD 为例） | 查什么 |
|---|---|---|
| `Fault_TileLegality` | 缺少 LB0；`B.IOT` 格式错误；出现 `B.IOR`/`B.IOS`；源形状或载体宽度不匹配；**源元素未定义**；不支持的 DataType；目的容量非法 | [MIRROR] 该指令页的 `Legality` 与 `Exceptions` 小节 |
| `Fault_BundleControl` | 头部命令位置或次数违规：`B.DATR` 出现在第一条主体指令之后、每块出现多次、或出现在 `B.IOR`/`B.IOT`/`B.IOS` 之后 | [MIRROR] `docs/block/attributes/B.DATR.md` |

**关键点**：这些故障在**产生目的效果之前**触发（preflight）。也就是说，失败时目的 Tile 没有被部分写入。

### H.4 编译期与运行期断言

#### H.4.1 `TASSIGN` 形式 2 的四个静态断言

| 断言 ID | 条件 | 不满足时的修复方向 |
|---|---|---|
| `SA-0351` | 内存空间存在（`capacity > 0`） | 换用有容量的 `TileType`；或确认编译标志没有把容量覆盖成 0 |
| `SA-0352` | Tile 可放入内存（`tile_size <= capacity`） | 减小 Tile 物理形状；或换更大的存储空间 |
| `SA-0353` | 地址未越界（`Addr + tile_size <= capacity`） | 降低起始地址；或减小 Tile |
| `SA-0354` | 地址对齐（`Addr % alignment == 0`） | 把地址对齐到 32B（该 `TileType` 的对齐要求） |

#### H.4.2 常见运行时断言

| 症状 | 断言内容 | 查什么 |
|---|---|---|
| TADD 报"有效行列不一致" | A2A3/A5/CPU_SIM 要求三个操作数运行时有效行列完全相同 | 第 3 章 §3.6.1；第 7A 章 §7A.3.2 |
| TLOAD/TSTORE 报"shape 必须大于 0" | 运行时源 shape 与 `dst.GetValidRow()/GetValidCol()` 必须大于 0 | 第 4 章 §4.7.1 |
| TROWSUM 报"有效行数不等" | `src.GetValidRow() == dst.GetValidRow()` | 第 9 章 §9.1.3 |
| TROWEXPAND 在 950 上报"有效行不等" | 950 断言 `srcValidRow == dstValidRow` 且两者非零 | 第 9 章 §9.2.3 |
| TMATMUL 报"累加器步幅不匹配" | `((m + 15) / 16) * 16 == TileRes::Rows` | 第 10 章 §10.3.3 |
| `pto.alloc_tile` 验证失败 | 静态 `v_row`/`v_col` 却传了 `valid_row`/`valid_col`（或动态却没传） | 第 15 章 §15.3 |
| Soft `SYNCALL` 卡死 | 参与核进出 barrier 的次数不一致 | 第 11A 章 §11A.3.3 |

### H.5 没有报错但结果不对

这是最难查的一类。按可能性从高到低排查：

| 顺序 | 检查项 | 症状特征 | 查什么 |
|---:|---|---|---|
| 1 | **有效区域外被当成有效数据** | 结果在边缘行列上出现垃圾值 | 填充语义默认是 `Null`（未定义），不是 0。第 3 章 §3.6；第 7B 章 §7B.3 |
| 2 | **物理形状与有效形状混用** | 归约/转置结果落在错误偏移 | 步长由物理形状决定，不由有效形状决定。第 3 章 §3.5.1 |
| 3 | **同步不足（RAW/WAR/WAW）** | 结果随运行变化、跨后端不一致 | 生产者/消费者边界。第 5 章 |
| 4 | **跨代理可见性未建立** | 另一个 Core 读到旧值 | `SYNCALL` 只给 barrier，不给可见性；需要事件 + `dcci`/`dsb`。第 6 章；第 11A 章 §11A.3.3 |
| 5 | **布局对不匹配但被接受** | 数据看起来"错位"而不是"乱码" | `TLOAD`/`TSTORE` 布局对。第 4 章 §4.7.1；第 10 章 §10.2 |
| 6 | **代际语义差异** | 在 A6 上对、A2/A3 上错（或反之） | 例如 `TSHRS` 的负标量。第 8 章 §8.3.3；第 14 章 §14.3.2 |
| 7 | **`tmp` 未按代际要求分配** | 归约/转置/量化结果异常 | 第 9 章 §9.1.4、§9.3.3；第 10 章 §10.5.3 |
| 8 | **Auto 模式下显式操作是空操作** | 写了 `TASSIGN`/`SYNCALL` 但行为像没写 | `__PTO_AUTO__`。第 7A 章 §7A.6；第 11A 章；第 12 章 §12.2.1 |
| 9 | **CPU_SIM 与硬件数值差异** | 仿真结果与硬件不逐位一致 | 累加顺序不同。第 9 章 §9.1.4 |
| 10 | **源元素本身未定义** | 结果在某些位置是垃圾值 | MIRROR 的合法性要求"源必须完全定义"。第 7B 章 §7B.3 |

**排查建议**：先做 1、2 两项（成本最低、命中率最高），再按 3→10 顺序。若涉及多核/多卡，直接跳到 4。

### H.6 五步调试流程（来自 MANUAL 07 §7.6）

按顺序走，不要跳步：

1. **结构正确性检查**：类型、元数、属性。
2. **合法域检查**：shape / layout / location 组合。
3. **同步检查**：依赖完备性。
4. **后端一致性检查**：画像约束。
5. **跨代表目标差分行为检查**：同一程序在不同目标上的行为差异。

第 1 步对应 `PARSE_*`/`STRUCT_*`，第 2 步对应 `LEGAL_*`，第 3 步对应 `ORDER_*`，第 4–5 步对应后端画像与一致性等级（第 17 章 §17.6）。

### H.7 什么时候该怀疑材料而不是你的代码

| 现象 | 可能原因 | 处理 |
|---|---|---|
| 两个页面（LIB 与 MIRROR）对同一件事说法不同 | 层次差异（架构接受集合 vs 实现检查） | 不是错误，按第 7A 章 §7A.7.1 的三层关系理解 |
| MIRROR 页面之间说法不一致 | 派生文档可能有过期内容 | 回到 ASL（`Normative ASL source`）判定 |
| LIB 页面与手册附录 B 模板章节不符 | LIB 页面未覆盖全部必需章节 | 用 MIRROR/ASL 补齐（第 7A 章 §7A.2） |
| 手册内部交叉引用编号不对 | 已知差异（如 MANUAL 02 §2.5 写"第 11 章"，实际是第 10 章） | 见附录 D 的"重要边界与差异" |
| 材料里根本没有依据 | 本地快照覆盖范围有限 | 写"本地材料未覆盖"，说明需要补哪一层；不要用常识补全 |

### H.8 维护说明

新增排查条目时：
1. 标明它属于哪一层（§H.1 的 ①–⑦）。
2. 给出可核对的依据路径。
3. 如果是"结果不对"类条目，按 §H.5 的顺序插入合适位置并说明排序理由。

---

## 附录 I 指令选择决策树

本附录解决一个具体问题：**我要做 X，该用哪条指令？**

用法：从 §I.1 的入口问题开始，按"是/否"往下走；找到候选指令后，**必须**去附录 B 查它的页面，再读页面确认约束（类型、布局、有效区域、代际）。

> **本附录只帮你缩小范围，不替代读指令页。** 候选指令的合法性永远以 [LIB] 页面与 [MIRROR]/[SPEC] 为准。
> 完整指令清单见 → 附录 B（141 个顶层页 + `comm/` 13 页）。

### I.1 入口：先分清你在哪一层

| 你的需求 | 去哪一节 |
|---|---|
| 把数据在 GM 与片上 Tile 之间搬运 | §I.2 搬运 |
| 对 Tile 做逐元素计算 | §I.3 逐元素 |
| 沿某个轴把多个元素压成一个值 | §I.4 归约 |
| 把一个值/一行/一列复制到更大区域 | §I.5 广播 |
| 改变元素的位置或排列（转置、抽取、插入、拼接） | §I.6 布局变换 |
| 做矩阵乘或矩阵-向量乘 | §I.7 矩阵 |
| 转换元素类型或量化 | §I.8 类型转换与量化 |
| 排序、随机数、初始化、打印 | §I.9 复杂操作 |
| 在同一个 Core 的 Cube 与 Vector 之间交换数据 | §I.10 核内通道 |
| 在多个 Core 之间汇合 | §I.11 核间同步 |
| 在多个 NPU 之间搬运或集合通信 | §I.12 NPU 间通信 |
| 把 Tile 绑定到确定的片上地址 | §I.13 资源绑定 |

### I.2 搬运（GM ↔ Tile）

| 需求 | 候选指令 | 关键约束 |
|---|---|---|
| 从 GM 读一块到 Tile | `TLOAD` | 元素**大小**相等；布局对匹配（ND→ND、DN→DN、NZ→NZ，Mat 另有跨布局路径）；运行时 shape 与有效行列 > 0 |
| 从 Tile 写一块到 GM | `TSTORE` | 源 Tile 位置必须是 `Vec`/`Mat`/`Acc`；布局对匹配；元素大小相同 |
| 提前预取（不阻塞） | `TPREFETCH` / `TPREFETCH_ASYNC` | 见页面 |
| 按索引从全局表取值 | `MGATHER`（+ `MGATHER_ADD`/`AND`/`CAS`/`DEC`/`EXCH`/`INC`/`MASK`/`MAX`/`MIN`/`OR`/`XOR` 变体） | 合并方式 `Coalesce::Row`/`Element`；越界策略 `GatherOOB::Clamp`/`Wrap`/`Undefined`；C++ 形式按 CPU/A2A3/950 分别定义 |
| 按索引把值写回全局表 | `MSCATTER`（+ `MSCATTER_ADD`/`AND`/`DEC`/`INC`/`MASK`/`MAX`/`MIN`/`OR`/`POPC`/`XOR` 变体） | 同上 |
| 累加器到 GM 的 fp 存储路径 | `TSTORE_FP` | 见页面；涉及 `FpTileData` 与 `STPhase` fp 别名 |

**决策要点**：
1. 先确认是"整块搬运"还是"按索引访存"——前者用 `TLOAD`/`TSTORE`，后者用 `MGATHER`/`MSCATTER`。
2. 搬运前先确认**布局对**。布局不匹配是 `TLOAD`/`TSTORE` 最常见的失败点。
3. 元素**大小**相等 ≠ 元素**类型**相等。

### I.3 逐元素（Tile-Tile 与 Tile-标量）

#### I.3.1 两个 Tile 之间

| 运算 | Tile-Tile | Tile-标量 / 立即数 |
|---|---|---|
| 加 | `TADD` | `TADDS` |
| 减 | `TSUB` | `TSUBS` |
| 乘 | `TMUL` | `TMULS` |
| 除 | `TDIV` | `TDIVS` |
| 取大 | `TMAX` | `TMAXS` |
| 取小 | `TMIN` | `TMINS` |
| 按位与 | `TAND` | `TANDS` |
| 按位或 | `TOR` | `TORS` |
| 按位异或 | `TXOR` | `TXORS` |
| 左移 | `TSHL` | `TSHLS` |
| 右移 | `TSHR` | `TSHRS` |
| 比较 | `TCMP` | `TCMPS` |
| 选择 | `TSEL` | `TSELS` |

#### I.3.2 单目与超越函数

| 运算 | 指令 |
|---|---|
| 绝对值 | `TABS` |
| 取负 | `TNEG` |
| 按位取反 | `TNOT` |
| ReLU | `TRELU` / `TPRELU`（带参数）/ `TLRELU`（Leaky ReLU，标量变体） |
| 倒数 | `TRECIP` |
| 平方根 / 倒数平方根 | `TSQRT` / `TRSQRT` |
| 指数 | `TEXP` |
| 对数 | `TLOG` |
| 幂 | `TPOW` / `TPOWS` |
| 取余 | `TREM` / `TREMS` |
| 浮点取模 | `TFMOD` / `TFMODS` |
| 乘加 | `TMADD` / `TMULA` / `TAXPY` |
| 按掩码选择 | `TPARTSEL` |

#### I.3.3 三个必须记住的差异

1. **标量类型来源不同**：`TADDS` 用**源** Tile 的 `DType`；`TSHRS` 用**目的** Tile 的 `DType`。不要互相外推。
2. **`TSHRS` 有代际语义差异**：A2/A3 与 950 只接受零和正标量；**A6 允许负标量并反转方向**（按 `|scalar|` 左移），64 位移位量按 `scalar & 63` 截断。
3. **不要从一条指令的约束外推到另一条**：例如 `TADDS` 页面明确要求行主序，`TSHRS` 页面没有给出同样的断言。

### I.4 归约（沿轴压成一个值）

| 需求 | 按行（每行一个结果） | 按列（每列一个结果） |
|---|---|---|
| 求和 | `TROWSUM` | `TCOLSUM` |
| 求积 | `TROWPROD` | `TCOLPROD` |
| 最大值 | `TROWMAX` | `TCOLMAX` |
| 最小值 | `TROWMIN` | `TCOLMIN` |
| 最大值索引 | `TROWARGMAX` | `TCOLARGMAX` |
| 最小值索引 | `TROWARGMIN` | `TCOLARGMIN` |
| 部分归约（Union） | `TPARTADD` / `TPARTMUL` / `TPARTMAX` / `TPARTMIN` / `TPARTARGMAX` / `TPARTARGMIN` | 同左 |

**决策要点**：
1. **"按行"= 每行一个结果（沿列求和）**，不是"沿行方向求和"。`TROWSUM` 的语义是 `dst[i,0] = sum_j src[i,j]`。
2. `TROWSUM`/`TTRANS` 等签名**要求显式传入 `tmp`**；`tmp` 是否被使用、需要多大按代际不同。
3. `TROWSUM` 的目的 Tile 可以是 ND 布局，或**列数严格为 1 的 DN 布局**。
4. CPU_SIM 上 `TROWSUM` 分 `A5` 与 `A2A3 兼容路径` 两条架构路径，类型集合与数值行为都不同（→ 第 9 章 §9.1.4）。

### I.5 广播（把一个值/一行/一列复制到更大区域）

| 需求 | 指令 |
|---|---|
| 把每行第 0 列广播到整行 | `TROWEXPAND` |
| 把每列第 0 行广播到整列 | `TCOLEXPAND` |
| 广播后做加/减/乘/除/取大/取小/指数差 | `TROWEXPANDADD` / `SUB` / `MUL` / `DIV` / `MAX` / `MIN` / `EXPDIF`；`TCOLEXPANDADD` / `SUB` / `MUL` / `DIV` / `MAX` / `MIN` / `EXPDIF` |
| 标量广播 | `TEXPANDS` |
| 广播后填充 | `TFILLPAD_EXPAND` |

**决策要点**：
- `TROWEXPAND` 取的是 `src[i, 0]`——**不是把整行复制过去**。
- A5 的源静态 `ValidCol` 必须为 1 或动态值 `-1`；单标量行广播应使用有效列数 1。

### I.6 布局变换（改变位置/排列）

| 需求 | 指令 |
|---|---|
| 转置 | `TTRANS` |
| 抽取子块 | `TEXTRACT` / `TEXTRACT_FP` |
| 插入子块 | `TINSERT` / `TINSERT_FP` |
| 拼接 | `TCONCAT` |
| 重排形状 | `TRESHAPE` |
| 交错 / 解交错 | `TINTERLEAVE` / `TDEINTERLEAVE` |
| 在 Tile 域内按索引收集/散布 | `TGATHER` / `TGATHERB` / `TSCATTER` |
| 填充 | `TFILLPAD` / `TFILLPAD_INPLACE` / `TFILLPAD_EXPAND` |
| 移动（含 fp 路径） | `TMOV` / `TMOV_FP` |
| IMG2COL | `TIMG2COL` |

**决策要点**：
- 布局变换不只改变元素排列，**还可能改变哪些元素仍然有效**（有效域映射）。读这类指令时同时看索引映射和有效区域。
- `TTRANS` 的 A2/A3 约束：源布局必须行主序；元素大小 1/2/4 字节；源/目的元素大小一致；`tmp` 大小按元素宽度、形状、路径计算。

### I.7 矩阵

| 需求 | 指令 |
|---|---|
| 矩阵 × 矩阵 | `TMATMUL` |
| 矩阵 × 矩阵（带累加） | `TMATMUL_ACC` |
| 矩阵 × 矩阵（带偏置） | `TMATMUL_BIAS` |
| 矩阵 × 矩阵（MX 量化） | `TMATMUL_MX` / `TMATMUL_MX_HIF4` |
| 矩阵 × 向量 | `TGEMV` |
| 矩阵 × 向量（带累加/偏置/MX） | `TGEMV_ACC` / `TGEMV_BIAS` / `TGEMV_MX` |

**决策要点**：
1. **操作数角色是硬约束**：`TileLeft::Loc == Left`、`TileRight::Loc == Right`、`TileRes::Loc == Acc`。
2. **累加器步幅约束**：`((m + 15) / 16) * 16 == TileRes::Rows`（`m = TileLeft::ValidRow`；TGEMV 的 `m = 1`）。间距对不上即使形状"看起来对"也会失败。
3. A2/A3 支持的四组 `(C, A, B)` 三元组：`(int32_t, int8_t, int8_t)`、`(float, half, half)`、`(float, float, float)`、`(float, bfloat16_t, bfloat16_t)`。
4. 950 布局要求更严格（Left `!isRowMajor` + `SFractal==RowMajor`；Right `isRowMajor` + `SFractal==ColMajor`；Acc `!isRowMajor` + `SFractal==RowMajor`）。
5. 运行时 `m/k/n` 必须在 `[1, 4095]`。

### I.8 类型转换与量化

| 需求 | 指令 |
|---|---|
| 元素类型转换（带舍入/饱和） | `TCVT` |
| 高精度 → 低精度量化（MX / INT8 仿射） | `TQUANT` / `TQUANT_DN` / `TQUANT_HIF4` |
| 反量化 | `TDEQUANT` |
| 设置量化标量/向量参数 | `SET_QUANT_SCALAR` / `SET_QUANT_VECTOR` |

**决策要点**：
- `TCVT` 有四种重载（是否显式给 `SaturationMode`、是否给 `tmp`）。**"接口里有 `tmp`"不等于"所有代际都使用它"**：CPU_SIM 接受但不访问存储；950 接受但不使用；A2/A3 只在特定转换中使用。
- `TQUANT` 的 MX 路径按 **32 元素**分组（依据是 [LIB]，不是 [MIRROR] 的 `mx-formats.md`）；INT8 路径是仿射量化，无分组，输入必须是 `FP32`。
- A2/A3 的 INT8 转换链是 `FP32 → S32 → FP32 → FP16 → INT8`（5 阶段，通过 `tmp`）；950 用原生广播 + 类型转换，无需 `tmp`。

### I.9 复杂操作

| 需求 | 指令 |
|---|---|
| 32 元素块排序（值+索引对） | `TSORT32` |
| 归并排序 | `TMRGSORT` |
| 直方图 | `THISTOGRAM` |
| 随机数 | `TRANDOM` |
| 初始化（常量/三角） | `TCI` / `TTRI` |
| 打印（调试） | `TPRINT` |

**决策要点**：
- `TSORT32`：按值**降序**，相同值索引小者优先；`dst` 存**值-索引对**（float 为 `R × 2C`，half 为 `R × 4C`）；3 参数形式要求 `validCol % 32 == 0`，4 参数形式通过 `tmp` 支持非 32 对齐尾部。底层 SFU 指令是 `VBS32`（`vbitsort`）。
- `TPRINT` 属于运行时与调试操作；对应的 IR 页面 `runtime_and_debug_ops.md` **没有**"实现检查"小节。

### I.10 核内通道（CV Pipe）

| 需求 | C++ | IR |
|---|---|---|
| 初始化 pipe | `TPipe` 模板参数声明 | `pto.aic_initialize_pipe` / `pto.aiv_initialize_pipe` |
| 生产者推送 | `TPUSH` | `pto.tpush_to_aiv` / `pto.tpush_to_aic` |
| 消费者弹出 | `TPOP` | `pto.tpop_from_aic` / `pto.tpop_from_aiv` |
| 消费后释放 | `TFREE` | `pto.tfree_from_aic` / `pto.tfree_from_aiv` |
| 分配全局槽位 | `TALLOC` | — |

**决策要点**：**普通 GM 读写、本地 Tile 计算或常规 `TLOAD`/`TSTORE` 通常不需要 CV Pipe。** 只有 Cube 与 Vector 需要结构化交换数据时才引入。两侧 `id`、方向（C2V/V2C）、条目类型、`split`/`nosplit` 必须一致；`pop` 后必须有匹配的 `free`。

> **命名澄清**：附录 B §B.3 的"核间通信"族（`TALLOC`/`TFREE`/`TPOP`/`TPUSH`）就是这些 CV Pipe 操作，**不是** NPU 间通信。

### I.11 核间同步

| 需求 | 指令 | 关键边界 |
|---|---|---|
| 跨核屏障（硬件路径） | `SYNCALL<SyncCoreType>()` | 只保证 barrier 到达；**不保证数据可见性** |
| 跨核屏障（软件路径） | `SYNCALL<Mode, CoreType>(gmWorkspace, usedCores)` | `gmWorkspace` 首次使用前必须清零；所有参与核必须以相同顺序、相同次数进入 |
| 生产者/消费者顺序（核内流水线） | `set_flag` / `wait_flag` | LIB 的实现层表达；架构要求是顺序与可见性 |
| 资源绑定（手动放置） | `TASSIGN` | **Auto 模式下是空操作** |

**决策要点**：
- `SYNCALL` 的参与者集合由 kernel 的编译与启动方式决定，**不由 `SYNCALL` 决定**。
- barrier 前后的跨核 GM 读写需要自行 `dcci` / `dsb`。
- auto 构建路径下 `SYNCALL` 是 no-op；CPU_SIM 下所有重载都是兼容性空操作。

### I.12 NPU 间通信（`docs/isa/comm/`，不在附录 B 的 141 页内）

| 需求 | 指令 |
|---|---|
| 本地写远端 | `TPUT` / `TPUT_ASYNC` / `TPUT_ASYNC_NOTIFY` |
| 远端读本地 | `TGET` / `TGET_ASYNC` |
| 一对多广播 | `TBROADCAST` |
| 多对一归约 | `TREDUCE` |
| 通信侧 gather / scatter | `TGATHER` / `TSCATTER` |
| 通知 / 测试 / 等待 | `TNOTIFY` / `TTEST` / `TWAIT` |

**决策要点**：
1. `TPUT`/`TGET` 都经 **UB staging**；staging Tile 必须预先在 UB 中分配；超出 UB Tile 容量时自动**二维滑动**。
2. `TGET_ASYNC` 立即返回 `AsyncEvent`，用 `AsyncSession`（`BuildAsyncSession<engine>()` 构建一次、复用）；**SDMA 只支持扁平连续一维**，URMA/RDMA 仅 950（NPU_ARCH 3510）且 URMA 要求 CANN Toolkit ≥ 9.1.0。
3. `TBROADCAST`/`TREDUCE` **只有根节点执行**；非根节点调用是未定义行为。
4. 乒乓形式要求 ping/pong Tile 类型和维度相同，且位于**不重叠的 UB 偏移**。

### I.13 资源绑定

| 需求 | 指令 |
|---|---|
| 运行时地址绑定（无编译时检查） | `TASSIGN(obj, addr)` |
| 编译时地址绑定（含 4 个 `static_assert`） | `TASSIGN<Addr>(obj)` |
| 设置 FMATRIX（IMG2COL 类） | `SETFMATRIX` |
| 设置 IMG2COL padding / 重复 | `SET_IMG2COL_PADDING` / `SET_IMG2COL_RPT` |

**决策要点**：
- 形式 2 的四个断言：SA-0351 内存空间存在、SA-0352 Tile 可放入、SA-0353 地址未越界、SA-0354 地址对齐。
- 容量与对齐由 `TileType` 决定（`Vec`→UB、`Mat`→L1、`Left`→L0A、`Right`→L0B、`Acc`→L0C、`Bias`→Bias、`Scaling`→FBuffer）。
- **Auto 模式（`__PTO_AUTO__`）下 `TASSIGN(tile, addr)` 是空操作。**

### I.14 选型后的必做检查

找到候选指令后，按这个顺序确认（每一步都能在附录 H 找到对应的报错形态）：

| # | 检查 | 依据 |
|---:|---|---|
| 1 | 元素类型是否一致？目标代际是否支持？ | [LIB] 该指令页"约束/实现检查" |
| 2 | Tile 位置（`TileType`）是否被该指令支持？ | 同上 |
| 3 | 布局（`blayout`/`slayout`/分形）是否满足？布局对是否匹配？ | 同上 |
| 4 | 有效区域：迭代域取谁的？运行时行列是否满足约束？ | 同上"有效区域"段 |
| 5 | 是否需要 `tmp`？大小与代际是否满足？ | 同上；第 9、10 章 |
| 6 | 域外元素是填充还是未指定？程序是否依赖域外值？ | [MIRROR] `State effects`；第 3 章 §3.10.2 |
| 7 | 同步：RAW/WAR/WAW 在哪里？Auto 还是 Manual？ | 第 5、12 章 |
| 8 | 跨代理可见性是否建立？ | 第 6 章；第 11A 章 §11A.3.3 |
| 9 | 代际：这是哪一代的约束？`A5`/`A6` 等代号是否有型号对应？ | 第 14 章 §14.2 |
| 10 | 关键断言来自 LIB 还是 MIRROR/ASL？ | 第 7B、16 章 |

### I.15 维护说明

新增指令或发现选型遗漏时：
1. 先确认该指令在 `docs/isa/` 顶层还是 `comm/` 子目录；
2. 更新本附录对应小节；
3. 如果是"两个指令容易混淆"，把区分要点写进该小节的"决策要点"；
4. 不要在本附录写具体代际的类型列表——那些属于指令页，会随版本变化。

---


---

## 全书维护约定

1. **单一事实源**：术语只在 `appendix/A-术语表.md`；指令索引只在 `appendix/B-指令索引.md`（脚本生成）；来源映射只在 `appendix/D-来源映射.md`。
2. **改章节先改导航**：章节号或标题变动时，同步 `README.md`、`00-导读.md`、`PLAN.md`、`KNOWLEDGE_GRAPH.md`、`appendix/D-来源映射.md`，然后重新运行本脚本。
3. **提交前跑校验**：`python tools/verify.py`。缺少外部快照时，依赖快照的检查显示 `SKIP`，应在准备快照后补跑。
4. **不引入材料未覆盖的知识**：材料未覆盖就写"本地材料未覆盖"，并在 `REVIEW_REPORT.md` 记录待核实来源。

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
