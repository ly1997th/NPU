# RISC-V 内容建设方案（v0）

- 日期：2026-12-03
- 状态：阶段 0 材料收集完成；教材第 0–4 章初稿完成；VCS/Verdi license 已修复，最小 VCS/FSDB/Verdi 流程已跑通
- 目标目录：`指令集教材/RISC-V/`

## 1. 定位

建设一套**中文、可复现、来源可追溯**的 RISC-V 处理器设计教材与实验，主线是：

> RV32I 基础 → 单周期 → 五级流水线 → 异常/CSR → 缓存与 SoC → 乱序执行 → 缓存一致性 → 分支预测

以开源 RTL 为主要阅读与实验对象，而不是写成一本 RISC-V ISA 手册。

与工作区已有内容的关系：

- 沿用 `指令集教材/PTO ISA/textbook/` 的 `PLAN + README + SOURCE_MAP + GLOSSARY + 固定章节模板` 范式；
- 沿用 `指令集教材/PTX/PTX官方学习材料清单.md` 的“逐条核验链接、版本、文件头”的纪律；
- ISA 契约以 RISC-V 官方 ratified spec 为准，教材只做解释与实现映射；
- 与 NPU 内容的分工：本目录讲通用处理器微架构，不展开 NPU 数据流/算子。

## 2. 现状与约束

| 项 | 现状 | 对计划的影响 |
|---|---|---|
| `指令集教材/RISC-V/` 目录 | 空 | 从零建立目录与材料基线 |
| 工作区范式 | 已有 PTO ISA 教材、PTX 材料清单、博客参考材料 | 复用模板与审计方法，不重复造轮子 |
| 操作系统 | Windows 11 + WSL2 Ubuntu 22.04 | 采集与仿真放在 WSL 中执行 |
| GitHub 可达性 | Windows Git Bash 访问 github.com 超时；WSL 内 `git ls-remote` 成功；codeload 极慢且易断 | 材料采集用 `raw.githubusercontent.com` 按固定 commit 拉取精选文件，不依赖完整 tarball/克隆 |
| EDA 工具 | WSL 已安装 Synopsys VCS/Verdi O-2018.09-SP2；license server 因 hostid 不匹配未启动；无 Verilator/Icarus | 用 VCS+Verdi 仿真；先解决 license。部分上游流程是 Verilator 专用，需要适配或仅阅读 |
| 交叉编译 | WSL 无 RISC-V GCC；apt 候选 `gcc-riscv64-unknown-elf` 10.2.0 | VCS 仿真本身不依赖 GCC；跑 riscv-tests/裸机程序时需要安装 |
| 书籍 | 受版权保护 | 只记录书目、章节映射与阅读建议，不复制正文/图 |

## 3. 目标与非目标

### 3.1 做

1. **材料基线**：每个候选材料核验 URL、许可证、最近提交、构建/仿真入口，固定 commit，形成 `MATERIALS.md` 与 `repos.lock.json`。
2. **教材正文**：18–22 章中文正文，按“概念 → RTL 映射 → 验证 → 性能”组织，每章附来源与版本。
3. **实验手册**：6 个实验，仿真优先；每个实验有可复现命令、验收标准和失败降级方案。
4. **来源映射**：章节级 `SOURCE_MAP.md`，关键断言可回溯到具体文件/提交/规范章节。
5. **审计**：链接、版本、术语、代码块、数字五类检查。

### 3.2 不做

- 不做 RISC-V ISA 全量参考手册；ISA 细节查官方 spec。
- 不覆盖所有开源核；每个专题只选一个主材料，其余作对照。
- 不把论文/README 的声称当作已复现结论；严格区分“已本地复现 / 已核验未复现 / 仅书目”。
- 不做 FPGA 上板流程；本项目只做仿真与源码阅读。
- 不复制教材正文、图表或受版权保护的代码。

## 4. 内容架构

