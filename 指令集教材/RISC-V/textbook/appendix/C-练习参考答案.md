# 附录 C 练习参考答案

> 本附录给出第 1–12 章练习的答案或解题要点。
> **编码类答案均可用第 2 章 §2.11 的 `rv32i_codec.py` 复核**：`python rv32i_codec.py selftest`
> 标 `[选做]` 的题目给要点而非完整答案。

---

## 第 1 章 RISC-V 是什么

### 概念题

1. **ISA vs 微架构**：ISA 是软件可见的契约（指令、寄存器、异常行为）；微架构是某份实现如何做到它。例：RV32I 规定 `add` 的语义（ISA）；37F 用单周期数据通路实现它（微架构）。

2. **x0 的作用**：把"零"硬连线进寄存器堆，让 `nop`（`addi x0,x0,0`）、`mv`（`addi rd,rs,0`）、`neg`（`sub rd,x0,rs`）、`j`（`jal x0,label`）都能用一条真实指令表达，省掉专用编码与专用硬件。

3. **没有条件码**：比较结果直接写进寄存器（`slt`/`sltu`）或直接用于分支判断。好处是消除"标志位被谁改写"的依赖跟踪问题，乱序执行时不必重命名标志寄存器。

4. **CSR 不属于 RV32I**：§1.8 明确指出 CSR 指令属 Zicsr。若把 CSR 算进 RV32I 最小状态，就与"RV32I 不含 CSR 指令"自相矛盾。RV32I 最小状态 = 32 寄存器 + PC + 内存。

5. **哈佛 vs 冯·诺依曼**：哈佛把指令与数据分开存储；冯·诺依曼共用一个地址空间。37F 用两个独立数组（`Instruction_Memory`、`Data_Memory`），属哈佛结构。这使第 5 章可以独立分析取指与访存两条路径。

### 阅读题

1. `opcode.vh` 的 11 个宏见附录 A §A.1，与 §1.8 的九类指令对应（LOAD/STORE/BRANCH 各占一个 opcode）。

2. `RV32I37F.v` 中 `ProgramCounter`（`:74-79`）、`RegisterFile`（`:144-154`）、`ALU`（`:177-184`）三个例化。关系：PC 驱动取指；寄存器堆的 `read_data1/2` 送 ALU 的 `src_A/src_B`；ALU 结果可写回寄存器堆。

3. [SPEC] 第 2 章 "RV32I Base Integer Instruction Set" 列出 40 条指令，与 §1.8 一致。

4. `csr.vh` 定义 `CSR_NONE`/`CSR_CSRRW`/`CSR_CSRRS`/`CSR_CSRRC`/`CSR_CSRRWI`/`CSR_CSRRSI`/`CSR_CSRRCI` 共 7 个常量——37F 顶层未接 CSR 数据通路，这些不生效。

### 纸面题

1. `mul` → **M**；`csrrw` → **Zicsr**；`fence.i` → **Zifencei**；`add` → **RV32I**；`ecall` → **RV32I**。

2. 最小状态图：寄存器堆 ⇄ ALU ⇄ 内存；PC → 指令存储器 → 控制单元 → 上述各部分。

3. **若 x0 可写**：`nop`（`addi x0,x0,0`）会把 x0 改成 0 之外的值（若立即数非 0）；`j label`（`jal x0,label`）会破坏 x0；`mv rd, rs` 不再等价于复制。更根本的是：任何把 x0 当源操作数的指令（`beqz`=`beq rs,x0`、`neg`=`sub rd,x0,rs`）语义全变。

### 溯源题

1. [SPEC] 第 2 章（RV32I 基础整数指令集）。
2. BASIC_RV32s `README.md` 描述其支持 RV32I + Zicsr + 异常/中断的最小集合。
3. RISC-V 规范**同时定义**小端与大端，不强制小端。本书实现按小端。

---

## 第 2 章 RV32I 指令编码

### 编码题

| 题 | 汇编 | 机器码 |
|---|---|---|
| 1 | `addi x10, x0, 42` | `0x02A00513` |
| 2 | `lw x1, 0(x2)` | `0x00012083` |
| 3 | `sw x1, 4(x2)` | `0x00112223` |
| 4 | `bne x5, x6, -4` | `0xFE629EE3` |
| 5 | `jal x0, 8` | `0x0080006F` |
| 6 | `srai x5, x6, 4` | `0x40435293` |
| 7 | `lui x5, 0xDEADB` | `0xDEADB2B7` |

### 译码题

| 题 | 机器码 | 汇编 |
|---|---|---|
| 1 | `0x00A282B3` | `add x5, x5, x10` |
| 2 | `0x00532423` | `sw x5, 8(x6)` |
| 3 | `0x010000EF` | `jal x1, 16` |
| 4 | `0xFFF30293` | `addi x5, x6, -1` |
| 5 | `0x4042D293` | `srai x5, x5, 4` |
| 6 | `0x00000073` | `ecall` |

> 题 5 的解析：opcode=`0x13`（OP-IMM），`funct3=101`（右移），`imm[10]=1` → SRAI；shamt=`imm[4:0]`=4。

### 概念题

1. **B/J 不编码最低位**：分支与跳转目标必须 2 字节对齐（`imm[0]` 恒 0），省下一位可扩大偏移范围（B 型 ±4 KiB，J 型 ±1 MiB）。

2. **S 型拆立即数**：为了让 `rs1`/`rs2` 永远在 19:15/24:20，译码器不必为 store 重新定位寄存器字段。立即数只能填剩下的位。

3. **U 型低 12 位不存在**：`lui`/`auipc` 的语义就是"取高 20 位、低 12 位补 0"，所以低 12 位不需要编码。

4. **I 型移位靠 `imm[10]` 区分 SRLI/SRAI**：因为 `rd`/`rs1`/`funct3` 位置已固定，剩下 `imm[11:5]` 可用作"第 7 位功能码"。不给它叫 `funct7` 是因为 `funct7` 在规范里专指 R 型的 31:25 位。I 型移位只需要 5 位 shamt，`imm[11:5]` 有 7 位可用，足够区分两种右移。

5. **`jalr` 清最低位**：规范要求目标地址最低位清 0（`target = (rs1 + imm) & ~1`），因为指令地址必须 2 字节对齐。**37F 的 `PCAligner` 清的是低 2 位**（`{raw_next_pc[31:2], 2'b0}`），比规范更严格——非 4 字节对齐的目标会被静默对齐到 4 字节边界，而不是触发异常。这是教学简化（第 5 章 §5.5.1）。

### 阅读题

1. `rtype.vh`/`itype.vh`/`load.vh`/`store.vh`/`branch.vh` 的取值见附录 A §A.5、A.6。

2. `Instruction_Decoder.v:18-78` 的 `case (opcode)` 覆盖 11 个 opcode 中的 6 个分支组（U/J/I/B/S/R）；**无 `default`**（第 6 章 §6.8.2）。

3. `Immediate_Generator.v:10-29` 的五个分支见附录 A 与第 6 章 §6.7.2；**有 `default`**（输出 0）。

4. `test_code.mem` 前 6 行译码：`addi x1,x0,700` / `slli x2,x1,24` / `slti x3,x2,1` / `sltiu x4,x2,1` / `xori x5,x1,3` / `srli x6,x2,4`（可用脚本验证）。

---

## 第 3 章 汇编、ABI 与裸机

### 概念题

1. **`ra` 是 caller-saved 但非叶子函数要保存它**：caller-saved 意味着"调用者若需要就自己保存"。非叶子函数内部还会 `call` 别的函数，那次 `call` 会覆盖 `ra`，所以它必须在序言里把自己的 `ra` 存到栈上。

2. **`sp` 16 字节对齐**：ABI 规定，用于保证栈上的 `double`/向量类型自然对齐，也便于调试器与展开器（unwinder）按固定粒度回溯。

3. **`s0` vs `t0`**：`s0` 是 callee-saved，被调用函数若用必须在序言保存、尾声恢复，调用者可假设它跨调用不变；`t0` 是 caller-saved，被调用者可随意改写，调用者若需跨调用保留必须自己存。

4. **叶子函数不保存 `ra`**：它不调用别的函数，`ra` 不会被覆盖。失效情况：函数被中断/异常打断且处理程序需要 `ra`（裸机 M 模式下需谨慎），或未来改成非叶子。

