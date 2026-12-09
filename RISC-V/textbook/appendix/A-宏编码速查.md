# 附录 A 宏编码速查

> 本附录汇总 37F 用到的全部头文件宏定义。**读 `ALU.v` / `Control_Unit.v` / `RV32I37F.v` 时必须对照这张表**——正文为了可读性只提信号名，不逐条列编码值。
>
> 源码位置：`../materials/historical/basic_rv32s_5260df/modules/headers/`

## A.1 `opcode.vh` —— 操作码（7 位）

| 宏 | 值 | 类别 | 典型指令 |
|---|---|---|---|
| `OPCODE_LUI` | `7'b0110111` | `0x37` | `lui` |
| `OPCODE_AUIPC` | `7'b0010111` | `0x17` | `auipc` |
| `OPCODE_JAL` | `7'b1101111` | `0x6F` | `jal` |
| `OPCODE_JALR` | `7'b1100111` | `0x67` | `jalr` |
| `OPCODE_BRANCH` | `7'b1100011` | `0x63` | `beq/bne/blt/bge/bltu/bgeu` |
| `OPCODE_LOAD` | `7'b0000011` | `0x03` | `lb/lh/lw/lbu/lhu` |
| `OPCODE_STORE` | `7'b0100011` | `0x23` | `sb/sh/sw` |
| `OPCODE_ITYPE` | `7'b0010011` | `0x13` | `addi/slti/.../srai` |
| `OPCODE_RTYPE` | `7'b0110011` | `0x33` | `add/sub/.../and` |
| `OPCODE_FENCE` | `7'b0001111` | `0x0F` | `fence` |
| `OPCODE_ENVIRONMENT` | `7'b1110011` | `0x73` | `ecall/ebreak/csr*` |

> 共 11 个宏。注意 `OPCODE_ENVIRONMENT` 覆盖了 CSR 指令，但 **37F 顶层并未接 CSR 数据通路**（见第 6 章 §6.8.1）。

## A.2 `alu_src_select.vh` —— ALU 操作数来源

### A 端（2 位）

| 宏 | 值 | 含义 | 37F 顶层是否处理 |
|---|---|---|---|
| `ALU_SRC_A_NONE` | `2'b00` | `src_A = 0` | ✅（else 分支） |
| `ALU_SRC_A_RD1` | `2'b01` | `src_A = read_data1` | ✅ |
| `ALU_SRC_A_PC` | `2'b10` | `src_A = pc` | ✅ |
| `ALU_SRC_A_RS1` | `2'b11` | CSR 立即数型的 rs1 字段 | ❌ **落到 else → 0** |

### B 端（3 位）

| 宏 | 值 | 含义 | 37F 顶层是否处理 |
|---|---|---|---|
| `ALU_SRC_B_NONE` | `3'b000` | `src_B = 0` | ✅（else 分支） |
| `ALU_SRC_B_RD2` | `3'b001` | `src_B = read_data2` | ✅ |
| `ALU_SRC_B_IMM` | `3'b010` | `src_B = imm` | ✅ |
| `ALU_SRC_B_CSR` | `3'b011` | `src_B = CSR 读出的值` | ❌ **落到 else → 0** |
| `ALU_SRC_B_SHAMT` | `3'b100` | `src_B = {27'b0, imm[4:0]}` | ✅ |

> **两个 ❌ 是 CSR 通路断链的第三处**（第 6 章 §6.8.1）。`Control_Unit` 会输出这两个值，但 `RV32I37F.v:207-229` 的多路器不认，结果操作数恒为 0。

## A.3 `rf_wd_select.vh` —— 写回来源（3 位）

