# 第 15 章 SoC、总线、MMIO 与 UART（仅仿真）

## 15.1 学习目标

读完本章，你应该能：

1. 说清 **SoC** 的组成：处理器核 + 存储器 + 外设 + 互连。
2. 解释**内存映射 I/O（MMIO）**：外设寄存器如何占用地址空间。
3. 读懂 BASIC_RV32s 的 `MMIO_Interface.v`：一个真实的地址译码 + UART 发送实现。
4. 理解为什么 **load/store 到外设**与到普通内存不同（副作用、不可缓存）。
5. 知道 UART 的基本时序与为什么需要波特率分频。

**必做题**：§15.9 概念题 1、2、3、4；纸面题 1、2、3；阅读题 1、2、3。

## 15.2 先修知识

- 第 5 章的数据存储器（地址译码、`alu_result[11:2]`）。
- 第 6 章的控制信号（`memory_read`/`memory_write`）。
- 第 14 章的缓存（为什么外设区域不能缓存）。

## 15.3 什么是 SoC

**SoC（System on Chip）**把完整系统集成在一块芯片上：

```text
┌──────────────────────────────────────────────────────┐
│                     SoC 顶层                          │
│  ┌──────────┐   ┌──────────┐   ┌──────────────────┐  │
│  │ 处理器核  │   │ 指令存储 │   │   数据存储        │  │
│  │ (5SP)    │   │  (I$)    │   │   (D$ / RAM)     │  │
│  └────┬─────┘   └──────────┘   └──────────────────┘  │
│       │                                              │
│       ▼                                              │
│  ┌────────────────────────────────────────────────┐  │
│  │         总线 / 互连（AXI / Wishbone）            │  │
│  └───┬───────────────┬──────────────┬──────────────┘  │
│      ▼               ▼              ▼                 │
│  ┌────────┐    ┌──────────┐   ┌──────────┐           │
│  │  UART  │    │  按键    │   │  LED     │           │
│  └────────┘    └──────────┘   └──────────┘           │
└──────────────────────────────────────────────────────┘
```

**37F 与 5SP 是"裸核"**——只有处理器核加两个存储器数组，没有总线与外设。本章把它们放进 SoC。

### 15.3.1 BASIC_RV32s 的两个 SoC

| 文件 | 用途 |
|---|---|
| `modules/46F5SP_SoC_TOP.v` | 调试型 SoC：按键单步、LED 状态、UART 输出调试信息 |
| `modules/46F5SP_MMIO_SoC_TOP.v` | MMIO 型 SoC：加 Benchmark Controller，测 Dhrystone |

**46F5SP_SoC_TOP 的端口**（`46F5SP_SoC_TOP.v:8-25`）：

```verilog
module RV32I46F5SPSoCTOP #(parameter XLEN = 32)(
    input clk,                      // 100MHz system clock from Nexys Video
    input reset_n,                  // System reset (active low)

    // Button Interface (Nexys Video)
    input btn_center,               // Single step execution
    input btn_up,                   // Continuous Execution / Pause
    input btn_down,                 // UART trigger: 发送当前 pc & instruction
    input btn_left,                 // UART trigger: 发送写寄存器地址与值
    input btn_right,                // UART trigger: 发送 EX 阶段 ALU 结果

    output [7:0] led,               // 状态 LED
    output uart_tx_in               // UART TX 引脚
);
```

**这五个按键就是一套硬件调试器**：单步、连续/暂停、查看 PC/指令、查看写回、查看 ALU 结果。比纯仿真方便——**但本书不做 FPGA 上板**（第 0 章 §0.2），本章只讲结构，不报上板结果。

## 15.4 总线

### 15.4.1 常见总线

| 总线 | 特点 | 本书材料中的使用者 |
|---|---|---|
| **AXI4** | 工业标准，支持乱序传输、多个 outstanding | RSD、Culsans（ACE 是 AXI 的缓存一致性扩展） |
| **Wishbone** | 简单、开源生态好 | Procyon |
| 私有总线 | 最简单，无握手 | BASIC_RV32s 的 MMIO |