5. **链接脚本 vs 37F**：不是文档错误，而是**适用对象不同**——`tutorials.md` 的地址空间对应 SoC/FPGA 版本；37F 单周期核只译码 `alu_result[11:2]`（4 KiB）且指令侧仅 39 字。见第 5 章 §5.8。

### 编写题

1. **`max3(a, b, c)`**（只用 a/t 寄存器，不用栈）：

```asm
# a0=a, a1=b, a2=c → a0=max
max3:
    mv   t0, a0          # t0 = a
    bge  t0, a1, 1f      # if a >= b skip
    mv   t0, a1          # t0 = b
1:  bge  t0, a2, 2f      # if max(a,b) >= c skip
    mv   t0, a2          # t0 = c
2:  mv   a0, t0
    ret
```

2. **`twice_add2(x, y)`**（非叶子，遵守 ABI）：

```asm
# a0=x, a1=y → a0 = 2*add2(x,y)
twice_add2:
    addi sp, sp, -16
    sw   ra, 12(sp)
    call add2            # a0 = x + y
    add  a0, a0, a0      # 乘 2（RV32I 无 mul）
    lw   ra, 12(sp)
    addi sp, sp, 16
    ret
```

> `add a0, a0, a0` 或 `slli a0, a0, 1` 都可以。**RV32I 没有 `mul`**（属 M 扩展）。

3. **递归版 `sum_to_n`**：

```asm
sum_to_n:
    addi sp, sp, -16
    sw   ra, 12(sp)
    sw   s0, 8(sp)
    mv   s0, a0          # s0 = n
    li   t0, 1
    bge  s0, t0, 1f      # if n >= 1 goto recurse
    li   a0, 0           # n <= 0 返回 0
    j    2f
1:  addi a0, s0, -1
    call sum_to_n        # a0 = sum_to_n(n-1)
    add  a0, a0, s0      # + n
2:  lw   s0, 8(sp)
    lw   ra, 12(sp)
    addi sp, sp, 16
    ret
```

4. **`strlen`**（要点）：用 `lbu` 而非 `lb`——`lb` 会把 `0x80` 以上的字节符号扩展成负数，导致比较出错。循环用 `beqz` 判零、`addi` 递增指针。

### 阅读题

1. `tutorials.md:154-165`：ROM `0x0000_0000`（64 KiB），RAM `0x1000_0000`（32 KiB）。**37F 不适用**，见第 5 章 §5.8.2。

2. `verify_dhrystone.md` 使用 `-march=rv32i -mabi=ilp32`（具体以该文件为准）。

3. `ret` = `jalr x0, 0(x1)`：`jalr` 把 `rs1 + imm` 作为目标并把 `PC+4` 写入 `rd`；`rd=x0` 故不保存返回地址，`rs1=x1`（`ra`）、`imm=0`。

4. `test_code.mem` 前 16 行主要使用 x1–x8（可用第 2 章脚本译码确认）。

### 纸面题

1. `sp = 0x1000_8000 - 32 = 0x1000_7FE0`
2. `ra` 存在 `28(sp)` → `0x1000_7FE0 + 28 = 0x1000_7FFC`
3. 32 是 16 的倍数，**满足** 16 字节对齐
4. **在 37F 上**：`0x1000_8000` 的 `alu_result[11:2]` = 0 → word 0；`0x1000_801C` 的 `[11:2]` = 7 → word 7。**这两个地址不是同一块存储**（0 与 7 不同），但 `0x1000_8000` 与 `0x1000_0000` **是**同一块（都落到 word 0）。第 3 章链接脚本的栈顶会与 `.data` 起点冲突。

---

## 第 4 章 仿真工具：VCS 与 Verdi

### 概念题

1. **VCS vs Verdi**：VCS 编译运行 RTL；Verdi 看波形与源码。编译要加 `-debug_access+all` 是因为默认编译会优化并丢弃调试信息，Verdi 就看不到信号名与源码的对应关系。

2. **`$readmemb` vs `$readmemh`**：前者读二进制（每行 32 个 `0`/`1`），后者读十六进制（每行 8 个 hex 字符）。**37F 全部三个存储器都用 `$readmemb`**（`Instruction_Memory.v:16`、`Data_Memory.v:19`、`RV32I37F_tb.v:19`）。

3. **`bin/vcs` 加了什么、没加什么**：只追加 `-LDFLAGS "-Wl,--no-as-needed /usr/local/lib/vcs_compat/libpthread_compat.so"`（解决 WSL 下 `pthread_yield` 链接问题）。**没加** Verdi PLI——FSDB 需要自己额外传 `-P`。

4. **为什么把 GCC/Spike 降为选读**：本地未安装，主路径因此不含"待安装"步骤，自学者当天就能动手。代价是失去"从 C 出发"与"差分测试"能力——但 37F 只有 39 字指令空间、4 KiB 数据空间，本来也跑不了编译出的 C 程序。

### 操作题

1. `vcs -ID` 应打印 O-2018.09-SP2。
2. 5 条指令的 `.mem`：每行必须是 32 个 `0`/`1` 字符，可带 `// 注释` 行。
3. 20 条指令覆盖 10 种运算：注意 `srai` 的 `imm[10]=1`、`sra` 的 `funct7[5]=1`。
4. 45 条指令在 37F 上：第 40 条起（`pc[31:2] >= 39`）`instruction` 返回 `32'b0`，译码器无 `default` → 输出锁存 → 寄存器不再更新，但 `pc` 继续递增。表现为"跑飞"。
5. FSDB 模板见 §4.7.3；标「未运行（待补）」。

### 溯源题

1. `SMOKE_TESTS.md` 第 3 节：最小 4 位计数器仿真，输出 `SMOKE_OK cnt=10 at 120000`。
2. `bin/vcs` 只有 `exec .../vcs -LDFLAGS "..." "$@"`。
3. `LM_LICENSE_FILE=27000@127.0.0.1`：WSL mirrored networking 后 `localhost` 解析为 `::1`，VCS 2018.09 的 license 客户端连不上；显式用 IPv4 规避。

---

## Lab 0

验收清单答案见 Lab 0 §11。关键数值：

- `x1` = `0x000002BC`（`addi x1, x0, 700`）
- `x2` = `0xBC000000`（`slli x2, x1, 24`）
- `$stop at time 410000`（410 ns）
- VCD 约 40 KiB

---

## 第 5 章 单周期数据通路

### 概念题

1. **`lw` 数据通路**：PC → 指令存储器 → 译码 → 寄存器堆读 `rs1` → ALU（`rs1 + imm`）算地址 → 数据存储器读 → `ByteEnableLogic` 符号扩展 → 写回 mux（`RF_WD_LOAD`）→ 寄存器堆写 `rd`。三个关键点：地址（`alu_result`）、读数据（`data_memory_read_data`）、写回（`register_file_write_data`）。

2. **分支复用 ALU**：`beq`/`bne` 用 SUB 的零标志（`a-b == 0` 即相等）；`blt`/`bge` 用 SLT（结果为 1 表示小于）。好处是省掉专用比较器。

3. **load 需要 `pc_stall`**：`DataMemory` 是同步读，`read_data` 在时钟沿后才有效。没有 `read_done` 握手的话，PC 会在数据还没到时就前进，写回拿到的是陈旧值。

4. **为什么第一拍的错误写入不影响结果**：第 1 拍 PC 被冻结，后续指令还没进译码，没有任何人读这个寄存器；等第 2 拍 PC 前进时，寄存器里已是正确值。**如果下一条指令恰好读同一寄存器**，它读到的是第 2 拍写入后的正确值——仍然没问题，因为 PC 在第 1 拍没动。

5. **39 与 36 的关系**：`Instruction_Memory.v:18-85` 硬编码 `data[0]`…`data[35]` 共 36 条；守卫取 39 留了 3 条余量供 testbench 的 `test_code.mem` 覆盖后使用。

### 阅读题

