# 第 6 章 控制单元、ALU 与立即数

## 6.1 学习目标

读完本章，你应该能：

1. 把 opcode/funct3/funct7 翻译成控制信号：跳转、分支、ALU 源选择、寄存器写、存储器读写、PC 停顿。
2. 解释 ALUController 如何用 `funct7[5]` 区分 `add/sub`、`srl/sra`，用 `imm[10]` 区分 `srli/srai`。
3. 说明分支比较如何复用 ALU 的 SUB/SLT/SLTU 与零标志。
4. 追踪 `InstructionDecoder → raw_imm → ImmediateGenerator → imm` 的立即数重排与符号扩展。
5. 指出这份教学核的控制边界：**CSR 通路三处断链**、非法指令无默认分支、寄存器移位量未取低 5 位。

**必做题**：§6.10 控制表题 1、2；ALU 题 1、2；立即数题 1。

## 6.2 先修知识

- 第 2 章的 opcode/funct3/funct7 与立即数格式。
- 第 5 章的数据通路与 37F 顶层。

## 6.3 控制单元的输入与输出

历史快照中的 `ControlUnit`：

```verilog
// modules/Control_Unit.v:7-23
module ControlUnit (
    input read_done,
    input write_done,
    input [6:0] opcode,
    input [2:0] funct3,

    output reg jump,
    output reg branch,
    output reg [1:0] alu_src_A_select,
    output reg [2:0] alu_src_B_select,
    output reg [2:0] csr_op,
    output reg register_file_write,
    output reg [2:0] register_file_write_data_select,
    output reg memory_read,
    output reg memory_write,
    output reg pc_stall
);
```

控制信号的含义：

| 信号 | 作用 |
|---|---|
| `jump` | 无条件跳转（JAL/JALR） |
| `branch` | 条件分支（BEQ/BNE/BLT/BGE/BLTU/BGEU） |
| `alu_src_A_select` | ALU 的 A 端：`read_data1` / `pc` / 无 |
| `alu_src_B_select` | ALU 的 B 端：`read_data2` / `imm` / `shamt` / 无 |
| `csr_op` | CSR 操作码；37F 顶层未连接 |
| `register_file_write` | 是否写寄存器堆 |
| `register_file_write_data_select` | 写回来源：ALU/LOAD/LUI/JUMP |
| `memory_read` / `memory_write` | 数据存储器读/写 |
| `pc_stall` | 保持 PC，等待存储器/多周期操作 |

37F 顶层把 `write_done` 固定为 1（`RV32I37F.v:127-142`），所以 `ControlUnit` 的 `else` 分支不会走到；`read_done` 只用于 load 的 `pc_stall`。

## 6.4 opcode 级控制表

以 37F 的 `ControlUnit` 为准（`Control_Unit.v:25-344`）。原始表格有 11 列，这里拆成两张：先看数据通路怎么被驱动，再看存储器与 PC 怎么被控制。

### 6.4.1 数据通路控制

| opcode | jump | branch | ALU A | ALU B | 写寄存器 | 写回源 |
|---|---|---|---|---|---|---|
| LUI | 0 | 0 | 无 | 无 | 1 | `imm` |
| AUIPC | 0 | 0 | PC | imm | 1 | ALU |
| JAL | 1 | 0 | PC | imm | 1 | PC+4 |
| JALR | 1 | 0 | rd1 | imm | 1 | PC+4 |
| BRANCH | 0 | 1 | rd1 | rd2 | 0 | 无 |
| LOAD | 0 | 0 | rd1 | imm | 1 | LOAD |
| STORE | 0 | 0 | rd1 | imm | 0 | 无 |
| OP-IMM | 0 | 0 | rd1 | imm/shamt | 1 | ALU |
| OP | 0 | 0 | rd1 | rd2 | 1 | ALU |
| FENCE | 0 | 0 | 无 | 无 | 0 | 无 |
| SYSTEM | 0 | 0 | rd1/rs1 | CSR/无 | 1/0 | CSR |

### 6.4.2 存储器与 PC 控制