### 15.4.2 最简单的握手

BASIC 的 MMIO 用**直接译码**，没有总线握手：

```verilog
wire uart_tx_hit   = (data_memory_address == UART_TX_ADDR);
wire uart_stat_hit = (data_memory_address == UART_STATUS_ADDR);
assign mmio_uart_status_hit = uart_tx_hit || uart_stat_hit;
```

**这是"地址译码"而非"总线事务"**——把数据存储器的地址/写使能直接引出来比较。好处是极简；坏处是无法扩展到多外设、无法插入等待周期。

真正的总线需要：

| 信号 | 作用 |
|---|---|
| `valid` / `ready` | 请求与应答（可插入等待） |
| `addr` | 地址 |
| `wdata` / `rdata` | 写/读数据 |
| `wstrb` | 字节选通（部分写） |
| `burst` | 突发传输（一次传多拍） |

## 15.5 MMIO：内存映射 I/O

### 15.5.1 概念

**MMIO（Memory-Mapped I/O）**：把外设寄存器映射到地址空间，用普通的 `load`/`store` 访问。

```text
地址空间：
0x0000_0000 ┌──────────────┐
            │ 指令存储器    │
0x1000_0000 ├──────────────┤
            │ 数据存储器    │
0x1001_0000 ├──────────────┤
            │ UART TX（只写）│  ← 写这里 = 发一个字节
0x1001_0004 ├──────────────┤
            │ UART 状态（只读）│ ← 读这里 = 查忙闲
            └──────────────┘
```

**好处**：不需要专用 I/O 指令，RISC-V 因此只有 load/store 两种访存（第 1 章 §1.6）。

**代价**：外设地址不能被缓存（第 14 章）——否则读状态寄存器会拿到旧值。

### 15.5.2 BASIC 的 MMIO 实现

`../materials/src/basic_rv32s/modules/MMIO_Interface.v` 全文不到 40 行，是一个**极简但完整**的 MMIO 实现：

```verilog
module MMIO_Interface (
    input clk,
    input reset,
    input [31:0] data_memory_write_data,
    input [31:0] data_memory_address,
    input data_memory_write_enable,
    input UART_busy,

    output reg [7:0] mmio_uart_tx_data,
    output [31:0] mmio_uart_status,
    output reg mmio_uart_tx_start,
    output mmio_uart_status_hit
);
    localparam UART_TX_ADDR     = 32'h10010000;   // Write-Only
    localparam UART_STATUS_ADDR = 32'h10010004;   // Read-Only
```

**地址译码**：

```verilog
wire uart_tx_hit   = (data_memory_address == UART_TX_ADDR);
wire uart_stat_hit = (data_memory_address == UART_STATUS_ADDR);
assign mmio_uart_status_hit = uart_tx_hit || uart_stat_hit;
assign mmio_uart_status = uart_stat_hit ? {31'h0, UART_busy} : 32'h0;
```

**写 UART TX**：

```verilog
always @ (posedge clk or posedge reset) begin
    if (reset) begin
        mmio_uart_tx_data  <= 8'h0;
        mmio_uart_tx_start <= 1'b0;
    end else begin
        mmio_uart_tx_start <= 1'b0;              // ← 默认拉低，单周期脉冲

        if (data_memory_write_enable && uart_tx_hit && !UART_busy) begin
            mmio_uart_tx_data  <= data_memory_write_data[7:0];  // ← 只取低 8 位
            mmio_uart_tx_start <= 1'b1;
        end
    end
end
```

**读懂这段的四个要点**：