1. `RV32I37F.v:74-108`：`ProgramCounter`（`:74-79`）、`PCAligner`（`:81-84`）、`InstructionMemory`（`:105-108`）；另有 `PCController`（`:86-98`）与 `PCPlus4`（`:100-103`）。
2. `Control_Unit.v:176`：`pc_stall = !read_done;`
3. `Byte_Enable_Logic.v:48-103`：`write_mask` 由 `funct3`（决定宽度）与 `address[1:0]`（决定字节位置）共同决定。非对齐 `sh`/`sw` 时 `write_mask = 0`，写被丢弃。
4. `Instruction_Memory.v:89`：`if (pc[31:2] < 39)`；`:18-85` 硬编码 36 条（`data[0]`…`data[35]`）。
5. `Data_Memory.v:18-20` 用 `$readmemb("modules/initial_data.mem", memory)`；该文件全 0、1023 行，故 `memory[1023]` 未初始化（X）。

### 纸面题

**`pc=0x10`，`beq x5, x6, 8`，`x5==x6`**：

1. `imm` = 8
2. `branch_taken` = 1（`alu_zero=1`）
3. `next_pc` = `0x10 + 8` = `0x18`

**`pc=0x20`，`jal x1, 16`**：

4. `jump_target` = `0x20 + 16` = `0x30`
5. `x1` 写回 `pc + 4` = `0x24`
6. `next_pc` = `0x30`

**地址混叠**：

7. `0x1000_4008` 的 `[11:2]` = `0x002` → **word 2**。它与 `0x0000_0008`、`0x1000_0008`、`0x2000_0008` 等**都是同一块存储**（低 12 位相同）。
8. 栈顶 `0x1000_8000` → word 0；`.data` 起点 `0x1000_0000` → word 0。**两者混叠**，栈会踩掉 `.data` 的第一个字。

### 溯源题

1. [SPEC] 第 2 章 `jal`：`rd = PC + 4`；`PC = PC + imm`。
2. 历史快照 `README.md`：37F 支持 RV32I 基础指令集（40 条），不含 M/A/F/D/C。
3. [SPEC] 第 2 章：取指地址必须 2 字节对齐；非对齐取指触发 instruction-address-misaligned 异常。37F 的 `PCAligner` 静默对齐，不 trap。

---

## 第 6 章 控制单元、ALU 与立即数

### 控制表题

1. **`addi x5, x6, -1`**：`jump=0`、`branch=0`、ALU A=`rd1`、ALU B=`imm`、写寄存器=1、写回源=ALU、存储器=无、`pc_stall=0`。

2. **`lw x5, 8(x6)`**：`jump=0`、`branch=0`、ALU A=`rd1`、ALU B=`imm`、写寄存器=1、写回源=LOAD、存储器=读、`pc_stall=!read_done`。

3. **`beq x5, x6, 8`**：`jump=0`、`branch=1`、ALU A=`rd1`、ALU B=`rd2`、写寄存器=0、写回源=无、存储器=无、`pc_stall=0`。

4. **`jalr x1, 0(x5)`**：`jump=1`、`branch=0`、ALU A=`rd1`、ALU B=`imm`、写寄存器=1、写回源=PC+4、存储器=无、`pc_stall=0`。**与 `jal` 的差别**：ALU A 端是 `rd1`（`rs1`）而非 `pc`，跳转目标 = `rs1 + imm`。

5. **`sw x5, 8(x6)`**（按 §6.4.3 六问推导）：算什么？地址 = `x6 + 8` → ALU A=`rd1`、B=`imm`；什么运算？ADD；结果去哪？数据存储器 → `memory_write=1`；写回什么？不写寄存器（`register_file_write=0`）；PC？不需要停顿（`pc_stall=0`）；跳转？否。

### ALU 题

1. **`sub x5, x6, x7`**：`funct3=000`、`funct7[5]=1`（`funct7=0100000`）；ALU 执行 SUB。
2. **`srai x5, x6, 4`**：`imm[10]=1`（`imm[11:5]=0100000`）；ALU 执行 SRA。
3. **`bltu x5, x6, 8`**：用 SLTU。`~alu_zero` 是因为 `sltu` 结果为 1 表示 `rs1 < rs2`（即分支成立），非零；结果为 0 表示不小于。
4. **`slli x5, x6, 40`**：RV32 下**不合法**（shamt 只能 5 位，最大 31）。汇编器会报错或截断（取决于实现）。37F 的 `shamt = {27'b0, imm[4:0]}` 会把 40 截成 `40 & 0x1F = 8`。
5. **`rs2 >= 32` 的 R 型移位**：如 `sll x5, x6, x7` 且 `x7 = 32`。规范要求移位量取 `rs2[4:0]` = 0，结果应为 `x6`；37F 的 `ALU.v:42-52` 用完整 32 位 `src_B`，`src_A << 32` 在 Verilog 中结果为 0。**两者不符。**

### 立即数题

1. **`jal x1, 16`**：`imm=16=0b10000`。J 型：`imm[20]=0`、`imm[10:1]=0000001000`、`imm[11]=0`、`imm[19:12]=0`。
   `raw_imm = {instr[31], instr[19:12], instr[20], instr[30:21]}` = `{0, 00000000, 0, 0000001000}`（20 位）
   `imm = {{11{raw_imm[19]}}, raw_imm[19:0], 1'b0}` = 16

2. **`sw x5, 8(x6)`**：`imm=8=0b1000`。S 型：`imm[11:5]=0000000`、`imm[4:0]=01000`。
   `raw_imm = {8'b0, instr[31:25], instr[11:7]}` = `{8'b0, 0000000, 01000}`（20 位）
   `imm = {{20{raw_imm[11]}}, raw_imm[11:0]}` = 8

3. **`bne x5, x6, -4`**：`-4` 的 13 位补码 = `1_1111_1111_1100`。`imm[12]=1`、`imm[11]=1`、`imm[10:5]=111111`、`imm[4:1]=1110`、`imm[0]=0`。
   `raw_imm = {instr[31], instr[7], instr[30:25], instr[11:8]}` = `{1, 1, 111111, 1110}`（12 位）
   `imm = {{19{raw_imm[11]}}, raw_imm[11:0], 1'b0}` = `{{19{1'b1}}, 12'b1111_1111_1110, 1'b0}` = `-4` ✓

4. **`raw_imm` 的命名**："raw" 指的是**尚未符号扩展**，不是"原始指令位"。它其实已经由 `InstructionDecoder` 重排成规范顺序了。这个名字容易让人误以为它就是 `instr[31:12]` 之类的原始切片。

### 溯源题

1. [SPEC] 第 2 章：`sll/srl/sra` 的移位量是 `rs2[4:0]`（低 5 位）。
2. `Control_Unit.v:176`：`pc_stall = !read_done;`
3. `Control_Unit.v:284-329`：`funct3` 为 `CSR_CSRRW`/`CSR_CSRRS`/`CSR_CSRRC` 时 `alu_src_A_select = ALU_SRC_A_RD1`；为 `CSR_CSRRWI`/`CSR_CSRRSI`/`CSR_CSRRCI`（立即数型）时 `alu_src_A_select = ALU_SRC_A_RS1`。
4. `RV32I37F.v:207-229` 缺少 `ALU_SRC_A_RS1`（A 端）与 `ALU_SRC_B_CSR`（B 端）分支，两者都落到 `else` → 0。

---

## 第 7 章 37F 源码精读

1. 取指链三模块：`ProgramCounter`（`:74-79`）、`PCAligner`（`:81-84`）、`InstructionMemory`（`:105-108`）；信号 `pc` / `raw_next_pc` / `next_pc` / `instruction`。

2. `beq x5, x6, 8` 的 `raw_imm`：`{instr[31], instr[7], instr[30:25], instr[11:8]}` = `{0, 0, 000000, 0100}` = `12'b0000_0000_0100`。

3. `Immediate_Generator.v:20-22`（B 型）：`imm = {{19{raw_imm[11]}}, raw_imm[11:0], 1'b0}` = `{{19{1'b0}}, 12'b0000_0000_0100, 1'b0}` = 8 ✓

4. `Control_Unit.v:176`：`pc_stall = !read_done;`

5. `ALU.v:42-52`：`alu_result = src_A << src_B;` 直接用完整 32 位 `src_B`。没取 `src_B[4:0]` 是教学简化——作者假设移位量不会超过 31，但规范要求必须截断。

6. `write_mask` 表（`Byte_Enable_Logic.v:48-103`）：

