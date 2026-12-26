# 第 12 章 异常、CSR 与精确异常

## 12.1 学习目标

读完本章，你应该能：

1. 区分**异常**（同步）与**中断**（异步）。
2. 说清精确异常的定义与它对流水线的要求。
3. 解释 CSR 的作用，列出 5SP 实现的 9 个 CSR 地址。
4. 读懂 `ExceptionDetector` 的三级检测与 `TrapController` 的状态机。
5. **回填第 5/6 章留下的边界**：misaligned 未接入、CSR 三处断链、非法指令无默认分支。

**必做题**：§12.10 概念题 1、2、3、5；纸面题 1、2；阅读题 1、2。

## 12.2 先修知识

- 第 9 章的流水线寄存器与 flush。
- 第 10、11 章的冒险处理。
- 第 1 章 §1.7 的特权级与 CSR 定位。
- **第 5 章 §5.8 与第 6 章 §6.8.1 的边界**（本章要修的就是它们）。

## 12.3 异常与中断

| | 异常（Exception） | 中断（Interrupt） |
|---|---|---|
| 触发源 | **当前指令**执行中检测到 | 外部事件（定时器、外设） |
| 时机 | 同步、可复现 | 异步、不可预测 |
| 例子 | `ecall`、`ebreak`、非法指令、非对齐访问 | 时钟中断、UART 接收中断 |
| 5SP 是否实现 | ✅ | ❌ 本书不展开 |

### 12.3.1 5SP 的异常类型

`trap.vh` 定义 8 种状态：

| 宏 | 值 | 含义 |
|---|---|---|
| `TRAP_NONE` | `3'b000` | 无异常 |
| `TRAP_EBREAK` | `3'b001` | `ebreak`（断点） |
| `TRAP_ECALL` | `3'b010` | `ecall`（环境调用） |
| `TRAP_MISALIGNED_INSTRUCTION` | `3'b011` | 取指地址非对齐 |
| `TRAP_MRET` | `3'b100` | `mret`（异常返回） |
| `TRAP_FENCEI` | `3'b101` | `fence.i`（指令流刷新） |
| `TRAP_MISALIGNED_STORE` | `3'b110` | store 地址非对齐 |
| `TRAP_MISALIGNED_LOAD` | `3'b111` | load 地址非对齐 |

> `TRAP_ILLEGAL_INSTRUCTION`（`4'b1000`）在源码中**被注释掉了**——5SP 未实现非法指令异常。这与 37F 的"译码器无 default"是同一类简化。

## 12.4 精确异常

### 12.4.1 定义

**精确异常（Precise Exception）**：异常发生时，

1. **异常点之前**的所有指令都已完成（写回）；
2. **异常点之后**的所有指令都已作废（不留任何架构副作用）；
3. 架构状态（寄存器、内存）与"顺序执行到异常点"完全一致。

### 12.4.2 为什么流水线需要它

五级流水里，一条指令可能在其任何一级触发异常：

```text
周期    IF      ID      EX      MEM     WB
 3     i3      i2      i1
 4     i4      i3      i2      i1      ← i1 在 MEM 级检测到非对齐 load
```

此时 `i2`、`i3`、`i4` 已经进入流水线。如果简单地"就地处理"：

- `i2` 可能已经改了寄存器（如果它在 WB 级）；
- `i3` 可能已经写了内存；
- 架构状态与"顺序执行到 `i1`"**不一致** → 无法恢复。

**精确异常要求**：必须让 `i1` 之前的指令完成、`i1` 之后的指令全部作废。`i2`/`i3`/`i4` 都在 `i1` 之后 → **全部 flush**。

### 12.4.3 5SP 的处理策略

`ExceptionDetector` 在 **ID / EX / MEM 三级**并行检测（`Exception_Detector.v:41-`）：

