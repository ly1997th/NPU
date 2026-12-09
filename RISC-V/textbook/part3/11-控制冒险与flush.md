# 第 11 章 控制冒险与 flush

## 11.1 学习目标

读完本章，你应该能：

1. 说清控制冒险的成因：分支结果在 EX 级才知道，IF 级已在取后续指令。
2. 解释为什么 `jal` 也有 2 拍惩罚（除非提前到 ID 级）。
3. 区分**静态预测**与**动态预测**，说明 5SP 用的是哪一种。
4. 读懂 5SP 的 `BranchPredictor`：`prediction_counter` 的 2 位饱和计数器。
5. 说明 `branch_prediction_miss` 如何触发 flush。

**必做题**：§11.9 概念题 1、2、3、4；纸面题 1、2；阅读题 1、2。

## 11.2 先修知识

- 第 9 章的流水线寄存器与 flush/stall 区别。
- 第 10 章的旁路与停顿。
- 第 6 章 §6.6 的分支逻辑（ALU 复用）。

## 11.3 什么是控制冒险

### 11.3.1 成因

分支指令在 **EX 级**才能确定方向（`BranchLogic` 用 ALU 的 `alu_zero` 判断），而 IF 级在同一时刻已经在取下一条指令了：

```text
周期    IF        ID        EX        MEM       WB
 3     i3        i2        i1(beq)
 4     i4        i3        i2        i1(beq)   ← 分支结果此刻才确定
                ↑
        i3、i4 可能是错的（分支成立时应跳走）
```

**控制冒险（Control Hazard）**：分支/跳转导致后续取指地址不确定。

### 11.3.2 惩罚

| 事件 | 结果确定于 | 已取入的错误指令 | 惩罚 |
|---|---|---|---|
| 条件分支（预测失败） | EX 级末 | IF、ID 两级 | **2 拍** |
| `jal` / `jalr` | EX 级末 | IF、ID 两级 | **2 拍** |
| 预测正确 | — | 无 | **0 拍** |

> **为什么 `jal` 也有惩罚？** `jal` 的目标地址由 ALU 算（`PC + imm`），同样在 EX 级末才得到。虽然 `jal` 是无条件跳转、方向确定，但**目标地址**要到 EX 级才知道。第 12 章会提到 `jalr` 更麻烦——目标依赖寄存器值。

## 11.4 三种应对策略

| 策略 | 做法 | 代价 | 5SP 是否采用 |
|---|---|---|---|
| **停顿等待** | 分支时冻结 IF/ID，直到结果确定 | 每次 2 拍 | ❌ |
| **静态预测** | 固定假设"不跳转"（或"跳转"） | 预测错时 2 拍 | 37F 隐含 |
| **动态预测** | 用历史信息预测方向 | 硬件开销；预测错时 2 拍 | ✅ **5SP** |

**5SP 选择动态预测**，因为分支行为常有规律（例如循环末尾的分支几乎总是跳回），2 位饱和计数器能以很小的硬件代价把命中率做到 80–95%。

## 11.5 5SP 的 BranchPredictor

`Branch_Predictor.v`（53 行）实现了一个**全局 2 位饱和计数器**。

### 11.5.1 预测逻辑