```text
RISC-V/
├── README.md                 # 入口、阅读顺序、当前进度
├── PLAN.md                   # 本文件
├── MATERIALS.md              # 材料总表与核验记录
├── SOURCE_MAP.md             # 章节级来源映射
├── GLOSSARY.md               # 中英术语总表
├── materials/
│   ├── repos.lock.json       # URL + commit + license + 本地路径
│   ├── SMOKE_TESTS.md        # 每个仓库的最小可运行命令与结果
│   └── src/                  # 固定 commit 的浅克隆（仅入选仓库）
├── textbook/
│   ├── 00-导读.md
│   ├── part1-ISA与工具链/
│   ├── part2-单周期/
│   ├── part3-五级流水/
│   ├── part4-存储与系统/
│   └── part5-进阶微架构/
├── labs/
│   ├── lab0-环境与冒烟测试/
│   ├── lab1-单周期/
│   ├── lab2-五级流水与冒险/
│   ├── lab3-缓存/
│   ├── lab4-乱序执行/
│   ├── lab5-分支预测/
│   └── lab6-缓存一致性/
└── appendix/
    ├── A-术语表.md
    ├── B-指令与模块索引.md
    ├── C-实验手册.md
    ├── D-来源映射.md
    └── E-常见误解.md
```

## 5. 主线材料决策

### 5.1 决策表

| 教学阶段 | 主线材料 | 辅助材料 | 决策理由 |
|---|---|---|---|
| 单周期 → 五级流水 | **BASIC_RV32s**（`RISC-KC/basic_rv32s`） | CVW（`openhwfoundation/cvw`） | 按“微架构路线图”组织、分阶段提交、Verilog-2001、MIT、带完整 SoC/测试工程与开发日志；适合逐阶段读 diff |
| 五级流水对照 | **CVW / CORE-V Wally** | Harris 教材 | SystemVerilog 工程化写法、缓存/分支预测/MMU/Linux 全链路；体量大，作对照而非主线 |
| 乱序入门 | **3-Wide OOO**（`aritramanna/3-Wide-RISC-V-OOO-RV32-IM-Processor`） | EDA Playground | 代码小、可在 EDA Playground 直接跑，适合先建立 ROB/保留站/发射宽度的直觉；分支预测与状态恢复未完成，不能当完整核 |
| 乱序主读 | **RSD**（`rsd-devel/rsd`） | Konata | 多后端（Verilator/ModelSim/XSim，VCS 有后仿目标）、Apache-2.0、活跃维护、有流水线可视化；本项目优先 VCS，需为功能仿真适配文件列表 |
| 乱序对比 | **Procyon**、**SoomRV** | — | Procyon 有 Verilator+SystemC（VCS 需另配 TB）；SoomRV 有 TAGE、64 项 ROB、4 KiB cache，且提供 sv2v 后的 Verilog |
| 缓存一致性 | **Culsans**（`pulp-platform/culsans`） | CVA6、ACE 规范 | 目前最完整的开源 snoop-based MOESI/ACE 实现；带 CITS 集成测试。作为唯一主材料，不贪多 |
| 分支预测入门 | BASIC_RV32s 内建 2-bit 预测器 | — | 先理解预测器与 flush/恢复的耦合 |
| 分支预测评估 | gshare 论文（Research Square） | — | **仅作评估方法参考**：论文未找到公开 RTL 仓库，不能作为可运行实验材料 |
| 分支预测进阶 | **TAGE**（`aaronshappell/tage-predictor`） | 2Bor2C/tage（C++） | SystemVerilog、MIT；上游是 Verilator C++ testbench，VCS 需自建 SV TB 或只读 RTL；算法作者侧 Verilog 实现尚未定位到确切 URL |
| 规范与黄金模型 | **RISC-V ISA Manual** + **Spike** + **riscv-tests/RISCOF** | Sail（选读） | 弥补来料清单缺失：ISA 契约、指令级黄金模型、合规测试是教材与实验的验证底座 |

### 5.2 为什么把 BASIC_RV32s 作为主线

1. **渐进性**：37F（单周期）→ 43F（加 CSR）→ 46F（加异常）→ 46F_5SP（五级流水 + 2-bit 动态预测 + 冒险单元），每一步都有独立顶层，适合“读 diff 学微架构”。
2. **可验证**：仓库带 UART SoC、Dhrystone、开发日志与调试记录；论文报告 Artix-7 50 MHz、1.09 DMIPS/MHz（论文数据，本项目不做上板复现）。
3. **可读性**：纯 Verilog-2001、MIT，模块命名直白，适合作为第一份逐行精读的 RTL。
4. **可扩展**：后续 Lab 可在 46F_5SP 上增加 gshare、cache、性能计数器，形成“同一代码基线的渐进实验”。

### 5.3 为什么不是“收集越多越好”