| opcode | 存储器读 | 存储器写 | pc_stall | 备注 |
|---|---|---|---|---|
| LUI | 无 | 无 | 0 | 不经 ALU，直接写回 `imm`（`RF_WD_LUI`） |
| AUIPC | 无 | 无 | 0 | ALU 算 `PC + imm` |
| JAL | 无 | 无 | 0 | ALU 算跳转目标 `PC + imm` |
| JALR | 无 | 无 | 0 | ALU 算 `rd1 + imm` |
| BRANCH | 无 | 无 | 0 | 不写寄存器，只产生 `branch_taken` |
| LOAD | 读 | 无 | `!read_done` | 等待同步读 |
| STORE | 无 | 写 | 0 | `write_mask` 由 funct3 决定 |
| OP-IMM | 无 | 无 | 0 | `SLLI/SRLI/SRAI` 的 B 端用 `shamt`（`{27'b0, imm[4:0]}`） |
| OP | 无 | 无 | 0 | — |
| FENCE | 无 | 无 | 0 | 37F 中等价于 NOP |
| SYSTEM | 无 | 无 | 0 | **数据通路在 37F 顶层未接，见 §6.8.1** |

### 6.4.3 这些控制信号是怎么推出来的

表格是结果，不是理由。以 `lw x5, 8(x6)` 为例走一遍推导：

1. **它要算什么？** 访存地址 = `x6 + 8`。所以 ALU 的 A 端必须是 `read_data1`（rs1 的值），B 端必须是 `imm`（8）。
2. **ALU 做什么运算？** 加法。所以 `ALUController` 对 LOAD 输出 `ADD`。
3. **结果去哪？** 地址送给 `DataMemory`，所以 `memory_read = 1`、`memory_write = 0`。
4. **写回什么？** 存储器读出的数据（经 `ByteEnableLogic` 扩展），所以写回源是 `RF_WD_LOAD`，且 `register_file_write = 1`。
5. **PC 怎么办？** 存储器同步读，数据下一拍才有，所以要 `pc_stall = !read_done`。
6. **要不要跳转/分支？** 不要，`jump = 0`、`branch = 0`。

其余 opcode 同理。**遇到不认识的 opcode，就按这六个问题逐个回答**，比背表格可靠得多。

## 6.5 ALUController

`ALUController` 把 opcode/funct3/funct7[5]/imm[10] 翻译成 4 位 `alu_op`（`ALU_Controller.v:8-158`）。

### 6.5.1 opcode 级映射

| opcode | ALU 操作 |
|---|---|
| AUIPC/JAL/JALR/LOAD/STORE | ADD（地址或 PC+imm） |
| BRANCH | BEQ/BNE → SUB；BLT/BGE → SLT；BLTU/BGEU → SLTU |
| OP-IMM | 见 6.5.2 |
| OP | 见 6.5.3 |
| SYSTEM | CSR：CSRRW/WI → BPA；CSRRS/SI → OR；CSRRC/CI → ABJ |
| 其他 | NOP |

### 6.5.2 OP-IMM

| funct3 | 指令 | ALU |
|---|---|---|
| 000 | ADDI | ADD |
| 001 | SLLI | SLL |
| 010 | SLTI | SLT |
| 011 | SLTIU | SLTU |
| 100 | XORI | XOR |
| 101 | SRLI/SRAI | `imm[10]=0` → SRL；`imm[10]=1` → SRA |
| 110 | ORI | OR |
| 111 | ANDI | AND |

### 6.5.3 OP

| funct3 | funct7[5]=0 | funct7[5]=1 |
|---|---|---|
| 000 | ADD | SUB |
| 001 | SLL | — |
| 010 | SLT | — |
| 011 | SLTU | — |
| 100 | XOR | — |
| 101 | SRL | SRA |
| 110 | OR | — |
| 111 | AND | — |

`funct7[5]` 就是 `funct7` 的第 5 位（从 0 开始数），即 `0100000` 与 `0000000` 的区别。

### 6.5.4 ALU 本体

`ALU.v:12-72` 实现：

- ADD/SUB/AND/OR/XOR；
- SLT：`$signed(src_A) < $signed(src_B)`；
- SLTU：无符号比较；
- SLL/SRL/SRA；
- ABJ：`src_B & ~src_A`（CSR clear 用）；
- BPA：直接输出 `src_A`（CSR write 用）；
- NOP：输出 0。