```verilog
// Branch_Predictor.v:21-29
always @(*) begin
    if (IF_opcode == `OPCODE_BRANCH) begin
        branch_estimation = prediction_counter[1];        // ← 取高位作为预测
        branch_target = prediction_target;
    end else begin
        branch_estimation = 1'b0;
        branch_target = {XLEN{1'b0}};
    end
end
```

`prediction_counter[1]`（最高位）作为预测方向：

| `prediction_counter` | 预测 | 状态名 |
|---|---|---|
| `2'b00` | 不跳 | 强不跳 |
| `2'b01` | 不跳 | 弱不跳 |
| `2'b10` | **跳** | 弱跳 |
| `2'b11` | **跳** | 强跳 |

### 11.5.2 状态转移（饱和计数）

```verilog
// Branch_Predictor.v:38-50
case ({EX_branch_taken, prediction_counter})
    3'b0_00: prediction_counter <= 2'b00;   // 不跳，停在强不跳
    3'b0_01: prediction_counter <= 2'b00;   // 不跳，弱不跳 → 强不跳
    3'b0_10: prediction_counter <= 2'b01;   // 不跳，弱跳 → 弱不跳
    3'b0_11: prediction_counter <= 2'b10;   // 不跳，强跳 → 弱跳
    3'b1_00: prediction_counter <= 2'b01;   // 跳，强不跳 → 弱不跳
    3'b1_01: prediction_counter <= 2'b10;   // 跳，弱不跳 → 弱跳
    3'b1_10: prediction_counter <= 2'b11;   // 跳，弱跳 → 强跳
    3'b1_11: prediction_counter <= 2'b11;   // 跳，停在强跳
endcase
```

画成状态图：

```text
        跳                跳                跳
  ┌──────────┐      ┌──────────┐      ┌──────────┐
  │ 强不跳   │─────▶│ 弱不跳   │─────▶│ 弱跳     │─────▶┌──────────┐
  │  2'b00   │      │  2'b01   │      │  2'b10   │      │ 强跳     │
  │ 预测:不跳│◀─────│ 预测:不跳│◀─────│ 预测:跳  │◀─────│  2'b11   │
  └──────────┘      └──────────┘      └──────────┘      │ 预测:跳  │
       ▲ 不跳             ▲ 不跳             ▲ 不跳        └──────────┘
       └──────────────────┴──────────────────┴────────────────▲
                                                    不跳（饱和）
```

**"饱和"的含义**：到达 `2'b00` 或 `2'b11` 后继续同方向不再变化。这让预测器对**偶发的异常行为不敏感**——一次误预测不会立刻翻转预测方向，需要连续两次反向才改变。这是 2 位计数器相对 1 位（"上次跳就预测跳"）的核心优势。

### 11.5.3 预测目标地址

```verilog
// Branch_Predictor.v:20
wire [XLEN-1:0] prediction_target =
    branch_estimation ? (IF_pc + IF_imm) : (IF_pc + {{XLEN-3{1'b0}}, 3'd4});
```

预测"跳"时，**目标地址在 IF 级就按 `PC + imm` 算好了**。这是关键：预测不只是猜方向，还要立刻给出目标，否则预测成功也没有收益。

`IF_imm` 在顶层用组合逻辑直接从指令位重排（`RV32I46F_5SP_Debug.v:50`）：

```verilog
assign IF_imm = {{20{instruction[31]}}, instruction[7], instruction[30:25], instruction[11:8], 1'b0};
```

这正是第 2 章 §2.7 的 B 型立即数公式——**在 IF 级就重排，避免等译码器**。

## 11.6 预测失败与 flush

### 11.6.1 顶层如何判断"预测失败"

`branch_prediction_miss` 由 `BranchLogic` 与预测值比较产生（`RV32I46F_5SP_Debug.v`）：

```text
预测跳（branch_estimation=1）  但实际不跳（branch_taken=0）  → miss
预测不跳（branch_estimation=0）但实际跳（branch_taken=1）    → miss
预测与实际一致                                              → 命中，无惩罚
```

### 11.6.2 PC_Controller 的优先级

`PC_Controller.v`（32 行）的多路选择，**顺序即优先级**：

```verilog
// PC_Controller.v:15-30
if (!pc_stall) begin
    if (trapped)                              next_pc = trap_target;
    else if (trapped == 1'b0 && jump)         next_pc = jump_target;
    else if (trapped == 1'b0 && branch_prediction_miss)
                                              next_pc = branch_target_actual;
    else if (trapped == 1'b0 && branch_estimation)
                                              next_pc = branch_target;
    else                                      next_pc = pc + 4;
end else begin
    next_pc = pc;
end
```

| 优先级 | 条件 | next_pc | 场景 |
|---|---|---|---|
| 1（最高） | `trapped` | `trap_target` | 异常（第 12 章） |
| 2 | `jump` | `jump_target` | `jal`/`jalr` |
| 3 | `branch_prediction_miss` | `branch_target_actual` | **纠正预测错误** |
| 4 | `branch_estimation` | `branch_target` | 预测跳，走预测目标 |
| 5 | 默认 | `pc + 4` | 顺序执行 |
| — | `pc_stall` | `pc` | 停顿（最高优先级，覆盖上面全部） |

> **注意 `pc_stall` 在最外层**：停顿期间无论什么条件都不动 PC。

### 11.6.3 flush 的触发

`Hazard_Unit.v:81-84`：

```verilog
if (trap_done && (branch_prediction_miss || EX_jump)) begin
    IF_ID_flush = 1'b1;
    ID_EX_flush = 1'b1;
end
```

**只 flush 前两级**（IF/ID 与 ID/EX），因为 EX 级及之后的指令都是分支之前的、正确的。`flush` 把它们置为 NOP（`32'h0000_0013`，第 9 章 §9.5.2）。

`trap_done` 这个条件看起来多余（它属于异常路径），但它保证异常处理期间不会误触发分支 flush——第 12 章会解释。

### 11.6.4 预测失败的全过程

以 `beq x5, x6, target` 为例，预测"不跳"但实际相等：

```text
周期   IF           ID           EX              MEM        WB
 3    i3(错)       i2(错)       beq
 4    i4(错)       i3(错)       i2 → NOP        beq       ← 判定 miss
                                  ↑
                          IF_ID_flush / ID_EX_flush
                          i2、i3 被作废为 NOP
 5    target+0     NOP          NOP             NOP       beq
 6    target+4     target+0     NOP             NOP       NOP
```

代价：**2 拍**（`i2`、`i3` 被冲刷）。

若预测正确，则 `i2`、`i3` 正常执行，**0 拍惩罚**。

## 11.7 37F 对比

| 方面 | 37F（单周期） | 5SP（五级流水） |
|---|---|---|
| 分支判断 | 同一周期内完成 | EX 级 |
| 控制冒险 | **不存在**（分支与取指在同一拍） | 存在 |
| 预测 | 无 | 2 位饱和计数器 |
| 分支惩罚 | 0 拍 | 预测错 2 拍；预测对 0 拍 |
| 目标地址计算 | `PCController` 组合逻辑 | IF 级预算预测目标 |

> **37F 为什么没有控制冒险？** 因为它没有流水线——分支判断和取指在同一个时钟周期内完成，`next_pc` 直接由组合逻辑算出并在下个沿生效。**控制冒险是流水线带来的代价。**

## 11.8 常见错误

| 错误 | 后果 | 纠正 |
|---|---|---|
| 以为 `jal` 没有惩罚 | 少算 2 拍 | `jal` 目标在 EX 级算出，同样 2 拍 |
| 以为预测成功就没有收益 | 设计时不算预测目标 | 预测跳时目标地址必须**在 IF 级**算好 |
| flush 时冲刷所有四级 | 把分支之前的正确指令也作废 | **只 flush IF/ID 与 ID/EX** |
| 用 1 位预测器 | 一次误预测就翻转方向 | 2 位饱和计数器抗偶发噪声 |
| 把 `pc_stall` 放在 `trapped` 后面 | 停顿时异常无法处理 | `pc_stall` 在最外层（第 12 章会讨论交互） |
| **以为 37F 有控制冒险** | **画蛇添足** | **单周期无控制冒险** |
| 预测目标用译码后的 `imm` | 目标晚一拍算出，预测无收益 | 用 IF 级组合逻辑重排的 `IF_imm` |

## 11.9 练习

> **必做题**：概念题 1、2、3、4；纸面题 1、2；阅读题 1、2。参考答案见 `appendix/C-练习参考答案.md` 第 11 章。

### 概念题

1. `[基础]` 什么是控制冒险？为什么它的惩罚是 2 拍？
2. `[基础]` 为什么 `jal` 是无条件跳转，却和条件分支一样有 2 拍惩罚？
3. `[基础]` 2 位饱和计数器相比 1 位预测器有什么优势？举一个具体序列说明。
4. `[基础]` 为什么预测"跳"时必须在 IF 级就把目标地址算出来？
5. `[进阶]` 为什么预测失败时只 flush IF/ID 与 ID/EX，而不 flush EX/MEM 与 MEM/WB？
6. `[进阶]` `PC_Controller` 中 `branch_prediction_miss` 的优先级为什么高于 `branch_estimation`？如果反过来会怎样？
7. `[进阶]` `Hazard_Unit` 的 flush 条件里有 `trap_done &&`。这个条件起什么作用？去掉会怎样？
8. `[选做]` 如果把分支判断从 EX 级提前到 ID 级（增加专用比较器），惩罚能降到几拍？硬件代价是什么？

### 纸面题

1. `[基础]` 某循环分支的实际结果序列为「跳、跳、跳、不跳」重复 4 轮（共 16 次），`prediction_counter` 初始为 `2'b10`（弱跳）。逐拍写出计数器的值与预测结果，统计 2 位预测器的命中次数。

2. `[基础]` 画出"预测不跳、实际跳转"时的五级流水时空图，标出被 flush 的指令与损失拍数。

3. `[进阶]` 承接题 1，改用 **1 位预测器**（"上次跳就预测跳"，初始预测为"跳"）跑同一序列，统计命中次数。**两者差多少？为什么？**

   > 这道题是理解"饱和"价值的关键：2 位预测器在循环退出那一次误预测后，计数器只降到 `2'b10`（仍预测跳），因此**重新进入循环时不会再次误预测**；1 位预测器则会连续误预测两次（退出一次、重入一次）。

4. `[进阶]` 一个程序有 1000 条指令，其中 150 条分支，预测命中率 85%。求因控制冒险损失的总周期数与实际 CPI。

5. `[选做]` 构造一个让 2 位饱和计数器**完全失效**（命中率接近 0）的序列，并说明为什么。提示：考虑「跳、不跳」严格交替的情形。

### 阅读题

1. `[基础]` 打开 `../materials/src/basic_rv32s/guidelines/clean_rtl/RV32I46F_5SP/Branch_Predictor.v`，找出 `branch_estimation` 取的是 `prediction_counter` 的哪一位。
2. `[基础]` 在同文件找出 8 个 `case` 分支，验证它们构成饱和计数（`2'b00`/`2'b11` 不再变化）。
3. `[进阶]` 打开 `PC_Controller.v`，按顺序列出 5 个 `next_pc` 分支及其条件。
4. `[进阶]` 在 `RV32I46F_5SP_Debug.v` 中找出 `IF_imm` 的 `assign`，说明它为什么是 B 型立即数公式。
5. `[进阶]` 在 `Hazard_Unit.v` 中找出 `branch_prediction_miss` 触发 flush 的分支，确认它只 flush 两级。
6. `[选做]` 阅读 `../materials/src/basic_rv32s/guidelines/architecture_logics/46F_5SP_Architecture/[46F5SP]Branch_Predictor.md`，对照源码核对其描述。

### 溯源题

1. `[基础]` 在 [SPEC] 第 2 章找到 B 型分支的立即数编码，确认 `IF_imm` 的重排公式与之等价。
2. `[进阶]` 说明为什么 5SP 的预测器是**全局**的（一个计数器）而不是**每分支一个**（按 PC 索引）。这有什么代价？
3. `[选做]` 第 19 章会讲 gshare 与 TAGE。查阅 `../materials/papers/gshare-equivalence-checked-2026.pdf`，说明它们相对 2 位饱和计数器的改进方向。

## 11.10 波形观察点

> 5SP 的 VCS 仿真尚未执行，本节标「未运行（待补）」。以下为源码推导的预期现象。

| 观察对象 | 预期现象 | 对应小节 |
|---|---|---|
| `prediction_counter` | 随分支结果在 `00`↔`11` 间移动，边界处饱和 | §11.5.2 |
| `branch_estimation` | 等于 `prediction_counter[1]`；非分支指令时为 0 | §11.5.1 |
| `branch_target` | 预测跳时为 `IF_pc + IF_imm`，否则为 `IF_pc + 4` | §11.5.3 |
| `branch_prediction_miss` | 预测与实际不符时为 1 | §11.6.1 |
| `IF_ID_flush` / `ID_EX_flush` | 预测失败时同为 1；`ID_instruction` 变 NOP | §11.6.3 |
| `next_pc` | 预测成功时走 `branch_target`；失败时走 `branch_target_actual` | §11.6.2 |

## 本章小结

分支结果在 EX 级才确定，而 IF 级已在取后续指令——这是**控制冒险**（Control Hazard）。预测失败要冲刷 IF/ID 与 ID/EX 两级，代价 2 拍；`jal`/`jalr` 因为目标地址同样在 EX 级算出，也有 2 拍惩罚。

5SP 用**全局 2 位**饱和计数器**（Saturating Counter）**做动态预测：取计数器最高位作为预测方向，预测跳时在 IF 级就算好 `PC + imm` 作为目标。饱和特性让预测器对偶发误预测不敏感。

`PC_Controller` 的优先级是 `trapped` > `jump` > `branch_prediction_miss` > `branch_estimation` > `pc+4`，外层再套 `pc_stall`。

**关键对比**：37F 单周期没有控制冒险（分支与取指在同一拍完成）。控制冒险是流水线带来的代价，动态预测把它摊薄到"预测失败时才付 2 拍"。

## 术语增量表

本章新引入的术语（完整表见 `GLOSSARY.md`）：

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 控制冒险 | Control Hazard | 分支/跳转导致后续取指地址不确定 | 第 11 章 |
| 静态预测 | Static Prediction | 编译期或设计期固定的分支方向假设 | 第 11 章 |
| 动态预测 | Dynamic Prediction | 用运行时历史信息预测分支方向 | 第 11 章 |
| 饱和计数器 | Saturating Counter | 到达边界后不再变化的计数器 | 第 11 章 |
| 预测失败 | Prediction Miss | 预测方向与实际不符 | 第 11 章 |

## 本章来源与版本

源码基线：`../materials/src/basic_rv32s/guidelines/clean_rtl/RV32I46F_5SP/Branch_Predictor.v`（53 行）、`PC_Controller.v`（32 行）、`Hazard_Unit.v`（110 行）、`RV32I46F_5SP_Debug.v`（719 行），commit `69f8f12cde96…`。模块说明见 `../materials/src/basic_rv32s/guidelines/architecture_logics/46F_5SP_Architecture/[46F5SP]Branch_Predictor.md`。

> 5SP 的 VCS 仿真尚未执行，本章命令标「未运行（待补）」。

版本：[RTL-5SP] `basic_rv32s` commit `69f8f12cde96…`；教材修订 2026-12-07。
