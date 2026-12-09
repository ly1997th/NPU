# 第 10 章 数据冒险与 forwarding

## 10.1 学习目标

读完本章，你应该能：

1. 说出数据冒险的成因：写回在 WB 级，而下一条指令 EX 级就需要结果。
2. 区分 RAW / WAR / WAW 三类依赖，说明为什么五级流水只需处理 RAW。
3. 解释 **forwarding（旁路）** 如何把结果从后级直接送回前级。
4. 说明为什么 **load-use 冒险**必须停顿而不能只靠旁路。
5. 在 5SP 源码中读懂 `Forward_Unit` 与 `Hazard_Unit` 的配合。

**必做题**：§10.9 概念题 1、2、3；纸面题 1、2、3；阅读题 1、2。

## 10.2 先修知识

- 第 9 章的五级划分与流水线寄存器。
- 第 5 章 §5.7.2（37F 单周期**天然没有**写后读冒险）。
- 第 6 章的控制信号。

## 10.3 什么是数据冒险

### 10.3.1 成因

单周期设计里，指令 N 在一个周期内完成"读寄存器 → 运算 → 写寄存器"，指令 N+1 在下一个周期读寄存器，**天然拿到新值**（第 7 章 §7.7）。

流水线把这件事拆开了：

```text
周期    IF      ID      EX      MEM     WB
 1     i1
 2     i2      i1
 3     i3      i2      i1
 4     i4      i3      i2      i1
 5     i5      i4      i3      i2      i1   ← i1 的结果此刻才写回
```

假设 `i1 = add x5, x6, x7`、`i2 = add x8, x5, x6`：

| 周期 | `i1` 在哪 | `i2` 在哪 | `i2` 需要的 `x5` |
|---|---|---|---|
| 3 | EX | ID | 读寄存器堆 → **拿到旧值** |
| 4 | MEM | EX | 用 ID 级读到的旧值运算 |
| 5 | WB | MEM | — |

**问题**：`i2` 在第 3 周期（ID 级）读寄存器堆时，`i1` 还在 EX 级，结果要到第 5 周期才写回。`i2` 读到的是**旧值**。

**数据冒险（Data Hazard）**：后一条指令依赖前一条尚未写回的结果。

### 10.3.2 三类依赖

| 类型 | 全称 | 含义 | 五级流水是否出现 |
|---|---|---|---|
| **RAW** | Read After Write | 写后读：先写 `x5`，再读 `x5` | ✅ **会出现，必须处理** |
| WAR | Write After Read | 读后写：先读 `x5`，再写 `x5` | ❌ 不出现 |
| WAW | Write After Write | 写后写：连续写 `x5` 两次 | ❌ 不出现 |

**为什么 WAR/WAW 不出现？** 因为五级流水中，读只发生在 ID 级、写只发生在 WB 级，且顺序固定：

- WAR 要求"后一条指令先写"，但它的 WB 一定晚于前一条的 ID → 不会读到被改写的值。
- WAW 要求"两次写按序生效"，但 WB 级按序写回 → 天然正确。

> WAR/WAW 在**乱序执行**（第 16 章）才成为问题，那时需要**寄存器重命名**。

## 10.4 Forwarding：把结果直接送回去

**Forwarding（旁路 / Bypassing）**的思路：结果不必等写回寄存器堆，**在它产生的那一级就直接送给需要它的指令**。

```text
        IF      ID      EX      MEM     WB
       ┌────┐  ┌────┐  ┌────┐  ┌────┐  ┌────┐
   ┌──▶│取指│─▶│译码│─▶│执行│─▶│访存│─▶│写回│──▶ 寄存器堆
   │   └────┘  └────┘  └────┘  └────┘  └────┘
   │                     ▲       │       │
   │                     └───────┴───────┘
   │                      旁路：从 MEM/WB 送回 EX
   └──────────────────────────────────────
```

`i1` 的 ALU 结果在 EX 级结束时就已经有了（存在 `EX_MEM` 寄存器里）。`i2` 在下一个周期进入 EX 级时，直接从 `EX_MEM` 拿——**不用等 WB**。

### 10.4.1 旁路的两条路径