| 指令 | `address[1:0]` | `write_mask` |
|---|---|---|
| `sb` | 00 | `4'b0001` |
| `sb` | 01 | `4'b0010` |
| `sb` | 10 | `4'b0100` |
| `sb` | 11 | `4'b1000` |
| `sh` | 00 | `4'b0011` |
| `sh` | 10 | `4'b1100` |
| `sh` | 01 / 11 | `4'b0000`（非对齐，写丢弃） |
| `sw` | 00 | `4'b1111` |
| `sw` | 01/10/11 | `4'b0000`（非对齐，写丢弃） |

7. 写回 mux 四个来源（`RV32I37F.v:231-247`）：`RF_WD_LOAD`（`byte_enable_logic` 输出）、`RF_WD_ALU`（`alu_result`）、`RF_WD_LUI`（`imm`）、`RF_WD_JUMP`（`pc_plus_4_signal`）；`default` → `32'b0`。

8. `src_A`/`src_B` 缺 `ALU_SRC_A_RS1` 与 `ALU_SRC_B_CSR` 分支 → CSR 指令的操作数恒为 0（第 6 章 §6.8.1 第三处断链）。

9. `Instruction_Memory.v:89` 的 39：只允许 `pc[31:2] < 39`；`:18-85` 硬编码 `data[0]`…`data[35]` 共 36 条。

10. `Data_Memory.v:18-20` 用 `initial_data.mem`（全 0、1023 行）预加载；`memory[1023]` 因文件只有 1023 行而未初始化，仿真时为 X。

---

## 第 8 章 验证与调试

### 运行题

1. 按 §8.4 编译运行，生成 `testbenches/results/waveforms/RV32I37F_tb_result.vcd`（约 40 KiB）。
2. `rv32i37f.pc`、`rv32i37f.instruction`、`rv32i37f.register_file.registers[1]`。
3. 改 `$stop` 为 `$finish` 后仿真自动退出。
4. 找一条 `lw`，观察 `registers[rd]` 两拍变化：垃圾值 → 正确值（第 5 章 §5.7.2）。
5. `pc` 拖到 `0x9C` 之后，`instruction` 变成 `0x00000000`（第 5 章 §5.8.1）。
6. FSDB 标「未运行（待补）」。

### 自检题

1. `x1 == 0x000002BC` 的检查代码见 §8.7.1。
2. `x2 == 0xBC000000`。
3. 改错第 1 条指令的立即数（`0x2BC` → `0x2BD`）后应输出 `FAIL: x1=000002bd expected 000002BC`。
4. 每拍检查的写法：

```systemverilog
always @(posedge clk) begin
    if (!reset) begin
        if (rv32i37f.pc !== expected_pc) begin
            $display("FAIL at %0t: pc=%h expected %h", $time, rv32i37f.pc, expected_pc);
            $finish;
        end
        expected_pc = expected_pc + 4;  // 需按实际控制流调整
    end
end
```

5. 39 条指令以内的自测程序：注意 `srai` 的 `imm[10]=1`、R 型移位避开 `rs2 >= 32`。

### 调试题

1. `read_done` 强制为 0 → `pc_stall` 恒 1 → PC 停住（死锁）。
2. `sll` 改 `src_A << src_B[4:0]` 后，`rs2=32` 的用例结果从 0 变成 `src_A`（符合规范）。
3. 接 `misaligned` 到 `$display`，非对齐 `sh`/`sw` 时打印。
4. 45 条指令的程序：第 40 条起取回 0，波形里找 `instruction` 第一次变 `0x00000000` 的时刻。
5. 改 `Instruction_Memory.v:89` 的 39 为 63 后重新编译，50 条指令的程序可正常运行。

### 溯源题

1. [SPEC] 第 2 章：load/store 要求自然对齐，非对齐访问触发 misaligned 异常。37F 的 `write_mask=0`（写被丢弃）**不是规范行为**。
2. `SMOKE_TESTS.md` 第 3、5 节；第 8 章 §8.4.1 的版本记录表。
3. `test_code.mem` 前 6 行译码见第 2 章阅读题 4。

---

## 第 9–12 章

第 9–12 章的练习答案见各章末尾与 `part3/` 下各章的"练习参考答案"段（写作时补入本附录）。核心要点：

### 第 9 章

- 流水线寄存器的作用：切分组合逻辑路径，使时钟频率不受整条数据通路延迟限制。
- 五级划分：IF（取指）/ ID（译码）/ EX（执行）/ MEM（访存）/ WB（写回）。
- 理想 CPI = 1；37F 单周期的 load 是 2 拍（平均 CPI > 1）。

### 第 10 章

- 数据冒险的三种类型：RAW（真依赖，必须处理）、WAR/WAW（流水线中不出现，因读写顺序固定）。
- Forwarding 覆盖大多数 RAW；load-use 冒险必须停顿 1 拍。
- 37F 单周期**不需要** forwarding（读组合、写同步，天然无冒险）。

### 第 11 章

- 控制冒险：分支结果在 EX 级才知道，IF/ID 级的后续指令可能是错的。
- 静态预测"不跳转"：分支成立时 flush 2 条指令。
- `jal` 的目标在 EX 级算出，同样有 2 拍惩罚（除非提前到 ID 级）。

### 第 12 章

- 精确异常的定义：异常前的指令全部完成、之后的全部作废。
- CSR 三处断链的修复：`csr_op` 接线、写回 mux 加 `RF_WD_CSR`、`src_A`/`src_B` 加 CSR 源分支。
- `Immediate_Generator` 把 `OPCODE_ENVIRONMENT` 当 I 型做**符号扩展**，但 CSR 地址是 12 位**无符号**——实现 CSR 时要改成零扩展。

---

## 第 13 章 性能评估

### 概念题

1. **CPI 与 IPC 互为倒数**。五级流水理想值：CPI = 1、IPC = 1。
2. **MIPS 不适合跨 ISA 比较**：一条 RISC-V 指令与一条 x86 指令做的事不同多。例如同一算法，RISC-V 可能需要 1.5 倍指令数——MIPS 更高不代表更快。
3. **DMIPS 分母 1757 来自 VAX 11/780** 的历史基准。DMIPS 强烈依赖编译器优化：SoomRV 报告 "4.0 to 11.8 DMIPS/MHz depending on compiler flags"，差近 3 倍，**必须注明编译选项**。
4. **37F 与 5SP 的 CPI 相近但性能不同**：37F 的周期是整条数据通路延迟，5SP 的周期只受最慢一级限制，通常快 3 倍以上。性能 = 频率 / CPI。
5. **5SP 不能直接读 `cycle`/`instret`**：`CSR_File.v` 只实现 9 个 CSR（第 12 章 §12.5.1），未实现 `0xC00`/`0xC01`/`0xC02`。需在 testbench 里自己数，或补上这三个 CSR。
6. **Amdahl 对比**（§13.5.1）：分支惩罚占 20% 时完美预测得 1.25×；缓存缺失从 10% 降到 1%（$s=10$）只得 1.099×。**因为前者占比更大**。
7. **Dhrystone 测不出缓存缺失**：整个程序能装进 L1 缓存，缺失率极低。用它评估 SoC 会低估访存瓶颈。
8. **SoomRV 报告两个指标**：CoreMark/MHz（5.42）与 DMIPS/MHz（4.0–11.8）。同时报告是因为 Dhrystone 编译器敏感、CoreMark 更现代。

### 纸面题

1. CPI = 1200/1000 = **1.2**；IPC = 1000/1200 ≈ **0.833**。
2. MIPS = 100 MHz × (1/1.2) = **83.3 MIPS**。
3. load-use = 15% × 40% = 6%，贡献 0.06；分支惩罚 = 20% × 10% = 2%，贡献 0.04。CPI = 1 + 0.06 + 0.04 = **1.10**。
4. 命中率 98% → 失败率 2%，惩罚 = 20% × 2% × 2 = 0.008。CPI = 1 + 0.06 + 0.008 = **1.068**。提升 = (1.10 − 1.068)/1.10 ≈ **2.9%**。
5. 加速比 = 1 / (0.7 + 0.3/4) = 1 / 0.775 = **1.29×**。
6. 37F：CPI = 1 + 0.20 = **1.20**；5SP：CPI = 1 + 0.05 + 0.04 = **1.09**。性能比 = (3 / 1.09) / (1 / 1.20) = 2.752 / 0.833 ≈ **3.30×**。
7. 微基准设计要点：每种情况写 20 条指令以内（37F 上限 39），用第 8 章的自检方法读 `registers[N]`，并用 testbench 计数器数周期。