- CVW、Culsans、SoomRV 都是完整工程，读透一个比收集五个半成品更有价值。
- 每个专题只设一个“主读”仓库，其他仓库只回答特定问题（例如“TAGE 怎么接 BTB”“ACE 通道怎么握手”）。
- 任何仓库在 Lab 0 冒烟测试失败，立即降级为“仅阅读”，不阻塞主线。

## 6. 章节规划（三批）

### 第一批：基础与五级流水（第 0–12 章）

| 章 | 主题 | 主源 | 实验 |
|---|---|---|---|
| 0 | 导读：材料层级、版本基线、如何读 RTL | 本目录 `MATERIALS.md` | Lab 0 |
| 1 | RISC-V 是什么：ISA、扩展、特权级、生态 | ISA Manual 第 1 章 | — |
| 2 | RV32I 指令编码与寻址 | ISA Manual 第 2 章 | 纸面译码练习 |
| 3 | 汇编、ABI、调用约定与裸机程序 | ISA Manual + GCC 文档 | 编译/反汇编 |
| 4 | 工具链、Spike 与合规测试 | Spike、riscv-tests | Lab 0 |
| 5 | 单周期数据通路：取指/译码/执行/访存/写回 | BASIC_RV32s 37F | Lab 1 |
| 6 | 控制单元、ALU 与立即数生成 | BASIC_RV32s 37F | Lab 1 |
| 7 | 单周期源码逐模块精读 | BASIC_RV32s 37F | Lab 1 |
| 8 | 验证方法：testbench、波形、自检测试 | BASIC_RV32s + riscv-tests | Lab 1 |
| 9 | 五级流水：阶段划分与流水线寄存器 | BASIC_RV32s 46F_5SP | Lab 2 |
| 10 | 数据冒险：forwarding 与 load-use stall | BASIC_RV32s hazard unit | Lab 2 |
| 11 | 控制冒险：分支/跳转、flush、静态预测 | BASIC_RV32s + CVW | Lab 2 |
| 12 | 异常、中断、CSR 与精确异常 | BASIC_RV32s 46F + ISA Manual | Lab 2 |

### 第二批：存储与系统（第 13–15 章）

| 章 | 主题 | 主源 | 实验 |
|---|---|---|---|
| 13 | 性能评估：CPI、IPC、DMIPS、瓶颈定位 | BASIC_RV32s Dhrystone + CVW | Lab 2 |
| 14 | 缓存基础：直接映射、组相联、替换与写策略 | CVW cache + 教材 | Lab 3 |
| 15 | SoC、总线、MMIO 与 UART（选读，仅仿真） | BASIC_RV32s SoC + CVW | — |

### 第三批：进阶微架构（第 16–20 章）

| 章 | 主题 | 主源 | 实验 |
|---|---|---|---|
| 16 | 乱序执行总览：ROB、保留站、重命名、推测 | 3-Wide OOO + RSD 文档 | Lab 4 |
| 17 | RSD 源码剖析：取指、调度、访存、提交 | RSD | Lab 4 |
| 18 | Procyon / SoomRV 对比：发射宽度、TAGE、访存 | Procyon、SoomRV | 阅读报告 |
| 19 | 分支预测进阶：gshare、TAGE、评估方法 | TAGE RTL + gshare 论文 | Lab 5 |
| 20 | 缓存一致性：MOESI、ACE、snoop 状态机 | Culsans + 论文 | Lab 6（选做） |

### 附录

- A 术语表（中英对照）
- B 指令与模块索引（RV32I 指令 → RTL 模块 → 测试）
- C 实验手册（Lab 0–6 的可复现命令）
- D 来源映射（章 → 文件/提交/规范章节）
- E 常见误解（如“流水线级数越多越快”“乱序一定比顺序快”）

## 7. 实验规划