```verilog
reg ID_trapped;   reg [2:0] ID_trap_status;
reg EX_trapped;   reg [2:0] EX_trap_status;
reg MEM_trapped;  reg [2:0] MEM_trap_status;
```

**为什么三级都要检测？** 不同异常在不同的级才暴露：

| 异常 | 最早可检测的级 | 原因 |
|---|---|---|
| `ecall`/`ebreak`/`mret`/`fence.i` | **ID** | 只需看 opcode 与 funct3/imm |
| 非对齐取指 | **ID** | 目标地址在 ID 级已知 |
| 非对齐 load/store | **EX/MEM** | 需要 ALU 算出的地址 |

`trap_status` 选择最老的异常（MEM > EX > ID），因为老指令的异常优先处理。

### 12.4.4 flush 的范围

`Hazard_Unit.v:86-91` 的 `pth_done_flush` 分支：

```verilog
if (pth_done_flush) begin
    IF_ID_flush = 1'b1;
    ID_EX_flush = 1'b1;
    EX_MEM_flush = 1'b1;
    MEM_WB_flush = 1'b1;
end
```

**四级全部 flush**——这与分支预测失败（只 flush 两级，第 11 章 §11.6.3）不同。原因：异常要求精确性，任何在异常点之后的指令都必须作废。

## 12.5 CSR：控制状态寄存器

### 12.5.1 5SP 实现的 9 个 CSR

`CSR_File.v`（107 行）只实现了 9 个地址（`valid_csr_address`）：

| 地址 | 名称 | 复位值 | 读写 | 说明 |
|---|---|---|---|---|
| `0xF11` | `mvendorid` | `0x52564B43` | 只读 | 厂商 ID（"RVKC"） |
| `0xF12` | `marchid` | `0x34365335` | 只读 | 架构 ID（"46S5"） |
| `0xF13` | `mimpid` | `0x34364931` | 只读 | 实现 ID（"46I1"） |
| `0xF14` | `mhartid` | `0x52564330` | 只读 | 硬件线程 ID（"RKC0"） |
| `0x300` | `mstatus` | `0x00001800` | 只读* | 机器状态（MIE=1, MPP=3） |
| `0x301` | `misa` | `0x40000100` | 只读* | 支持的 ISA（RV32I） |
| `0x305` | `mtvec` | `0x00001000` | **可写** | 异常向量基址 |
| `0x341` | `mepc` | `0x00000000` | **可写** | 异常发生时的 PC |
| `0x342` | `mcause` | `0x00000000` | **可写** | 异常原因 |

> `mstatus`/`misa` 在 5SP 中是 `wire` 常量，只能读不能写。只有 `mtvec`/`mepc`/`mcause` 是 `reg`，可写。

### 12.5.2 CSR 访问的两拍时序

`CSR_File.v` 有一个值得注意的设计：**CSR 访问需要两拍**。

```verilog
// CSR_File.v:52-75（节选）
if (csr_access && !csr_processing) begin
    csr_ready = 1'b0;        // 第一拍：忙
end else if (csr_processing) begin
    csr_ready = 1'b1;        // 第二拍：就绪
end else begin
    csr_ready = 1'b1;
end
```

`csr_ready` 会拉低 `HazardUnit` 的停顿信号（`Hazard_Unit.v:95-100`）：

```verilog
end else if (!trap_done || !csr_ready) begin
    IF_ID_stall = 1'b1;
    ID_EX_stall = 1'b1;
    EX_MEM_stall = 1'b1;
    MEM_WB_stall = 1'b1;
end
```

**为什么需要两拍？** CSR 寄存器堆的读出与译码逻辑比通用寄存器堆更长，单拍难以收敛。5SP 选择"CSR 访问时整体停顿一拍"而非增加流水级。

> **注意**：这与第 10 章的 load-use 停顿是两套独立机制。CSR 停顿是**无条件**的（每次 CSR 访问都停），load-use 是**有条件**的。

### 12.5.3 异常处理流程