### 阅读题

1. `counter.sv`：`clk` 时钟、`reset` 同步复位、`en` 使能；`q` 是计数值。
2. `verify_dhrystone.md`：`-march=rv32i -mabi=ilp32`；链接脚本 ROM `0x0000_0000`、RAM `0x1000_0000`（**不适用于 37F**）。
3. `cache.sv` 的 `CacheMiss`/`CacheAccess` 输出用于算缺失率，是"让硬件报告关键事件"的良好实践。
4. `46F5SP_MMIO_SoC_TOP.v:45-84`：`benchmark_start` 来自 `Unified_UART_Controller.v:10`，由按键触发 Dhrystone 运行。
5. SoomRV README：5.42 CoreMark/MHz；4.0–11.8 DMIPS/MHz（**取决于编译器选项**）。

### 溯源题

1. `cycle` = `0xC00`、`time` = `0xC01`、`instret` = `0xC02`。
2. 补这三个计数器需要：在 `CSR_File.v` 的 `valid_csr_address` 加地址、在读出 `case` 加分支、加三个 `reg` 计数器并在 `clk_enable` 时递增。
3. CoreMark 更现代、包含更贴近真实嵌入式负载的模式；Dhrystone 年代久远且编译器敏感。

---

## 第 14 章 缓存基础

### 概念题

1. **时间局部性**：刚访问的数据很可能再被访问（循环变量）；**空间局部性**：邻近地址很可能被访问（数组顺序遍历）。
2. **offset** 在行内定位字节（$2^{\text{offset}}$ = 行大小）；**index** 选组（$2^{\text{index}}$ = 组数）；**tag** 与组内各路比较判定命中。
3. **直接映射**每组 1 路、最简单但冲突缺失多；**组相联**每组多路、并行比较 tag，是主流；**全相联**只有 1 组、任意位置可放，适合 TLB。
4. **写穿**每次写都到下级，一致性好但慢；**写回**只写缓存并标 dirty，被替换时才写回，需要 dirty 位。
5. **BASIC I$ 容量 256 字节**（32 组 × 2 路 × 4 字节 = 64 字）；地址 10 位 → 覆盖 1024 字，即 **1/16** 地址空间。
6. **2 路只需 1 位**：记录"上次踢的是谁"，下次踢另一路。4 路需要 3 位（Tree-PLRU 为 `NUMWAYS-1` 位）。
7. **Tree-PLRU 省掉真 LRU 的访问序记录**：真 LRU 需 $\log_2(N!)$ 位，Tree-PLRU 只需 `NUMWAYS-1` 位（4 路 = 3 位）。
8. **`READ_ONLY_CACHE`** 让 I$ 与 D$ 共用一份代码：I$ 置 1 后跳过所有写相关逻辑（`cachefsm.sv:109-110` 的条件都带 `~READ_ONLY_CACHE`）。
9. **写分配**适合后续会再访问的场景（L1 D$ 常见）；写不分配适合"写一次就不再来"的场景。

### 纸面题

1. 4 KiB、64 B 行、4 路：组数 = 4096/(64×4) = **16**；index = **4 位**；offset = **6 位**；tag = 32 − 4 − 6 = **22 位**。
2. `0x12345678`：offset = `0x38`（低 6 位）；index = `0x19`（bits[11:6]）；tag = `0x12345`（bits[31:12]）。
3. BASIC I$：容量 **256 字节 = 64 字**；index = 5 位（32 组）；tag = 5 位；offset = **0 位**（每行 1 字）。
4. 循环 64 字 × 4 轮（256 次）：**2 路命中 192/256 = 75%**；**直接映射命中 0/256 = 0%**。
   原因：64 个字分成两组 tag（0 和 1），每组 32 个字正好占满 32 个组。2 路能同时容纳两个 tag；直接映射每组只能存 1 个，tag 0 与 tag 1 互相驱逐。
5. 交替访问 word 0 与 word 32（都落 set 0）：**2 路命中 14/16**；**直接映射命中 0/16**。说明组相联解决了**冲突缺失**。
6. 循环 40 字 × 4 轮（160 次）：**2 路命中 120/160 = 75%**；**直接映射命中 72/160 = 45%**。
   直接映射不是 0 的原因：40 个字里前 32 个占满 32 组，后 8 个字（word 32–39）落在 set 0–7，与前 32 个冲突——但每轮仍有部分访问能命中。
7. 4 路 Tree-PLRU 状态转移：见 §14.6.2 的树形图，命中某路时把路径上的位指向另一侧。

### 阅读题

1. `Instruction_Cache.v`：`index = address[4:0]`（5 位）、`tag = address[9:5]`（5 位），offset 为 0 位。
2. `lru[index]` **只在替换时更新**（`:56-70`），命中时不更新——这是简化。
3. `cache.sv`：`SETTOP = SETLEN + OFFSETLEN`；`TAGLEN = PA_BITS - SETTOP`。
4. `cachefsm.sv:113-114`：`STATE_FETCH` 在 `CacheBusAck` 时转 `STATE_WRITE_LINE`，否则等待。
5. `cacheLRU.sv`：`LRUMemory` 位宽 `NUMWAYS-2`（即 `NUMWAYS-1` 个有效位），因为树形结构有 `NUMWAYS-1` 个内部节点。
6. `CMOpM`：`1`=cbo.inval、`2`=cbo.clean、`4`=cbo.flush、`8`=cbo.zero。

### 溯源题

1. CMO 扩展定义 `cbo.inval/clean/flush/zero` 四条指令。
2. **`cbo.clean`** 写回脏行但保留；**`cbo.flush`** 写回并作废。前者用于"确保下级看到数据"，后者用于"彻底清除"。
3. RSD `MicroArch.toml`：`dcache_way_num = 2`、`dcache_index_bit_width_base = 9` → 总行数 $2^9$ = 512 行 × 2 路 = 1024 行。

---

## 第 15 章 SoC、总线、MMIO 与 UART

### 概念题

1. **SoC = 处理器核 + 存储器 + 外设 + 互连**。37F 缺总线、外设、互连（只有核 + 两个数组）。
2. **MMIO** 把外设寄存器映射到地址空间，用 load/store 访问。**好处**：不需要专用 I/O 指令；**代价**：外设地址不可缓存、访问必须保序。
3. **外设不能缓存**：若 UART 状态寄存器被缓存，`lw` 拿到缓存的旧值，`bnez` 死循环。
4. **`mmio_uart_tx_start` 是单周期脉冲**：在 `always` 块里先默认拉低，命中时置 1，下一拍自动回 0。
5. **UART 忙时写入被静默丢弃**（`!UART_busy` 条件）。这不是好设计——没有错误报告，但教学实现选择了简单。
6. **`fence` 的作用**：外设访问有副作用且必须保序，若硬件合并或乱序两次 `sw` 到 UART，字符会丢失。
7. **UART"异步"**：没有时钟线，靠约定波特率各自计时。波特率不匹配会导致采样点偏移、误码。
8. **五个按键构成硬件调试器**：单步、连续/暂停、查看 PC/指令、查看写回、查看 ALU 结果。比纯仿真方便，但需要上板。

### 纸面题

1. 50 MHz / 115200 = **434**（实际 115207.4，误差 +0.01%）；8N1 每帧 = 起始 1 + 数据 8 + 停止 1 = **10 位**。
2. 发送 `"Hi"`：

```asm
    li   t0, 0x10010000      # UART TX
    li   t1, 0x48            # 'H'
    sw   t1, 0(t0)
    li   t1, 0x69            # 'i'
    sw   t1, 0(t0)
```

3. 等待空闲后发送：

```asm
uart_putc:                   # a0 = 待发字节
    li   t0, 0x10010004      # 状态寄存器
1:  lw   t1, 0(t0)
    andi t1, t1, 1
    bnez t1, 1b              # 忙则等
    li   t0, 0x10010000
    sw   a0, 0(t0)
    ret
```