| Lab | 目标 | 材料 | 验收标准 | 失败降级 |
|---|---|---|---|---|
| Lab 0 | 核验 VCS/Verdi、跑通 Spike 与 riscv-tests | VCS/Verdi + Spike | VCS 编译/仿真通过；Verdi 打开波形；`spike` 跑通裸机测试 | 只读 + 预编译 hex |
| Lab 1 | 跑通单周期核，改一条指令 | BASIC_RV32s 37F + VCS/Verdi | VCS 仿真通过；新增指令的 test 通过；Verdi 波形可解释 | 只读源码 + 纸面推演 |
| Lab 2 | 跑通五级核，制造/修复 load-use 冒险 | BASIC_RV32s 46F_5SP + VCS/Verdi | 对比修复前后波形与 CPI；Dhrystone 结果可复现 | 只做功能仿真 |
| Lab 3 | 缓存命中率与 CPI 对比 | CVW cache + BASIC_RV32s | 仿真通过；给出命中率、CPI 变化与替换/写策略解释 | 只读 CVW cache 源码 + 纸面推演 |
| Lab 4 | RSD VCS 功能仿真 + Konata 观察 | RSD（需适配 VCS 文件列表） | 仿真通过；能指出 ROB/保留站瓶颈 | 3-Wide EDA Playground 在线跑 |
| Lab 5 | TAGE 预测器 VCS 仿真与准确率 | aaronshappell/tage-predictor（需自建 SV TB） | VCS 测试通过；给出 trace 准确率 | 用 C++ 模型做 trace 级预研 |
| Lab 6 | Culsans 阅读/仿真 | Culsans | 能解释 MOESI 状态迁移与 ACE 通道；CITS 可选 | 只读论文 + RTL 状态机 |

**实验原则**：

- 只做仿真与源码阅读，不做 FPGA 上板。
- 每个实验先记录“最小可运行命令”，再谈改动。
- 任何性能数字必须附：工具版本、测试程序、编译选项、运行命令。
- 代码块标注来源；自写代码单独标注“本书实验代码”。

## 8. 执行批次与完成定义

### 阶段 0：材料核验与落盘

**动作**

1. 补齐/核验材料 URL 与 commit：3-Wide OOO、gshare 论文、TAGE 作者 Verilog、2025 中文实战教程（已完成或明确缺口）。
2. 对每个入选仓库核验：默认分支、HEAD commit、许可证、构建入口、测试入口、工具链。
3. 按固定 commit 下载精选源码快照，记录 commit 与体积；书籍只记书目（已完成）。
4. 核验 VCS/Verdi 安装与 license；安装 `gcc-riscv64-unknown-elf` 与 Spike。
5. 运行冒烟测试，写入 `materials/SMOKE_TESTS.md`。

**交付物**：`MATERIALS.md`、`materials/repos.lock.json`、`materials/SMOKE_TESTS.md`、`README.md`。

**完成定义（DoD）**

- 每个材料有 URL、许可证、commit/tag、角色、核验状态。
- BASIC_RV32s 至少一个单周期顶层 VCS 仿真通过，Verdi 能打开波形；Spike 能跑一条裸机程序。
- 失败仓库有明确降级结论，不留在“待定”状态。

### 阶段 1：第一批教材 + Lab 0–2

**动作**：写第 0–12 章；实现 Lab 0–2；每章跑通对应 RTL 引用。

**DoD**

- 每章有学习目标、先修、概念、RTL 映射、示例、练习、小结、来源表。
- 所有 RTL 文件名/信号名与固定 commit 一致。
- Lab 0–2 的命令可复制执行，结果与文档一致。
- 至少一次“破坏-观察-修复”的冒险实验记录。

### 阶段 2：第二批教材 + Lab 3

**动作**：写第 13–15 章；完成缓存实验；SoC 章节仅做仿真层面的阅读。

**DoD**

- 缓存实验给出命中率与 CPI 变化，命令可复现。
- SoC 章节明确“只做仿真/源码阅读，不涉及上板”。
- 性能章节的数字全部可复现；不可复现的论文数字标注来源与条件。

### 阶段 3：第三批教材 + Lab 4–6

**动作**：写第 16–20 章；跑通 RSD 与 TAGE；Culsans 以阅读为主，仿真选做。

**DoD**

- 乱序章节能画出“取指→重命名→调度→执行→提交”的信息流，并映射到 RSD 模块。
- TAGE 实验给出准确率与测试条件；不做综合/频率声明。
- Culsans 章节能解释 MOESI 状态迁移与 ACE 通道，不虚构信号名。

### 阶段 4：全稿审计

**动作**：链接检查、commit 校验、术语统一、代码块来源核对、数字复核。

**DoD**

- 每条实质性断言可回溯到 `SOURCE_MAP.md` 的条目。
- 所有外链在核验日可访问；失效链接有替代或删除记录。
- 术语表覆盖正文全部加粗术语；中英一致。
- 无“通常/可能”式模糊断言替代规范结论。

## 9. 质量与核验规则

### 9.1 来源层级

