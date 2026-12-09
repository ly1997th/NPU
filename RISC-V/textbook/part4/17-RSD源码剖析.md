# 第 17 章 RSD 源码剖析

## 17.1 学习目标

读完本章，你应该能：

1. 说出 RSD 的**完整流水线阶段**（比五级多得多）。
2. 解释 RSD 为什么把执行分成**四条独立后端**。
3. 读懂 `Core.sv` 的接口（IF）声明模式与模块例化。
4. 理解 RSD 的**推测执行 + 重放（replay）**机制。
5. 知道 RSD 的构建配置如何由 `MicroArch.toml` 生成。

**必做题**：§17.8 概念题 1、2、3、4；阅读题 1、2、3、4。

## 17.2 先修知识

- 第 16 章的乱序执行三机制（重命名、ROB、发射队列）。
- 第 11 章的分支预测。
- 第 14 章的缓存。

## 17.3 RSD 是什么

**RSD** 是一个 32 位 RISC-V 乱序超标量核（`../materials/src/rsd/README.md`）：

| 方面 | 规格 |
|---|---|
| ISA | RV32IMAF、Zicsr、Zifencei、Zba、Zicond；可选 Zicfilp |
| 特权级 | M/S/U（**无 MMU**） |
| 默认配置 | 2-wide 取指、最多 6-wide 发射、64 项 ROB |
| 语言 | SystemVerilog |
| 总线 | AXI4 |
| 目标平台 | Xilinx Zynq（Avnet Zedboard） |

> **注意 RSD 无 MMU**：它能跑 Zephyr 这类嵌入式 RTOS，但不能跑需要虚拟内存的完整 Linux。这一点与 SoomRV（第 18 章）形成对比——后者能启动 Linux。

### 17.3.1 与本书前几章的关系

| 核 | 章节 | 特点 |
|---|---|---|
| 37F | 第 5–8 章 | 单周期，无异常 |
| 5SP | 第 9–12 章 | 五级流水，顺序执行 |
| **RSD** | 本章 | 乱序超标量，多发射 |
| Procyon / SoomRV | 第 18 章 | 对比 |

## 17.4 流水线阶段

`Core.sv:70-105` 的接口声明揭示了完整流水线：

```systemverilog
// 取指侧
NextPCStageIF      npStageIF( clk, rst, rstStart );
FetchStageIF       ifStageIF( clk, rst, rstStart );
PreDecodeStageIF   pdStageIF( clk, rst );
DecodeStageIF      idStageIF( clk, rst );

// 前端
RenameStageIF      rnStageIF( clk, rst, rstStart );
ScheduleStageIF    scStageIF( clk, rst );

// 四条后端
IntegerIssueStageIF        intIsStageIF( clk, rst );
IntegerRegisterReadStageIF intRrStageIF( clk, rst );
IntegerExecutionStageIF    intExStageIF( clk, rst );

ComplexIntegerIssueStageIF        complexIsStageIF( clk, rst );
ComplexIntegerRegisterReadStageIF complexRrStageIF( clk, rst );
ComplexIntegerExecutionStageIF    complexExStageIF( clk, rst );

MemoryIssueStageIF        memIsStageIF( clk, rst );
MemoryRegisterReadStageIF memRrStageIF( clk, rst );
MemoryExecutionStageIF    memExStageIF( clk, rst );
MemoryTagAccessStageIF    mtStageIF( clk, rst );
MemoryAccessStageIF       maStageIF( clk, rst );

FPIssueStageIF        fpIsStageIF( clk, rst );
FPRegisterReadStageIF fpRrStageIF( clk, rst );
FPExecutionStageIF    fpExStageIF( clk, rst );

// 退休
CommitStageIF cmStageIF( clk, rst );
```

### 17.4.1 阶段总览

```text
前端（顺序）：
  NextPC → Fetch → PreDecode → Decode → Rename → Schedule
                                                    │
                        ┌───────────────────────────┼───────────────────────────┐
                        ▼                           ▼                           ▼
后端（乱序）：      Integer                    Complex Integer               Memory
                  Issue → RegRead → Exec      Issue → RegRead → Exec    Issue → RegRead → Exec
                        │                           │                    → TagAccess → Access
                        │                           │                           │
                        └───────────────────────────┼───────────────────────────┘
                                                    ▼
                                              Commit（按序退休）
```