1. **`mmio_uart_tx_start` 是单周期脉冲**：先默认拉低，命中时置 1，下一拍自动回 0。
2. **`!UART_busy` 是流控**：UART 忙时写入被**静默丢弃**（没有错误报告）。
3. **只取低 8 位**：UART 是字节接口，写 32 位字只发最低字节。
4. **状态寄存器只读**：读到 `{31'h0, UART_busy}`——bit 0 表示忙。

### 15.5.3 用汇编访问

```asm
# 发送字符 'A'（0x41）
    li   t0, 0x10010000      # UART TX 地址
    li   t1, 0x41            # 'A'
    sw   t1, 0(t0)           # 写入即发送

# 等待 UART 空闲
1:  li   t0, 0x10010004      # UART 状态地址
    lw   t1, 0(t0)
    andi t1, t1, 1           # bit 0 = busy
    bnez t1, 1b              # 忙则继续等
```

> **注意**：`sw` 到 UART 后**不需要**再读回确认——MMIO 的写有副作用（发送字符），不是普通内存。

## 15.6 UART

### 15.6.1 什么是 UART

**UART（Universal Asynchronous Receiver/Transmitter）**：异步串行通信。

```text
空闲 ──┐     ┌───┬───┬───┬───┬───┬───┬───┬───┬───┐
       └─────┤起始│ D0│ D1│ D2│ D3│ D4│ D5│ D6│ D7│奇偶│停止│
       低电平  低                      数据            高
```

| 参数 | 常见值 |
|---|---|
| 波特率 | 9600 / 115200 |
| 数据位 | 8 |
| 奇偶校验 | 无（最常见） |
| 停止位 | 1 |

**"异步"意味着没有时钟线**——收发双方靠约定好的波特率各自计时。因此**波特率必须精确匹配**，否则采样点偏移会导致误码。

### 15.6.2 波特率分频

假设系统时钟 50 MHz、目标波特率 115200：

```text
分频系数 = 50_000_000 / 115200 ≈ 434
```

发送器每 434 个时钟周期输出一个位。

`46F5SP_SoC_TOP.v:28-40` 有一个时钟分频（100 MHz → 50 MHz）：

```verilog
// Clock Divider: 100MHz -> 50MHz
reg clk_50mhz_unbuffered;
wire clk_50mhz;

BUFG clk_50mhz_bufg (               // Vivado 自动综合，无需 include
    .I(clk_50mhz_unbuffered),
    .O(clk_50mhz)
);

always @(posedge clk or posedge reset) begin
    if (reset) clk_50mhz_unbuffered <= 1'b0;
    else       clk_50mhz_unbuffered <= ~clk_50mhz_unbuffered;
end
```

**注意 `BUFG`**：这是 Xilinx 的全局时钟缓冲原语，**不能仿真**（需 Vivado 综合时自动插入）。这也是本书不做上板的原因之一。

### 15.6.3 BASIC 的 UART 模块

| 文件 | 作用 |
|---|---|
| `modules/UART_TX.v` | 发送器（并转串） |
| `modules/Debug_UART_Controller.v` | 调试信息格式化与发送 |
| `modules/Unified_UART_Controller.v` | 统一控制器（含 `benchmark_start` 输出） |

## 15.7 外设访问与普通内存的差别

| | 普通内存 | MMIO 外设 |
|---|---|---|
| 读 | 可重复、无副作用 | **可能有副作用**（读状态可能清中断标志） |
| 写 | 可缓存、可合并 | **不可缓存**、不可合并 |
| 访问次数 | 多次读同一地址结果相同 | **多次读可能得到不同结果** |
| 顺序 | 可乱序（硬件保证语义） | **必须保序**（`fence`） |

### 15.7.1 为什么需要 fence

```asm
    sw   t1, 0(t0)      # 写 UART TX
    sw   t2, 0(t0)      # 再写一次
```

如果硬件把两次写合并成一次，第二个字符就丢了。RISC-V 的 `fence` 指令（第 2 章 §2.5 的 MISC-MEM）用于约束访存顺序。