| 层级 | 用途 | 例子 |
|---|---|---|
| [SPEC] | ISA/特权级契约 | RISC-V ISA Manual、 ratified spec |
| [RTL] | 实现事实 | BASIC_RV32s、CVW、RSD、Culsans |
| [PAPER] | 设计动机、评估方法 | BASIC_RV32s 论文、Culsans 论文、gshare 论文 |
| [BOOK] | 教学组织、背景 | Harris、胡振波 |
| [BLOG] | 线索与补充 | 工作区 `参考材料/博客内容/` 中的中文架构文章 |

冲突时：`[SPEC] > [RTL] > [PAPER] > [BOOK] > [BLOG]`。实现与规范不一致时，明确写“实现如此，规范要求是……”，不调和。

### 9.2 状态标签

- ✅ **已本地复现**：命令跑通，输出/波形已记录。
- ◐ **已核验未复现**：URL/许可证/commit/README 已核验，但未本地构建。
- ○ **仅书目/线索**：仅有出版信息或搜索摘要，未拿到可运行材料。

正文中每个材料首次出现时标注状态；不用“据说”“应该可以”。

### 9.3 代码与数字纪律

- 代码块必须标来源：`[RTL] path:line` 或“本书实验代码”。
- 性能数字必须附：工具版本、测试程序、编译选项、运行命令、测量方法。
- 不虚构模块名、信号名、寄存器名、API。
- 书籍内容只做转述与章节映射，不逐段复制。

## 10. 来料核验结果与修正（2026-12-03）

### 10.1 已核验为真实存在

| 材料 | 核验结果 |
|---|---|
| Harris 等《RISC-V System-on-Chip Design》 | Elsevier/Morgan Kaufmann，2026 年出版，ISBN 978-0-323-99498-9；配套 CVW |
| Harris & Harris《数字设计和计算机体系结构（RISC-V版）》 | 机械工业出版社，2025-01，ISBN 978-7-111-76737-4 |
| 胡振波/芯来《手把手教你 RISC-V CPU（上）：处理器设计》 | 人民邮电出版社，2021-10，ISBN 978-7-115-56800-7；下册 2021-09，ISBN 978-7-115-56949-3 |
| BASIC_RV32s | `RISC-KC/basic_rv32s`，MIT，Verilog，116 stars，2026-02 仍更新；论文 arXiv 2510.15887 |
| CVW | `openhwgroup/cvw` 已重定向到 `openhwfoundation/cvw`，SHL-2.1，677 stars，2026-12 仍更新 |
| 3-Wide OOO | `aritramanna/3-Wide-RISC-V-OOO-RV32-IM-Processor`，Apache-2.0，32 stars，2025-08 更新；EDA Playground 链接存在 |
| RSD | `rsd-devel/rsd`，Apache-2.0，1224 stars，2026-11 仍更新；功能仿真支持 Verilator/ModelSim/XSim，VCS 有后仿目标；Konata 可视化 |
| Procyon | `0ctobyte/procyon`，MIT，12 stars，2023-04 最后更新；Verilator+SystemC；VCS 需另配 TB |
| SoomRV | `mathis-s/SoomRV`，MIT，260 stars，2026-11 仍更新；4-wide OOO、TAGE、sv2v Verilog |
| Culsans | `pulp-platform/culsans`，Solderpad，41 stars，2024-05 最后更新；MOESI/ACE、CVA6 |
| TAGE SystemVerilog | `aaronshappell/tage-predictor`，MIT，15 stars，2021-05 |
| gshare 论文 | Research Square，DOI 10.21203/rs.3.rs-10294495/v1，2026-07；Artix-7 xc7a100t |

### 10.2 来料需要修正/降级的地方

| 来料说法 | 核验结论 | 处理 |
|---|---|---|
| gshare 论文“代码和评估方法一并公开” | 未找到该论文的公开 RTL 仓库；检索到的 GitHub 项目均非该论文 | **降级为评估方法参考**，不作为可运行实验材料 |
| “TAGE 作者 Verilog 实现（约 20 stars）” | 聚合页提到该仓库，但未定位到确切 URL | 暂用 `aaronshappell/tage-predictor`；作者实现待补链 |
| “2025 中文实战教程（博客园/CSDN）” | 未定位到唯一原文 | 不列为依赖；如后续找到，仅作 [BLOG] |
| “BASIC_RV32s 是唯一以路线图组织” | 无法证实“唯一”；但确实是少数按阶段提交的教学框架 | 改为“目前检索到的最适合主线的一份”，不写“唯一” |
| 香山/BOOM 作为乱序学习材料 | 设计语言为 Chisel/Scala | 维持来料结论：仅作高性能组织阅读参考，不进设计主线 |