| 阶段 | 文件 | 作用 |
|---|---|---|
| `NextPCStage` | `Pipeline/FetchStage/NextPCStage.sv` | 算下一条 PC（结合分支预测） |
| `FetchStage` | `Pipeline/FetchStage/FetchStage.sv` | 从 I$ 取指 |
| `PreDecodeStage` | `Pipeline/PreDecodeStage.sv` | 预译码（识别分支等） |
| `DecodeStage` | `Pipeline/DecodeStage.sv` | 完整译码 |
| `RenameStage` | `Pipeline/RenameStage.sv` | 寄存器重命名、分配 ROB 项 |
| `ScheduleStage` | `Pipeline/ScheduleStage.sv` | 送入发射队列 |
| `*IssueStage` | 各后端 | 从发射队列选指令 |
| `*RegisterReadStage` | 各后端 | 读物理寄存器堆 |
| `*ExecutionStage` | 各后端 | 执行 |
| `CommitStage` | `Pipeline/CommitStage.sv` | 按序退休 |

### 17.4.2 为什么分四条后端

| 后端 | 处理什么 | 为什么独立 |
|---|---|---|
| **Integer** | 简单整数运算（add/sub/逻辑/移位） | 延迟短（1 拍），可高发射 |
| **Complex Integer** | 乘除、复杂操作 | 延迟长（多拍），不阻塞简单指令 |
| **Memory** | load/store | 延迟不定（缓存缺失），需要 5 个阶段 |
| **FP** | 浮点运算 | 延迟长，且有独立寄存器堆 |

**核心思想**：把不同延迟的指令分到不同后端，**长延迟指令不会阻塞短延迟指令**。这是第 16 章"顺序执行浪费"问题的结构性解法。

Memory 后端比 Integer 多两个阶段（`TagAccess` + `Access`）——因为要访问缓存的 tag 阵列与数据阵列。

### 17.4.3 与五级流水的对照

| 五级流水（5SP） | RSD | 差异 |
|---|---|---|
| IF | NextPC + Fetch + PreDecode | 拆成 3 级 |
| ID | Decode + Rename + Schedule | 拆成 3 级，加重命名与调度 |
| EX | 四条后端的 Issue/RegRead/Exec | 按指令类型分流 |
| MEM | Memory 后端的 TagAccess + Access | 拆成 2 级 |
| WB | CommitStage | 改为按序退休 |

**五级 → RSD 约 14+ 级**，但每级逻辑更简单，频率可以更高。

## 17.5 接口（IF）声明模式

RSD 大量使用 SystemVerilog **interface**，这是它区别于 BASIC_RV32s 的重要风格差异。

```systemverilog
// Core.sv:70
NextPCStageIF npStageIF( clk, rst, rstStart );
```

`NextPCStageIF` 是一个 `interface`，在 `Pipeline/FetchStage/NextPCStageIF.sv` 中定义。所有阶段共享**一个 interface 实例**，阶段之间通过 interface 的 modport 通信。

**好处**：

| 好处 | 说明 |
|---|---|
| 信号集中 | 跨阶段信号都在 interface 里，不散落 |
| 编译期检查 | modport 声明读写权限，写错会报错 |
| 易于波形观察 | interface 是一层，信号名有规律 |

**代价**：初学者上手门槛高——**必须先读懂 interface 才能读懂数据流**。RSD 的每个阶段都有配套的 `*IF.sv` 文件。

## 17.6 推测执行与重放

### 17.6.1 推测什么

RSD 在三个层面做推测（`README.md`）：

| 层面 | 推测内容 | 失败后果 |
|---|---|---|
| 分支 | 方向与目标 | flush 后面的指令 |
| load | 能否提前执行（内存依赖） | 重放该 load |
| store | 数据何时可用 | 延迟 store 提交 |

### 17.6.2 重放（Replay）

RSD 的 `Scheduler/ReplayQueue.sv`：

```toml
# Replay queue entries.
replay_queue_entry_num = 20
```

**重放的触发**：推测的 load 执行完，发现它依赖的 store 其实还没写（或地址算出来后发现冲突）→ load 结果作废 → 重新执行。

**为什么用队列而不是直接重发？** 因为重放可能连锁——一条 load 重放会让依赖它的指令也失效，队列能批量处理。

### 17.6.3 恢复管理器

`Recovery/RecoveryManager.sv` 负责分支预测失败后的恢复：

```text
分支预测失败
    │
    ▼
RecoveryManager 通知：
  - RenameLogic：回滚 RMT 到该分支时的快照
  - ActiveList：从该分支位置截断
  - Scheduler：清空该分支之后的发射队列项
  - FetchUnit：重新取指
```