### 15.7.2 为什么外设区域不能缓存

如果 UART 状态寄存器被缓存：

```asm
1:  lw   t1, 0(t0)      # 第一次读：真的访问 UART，缓存起来
    andi t1, t1, 1
    bnez t1, 1b          # 之后每次读都拿到缓存的旧值 → 死循环
```

**解决**：外设地址区域在页表/MMU 中标记为不可缓存，或在缓存控制器里划出非缓存窗口。CVW 的 `cache.sv` 用 `READ_ONLY_CACHE` 等参数区分 I$/D$，更完整的做法是按地址范围配置属性（**本书材料未覆盖**）。

## 15.8 常见错误

| 错误 | 后果 | 纠正 |
|---|---|---|
| 以为 MMIO 写可以缓存 | 外设不响应 | 外设区域必须不可缓存 |
| 连续写 UART 不查 busy | 字符被丢弃 | BASIC 的实现**忙时静默丢弃**，见 §15.5.2 |
| 波特率不匹配 | 收到乱码 | 分频系数 = 时钟 / 波特率 |
| 忘了 `fence` | 访存乱序导致外设行为异常 | 外设访问前后加 `fence` |
| **以为 37F 有 MMIO** | **误判能力** | **37F 无总线无外设，见 §15.3** |
| **在 37F 上访问 `0x1001_0000`** | **地址混叠到 word 0** | **37F 只译码 `alu_result[11:2]`，见第 5 章 §5.8.2** |
| 以为 `sw` 到 UART 后要读回确认 | 多余操作 | MMIO 写有副作用，无需读回 |
| 用 32 位读 UART 状态期望 32 位有效 | 误判 | 状态只有 bit 0（busy），其余为 0 |

## 15.9 练习

> **必做题**：概念题 1、2、3、4；纸面题 1、2、3；阅读题 1、2、3。参考答案见 `appendix/C-练习参考答案.md` 第 15 章。

### 概念题

1. `[基础]` SoC 由哪几部分组成？37F 缺了哪些？
2. `[基础]` 什么是 MMIO？它相比专用 I/O 指令有什么好处与代价？
3. `[基础]` 为什么外设区域不能缓存？举 UART 状态寄存器的例子说明。
4. `[基础]` BASIC 的 MMIO 里，`mmio_uart_tx_start` 为什么是单周期脉冲？它怎么实现的？
5. `[基础]` BASIC 的 UART 忙时写入会发生什么？这是好设计吗？
6. `[进阶]` 为什么访问外设前后需要 `fence`？举一个具体场景。
7. `[进阶]` UART 为什么叫"异步"？波特率不匹配会导致什么？
8. `[选做]` 46F5SP_SoC_TOP 的五个按键构成了一套硬件调试器。说明它相比纯仿真调试的优劣。

### 纸面题

1. `[基础]` 系统时钟 50 MHz、目标波特率 115200、8N1。求分频系数与每帧总位数（含起始/停止）。
2. `[基础]` 写出向 BASIC 的 UART 发送字符串 `"Hi"` 的汇编（提示：`'H'=0x48`、`'i'=0x69`）。
3. `[基础]` 写出等待 UART 空闲后发送一个字节的汇编子程序。
4. `[进阶]` 承接题 1，如果系统时钟是 100 MHz 而目标波特率仍是 115200，分频系数是多少？实际波特率是多少？误差百分比？
5. `[进阶]` 37F 上执行 `sw t1, 0(t0)` 且 `t0 = 0x1001_0000` 会发生什么？若要让它访问 word 0 该用什么地址？
6. `[选做]` 设计一个 MMIO 扩展：增加一个只读的"循环计数器"寄存器（每次读返回递增的值），写出地址译码与实现。

### 阅读题