`TrapController`（`Trap_Controller.v`，212 行）是一个 10 状态的状态机：

```verilog
localparam  IDLE             = 4'b0000,
            WRITE_MEPC       = 4'b0001,
            WRITE_MCAUSE     = 4'b0010,
            READ_MTVEC       = 4'b0011,
            READ_MEPC        = 4'b0100,
            GOTO_MTVEC       = 4'b0101,
            RETURN_MRET      = 4'b0110,
            MEM_STANDBY      = 4'b0111,
            WB_STANDBY       = 4'b1000,
            RTRE_STANDBY     = 4'b1001,
            ECALL_MEPC_WRITE = 4'b1010;
```

**进入异常**的典型路径：

```text
IDLE ──(检测到异常)──▶ WRITE_MEPC ──▶ WRITE_MCAUSE ──▶ READ_MTVEC
                                                          │
                          ┌───────────────────────────────┘
                          ▼
                     GOTO_MTVEC ──▶ 跳到 mtvec 指向的地址
```

| 步骤 | 状态 | 做什么 | 写哪个 CSR |
|---|---|---|---|
| 1 | `WRITE_MEPC` | 记录异常发生时的 PC | `mepc` ← 异常指令的 PC |
| 2 | `WRITE_MCAUSE` | 记录异常原因 | `mcause` ← `trap_status` |
| 3 | `READ_MTVEC` | 读异常向量基址 | 读 `mtvec` |
| 4 | `GOTO_MTVEC` | 跳转到处理程序 | `trap_target` ← `mtvec` |

**返回**（`mret`）：

```text
RETURN_MRET ──▶ 读 mepc ──▶ 跳回 mepc 指向的地址
```

### 12.5.4 TrapController 的输出

| 输出 | 作用 |
|---|---|
| `trap_target` | 异常跳转目标，送给 `PCController`（最高优先级） |
| `csr_write_enable` / `csr_trap_address` / `csr_trap_write_data` | 写 CSR 的三要素 |
| `trap_done` | 异常处理完成（门控分支 flush，见第 11 章 §11.6.3） |
| `misaligned_instruction_flush` / `misaligned_memory_flush` | 分类 flush |
| `pth_done_flush` | **四级全 flush**（精确异常要求） |
| `standby_mode` | 等待流水线排空 |
| `ic_clean` | 指令缓存清理标志（`fence.i` 用） |
| `debug_mode` | `ebreak` 进入调试模式 |

## 12.6 回填第 5/6 章的边界

这是本章最重要的实践部分。第 5 章 §5.8 列出的边界，现在可以在 5SP 上对照：

### 12.6.1 misaligned 未接入 → 5SP 已实现

| | 37F | 5SP |
|---|---|---|
| `ByteEnableLogic.misaligned` | **输出悬空**（`RV32I37F.v:194-205` 未连接） | **接入 `ExceptionDetector`** |
| 非对齐 load/store | 静默：`write_mask=0`，写被丢弃 | **触发 `TRAP_MISALIGNED_LOAD/STORE`** |
| 非对齐取指 | `PCAligner` 静默清低 2 位 | **触发 `TRAP_MISALIGNED_INSTRUCTION`** |

**教训**：`misaligned` 信号在 37F 里已经算出来了，只是没接线。**"实现了但没接"和"没实现"在波形上表现完全不同**——37F 的非对齐 store 是"静默丢弃"，很容易被误认为正常行为。

### 12.6.2 CSR 三处断链 → 5SP 已修

第 6 章 §6.8.1 指出 37F 的 CSR 通路有**三处**断链。5SP 的修法：

| 断链 | 37F | 5SP |
|---|---|---|
| ① `csr_op` 未接 | `ControlUnit` 输出悬空 | **例化 `CSRFile`（`RV32I46F_5SP_Debug.v:339`）** |
| ② 写回 mux 无 `RF_WD_CSR` | 落 `default` → 0 | **写回 mux 增加 CSR 分支** |
| ③ `src_A`/`src_B` 不认 CSR 源 | 落 `else` → 0 | **多路器增加 CSR 源分支** |