**关键**：RMT 必须能**回滚**。RSD 用 `RetirementRMT.sv`（退休映射表）保存"已退休的架构映射"，恢复时从它重建。

## 17.7 构建配置

### 17.7.1 MicroArch.toml → RTL

RSD 的微架构参数集中在 `Config/MicroArch.toml`，由生成器转成 SystemVerilog：

```bash
python3 Processor/Tools/ConfigGenerator/ConfigGenerator.py --rsd-root .
```

```toml
# MicroArch.toml:1-6
# Microarchitecture defaults shared by simulation and synthesis.
# Derived widths and tool/board macros remain in SystemVerilog.
# Changing settings still requires RTL verification for that configuration.
# Make regenerates the tracked outputs. Before launching tools directly, run:
# python3 Processor/Tools/ConfigGenerator/ConfigGenerator.py --rsd-root .
```

**这个设计的好处**：改一个参数不用手工改几十处 `localparam`。**代价**：生成器本身是黑盒，出问题时要看生成结果。

### 17.7.2 仿真器支持

`../materials/src/rsd/Processor/Src/Makefiles/` 下的构建文件：

| 文件 | 工具 |
|---|---|
| `Verilator.inc.mk` | Verilator（开源，最快） |
| `ModelSim.inc.mk` | ModelSim / QuestaSim |
| `XSimCore.inc.mk` | Xilinx Vivado 仿真器 |
| `VCS.mk` | Synopsys VCS |
| `Synplify.mk` / `Vivado.mk` | 综合 |

> **本书环境是 VCS，但 RSD 的 `VCS.mk` 是后仿（post-synthesis）而非功能仿真**，见 `SOURCE_MAP.md`。**RSD 的功能仿真本地未执行**，本章命令标「未运行（待补）」。

### 17.7.3 配置约束

`MicroArch.toml` 的注释明确了几条硬约束：

```toml
# Integer and FP physical register counts. Both must currently be equal,
# powers of two, and greater than the 32 architectural registers.
pscalar_num = 64
```

```toml
# Active-list (reorder buffer) entries. Must be a power of two.
active_list_entry_num = 64
```

```toml
# Instructions committed per cycle. Must be at least fetch_width for recovery.
commit_width = 2
```

| 约束 | 原因 |
|---|---|
| 物理寄存器数相等、2 的幂、大于 32 | 与索引位宽、FP/整数对称性有关 |
| ROB 项数为 2 的幂 | 环形指针用位运算回绕 |
| `commit_width >= fetch_width` | 恢复时需要快速排空 ROB |

**改配置前先读注释**——违反约束会在生成或综合阶段才报错，很难定位。

## 17.8 练习

> **必做题**：概念题 1、2、3、4；阅读题 1、2、3、4。参考答案见 `appendix/C-练习参考答案.md` 第 17 章。

### 概念题

1. `[基础]` RSD 的流水线有多少级？前端与后端各包含哪些阶段？
2. `[基础]` 为什么 RSD 要分四条后端（Integer / Complex Integer / Memory / FP）？
3. `[基础]` RSD 推测执行有哪三个层面？各自失败后怎么办？
4. `[基础]` 什么是重放（replay）？为什么需要重放队列而不是直接重发？
5. `[基础]` RSD 的 interface（IF）模式有什么好处与代价？
6. `[进阶]` Memory 后端为什么比 Integer 多两个阶段（TagAccess、Access）？
7. `[进阶]` 分支预测失败时，RSD 需要回滚哪些状态？为什么需要 `RetirementRMT`？
8. `[进阶]` `MicroArch.toml` 里 `pscalar_num` 为什么必须大于 32？
9. `[选做]` RSD 无 MMU，这对它能运行的软件有什么限制？与 SoomRV 对比。

### 纸面题

1. `[基础]` 一条 `add` 指令在 RSD 里走哪几个阶段？一条 `lw` 呢？列出来并对比。
2. `[进阶]` RSD 默认 2-wide 取指、最多 6-wide 发射、2-wide 退休。**为什么发射宽度可以大于取指宽度？** 这在什么情况下有收益？
3. `[进阶]` 若把 `active_list_entry_num` 从 64 改成 32，而 `fetch_width` 保持 2，平均每条指令执行 4 拍，ROB 会成为瓶颈吗？计算一下。
4. `[选做]` 画出一个 `lw` 从取指到退休在 RSD 各阶段的信号流（标注它在每个阶段做什么）。

### 阅读题