| 宏 | 值 | 含义 | 37F 写回 mux 是否处理 |
|---|---|---|---|
| `RF_WD_NONE` | `3'b000` | 不写回 | ✅（default → 0） |
| `RF_WD_LOAD` | `3'b001` | `byte_enable_logic` 扩展后的读数据 | ✅ |
| `RF_WD_ALU` | `3'b010` | `alu_result` | ✅ |
| `RF_WD_CSR` | `3'b011` | CSR 读出的值 | ❌ **落到 default → 0** |
| `RF_WD_LUI` | `3'b100` | `imm` | ✅ |
| `RF_WD_JUMP` | `3'b101` | `pc_plus_4_signal` | ✅ |

> `RF_WD_CSR` 是 CSR 断链的第二处。写回 mux 在 `RV32I37F.v:231-247`。

## A.4 `alu_op.vh` —— ALU 操作（4 位）

| 宏 | 值 | 运算 | 备注 |
|---|---|---|---|
| `ALU_OP_ADD` | `4'b0000` | `src_A + src_B` | 地址计算、PC+imm |
| `ALU_OP_SUB` | `4'b0001` | `src_A - src_B` | `beq/bne` 靠它的零标志 |
| `ALU_OP_AND` | `4'b0010` | `src_A & src_B` | — |
| `ALU_OP_OR` | `4'b0011` | `src_A \| src_B` | CSRRS/CSRRSI |
| `ALU_OP_XOR` | `4'b0100` | `src_A ^ src_B` | — |
| `ALU_OP_SLT` | `4'b0101` | `$signed(A) < $signed(B)` | `blt/bge` |
| `ALU_OP_SLTU` | `4'b0110` | `A < B`（无符号） | `bltu/bgeu` |
| `ALU_OP_SLL` | `4'b0111` | `src_A << src_B` | ⚠️ **未取低 5 位** |
| `ALU_OP_SRL` | `4'b1000` | `src_A >> src_B` | ⚠️ **未取低 5 位** |
| `ALU_OP_SRA` | `4'b1001` | `$signed(A) >>> src_B` | ⚠️ **未取低 5 位** |
| `ALU_OP_ABJ` | `4'b1010` | `src_B & ~src_A` | CSRRC/CSRRCI |
| `ALU_OP_BPA` | `4'b1110` | 直接输出 `src_A` | CSRRW/CSRRWI |
| `ALU_OP_NOP` | `4'b1111` | 输出 0 | 非法/未定义 opcode |

> **⚠️ 移位量的规范要求是 `rs2[4:0]`**（5 位），但 37F 的 `ALU.v:42-52` 直接用完整 32 位 `src_B`。`rs2 >= 32` 时结果与规范不符。详见第 6 章 §6.8.3。
>
> `ALU_OP_BPA`（`4'b1110`）与 `ALU_OP_NOP`（`4'b1111`）之间**没有** `4'b1011`~`4'b1101`——这些是未使用编码。

## A.5 `load.vh` / `store.vh` / `branch.vh` —— funct3

### LOAD（opcode `0x03`）

| 宏 | funct3 | 指令 |
|---|---|---|
| `LOAD_LB` | `3'b000` | `lb` |
| `LOAD_LH` | `3'b001` | `lh` |
| `LOAD_LW` | `3'b010` | `lw` |
| `LOAD_LBU` | `3'b100` | `lbu` |
| `LOAD_LHU` | `3'b101` | `lhu` |

### STORE（opcode `0x23`）

| 宏 | funct3 | 指令 |
|---|---|---|
| `STORE_SB` | `3'b000` | `sb` |
| `STORE_SH` | `3'b001` | `sh` |
| `STORE_SW` | `3'b010` | `sw` |

### BRANCH（opcode `0x63`）

| 宏 | funct3 | 指令 | ALU 操作 | 分支条件 |
|---|---|---|---|---|
| `BRANCH_BEQ` | `3'b000` | `beq` | SUB | `alu_zero` |
| `BRANCH_BNE` | `3'b001` | `bne` | SUB | `~alu_zero` |
| `BRANCH_BLT` | `3'b100` | `blt` | SLT | `~alu_zero` |
| `BRANCH_BGE` | `3'b101` | `bge` | SLT | `alu_zero` |
| `BRANCH_BLTU` | `3'b110` | `bltu` | SLTU | `~alu_zero` |
| `BRANCH_BGEU` | `3'b111` | `bgeu` | SLTU | `alu_zero` |