**教训**：三处必须一起改。只接 `csr_op` 而不改写回 mux，CSR 读出的值仍然写不进寄存器堆——**这正是 37F 的实际状态**。

### 12.6.3 非法指令无 default → 5SP 仍未实现

| | 37F | 5SP |
|---|---|---|
| `InstructionDecoder` 的 `default` | ❌ 无 | ❌ 无 |
| 非法指令异常 | ❌ 无 | ❌ **无**（`TRAP_ILLEGAL_INSTRUCTION` 被注释掉） |

**这是 5SP 仍然存在的缺口。** 非法 opcode 会让译码器锁存（锁存器推断，第 6 章 §6.8.2）。

> **给你的实验建议**：写一条非法指令（如全 0），观察 37F 与 5SP 的行为。两者都会锁存，但 5SP 有 `flush` 机制，锁存状态可能被后续指令覆盖，表现与 37F 不同。

### 12.6.4 CSR 地址的符号扩展问题

第 7 章 §7.5.2 提到一个细节：`Immediate_Generator.v` 把 `OPCODE_ENVIRONMENT` 当 I 型做**符号扩展**：

```verilog
`OPCODE_JALR, `OPCODE_LOAD, `OPCODE_ITYPE, `OPCODE_FENCE, `OPCODE_ENVIRONMENT:
    imm = {{20{raw_imm[11]}}, raw_imm[11:0]};
```

但 **CSR 地址是 12 位无符号数**。地址 `0xF11`（`mvendorid`）的 `imm[11]=1`，符号扩展会变成 `0xFFFFF11`——**错**。

**修法**：CSR 指令的 `imm` 应做**零扩展**：

```verilog
`OPCODE_ENVIRONMENT: imm = {20'b0, raw_imm[11:0]};
```

5SP 的 `Hazard_Unit` 用 `EX_imm` 比较 CSR 地址（`Hazard_Unit.v:52-53`），所以这个符号扩展问题在 5SP 上同样存在。

## 12.7 常见错误

| 错误 | 后果 | 纠正 |
|---|---|---|
| 以为异常可以"就地处理" | 架构状态不一致，无法恢复 | 精确异常要求前序完成、后序作废 |
| 异常时只 flush 两级 | 后续指令的副作用残留 | **四级全 flush**（`pth_done_flush`） |
| **以为接上 `csr_op` 就能用 CSR** | **三处断链要一起修** | 还要改写回 mux 与 `src_A/src_B` |
| **把 CSR 地址做符号扩展** | **`0xF11` 变成 `0xFFFFF11`** | **CSR 地址是 12 位无符号，要零扩展** |
| 以为 `misaligned` 没算出来 | 以为要重新实现 | 37F 已算出，只是**没接线** |
| 以为 CSR 访问零代价 | 少算一拍 | 5SP 的 CSR 访问停顿 1 拍 |
| 以为 5SP 实现了非法指令异常 | 误判行为 | `TRAP_ILLEGAL_INSTRUCTION` 被注释掉，仍未实现 |
| 把 `mret` 当普通指令 | 异常无法返回 | `mret` 走 `RETURN_MRET` 状态，读 `mepc` 跳转 |
| 以为中断与异常处理相同 | 混淆同步/异步 | 中断异步，5SP 本书不展开 |

## 12.8 5SP 与 37F 的完整对比