`alu_zero = (alu_result == 0)`（`ALU.v:71`），分支逻辑用它判断相等。

## 6.6 分支逻辑

`BranchLogic.v:11-40`：

| funct3 | 分支 | 条件 | 复用 |
|---|---|---|---|
| 000 | BEQ | `alu_zero` | SUB |
| 001 | BNE | `~alu_zero` | SUB |
| 100 | BLT | `~alu_zero` | SLT |
| 101 | BGE | `alu_zero` | SLT |
| 110 | BLTU | `~alu_zero` | SLTU |
| 111 | BGEU | `alu_zero` | SLTU |

为什么 `BLT` 用 `~alu_zero`？因为 ALU 算的是 `slt(rs1, rs2)`：结果为 1 表示小于，非零；结果为 0 表示不小于。

`BGE` 用 `alu_zero`：`slt` 结果为 0 表示 `rs1 >= rs2`（有符号）。

## 6.7 立即数：先重排，再扩展

### 6.7.1 译码器重排

`InstructionDecoder` 不直接输出原始指令位，而是把不同格式的立即数重排成 20 位 `raw_imm`：

| 类型 | `raw_imm` 组成 | 行号 |
|---|---|---|
| U | `instr[31:12]` | `Instruction_Decoder.v:19-27` |
| J | `{instr[31], instr[19:12], instr[20], instr[30:21]}` | `Instruction_Decoder.v:29-37` |
| I | `{8'b0, instr[31:20]}` | `Instruction_Decoder.v:39-47` |
| B | `{instr[31], instr[7], instr[30:25], instr[11:8]}` | `Instruction_Decoder.v:49-57` |
| S | `{8'b0, instr[31:25], instr[11:7]}` | `Instruction_Decoder.v:59-67` |

### 6.7.2 立即数生成器扩展

`ImmediateGenerator.v:9-30`：

| 类型 | 扩展 |
|---|---|
| I/S | `{{20{raw_imm[11]}}, raw_imm[11:0]}` |
| U | `{raw_imm, 12'b0}` |
| B | `{{19{raw_imm[11]}}, raw_imm[11:0], 1'b0}` |
| J | `{{11{raw_imm[19]}}, raw_imm[19:0], 1'b0}` |

验证一个例子：`beq x5, x6, 8` 的 B 型立即数：

- 原始：`imm[12]=0, imm[11]=0, imm[10:5]=000000, imm[4:1]=0100`
- 译码器 `raw_imm = {0, 0, 000000, 0100}`（12 位）
- 生成器：`{{19{0}}, 12'b...0100, 1'b0}` = 8
- `PCController`：`next_pc = pc + 8`

## 6.8 三个控制边界

### 6.8.1 CSR 通路的三处断链

`ControlUnit` 对 `OPCODE_ENVIRONMENT` 产生了完整的控制信号，但 **37F 顶层三处都没接**。也就是说，CSR 指令在这份核里**不是"部分可用"，而是一条数据通路都没有**。

| 断链 | 位置 | 后果 |
|---|---|---|
| ① `csr_op` 未连接 | `RV32I37F.v:127-142` 的 `ControlUnit` 例化没有 `.csr_op(...)` | 没有 CSR 文件，控制信号悬空 |
| ② 写回 mux 无 `RF_WD_CSR` 分支 | `RV32I37F.v:231-247` | `register_file_write_data_select = RF_WD_CSR` 落到 `default` → 写回 `32'b0` |
| ③ **`src_A`/`src_B` 多路器不认 CSR 源** | `RV32I37F.v:207-229` | `ALU_SRC_A_RS1`（`2'b11`）与 `ALU_SRC_B_CSR`（`3'b011`）都落到 `else` → 操作数恒为 `32'b0` |

第三条最容易被忽略。`Control_Unit.v:284-329` 确实为 CSR 指令设置了 `alu_src_A_select = ALU_SRC_A_RS1`（立即数型 CSR）或 `ALU_SRC_A_RD1`，以及 `alu_src_B_select = ALU_SRC_B_CSR`，但顶层的两个多路器**只处理**：