4. 100 MHz / 115200 = **868**（实际 115207.4，误差 +0.01%）。误差极小，可接受。
5. `t0 = 0x1001_0000` 在 37F 上：`alu_result[11:2]` = 0 → **访问 word 0**。要访问 word 0 直接用 `0x0000_0000` 即可（第 5 章 §5.8.2）。
6. 只读循环计数器：地址译码 `hit = (addr == COUNTER_ADDR)`，`assign rdata = hit ? {31'b0, cnt} : 32'b0`，`always @(posedge clk) if (hit && !write) cnt <= cnt + 1`。

### 阅读题

1. `MMIO_Interface.v`：`UART_TX_ADDR = 32'h10010000`（只写）、`UART_STATUS_ADDR = 32'h10010004`（只读）。
2. `mmio_uart_tx_start` 在 `:23` 默认拉低、`:27` 命中时置 1 → 脉冲。
3. `46F5SP_SoC_TOP.v:14-18`：center=单步、up=连续/暂停、down=发 PC+指令、left=发写寄存器、right=发 ALU 结果。
4. `BUFG` 是 Xilinx 全局时钟缓冲原语，**不能仿真**（需 Vivado 综合时自动插入）——这也是本书不做上板的原因之一。
5. `46F5SP_MMIO_SoC_TOP.v:45-84`：`benchmark_start` 来自 `Unified_UART_Controller.v:10`，按键触发 Dhrystone。
6. `UART_TX.v`：把并行字节按位串行输出，每个位持续一个波特率周期，起始位拉低、停止位拉高。

### 溯源题

1. `fence` 约束访存顺序（读/写之间），用于保证外设访问与内存访问的相对顺序。
2. `cbo.*` 用于缓存维护（配合 DMA）；`fence.i` 用于指令流刷新（自修改代码）。
3. AXI4 有 `valid`/`ready` 握手、突发传输、多 outstanding；BASIC 的直接译码没有握手，无法插入等待周期，也不能扩展到多外设。

---

## 第 16 章 乱序执行总览

### 概念题

1. **顺序执行的浪费**：长延迟指令（cache miss 的 load）阻塞所有后续指令，即使它们不依赖它。
2. **WAR/WAW 是假依赖**。五级流水中读写级别固定（读只 ID、写只 WB），不会出现；乱序执行打破这个前提后必须靠重命名消除。
3. **重命名**：每次写架构寄存器时分配新的物理寄存器，更新 RMT。消除 WAR/WAW。
4. **ROB 三个作用**：保序提交、精确异常、分支恢复。**只能从头部退休**——保证任何时刻架构状态等价于"顺序执行到 ROB 头部"。
5. **操作数全部就绪时**可以发射（由 Select Logic 每拍挑选）。
6. **唤醒**解决"等操作数"问题：结果一产生就通知消费者，比轮询寄存器堆快。
7. **内存依赖预测**：load/store 地址要到 EX 级才知道，预测 load 是否依赖前面的 store。预测错时重放该 load。
8. **`commit_width >= fetch_width`**：退休速度不能低于取指速度，否则 ROB 溢出。
9. **乱序保证精确异常**：异常指令退休时才触发；它之前的都已提交，之后的都未提交。

### 纸面题

1. 重命名（x1→p1、x2→p2、x4→p4、x6→p6、x7→p7，从 p17 分配）：

```asm
add  x5, x1, x2   →  add  p17, p1,  p2
sub  x3, x5, x4   →  sub  p18, p17, p4      # 读 p17（真依赖 RAW）
mul  x5, x6, x7   →  mul  p19, p6,  p7      # 写 p19，WAW 消除
add  x8, x5, x3   →  add  p20, p19, p18     # 读 p19、p18（真依赖）
```

真依赖：`sub` 依赖 `add`（p17）；`add x8` 依赖 `mul`（p19）与 `sub`（p18）。

2. 依赖图：`add p17` → `sub p18` → `add p20`；`mul p19` → `add p20`。**`add p17` 与 `mul p19` 可以并行**（无依赖）。
3. 理想（无依赖、无缺失）**IPC = 2**（受 2-wide 取指限制）；最坏（全部串行依赖）**IPC = 1**。
4. ROB 8 项、每拍取 2 条、每条 3 拍且全独立：第 1–4 拍每拍进 2 条，第 4 拍填满 8 项。之后每 3 拍退休 2 条 → **IPC 降到 2/3 ≈ 0.67**。
5. **物理寄存器 = 架构寄存器时无法重命名**：每次写都要覆盖旧值，在途指令的中间结果无处存放，WAR/WAW 会真实发生。
6. 16 项 ROB 状态表字段：`指令`、`目标物理寄存器`、`完成标志`、`异常标志`。退休逻辑：

```
每拍：
  for i in 0..commit_width-1:
    if ROB[head].done and not ROB[head].exception:
      提交 ROB[head].目标物理寄存器的值到架构状态
      释放旧物理寄存器
      head = (head + 1) % 16
    else:
      break   # 必须按序，不能跳过
```

### 阅读题

1. `MicroArch.toml`：`active_list_entry_num = 64`、`issue_queue_entry_num = 16`、`pscalar_num = 64`。
2. `fetch_width = 2`、`commit_width = 2`；注释 "Must be at least fetch_width for recovery"。
3. `RMT.sv:34-39`：`RMT_Entry` 含 `phyRegNum`（物理寄存器号）+ `regIssueQueuePtr`（发射队列位置）。
4. `ActiveList.sv:24-30` 注释：1 input to tail（dispatch）、1 output from head（commit/recovery）、1 input to random entries（execution）。
5. `Scheduler/`：`WakeupLogic` 负责"操作数就绪时唤醒等待者"，`SelectLogic` 负责"每拍挑出可发射的指令"。
6. `mdt_entry_num = 1024`（内存依赖预测表）、`replay_queue_entry_num = 20`（重放队列）——配合处理内存依赖预测失败。

### 溯源题

1. RISC-V 有 32 个架构寄存器（x0–x31）；重命名需要更多物理寄存器以容纳在途指令的中间结果。
2. RSD README：支持 RV32IMAF、Zicsr、Zifencei、Zba、Zicond；默认 2-wide fetch、最多 6-wide issue、64-entry ROB。
3. "speculative OoO load/store execution and dynamic memory disambiguation" = 推测执行 load/store 并动态预测内存依赖。

---

## 第 17 章 RSD 源码剖析

### 概念题

1. **RSD 流水线约 14+ 级**：前端 6 级（NextPC → Fetch → PreDecode → Decode → Rename → Schedule）+ 四条后端（各 3–5 级）+ Commit。
2. **四条后端**：把不同延迟的指令分开，长延迟指令（乘除、访存、浮点）不阻塞短延迟指令。
3. **三个推测层面**：分支（失败则 flush）、load（失败则重放）、store（延迟提交）。
4. **重放**：推测的 load 执行完发现依赖的 store 还没写 → 结果作废重新执行。**用队列**是因为重放可能连锁（一条 load 重放让依赖它的指令也失效）。
5. **interface 的好处**：信号集中、编译期 modport 检查、易于波形观察；**代价**：初学者必须先读懂 interface。
6. **Memory 多两个阶段**：缓存访问要分 tag 阵列与数据阵列两拍。
7. **分支失败要回滚**：RMT、ActiveList、Scheduler、FetchUnit。`RetirementRMT` 保存已退休的架构映射，用于重建。
8. **`pscalar_num > 32`**：必须有富余物理寄存器容纳在途指令的中间结果。
9. **RSD 无 MMU**：能跑 Zephyr 等嵌入式 RTOS，不能跑需要虚拟内存的完整 Linux（SoomRV 可以）。

### 纸面题

1. `add` 走：NextPC → Fetch → PreDecode → Decode → Rename → Schedule → **Integer** Issue → RegRead → Exec → Commit。
   `lw` 走：… → Schedule → **Memory** Issue → RegRead → Exec → **TagAccess → Access** → Commit。
   `lw` 多两个阶段。