| 路径 | 从哪一级 | 到哪一级 | 覆盖的场景 |
|---|---|---|---|
| **MEM → EX** | `EX_MEM` 寄存器 | EX 级 ALU 输入 | `i2` 紧跟 `i1`（间隔 1 条） |
| **WB → EX** | `MEM_WB` 寄存器 | EX 级 ALU 输入 | `i2` 与 `i1` 间隔 2 条 |

**MEM 优先于 WB**：如果两条路径都能提供同一个寄存器的值，必须选**更年轻**的那条（MEM 级的指令比 WB 级的更晚执行）。5SP 的 `Forward_Unit` 用这个优先级：

```verilog
// Forward_Unit.v:36-42
assign alu_forward_source_select_a =
        hazard_mem[0] ? 2'b10 :      // ← MEM 优先
        hazard_wb[0]  ? 2'b11 : 2'b00;
```

### 10.4.2 5SP 的 Forward_Unit

`Forward_Unit.v`（82 行）做两件事：

**① 决定旁路选择**（`alu_forward_source_select_a/b`）：

| `select` 值 | 含义 |
|---|---|
| `2'b00` | 不旁路，用 ID 级读到的寄存器值 |
| `2'b10` | 旁路 MEM 级的数据 |
| `2'b11` | 旁路 WB 级的数据 |

**② 按 opcode 选出正确的写回值**（`MEM_forward_data_value`）：

```verilog
// Forward_Unit.v:54-64
case (MEM_opcode)
    `OPCODE_LOAD:        MEM_forward_data_value = byte_enable_logic_register_file_write_data;
    `OPCODE_ENVIRONMENT: MEM_forward_data_value = MEM_csr_read_data;
    `OPCODE_LUI:         MEM_forward_data_value = MEM_imm;
    `OPCODE_JAL:         MEM_forward_data_value = MEM_pc_plus_4;
    `OPCODE_JALR:        MEM_forward_data_value = MEM_pc_plus_4;
    default:             MEM_forward_data_value = MEM_alu_result;
endcase
```

**为什么必须按 opcode 分？** 因为"这条指令写回寄存器的值"取决于指令类型：

| 指令 | 写回值来自 |
|---|---|
| `add`/`sub`/逻辑/移位 | `alu_result` |
| `lw` | `ByteEnableLogic` 扩展后的读数据 |
| `lui` | `imm` |
| `jal`/`jalr` | `pc_plus_4` |
| CSR 指令 | `csr_read_data` |

如果一律用 `alu_result`，`lw`/`lui`/`jal` 的旁路就会送出错误的值。**这张表与第 5 章 §5.5.5 的写回 mux 是同一个逻辑**——旁路只是把写回 mux 提前到了 EX 级。

### 10.4.3 CSR 的旁路

CSR 指令之间也有依赖（如连续两条 `csrrw` 同一地址）。5SP 单独处理：

```verilog
// Forward_Unit.v:75-81
if (csr_hazard_mem)      csr_forward_data_value = MEM_csr_write_data;
else if (csr_hazard_wb)  csr_forward_data_value = WB_csr_write_data;
else                     csr_forward_data_value = csr_read_data;
```

`csr_hazard_mem`/`csr_hazard_wb` 由 `Hazard_Unit` 按 CSR 地址比较产生（第 12 章详述）。

## 10.5 load-use 冒险：旁路救不了

### 10.5.1 为什么

`lw` 的数据在 **MEM 级**才从存储器读出（同步读），而紧跟它的指令在 **EX 级**就需要这个值。

```text
周期    IF      ID      EX      MEM     WB
 3     i3      i2      i1(lw)
 4     i4      i3      i2      i1(lw)   ← lw 的数据此刻才有
 5     i5      i4      i3      i2      i1
              ↑
        i2 在第 4 周期进入 EX，需要 lw 的数据
        但 lw 的数据在第 4 周期末才产生 → 来不及