1. `[基础]` 打开 `../materials/src/basic_rv32s/modules/MMIO_Interface.v`，找出两个 `localparam` 地址与它们的读写属性。
2. `[基础]` 在同文件找出 `mmio_uart_tx_start` 的赋值位置，说明它为什么是脉冲。
3. `[基础]` 打开 `../materials/src/basic_rv32s/modules/46F5SP_SoC_TOP.v`，列出五个按键各自的功能。
4. `[进阶]` 在同文件找出时钟分频逻辑，说明 `BUFG` 的作用与为什么仿真需要特殊处理。
5. `[进阶]` 打开 `../materials/src/basic_rv32s/modules/46F5SP_MMIO_SoC_TOP.v`，找出 `benchmark_start` 的产生与用途。
6. `[选做]` 阅读 `../materials/src/basic_rv32s/modules/UART_TX.v`，说明它如何把并行字节转成串行位流。

### 溯源题

1. `[基础]` 在 [SPEC] 第 2 章找到 `fence` 的语义，说明它约束什么。
2. `[进阶]` 在 [SPEC] 中查找 CMO 扩展与 `fence.i`，说明它们在什么场景下必需。
3. `[选做]` 查 AXI4 与 Wishbone 的握手差异，说明为什么 BASIC 的"直接译码"不能扩展到多外设。

## 15.10 本章小结

**SoC** = 处理器核 + 存储器 + 外设 + 互连。37F 与 5SP 是裸核；BASIC_RV32s 提供了两个 SoC 顶层（调试型与 MMIO 型）。

**MMIO** 把外设寄存器映射到地址空间，用 `load`/`store` 访问。BASIC 的 `MMIO_Interface.v` 是一个极简实现：地址译码（`0x1001_0000` 写 TX、`0x1001_0004` 读状态）+ 单周期发送脉冲 + 忙时流控。

**外设与内存的三个关键差别**：读可能有副作用、不可缓存、必须保序（`fence`）。忽略任何一条都会导致难以调试的问题。

**UART** 是异步串行，靠约定波特率计时，因此分频系数必须精确。BASIC 的 SoC 用 `BUFG` 做时钟缓冲——**这是 Xilinx 原语，不能仿真**，也是本书不做上板的原因之一。

## 术语增量表

本章新引入的术语（完整表见 `GLOSSARY.md`）：

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 片上系统 | SoC (System on Chip) | 集成处理器、存储、外设与互连的完整系统 | 第 15 章 |
| 总线 | Bus | 组件之间交换地址与数据的通道 | 第 15 章 |
| 内存映射 I/O | MMIO | 把外设寄存器映射到地址空间 | 第 15 章 |
| 通用异步收发器 | UART | 异步串行通信接口 | 第 15 章 |
| 波特率 | Baud Rate | 每秒传输的符号数；UART 中即每秒位数 | 第 15 章 |

## 本章来源与版本

| 内容 | 来源 |
|---|---|
| MMIO 地址译码与 UART 发送 | `../materials/src/basic_rv32s/modules/MMIO_Interface.v` |
| 调试型 SoC 顶层、按键、时钟分频 | `../materials/src/basic_rv32s/modules/46F5SP_SoC_TOP.v` |
| MMIO 型 SoC、Benchmark 触发 | `../materials/src/basic_rv32s/modules/46F5SP_MMIO_SoC_TOP.v:45-84` |
| Benchmark 起始信号 | `../materials/src/basic_rv32s/modules/Unified_UART_Controller.v:10` |
| UART 发送器 | `../materials/src/basic_rv32s/modules/UART_TX.v` |

> **本书不做 FPGA 上板**（第 0 章 §0.2）。46F5SP SoC 含 Xilinx `BUFG` 原语，无法纯仿真；本章只讲结构，不报上板结果。AXI4/Wishbone 的完整协议**本地材料未覆盖**（CVW 的子模块未递归采集）。

版本：[SPEC] 2026-11-09；BASIC `69f8f12cde96…`；教材修订 2026-12-07。