| 能力 | 37F | 5SP |
|---|---|---|
| 指令集 | RV32I（40 条） | RV32I（40 条） |
| 流水线 | ❌ 单周期（变长） | ✅ 五级 |
| 数据旁路 | 不需要 | ✅ `ForwardUnit` |
| load-use 停顿 | 不需要（每个 load 占 2 拍） | ✅ 条件停顿 |
| 分支预测 | ❌ 无 | ✅ 2 位饱和计数器 |
| CSR | ❌ 三处断链 | ✅ 9 个 CSR |
| 异常检测 | ❌ 无 | ✅ ID/EX/MEM 三级 |
| 精确异常 | 不适用 | ✅ 四级全 flush |
| 非对齐访问 | ❌ 静默丢弃 | ✅ 触发异常 |
| 非法指令异常 | ❌ 无 | ❌ 仍无 |
| 中断 | ❌ 无 | ❌ 本书不展开 |

## 12.9 练习

> **必做题**：概念题 1、2、3、5；纸面题 1、2；阅读题 1、2。参考答案见 `appendix/C-练习参考答案.md` 第 12 章。

### 概念题

1. `[基础]` 异常与中断的区别是什么？各举两个例子。
2. `[基础]` 什么是精确异常？为什么流水线必须保证它？
3. `[基础]` 为什么异常处理要 flush 四级，而分支预测失败只 flush 两级？
4. `[基础]` 5SP 实现了哪 9 个 CSR？哪些可写、哪些只读？
5. `[基础]` 37F 的 CSR 通路有哪三处断链？5SP 分别怎么修的？
6. `[进阶]` 为什么 CSR 访问要停顿一拍？`csr_ready` 如何与 `HazardUnit` 配合？
7. `[进阶]` 37F 的 `ByteEnableLogic.misaligned` 已经算出来了但没接线。这在波形上与"没实现"有什么区别？
8. `[进阶]` 为什么 CSR 地址不能做符号扩展？举 `0xF11` 的例子。
9. `[选做]` 5SP 仍未实现非法指令异常。如果要补，需要改哪些地方？（提示：译码器、异常检测、trap 状态机三处）

### 纸面题

1. `[基础]` 5SP 的 `mtvec` 复位值是 `0x00001000`。若发生 `ecall`，`mepc` 记录什么？最终 PC 跳到哪里？
2. `[基础]` 读 `misa`（`0x301`）应返回什么值？据此判断 5SP 支持哪些扩展。
3. `[进阶]` 一条指令在 MEM 级检测到非对齐 load。此时 IF/ID/EX/MEM 四级各有一条指令。逐级说明哪些要 flush、哪些要完成，为什么。
4. `[进阶]` `ExceptionDetector` 为什么要在 ID/EX/MEM 三级都检测？只检测 MEM 级会漏掉什么？
5. `[选做]` 设计一个测试序列，验证 5SP 的精确异常：让异常点前后的指令都改同一个寄存器，观察最终值。

### 阅读题

1. `[基础]` 打开 `../materials/src/basic_rv32s/guidelines/clean_rtl/RV32I46F_5SP/CSR_File.v`，找出 `valid_csr_address` 的 9 个地址。
2. `[基础]` 在同文件找出 `csr_ready` 的逻辑，说明它为什么会拉低。
3. `[进阶]` 打开 `Exception_Detector.v`，找出 ID/EX/MEM 三级各自的检测条件，说明各类异常最早在哪一级被发现。
4. `[进阶]` 打开 `Trap_Controller.v`，找出 `WRITE_MEPC` → `WRITE_MCAUSE` → `READ_MTVEC` → `GOTO_MTVEC` 的状态转移。
5. `[进阶]` 打开 `Hazard_Unit.v`，对比 `branch_prediction_miss` 分支与 `pth_done_flush` 分支的 flush 范围。
6. `[选做]` 在 `RV32I46F_5SP_Debug.v` 中确认 `CSRFile` 与 `ExceptionDetector` 的例化位置，以及 `misaligned` 信号是否接入。

### 溯源题

1. `[基础]` 在 [SPEC] 特权架构章找到 `mstatus`/`misa`/`mtvec`/`mepc`/`mcause` 的定义与地址。
2. `[进阶]` 在 [SPEC] 中找到 `mret` 的语义，说明它与 `jalr` 的差别。
3. `[选做]` 说明 5SP 的 `misa = 0x40000100` 如何编码"RV32I"（提示：`MXL` 位与扩展位）。