```

**旁路只能把"已经产生"的数据送回去，不能把"还没产生"的数据提前。** 所以必须**停顿 1 拍**。

### 10.5.2 5SP 的检测与处理

`Hazard_Unit.v:47` 的检测条件：

```verilog
wire load_hazard = (EX_opcode == `OPCODE_LOAD && (EX_rd != 5'd0)
                    && ((EX_rd == ID_rs1) || (EX_rd == ID_rs2)));
```

三个条件缺一不可：

| 条件 | 为什么 |
|---|---|
| `EX_opcode == OPCODE_LOAD` | 只有 load 才有这个问题 |
| `EX_rd != 5'd0` | 写 x0 无效，不构成依赖 |
| `EX_rd == ID_rs1 \|\| EX_rd == ID_rs2` | 下一条指令真的读这个寄存器 |

处理（`Hazard_Unit.v:74-80`）：

```verilog
if (load_hazard) begin
    IF_ID_stall = 1'b1;
    ID_EX_stall = 1'b1;
    EX_MEM_stall = 1'b1;
    MEM_WB_stall = 1'b1;
    ID_EX_flush = 1'b1;
end
```

**注意 `ID_EX_flush = 1'b1` 这一条**：停顿期间 ID/EX 寄存器被冲刷成 NOP。这一拍插入的"空泡"就是代价。

### 10.5.3 时序图

```text
周期    IF        ID        EX        MEM       WB
 3     add       lw        ...
 4     sub       add       lw        ...
 5     (stall)   sub       NOP       add       lw      ← 插入空泡
 6     next      (stall)   sub       NOP       add     ← sub 在此进 EX，旁路拿到 lw 数据
```

第 5 周期 `IF_ID_stall` 与 `ID_EX_stall` 同时为 1，PC 与 ID 级内容保持不变；`ID_EX_flush` 把 ID/EX 置为 NOP。到第 6 周期 `sub` 进入 EX 时，`lw` 的数据已在 `EX_MEM` 寄存器中，**旁路生效**。

## 10.6 旁路与停顿的配合

`Hazard_Unit` 同时输出旁路使能与停顿信号，两者是**互补**的：

| 情况 | 旁路 | 停顿 | 结果 |
|---|---|---|---|
| 无依赖 | `hazard_* = 00` | 无 | 用 ID 级读到的值 |
| 依赖 MEM 级指令（非 load） | `hazard_mem = 1x` | 无 | 从 `EX_MEM` 旁路 |
| 依赖 WB 级指令 | `hazard_wb = 1x` | 无 | 从 `MEM_WB` 旁路 |
| **依赖 EX 级的 load** | — | **stall 1 拍** | 插入 NOP，下一拍再旁路 |

**旁路检测的是 EX 级的源寄存器**（`EX_rs1`/`EX_rs2`）与 MEM/WB 级的目的寄存器：

```verilog
// Hazard_Unit.v:48-51
wire mem_hazard_rs1 = MEM_register_write_enable && (MEM_rd != 5'd0) && (MEM_rd == EX_rs1);
wire mem_hazard_rs2 = MEM_register_write_enable && (MEM_rd != 5'd0) && (MEM_rd == EX_rs2);
wire wb_hazard_rs1  = WB_register_write_enable  && (WB_rd  != 5'd0) && (WB_rd  == EX_rs1);
wire wb_hazard_rs2  = WB_register_write_enable  && (WB_rd  != 5'd0) && (WB_rd  == EX_rs2);
```

而 **load-use 检测的是 ID 级的源寄存器**（`ID_rs1`/`ID_rs2`）与 EX 级的目的寄存器——因为要判断"下一条指令会不会用到还没产生的数据"。

### 10.6.1 WB 优先级的处理

```verilog
// Hazard_Unit.v:71-72
hazard_wb[0] = wb_hazard_rs1 && !mem_hazard_rs1;
hazard_wb[1] = wb_hazard_rs2 && !mem_hazard_rs2;
```

`&& !mem_hazard_rs1` 保证 MEM 与 WB 同时命中时**只选 MEM**（更年轻的指令）。这与 `Forward_Unit` 的 `hazard_mem ? 2'b10 : hazard_wb ? 2'b11 : 2'b00` 是**双重保险**——两处都做了优先级处理。

## 10.7 性能影响

| 场景 | 代价 |
|---|---|
| 旁路命中 | **0 拍**（无代价） |
| load-use 停顿 | **1 拍** |
| 理想 CPI | 1 |
| 实际 CPI | 1 + load-use 频率 |

例：load 占 20%，其中 50% 紧跟被使用 → load-use 频率 10% → CPI ≈ 1.1。

> **对比 37F**：37F 每个 load 都占 2 拍（100% 停顿），CPI ≈ 1.2。流水线的旁路把"非 load 依赖"全部消除了，只剩 load-use 这一种。**这就是流水线的核心收益。**

## 10.8 常见错误

| 错误 | 后果 | 纠正 |
|---|---|---|
| 以为 forwarding 能解决所有数据冒险 | load-use 没处理，结果错 | load-use 必须停顿 1 拍 |
| **以为 37F 需要 forwarding** | **画蛇添足** | **单周期读组合/写同步，天然无冒险（第 7 章 §7.7）** |
| 旁路一律用 `alu_result` | `lw`/`lui`/`jal` 旁路值错误 | 按 opcode 选写回源，见 §10.4.2 |
| MEM 与 WB 同时命中时选 WB | 拿到较旧的指令结果 | **MEM 优先**（更年轻），见 §10.4.1 |
| load-use 检测漏掉 `rd != 0` | 对 x0 的假依赖造成无谓停顿 | 必须加 `EX_rd != 5'd0` |
| 把 stall 与 flush 混用 | 指令被错误作废或错误保留 | stall=保持；flush=作废成 NOP |
| 以为 WAR/WAW 需要处理 | 浪费硬件 | 五级流水中不出现，第 16 章乱序才需要 |

## 10.9 练习

> **必做题**：概念题 1、2、3；纸面题 1、2、3；阅读题 1、2。参考答案见 `appendix/C-练习参考答案.md` 第 10 章。

### 概念题

1. `[基础]` 什么是数据冒险？用 `add x5,x6,x7` 后跟 `add x8,x5,x6` 说明。
2. `[基础]` 为什么五级流水只需处理 RAW，不必处理 WAR/WAW？
3. `[基础]` 为什么 load-use 冒险不能只靠旁路解决？
4. `[基础]` 旁路为什么必须按 opcode 选择数据源？举 `lw` 与 `jal` 的例子。
5. `[进阶]` MEM 与 WB 同时能提供同一个寄存器的值时，为什么必须选 MEM？
6. `[进阶]` `Hazard_Unit` 的 load-use 检测用 `ID_rs1/ID_rs2`，而旁路检测用 `EX_rs1/EX_rs2`。为什么？
7. `[进阶]` 为什么 load-use 停顿时除了 stall 还要 `ID_EX_flush`？只 stall 不 flush 会怎样？
8. `[选做]` 如果把数据存储器改成组合读（异步读），load-use 冒险还需要停顿吗？代价是什么？

### 纸面题

1. `[基础]` 给定序列 `add x5,x6,x7` / `add x8,x5,x6` / `add x9,x8,x5`，画出五级流水时空图，标出每次旁路发生在哪一级、哪一拍。

2. `[基础]` 给定序列 `lw x5, 0(x6)` / `add x8, x5, x6`，画出时空图，标出停顿的那一拍与旁路发生的位置。

3. `[基础]` 序列 `lw x5,0(x6)` / `addi x7,x7,1` / `add x8,x5,x6` 是否需要停顿？为什么？

4. `[进阶]` 承接题 2，如果停顿信号只作用于 `IF_ID_stall` 而不加 `ID_EX_flush`，`add` 会被执行几次？

5. `[进阶]` 程序有 1000 条指令，其中 150 条 load，60 条构成 load-use 冒险。求实际 CPI 与总周期数。

6. `[选做]` 设计一个测试序列，覆盖 MEM→EX 与 WB→EX 两种旁路，并说明如何用波形区分它们。

### 阅读题

1. `[基础]` 打开 `../materials/src/basic_rv32s/guidelines/clean_rtl/RV32I46F_5SP/Forward_Unit.v`，找出 `alu_forward_source_select_a` 的三级优先级。
2. `[基础]` 在同文件找出 `MEM_forward_data_value` 的 `case`，说明为什么 `OPCODE_LOAD` 不用 `MEM_alu_result`。
3. `[进阶]` 打开 `Hazard_Unit.v`，找出 `load_hazard` 的三个条件，逐条解释。
4. `[进阶]` 在同文件找出 `hazard_wb[0]` 的表达式，说明 `&& !mem_hazard_rs1` 的作用。
5. `[选做]` 在 `RV32I46F_5SP_Debug.v` 中找出 `ForwardUnit` 的例化，确认它的 `hazard_mem`/`hazard_wb` 来自 `HazardUnit`。

### 溯源题

1. `[基础]` 在 [SPEC] 第 2 章确认 `x0` 恒为 0、写入被忽略，说明为什么所有冒险检测都要加 `rd != 0`。
2. `[进阶]` 阅读 `../materials/src/basic_rv32s/guidelines/architecture_logics/46F_5SP_Architecture/[46F5SP]Forward_Unit.md`，对照源码核对其描述。
3. `[选做]` 说明为什么旁路网络会增加布线复杂度与功耗，工业设计上如何权衡。

## 10.10 波形观察点

> 5SP 的 VCS 仿真尚未执行，本节标「未运行（待补）」。以下为源码推导的预期现象。

| 观察对象 | 预期现象 | 对应小节 |
|---|---|---|
| `hazard_mem[0]` | `i2` 依赖 `i1`（非 load）时为 1 | §10.4.1 |
| `hazard_wb[0]` | 依赖隔 2 条的指令时为 1；与 `hazard_mem` 同时为 1 时被压低 | §10.6.1 |
| `alu_forward_source_select_a` | `2'b10`=MEM 旁路；`2'b11`=WB 旁路；`2'b00`=不旁路 | §10.4.2 |
| `load_hazard` | load 后紧跟使用其结果的指令时为 1 | §10.5.2 |
| `IF_ID_stall` / `ID_EX_stall` | load-use 停顿期间同为 1 | §10.5.2 |
| `ID_EX_flush` | load-use 停顿期间为 1，`EX_instruction` 变成 NOP | §10.5.3 |

## 本章小结

流水线把"读寄存器"（ID 级）和"写寄存器"（WB 级）拆到不同周期，产生 RAW **数据冒险**（Data Hazard）。**Forwarding** 把结果从 `EX_MEM`/`MEM_WB` 直接送回 EX 级 ALU 输入，覆盖绝大多数情况且零代价；**load-use 冒险**因为数据在 MEM 级才产生，旁路来不及，必须停顿 1 拍。

5SP 的 `Forward_Unit` 按 opcode 选择正确的写回源（`alu_result` / load 数据 / `imm` / `pc_plus_4` / CSR 数据），`Hazard_Unit` 同时产生旁路使能与停顿/冲刷信号。MEM 优先于 WB 的优先级在两处都有实现。

**关键对比**：37F 单周期每个 load 都占 2 拍；流水线只对 load-use 停顿，旁路消除了其余全部依赖。这就是流水线相对单周期的核心收益。

## 术语增量表

本章新引入的术语（完整表见 `GLOSSARY.md`）：

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 数据冒险 | Data Hazard | 后一条指令依赖前一条尚未写回的结果 | 第 10 章 |
| 旁路 | Forwarding / Bypassing | 把结果从后级直接送到前级，不等写回 | 第 10 章 |
| 装载-使用冒险 | Load-use Hazard | load 结果紧接被下一条指令使用，需停顿 | 第 10 章 |
| 写后读 | RAW (Read After Write) | 五级流水中唯一需要处理的数据依赖 | 第 10 章 |

## 本章来源与版本

源码基线：`../materials/src/basic_rv32s/guidelines/clean_rtl/RV32I46F_5SP/Forward_Unit.v`（82 行）、`Hazard_Unit.v`（110 行），commit `69f8f12cde96…`。模块说明见 `../materials/src/basic_rv32s/guidelines/architecture_logics/46F_5SP_Architecture/[46F5SP]Forward_Unit.md` 与 `[46F5SP]Hazard_Unit.md`。

> 5SP 的 VCS 仿真尚未执行，本章命令标「未运行（待补）」。

版本：[RTL-5SP] `basic_rv32s` commit `69f8f12cde96…`；教材修订 2026-12-07。