### 10.3 来料缺失、但教材必需的材料

| 材料 | 作用 | 处理 |
|---|---|---|
| RISC-V ISA Manual（ratified） | ISA/特权级契约 | 列为 [SPEC]，章节 1–3、12 的主源 |
| Spike | 指令级黄金模型 | Lab 0 必装；用于差分测试 |
| riscv-tests / RISCOF | 合规与自检测试 | Lab 0/1/2 的验收依据 |
| Sail RISC-V | 形式化黄金模型（选读） | 第 4 章“深入阅读”，不强制 |
| Konata | 乱序流水线可视化 | Lab 4 工具 |
| GTKWave / Surfer | 波形查看 | Lab 1/2 工具 |

## 11. 风险与对策

| 风险 | 影响 | 对策 |
|---|---|---|
| GitHub 在 Windows 侧不可达、codeload 极慢 | 无法完整克隆/更新 | 用 raw CDN 按固定 commit 下载精选文件；必要时用镜像但标注“镜像可能漂移” |
| VCS/Verdi license hostid 不匹配 | 无法 checkout license，仿真不能跑 | 将 license 绑定到 WSL 可见的 MAC（如 mirrored networking），或在有授权 MAC 的主机运行 license server；**不使用 keygen/伪造 license** |
| VCS O-2018.09 版本较旧 | 部分 SystemVerilog 新语法不支持 | 先用 BASIC_RV32s Verilog-2001 验证流程；新语法仓库降级为阅读或改用兼容写法 |
| CVW/Culsans 体量大、依赖多 | 构建可能失败 | 精选快照 + 只读优先；完整构建依赖缺失时降级为阅读，不阻塞主线 |
| 书籍不可获取 | 无法逐页对照 | 教材自包含；书籍只作章节映射与延伸阅读；不复制内容 |
| 进阶专题范围膨胀 | 写作周期失控 | 每专题一个主读仓库；Culsans 只读不仿真也可交付；Procyon/SoomRV 只做对比章 |
| 论文数字不可复现 | 误导读者 | 数字必须标注“论文声称”与实验条件；本地只报告自己跑出的数 |
| 版本漂移 | 章节引用失效 | `repos.lock.json` 固定 commit；每章来源表写 commit；审计阶段统一校验 |

## 12. 已确认事项（2026-12-03）

1. **放弃 E203 案例**：不再采集 E203/e200 相关材料，不设 E203 章节与 Lab。
2. **放弃 FPGA 条件**：不做上板流程；全部实验以仿真与源码阅读为准。
3. **先收集材料**：先执行材料核验与本地落盘，教材正文后置。
4. **仿真工具**：使用 Synopsys **VCS + Verdi**（已安装 O-2018.09-SP2）；不再以 Verilator/Icarus 为主。

## 13. 阶段 0 状态（2026-12-03）

**已完成**

1. 精选源码快照：11 个仓库、4,926 个文件、0 下载失败，落在 `materials/src/`；固定 commit 见 `materials/repos.lock.json`。
2. 公开论文/规范 PDF：5 份，落在 `materials/papers/`（含 ratified ISA 手册）。
3. 清单与说明：`MATERIALS.md`、`materials/repos.lock.json`、`materials/SMOKE_TESTS.md`、`materials/README.md`。
4. 教材第 0–8 章初稿：`textbook/00-导读.md`、`textbook/part1/01–04`、`textbook/part2/05–08`。
5. VCS/Verdi license 修复（WSL mirrored networking）；最小 VCS 仿真、FSDB、Verdi checkout 已通过。
6. 37F 版本解决：固定到 commit `5260df419896` 的历史快照 `materials/historical/basic_rv32s_5260df/`，VCS 编译/运行通过。

**待做**

7. 为 37F 历史快照写 VCS filelist 与 `run_vcs.sh`；安装 RISC-V GCC、Spike。
8. 写第 9–12 章（五级流水，以 `guidelines/clean_rtl/RV32I46F_5SP/` 为基线），再进入第 13–20 章。

材料已落盘；第 0–8 章初稿、VCS/Verdi 最小冒烟与 37F 单周期基线均已完成。下一步写第 9–12 章。