```verilog
// RV32I37F.v:207-229（节选）
if      (alu_src_A_select == `ALU_SRC_A_RD1) src_A = read_data1;
else if (alu_src_A_select == `ALU_SRC_A_PC)  src_A = pc;
else                                        src_A = 32'b0;   // ← RS1 落这里

if      (alu_src_B_select == `ALU_SRC_B_RD2)   src_B = read_data2;
else if (alu_src_B_select == `ALU_SRC_B_IMM)   src_B = imm;
else if (alu_src_B_select == `ALU_SRC_B_SHAMT) src_B = {27'b0, imm[4:0]};
else                                           src_B = 32'b0; // ← CSR 落这里
```

所以一条 `csrrw x5, mstatus, x6` 在 37F 上会：`src_A = 0`、`src_B = 0`、ALU 输出 0、写回 0 —— **`x5` 得到 0，CSR 状态毫无变化**。

> **修复提示**（第 12 章会做）：需要同时补 CSR 文件、接 `csr_op`、在写回 mux 加 `RF_WD_CSR` 分支、在两个 src mux 加 CSR 源分支。**四处缺一不可。**

### 6.8.2 非法指令无默认分支

`InstructionDecoder` 的 `case` 没有 `default`（`Instruction_Decoder.v:18-78`）。非法 opcode 时，`opcode/funct3/rs1/rs2/rd/raw_imm/funct7` 的输出保持上一次的值，综合会推断锁存器。规范要求非法指令触发异常；37F 没有实现。

### 6.8.3 寄存器移位量未取低 5 位

`ALU.v` 的移位：

```verilog
alu_result = src_A << src_B;
alu_result = src_A >> src_B;
alu_result = $signed(src_A) >>> src_B;
```

RISC-V 规定 `sll/srl/sra` 的移位量是 `rs2[4:0]`（5 位）。这份 RTL 直接用完整的 32 位 `src_B`：

- 如果 `rs2 < 32`，结果与规范一致；
- 如果 `rs2 >= 32`，Verilog 会按大移位处理（逻辑移位结果为 0），而规范要求只用低 5 位（相当于 `rs2 mod 32`）。

I 型移位通过 `shamt = {27'b0, imm[4:0]}` 避开了这个问题（`RV32I37F.v:224-226`）；R 型移位没有。写测试时要用 `rs2 >= 32` 的用例暴露它。

## 6.9 常见错误

| 错误 | 后果 | 纠正 |
|---|---|---|
| 把 `funct7[5]` 当成整个 funct7 | `sub/sra` 译码错误 | 只看第 5 位 |
| **以为 `srai` 是靠 `funct7` 区分的** | **I 型没有 funct7 字段** | **I 型移位看 `imm[11:5]`；`imm[10]=1` 是 SRAI** |
| **以为 `csr_op` 接上就能用 CSR** | **CSR 读写结果仍全是 0** | **共三处断链，`src_A/src_B` 也要改，见 §6.8.1** |
| 忽略 R 型移位量截断 | `sll/srl/sra` 在 rs2≥32 时错 | 规范要求 `rs2[4:0]`；RTL 未实现 |
| 分支比较用错 SLT/SLTU | 有符号/无符号分支错 | BLT/BGE 用 SLT；BLTU/BGEU 用 SLTU |
| 非法 opcode 当 NOP | 仿真出现锁存/X | 37F 无默认分支；需补异常 |
| **背控制表而不是推导** | **换个指令就不会了** | **按 §6.4.3 的六个问题逐个回答** |

## 6.10 练习

> **必做题**：控制表题 1、2；ALU 题 1、2；立即数题 1。参考答案见 `appendix/C-练习参考答案.md` 第 6 章。

### 控制表题

1. `[基础]` 填出 `addi x5, x6, -1` 的 `jump/branch/ALU A/ALU B/写寄存器/写回源/存储器/pc_stall`。
2. `[基础]` 填出 `lw x5, 8(x6)` 的同一张表。
3. `[基础]` 填出 `beq x5, x6, 8` 的同一张表。
4. `[进阶]` 填出 `jalr x1, 0(x5)` 的同一张表，并说明它与 `jal` 的差别。
5. `[进阶]` 不查表，用 §6.4.3 的六个问题推导 `sw x5, 8(x6)` 的控制信号。

### ALU 题

1. `[基础]` `sub x5, x6, x7` 的 `funct3/funct7[5]` 是多少？ALU 执行什么？
2. `[基础]` `srai x5, x6, 4` 的 `imm[10]` 是多少？ALU 执行什么？
3. `[基础]` `bltu x5, x6, 8` 用哪个 ALU 操作？为什么用 `~alu_zero`？
4. `[进阶]` `slli x5, x6, 40` 在 RV32I 下合法吗？汇编器会怎么处理？37F 会怎么执行？
5. `[进阶]` 构造一个 `rs2 >= 32` 的 R 型移位用例，说明 37F 与规范的差异（对照 §6.8.3）。

### 立即数题

1. `[基础]` 手动重排 `jal x1, 16` 的 J 型立即数，写出 `raw_imm` 与 `imm`。
2. `[基础]` 手动重排 `sw x5, 8(x6)` 的 S 型立即数，写出 `raw_imm` 与 `imm`。
3. `[进阶]` 手动重排 `bne x5, x6, -4` 的 B 型立即数，写出 `raw_imm` 与 `imm`，并确认符号扩展正确。
4. `[选做]` 说明为什么 `raw_imm` 叫 "raw" 但其实**已经重排过**——这个名字容易误解在哪里？

### 溯源题

1. `[基础]` 在 [SPEC] 第 2 章找到 `sll/srl/sra` 的移位量定义，确认是 `rs2[4:0]`。
2. `[基础]` 在 `../materials/historical/basic_rv32s_5260df/modules/Control_Unit.v` 中找到 `OPCODE_LOAD` 分支，记录 `pc_stall` 的表达式。
3. `[进阶]` 在同文件 `OPCODE_ENVIRONMENT` 分支中，找出 `alu_src_A_select` 的两种取值，说明它们分别对应哪类 CSR 指令。
4. `[选做]` 在 `RV32I37F.v:207-229` 逐行确认 `src_A`/`src_B` 多路器缺少哪些分支。

## 6.11 波形观察点

| 观察对象 | 预期现象 | 对应小节 |
|---|---|---|
| `alu_src_A_select` / `alu_src_B_select` | 随 opcode 变化；LUI 时两者都是 NONE | §6.4.1 |
| `alu_op` | OP-IMM 的 `srai` 与 `srli` 取值不同 | §6.5.2 |
| `alu_zero` + `branch_taken` | `beq` 时 `alu_zero` 直接等于 `branch_taken` | §6.6 |
| `src_A` / `src_B` | 执行 CSR 指令时**两者都是 0** | §6.8.1 |
| `raw_imm` → `imm` | B/J 型在 `imm` 的最低位补 0 | §6.7 |

## 本章小结

控制单元把 opcode/funct3 翻译成“谁来驱动数据通路”；ALUController 再把更细的 funct 翻译成 ALU 操作。立即数不是直接取指令位，而是先由译码器重排成 `raw_imm`，再由生成器统一符号扩展。37F 的控制有三处边界：CSR 未接、非法指令无默认、R 型移位量未截断；这些是第 8 章验证和第 12 章异常/CSR 的入口。

## 术语增量表

本章新引入的术语（完整表见 `GLOSSARY.md`）：

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 控制信号 | Control Signal | 控制单元输出的多路选择/写使能等信号 | 第 6 章 |
| 立即数重排 | Immediate Reassembly | 把打散的指令位重组成规范顺序 | 第 6 章 |
| 锁存器推断 | Latch Inference | 组合逻辑未覆盖所有分支时综合出锁存器 | 第 6 章 |

## 本章来源与版本

源码基线：`../materials/historical/basic_rv32s_5260df/`，commit `5260df419896`。逐条断言与路径的对应关系见 `SOURCE_MAP.md` 第 6 章。

版本：[RTL] `basic_rv32s` commit `5260df419896`（历史快照）；[SPEC] 2026-11-09；教材修订 2026-12-07。