2. **发射宽度可以大于取指宽度**：发射队列会积累指令，在依赖解除后集中发射。收益场景：前面有长延迟指令阻塞、后面积累了大量独立指令。
3. ROB 32 项、fetch 2 条、执行 4 拍：ROB 填满需 16 拍；每拍退休 2 条（执行 4 拍后）→ 稳态下 ROB 占用约 8 项，**不构成瓶颈**。
4. `lw` 在 RSD 的信号流：取指 → 预译码识别 → 译码出 opcode/rd/rs1/imm → 重命名（分配物理寄存器与 ROB 项）→ 进 Memory 发射队列 → 等 rs1 就绪 → 读物理寄存器 → ALU 算地址 → TagAccess 查缓存 tag → Access 读数据 → 标记 ROB 完成 → 按序退休。

### 阅读题

1. `Core.sv:70-105` 的 `*StageIF`：前端（np/if/pd/id/rn/sc）、四条后端（int*/complex*/mem*/fp*）、退休（cm）。
2. `MicroArch.toml`：`int_issue_width = 2`、`enable_fp_pipe = true`、`enable_unified_muldiv_mem_pipe = false`、`enable_unified_ldst_mem_pipe = false`。
3. `Pipeline/` 子目录：`FetchStage`、`IntegerBackEnd`、`ComplexIntegerBackEnd`、`MemoryBackEnd`、`FPBackEnd`。
4. `Scheduler/` 中与重放相关：`ReplayQueue.sv`、`MemoryDependencyPredictor.sv`。
5. `RMT.sv` 是当前映射表；`RetirementRMT.sv` 保存已退休的架构映射，恢复时从它重建。
6. `Makefiles/` 中 `VCS.mk` 是**后仿**（post-synthesis）目标，不是功能仿真（见 `SOURCE_MAP.md`）。

### 溯源题

1. RSD 支持 RV32IMAF、Zicsr、Zifencei、Zba、Zicond（可选 Zicfilp）；M/S/U 特权级，无 MMU。
2. "high-speed speculative instruction scheduler with a replay mechanism" 对应 `Scheduler/` 下的 `IssueQueue.sv`、`ReplayQueue.sv`、`SelectLogic.sv`、`WakeupLogic.sv`。
3. `ConfigGenerator` 的**优势**：改一个参数不用手工改几十处 `localparam`；**劣势**：生成器是黑盒，出问题时要看生成结果，调试链路变长。

---

## 第 18 章 Procyon 与 SoomRV 对比

### 概念题

1. **RSD** 做"小而全"（四后端 + 重放，无 MMU）；**Procyon** 做"可配"（参数随机化测试）；**SoomRV** 做"快"（4-wide、TAGE、有 MMU）。
2. **SoomRV 有 TLB**（ITLB 8 + DTLB 8）→ 支持虚拟内存；RSD 与 Procyon 无 MMU。
3. **tag-indexed 寄存器堆**：用指令标签而非物理寄存器号索引，省掉物理寄存器号的比较逻辑，唤醒路径更短。
4. **参数随机化能抓到**：参数之间的意外耦合（如"发射队列 8 项 + ROB 16 项"组合死锁）。**抓不到**：证明正确性（只能提高发现 bug 的概率）、RV32I 之外的扩展。
5. **PMA** 按地址范围定义内存属性；SoomRV 用它把 `< 0x8000_0000` 全部标记为 MMIO，解决第 15 章的"外设不可缓存"问题。
6. **VIPT 比 PIPT 快**：用虚拟地址索引，无需等 TLB 翻译完成即可并行访问缓存。**代价**：需要页大小与缓存大小匹配以避免别名问题。
7. `NUM_PORTS = NUM_AGUS + NUM_ALUS = 5`（发射端口）；`NUM_PORTS_TOTAL = NUM_ALUS + 2*NUM_AGUS = 7`（额外计入 store 的数据端口）。
8. **非阻塞缓存收益**：隐藏访存延迟；**代价**：需处理"返回数据对应哪次 miss"与内存序问题。
9. **取指宽度与 ROB 容量是两个独立维度**：前者决定"每拍能进多少"，后者决定"能在途多少"。SoomRV 靠更宽的取指与更强的预测器提升吞吐，不必扩大 ROB。

### 纸面题

1. SoomRV 缓存：4096 组 × 4 路 × 64 B = **1 MiB**；index = **12 位**；offset = **6 位**；tag = 32 − 12 − 6 = **14 位**。
2. `FETCH_BITS = 16 << 3 = 128` 位 = **16 字节** = **4 条指令**。
3. RSD 64/2 = **32 拍**填满；SoomRV 64/4 = **16 拍**填满。**说明取指越宽，ROB 填满越快**——SoomRV 需要更强的退休能力与预测器配合。
4. `0x1100_bff8` < `0x8000_0000` → **MMIO**；`0x8000_0000` → **内存**（且是复位入口 `ENTRY_POINT`）。
5. 必须随机化的参数与范围：`fetch_width` 1–4、`active_list_entry_num` 16–128、`issue_queue_entry_num` 8–64、`pscalar_num` 32–128、`dcache_way_num` 1–4、`btb_entry_num` 256–4096。

### 阅读题

1. `Config.sv`：`ROB_SIZE_EXP = 6`（64 项）、`RF_SIZE_EXP = 6`（64 项）、`SQ_SIZE = 16`、`BTB_ENTRIES = 4096`。
2. `TAGE_STAGES = 6`、`TAGE_TABLE_SIZE = 256`、`RETURN_SIZE = 32` → 6 级 TAGE、每表 256 项、32 项返回栈。
3. Procyon README：`make NUM_MODELS=50`（随机化顶层参数跑 rv32ui 架构测试）。
4. `../materials/src/procyon/rtl/core/` 分类：`ccu_*`（缓存控制单元）、`dcache_*`（数据缓存）、`lsu_*`（访存单元）、`rat*`（寄存器别名表）、`rob.sv`（重排序缓冲）。
5. `Config.sv`：`NUM_AGUS = 2`、`NUM_ALUS = 3`、`NUM_PORTS = 5` → 3 个 ALU + 2 个地址生成单元。
6. PMA 宏：`IS_MMIO_PMA(addr) = addr < 32'h8000_0000`；`SYSCON_ADDR = 0x1110_0000`、`MTIME_ADDR = 0x1100_bff8`、`MTIMECMP_ADDR = 0x1100_4000`（机器定时器）。

### 溯源题

1. SoomRV README：5.42 CoreMark/MHz；4.0–11.8 DMIPS/MHz（**取决于编译器选项**，本地未复现）。
2. **SoomRV 能启动 Linux** 因为它有 MMU/TLB 与完整 M/S/U 特权级；**RSD 无 MMU**，只能跑 Zephyr 这类嵌入式 RTOS。
3. RSD README 明确 "M/S/U privilege modes (no MMU)"。

---

## 第 19 章 分支预测进阶

### 概念题

1. **两个问题**：所有分支共享同一个计数器（互相污染）；短历史无法区分同一分支在不同上下文的行为。
2. **gshare 索引** = `GHR ^ PC[高位]`。异或把 PC 与全局历史结合：同一 PC 在不同历史下落不同表项，减少冲突。
3. **几何历史长度**：按几何级数增长。本地实现用 **(5, 15, 44, 130)**。
4. **三个数组**：`ctr`（3 位预测计数器）、`tag`（9 位，检测索引冲突）、`u`（2 位有用计数）。
5. **选历史最长的表**（`providers = tag_hits[3] ? T4 : tag_hits[2] ? T3 : ...`）——长历史更精确。
6. **BTB** 解决"跳到哪"（方向预测只给跳不跳）；**RAS** 解决 `ret` 的多目标问题——同一 `ret` PC 返回到不同地址，BTB 只能记一个。
7. **分配条件**：表项处于弱状态（`3'b011` 或 `3'b100`）且 `u == 0`。**初始化为弱正确**是给新项学习机会，不一开始就强烈相信。
8. **`u` 的作用**：标记表项价值，没用的被回收。**定期清零**防止 `u` 饱和（饱和后所有表项都"看起来有用"）。
9. **GHR 在各级都有一份**：预测在 F 级做，分支结果在 M 级才确定，历史需沿流水线传下去。
10. **备选提供者机制**：若提供者错而备选对，说明该表项"还没学好"，不分配新项——避免长历史表被噪声塞满。

### 纸面题