## 12.10 波形观察点

> 5SP 的 VCS 仿真尚未执行，本节标「未运行（待补）」。以下为源码推导的预期现象。

| 观察对象 | 预期现象 | 对应小节 |
|---|---|---|
| `trap_status` | 异常时为 `trap.vh` 中某个非 0 值 | §12.3.1 |
| `ID_trapped`/`EX_trapped`/`MEM_trapped` | 异常最早出现的级为 1 | §12.4.3 |
| `pth_done_flush` | 异常时为 1，四级 `*_flush` 同时为 1 | §12.4.4 |
| `trap_handle_state` | 按 IDLE→WRITE_MEPC→…→GOTO_MTVEC 推进 | §12.5.3 |
| `csr_ready` | CSR 访问第一拍为 0，四级 `*_stall` 同时为 1 | §12.5.2 |
| `mepc` / `mcause` | 异常时分别记录 PC 与原因 | §12.5.3 |
| `trap_target` | 等于 `mtvec` 的值 | §12.5.4 |

## 本章小结

**异常**由当前指令触发（同步），**中断**由外部事件触发（异步）。精确异常要求异常点之前的指令全部完成、之后的全部作废——这在流水线里意味着**四级全 flush**（`pth_done_flush`），与分支预测失败的"只 flush 两级"不同。

5SP 实现了 9 个 CSR、8 种 trap 状态、`ExceptionDetector` 的三级检测与 `TrapController` 的 10 状态状态机。CSR 访问需要两拍，通过 `csr_ready` 拉低 `HazardUnit` 的停顿信号。

**本章回填了第 5/6 章的三条边界**：

1. `misaligned` 在 37F 已算出但未接线 → 5SP 接入 `ExceptionDetector`，非对齐访问触发异常而非静默丢弃；
2. CSR 三处断链（`csr_op`、写回 mux、`src_A/src_B`）→ 5SP 三处都修了，**必须一起改**；
3. 非法指令无 `default` → **5SP 仍未实现**（`TRAP_ILLEGAL_INSTRUCTION` 被注释掉），这是剩余缺口。

另外 `Immediate_Generator` 对 `OPCODE_ENVIRONMENT` 做符号扩展是错的（CSR 地址是 12 位无符号），5SP 同样存在这个问题。

## 术语增量表

本章新引入的术语（完整表见 `GLOSSARY.md`）：

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 异常 | Exception | 指令执行中检测到的同步事件 | 第 12 章 |
| 中断 | Interrupt | 与当前指令无关的异步事件 | 第 12 章 |
| 精确异常 | Precise Exception | 异常发生前的指令全部完成、之后的全部作废 | 第 12 章 |
| 陷入 | Trap | 异常或中断触发的控制权转移 | 第 12 章 |
| 异常向量 | Trap Vector | `mtvec` 指向的异常处理入口地址 | 第 12 章 |

## 本章来源与版本

源码基线：`../materials/src/basic_rv32s/guidelines/clean_rtl/RV32I46F_5SP/` 下的 `CSR_File.v`（107 行）、`Exception_Detector.v`（260 行）、`Trap_Controller.v`（212 行）、`Hazard_Unit.v`（110 行）、`RV32I46F_5SP_Debug.v`（719 行），commit `69f8f12cde96…`；`trap.vh` 来自 `../materials/src/basic_rv32s/guidelines/clean_rtl/headers/`。逐条断言与路径的对应关系见 `SOURCE_MAP.md` 第 12 章。

> 5SP 的 VCS 仿真尚未执行，本章命令标「未运行（待补）」。

版本：[RTL-5SP] `basic_rv32s` commit `69f8f12cde96…`；[SPEC] 2026-11-09；教材修订 2026-12-07。