1. `[基础]` 打开 `../materials/src/rsd/Processor/Src/Core.sv`，找出所有 `*StageIF` 的例化，按前端/后端/退休分类。
2. `[基础]` 打开 `../materials/src/rsd/Processor/Config/MicroArch.toml`，找出四条后端相关的参数（`int_issue_width`、`enable_fp_pipe`、`enable_unified_muldiv_mem_pipe`、`enable_unified_ldst_mem_pipe`）。
3. `[进阶]` 列出 `../materials/src/rsd/Processor/Src/Pipeline/` 下的目录，说明四条后端各自的子目录。
4. `[进阶]` 打开 `../materials/src/rsd/Processor/Src/Scheduler/`，找出与重放相关的文件。
5. `[进阶]` 在 `../materials/src/rsd/Processor/Src/RenameLogic/` 下找出 `RMT.sv` 与 `RetirementRMT.sv`，说明两者分工。
6. `[选做]` 在 `../materials/src/rsd/Processor/Src/Makefiles/` 中找出 VCS 与 Verilator 的构建文件，说明 `VCS.mk` 的用途（提示：查 `SOURCE_MAP.md`）。

### 溯源题

1. `[基础]` 阅读 `../materials/src/rsd/README.md`，记录它支持的 ISA 扩展与特权级。
2. `[进阶]` 在同 README 找出"high-speed speculative instruction scheduler with a replay mechanism"的说明，对照 `Scheduler/` 目录。
3. `[选做]` 说明 RSD 的 `ConfigGenerator` 相比手工 `localparam` 的优劣，以及它在什么情况下会成为调试障碍。

## 17.9 本章小结

RSD 是 32 位乱序超标量核（RV32IMAF，无 MMU）。它的流水线远超五级：**前端 6 级**（NextPC → Fetch → PreDecode → Decode → Rename → Schedule）+ **四条独立后端**（Integer / Complex Integer / Memory / FP，各 3–5 级）+ **按序退休**。

**四条后端是关键设计**：把不同延迟的指令分开，长延迟指令（乘除、访存、浮点）不会阻塞短延迟指令。Memory 后端因缓存访问拆成 TagAccess + Access 两级。

RSD 大量使用 SystemVerilog **interface** 传递跨阶段信号——信号集中、编译期检查，但**初学者必须先读懂 interface 才能读懂数据流**。

推测执行有三个层面（分支、load、store），失败后靠 `ReplayQueue`（20 项）与 `RecoveryManager` 恢复。微架构参数集中在 `MicroArch.toml`，由 `ConfigGenerator` 生成 RTL，但**改配置前必须读注释里的硬约束**。

> **本地缺口**：RSD 的 `VCS.mk` 是后仿而非功能仿真；RSD 仿真本地未执行，本章命令标「未运行（待补）」。

## 术语增量表

本章新引入的术语（完整表见 `GLOSSARY.md`）：

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 后端 | Back End | 乱序核中执行指令的部分；RSD 有四条 | 第 17 章 |
| 前端 | Front End | 乱序核中取指、译码、重命名的部分 | 第 17 章 |
| 重放 | Replay | 推测执行失败后重新执行指令 | 第 17 章 |
| 接口 | Interface | SystemVerilog 的接口类型；RSD 用它传递跨阶段信号 | 第 17 章 |
| 退休映射表 | Retirement RMT | 保存已退休架构映射，用于恢复 | 第 17 章 |

## 本章来源与版本

| 内容 | 来源 |
|---|---|
| ISA、特性、默认配置 | `../materials/src/rsd/README.md` |
| 流水线阶段 | `../materials/src/rsd/Processor/Src/Core.sv:70-105` |
| 微架构参数与约束 | `../materials/src/rsd/Processor/Config/MicroArch.toml` |
| 阶段实现 | `../materials/src/rsd/Processor/Src/Pipeline/`（18 个文件，含四条后端子目录） |
| 重命名 | `../materials/src/rsd/Processor/Src/RenameLogic/`（9 个文件） |
| 调度与重放 | `../materials/src/rsd/Processor/Src/Scheduler/`（13 个文件） |
| 恢复 | `../materials/src/rsd/Processor/Src/Recovery/RecoveryManager.sv` |
| 构建 | `../materials/src/rsd/Processor/Src/Makefiles/` |

> **本地缺口**：RSD 仿真未执行；`VCS.mk` 是后仿目标。CVW/Culsans 子模块未递归采集，RSD 依赖的 AXI 子模块可能不完整。

版本：RSD `3ac575a1b997…`；[SPEC] 2026-11-09；教材修订 2026-12-07。