> 分支复用 ALU：`beq/bne` 用 SUB 的零标志；`blt/bge` 用 SLT；`bltu/bgeu` 用 SLTU。详见第 6 章 §6.6。

## A.6 `rtype.vh` / `itype.vh` —— funct3 与 funct7

### R 型（opcode `0x33`）

| funct3 | `funct7[5]=0` | `funct7[5]=1` |
|---|---|---|
| `3'b000` | `add` | `sub` |
| `3'b001` | `sll` | — |
| `3'b010` | `slt` | — |
| `3'b011` | `sltu` | — |
| `3'b100` | `xor` | — |
| `3'b101` | `srl` | `sra` |
| `3'b110` | `or` | — |
| `3'b111` | `and` | — |

> `ALUController` 只看 `funct7[5]`（第 5 位，从 0 数），不比较整个 `funct7`。见第 6 章 §6.5.3。

### I 型（opcode `0x13`）

| funct3 | 指令 | ALU | 备注 |
|---|---|---|---|
| `3'b000` | `addi` | ADD | — |
| `3'b001` | `slli` | SLL | `imm[11:5]` 必须为 0 |
| `3'b010` | `slti` | SLT | — |
| `3'b011` | `sltiu` | SLTU | — |
| `3'b100` | `xori` | XOR | — |
| `3'b101` | `srli`/`srai` | SRL/SRA | **`imm[10]` 区分** |
| `3'b110` | `ori` | OR | — |
| `3'b111` | `andi` | AND | — |

> **I 型没有 `funct7` 字段。** 区分 `srli`/`srai` 的是 `imm[10]`（即 `imm[11:5]` 的第 5 位），不是 `funct7`。见第 2 章 §2.6 与第 6 章 §6.5.2。

## A.7 `csr.vh` —— CSR 操作

| 宏 | funct3 | 指令 | ALU 操作 |
|---|---|---|---|
| `CSR_CSRRW` | `3'b001` | `csrrw` | BPA |
| `CSR_CSRRS` | `3'b010` | `csrrs` | OR |
| `CSR_CSRRC` | `3'b011` | `csrrc` | ABJ |
| `CSR_CSRRWI` | `3'b101` | `csrrwi` | BPA |
| `CSR_CSRRSI` | `3'b110` | `csrrsi` | OR |
| `CSR_CSRRCI` | `3'b111` | `csrrci` | ABJ |

> **37F 顶层未接 CSR 数据通路**，这些宏在 37F 上不产生任何效果（三处断链，见第 6 章 §6.8.1）。第 12 章会补上。

## A.8 速查：信号 → 宏 → 是否生效

| 你在波形里看到的 | 对应宏 | 37F 上是否生效 |
|---|---|---|
| `alu_src_A_select = 2'b01` | `ALU_SRC_A_RD1` | ✅ |
| `alu_src_A_select = 2'b11` | `ALU_SRC_A_RS1` | ❌ 落 0 |
| `alu_src_B_select = 3'b011` | `ALU_SRC_B_CSR` | ❌ 落 0 |
| `register_file_write_data_select = 3'b011` | `RF_WD_CSR` | ❌ 落 0 |
| `alu_op = 4'b1010` | `ALU_OP_ABJ` | ✅（但操作数是 0） |
| `csr_op = funct3` | — | ❌ 悬空 |

## 本附录来源与版本

全部宏定义取自 `../materials/historical/basic_rv32s_5260df/modules/headers/`（commit `5260df419896`），逐条与源码核对一致。

版本：[RTL] `basic_rv32s` commit `5260df419896`；教材修订 2026-12-07。