1. GHR = `0x1F3`、PC 相关位 = `0x2A5` → index = `0x1F3 ^ 0x2A5` = **`0x356`**。
2. 存储计算：
   - **T0**：$2^{11}$ = 2048 项 × 2 位 = 4096 位 = **512 字节**
   - **T1–T4**：4 × $2^9$（512 项）× (3 + 9 + 2) 位 = 4 × 512 × 14 = 28672 位 = **3584 字节**
   - **合计 4096 字节（4 KiB）**
3. 饱和计数器从 `2'b01` 起，序列 跳/跳/跳/不跳/跳：

| 拍 | 状态 | 预测 | 实际 | 结果 |
|---|---|---|---|---|
| 1 | `01` | 不跳 | 跳 | miss |
| 2 | `10` | 跳 | 跳 | HIT |
| 3 | `11` | 跳 | 跳 | HIT |
| 4 | `11` | 跳 | 不跳 | miss |
| 5 | `10` | 跳 | 跳 | HIT |

命中 3/5。

4. 从 4 表增至 6 表：6 × 512 × 14 = 43008 位 = 5376 字节，**增加 1792 字节**。
5. T2 命中但预测失败、T1 预测正确 → **不会分配新项**。因为备选提供者已经对了，说明长历史表项"还没学好"，分配只会塞入噪声。
6. **几何级数 vs 线性**：覆盖 5 到 130 的历史，几何级数只需 4 个表（5/15/44/130）；线性递增（5,10,...,130）需要 26 个表——面积与功耗差 6 倍以上。

### 阅读题

1. `gshare.sv`：`TYPE == 1` → `GHR ^ {PC[k+1] ^ PC[1], PC[k:2]}`（gshare）；`TYPE == 0` → 仅 `GHR`（global）。
2. `satCounter2.sv` 的四个 `case` 分支与第 11 章 §11.5.2 的 5SP 实现逻辑一致。
3. `tage_predictor.sv`：文件头注释 `(5, 15, 44, 130)`；`providers` 用三级 `?:` 从 T4 向下选。
4. `tage_table.sv`：`ctr` 3 位、`tag` 9 位、`u` 2 位；`alloc_i` 时初始化为弱正确、`u` 置 0。
5. `bht.sv` 注释说明表项格式 `[Bit 1][Bit 0]`：Bit 1 = 方向，Bit 0 = 强弱。
6. SoomRV `Config.sv`：`TAGE_STAGES = 6`、`TAGE_TABLE_SIZE = 256`；本地实现是 4 表、512 项。

### 溯源题

1. `gshare-equivalence-checked-2026.pdf`：gshare 的定义与等价性检查方法（论文内容以该 PDF 为准）。
2. `ifu/bpred/` 组合：`staticbp`（静态）+ `localbpbasic`/`twoBitPredictor`（局部）+ `gshare`（全局）+ `btb`（目标）+ `RASPredictor`（返回）+ `icpred`（与缓存协同），由 `bpred.sv` 整合。
3. RSD `MicroArch.toml`：`btb_entry_num = 1024`、`pht_entry_num = 2048`、`branch_global_history_bit_width = 10` → **gshare**（10 位全局历史）。

---

## 第 20 章 缓存一致性

### 概念题

1. **私有缓存导致不一致**：核 0 写 `x = 1`（写回，标 dirty），核 1 从自己的缓存读到旧值 0。
2. **MOESI**：M（独占已改）、O（共享已改）、E（独占未改）、S（共享）、I（无效）。**E 与 S 的区别**：E 表示"只有我有"，写时无需通知他人；S 表示"别人可能也有"。
3. **写无效**写前让其他副本失效（一次广播）；**写更新**每次写都广播新值。现代处理器几乎都用写无效——广播开销随写频率线性增长。
4. **snoop** 适合 2–8 核（实现简单但总线成为瓶颈）；**directory** 适合 16+ 核（流量增长慢但目录存储与实现复杂）。
5. **ACE 三类通道**：主通道（核 → 互连，发起读写）、snoop 通道（互连 → 核，通知监听）、snoop 响应（核 → 互连，回复是否有副本/是否 dirty）。
6. **O 状态**解决"读共享后写回主存"的延迟问题——保持 dirty 而不写回。**代价**：状态管理更复杂。
7. **从 E 写不需发无效化**（没有别人持有）；**从 S 写必须发无效化**（其他持有者必须失效）。
8. **`fence` 管内存序**（多地址读写顺序）；**一致性协议管副本失效**（单地址多副本）。两者不能互相替代。
9. **共享区与非缓存区重叠**（`sharedOffset = 0x40000 < uncachedLength = 0x60000`）：`0x8004_0000`–`0x8005_FFFF` 既是共享区又在非缓存区。若某核把该区间当可缓存而另一核当非缓存，会导致一致性失效。

### 纸面题

1. 核 0 处于 E；核 1 读 → **核 0 转 S、核 1 转 S**；核 0 写 → **核 0 转 M、核 1 转 I**（并收到无效化）。

2. 核 0 处于 M；核 1 读 → **核 0 转 O、核 1 转 S**。**主存的值不变**（O 状态保持 dirty，延迟写回）。

3. Culsans DRAM（1 GiB，基址 `0x8000_0000`）：
   - 非缓存区：`0x8000_0000`–`0x8005_FFFF`（384 KiB）
   - 共享区：`0x8004_0000`–`0x8007_FFFF`（256 KiB）
   - 可缓存区：`0x8006_0000`–`0xBFFF_FFFF`

4. `0x8005_0000` **同时落在共享区与非缓存区**（重叠区间 `0x8004_0000`–`0x8005_FFFF`）。说明两套规则的优先级需要明确——**实际以哪个为准取决于 CVA6 的 PMA 实现**（本地未覆盖）。

5. 四个核都是 S；核 0 要写 → **发 3 次无效化**（给核 1、2、3），核 0 转 **M**，其余三核转 **I**。

6. 2 核 snoop 状态转换表（每核 5 状态 × 事件），关键行：

| 当前 | 事件 | 下一状态 | 动作 |
|---|---|---|---|
| I | 读缺失，无人有 | E | 从主存读 |
| I | 读缺失，对方有 | S | 从对方或主存读 |
| I | 写缺失 | M | 读行 + 发无效化 |
| E | 写 | M | 直接写 |
| E | 对方读 | S | — |
| S | 写 | M | 发无效化 |
| S | 对方写 | I | 失效 |
| M | 对方读 | O | 提供数据 |
| M | 对方写 | I | 提供数据 + 失效 |
| O | 对方写 | I | 提供数据 + 失效 |
| M/O | 被替换 | I | 写回主存 |

### 阅读题

1. `culsans_pkg.sv`：`NB_CORES = 2`、`sharedOffset = 64'h40000`、`sharedLength = 64'h40000`、`uncachedLength = 64'h60000`。
2. 同文件 `soc_bus_start_t`：`DRAMBase = 64'h8000_0000`；`DRAMLength = 64'h40000000`（1 GiB）。
3. `culsans_top.sv:652-690`：`ACE_BUS core_to_CCU[NB_CORES]`、`SNOOP_BUS CCU_to_core[NB_CORES]`、`CCU_CFG`（`NoSlvPorts: NB_CORES`）、`ace_ccu_top_intf i_ccu`。
4. `ArianeFpgaSocCfg`：`RASDepth: 2`、`BTBEntries: 32`、`BHTEntries: 128` —— 远小于 SoomRV 的 4096 BTB / 256 BHT（FPGA 面积受限）。
5. 默认配置的共享区是 `DRAMBase + 0x40000`（256 KiB）、可缓存区从 `DRAMBase + 0x60000` 起；`ArianeFpgaSocCfg` 的共享区与可缓存区**都是整个 DRAM**（FPGA 简化版）。
6. `../materials/src/culsans/rtl/` 下**只有** `include/` 与 `src/`，**缺 `ace/`、`axi/`、`register_interface/`** —— `culsans_top.sv` 的 `` `include "ace/assign.svh" `` 等无法解析，**无法本地编译**。

### 溯源题

1. Culsans README：基于 CVA6 的紧耦合缓存一致性单元，目标 2~4 核。
2. `NoSlvPorts` 等于 `NB_CORES` 因为每个核占一个从端口（CCU 的从端口侧连接各核的主通道）。
3. MOESI 相对 MESI 引入 O 状态的动机：减少"读共享后写回主存"的延迟；代价是状态数增加、转换逻辑更复杂。
