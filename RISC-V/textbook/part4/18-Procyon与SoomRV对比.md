# 第 18 章 Procyon 与 SoomRV 对比

## 18.1 学习目标

读完本章，你应该能：

1. 说出三个乱序核（**RSD / Procyon / SoomRV**）的设计取向差异。
2. 解释 SoomRV 的 **tag-indexed 寄存器堆**与"load after issue"。
3. 理解 Procyon 的**参数化**方式与它的非阻塞缓存设计。
4. 用一张对照表说明三核在 ISA、MMU、缓存、预测器上的差别。
5. 知道为什么"哪个核更快"不能脱离配置与编译器讨论。

**必做题**：§18.8 概念题 1、2、3、4；纸面题 1、2；阅读题 1、2、3。

## 18.2 先修知识

- 第 16 章的乱序三机制。
- 第 17 章的 RSD 流水线。
- 第 14 章的缓存。

## 18.3 三个乱序核的定位

| | RSD | Procyon | SoomRV |
|---|---|---|---|
| 定位 | 紧凑型，适配小 FPGA | 高度参数化，教学/研究 | 高性能，能启动 Linux |
| ISA | RV32IMAF + Zba/Zicond | RV32I | RV32IMAC |
| MMU | **无** | 无 | **有（M/S/U + 虚拟内存）** |
| 能跑 Linux | ❌ | ❌ | ✅ |
| 总线 | AXI4 | Wishbone | AXI |
| 语言 | SystemVerilog | SystemVerilog | SystemVerilog |

### 18.3.1 取向差异

```text
RSD      ：把乱序做"小而全"——四后端、重放机制、64 物理寄存器
Procyon  ：把乱序做"可配"——参数随机化测试，验证不同配置
SoomRV   ：把乱序做"快"——4-wide、tag-indexed RF、TAGE、虚拟内存
```

**没有"最好的核"，只有"适合某目标的核"**：
- 想学乱序实现 → RSD（结构清晰、模块化）
- 想研究参数影响 → Procyon（参数随机化）
- 想跑真实软件 → SoomRV（有 MMU）

## 18.4 Procyon

### 18.4.1 特点

`../materials/src/procyon/README.md`：

> Procyon is a dynamically scheduling, scalar, speculative RISCV processor supporting the RV32I ISA.

| 特性 | 说明 |
|---|---|
| 乱序执行 | ✅ 动态调度 |
| L1 I$ | ✅ |
| **非阻塞 L1 D$** | ✅ 可配置 outstanding miss 数量 |
| 跨分支推测 | ✅ |
| 推测 load + 内存消歧 | ✅ |
| 整数发射管线数 | **可配置** |
| 总线 | Wishbone |

### 18.4.2 参数随机化测试

这是 Procyon 最有特色的做法：

> The `arch` suite runs rv32ui architectural tests across multiple models of the Procyon core. **Each model will have its top level parameters randomized.**

```bash
make NUM_MODELS=50
```

**思路**：与其手工测几种配置，不如**随机生成 50 种参数组合**，每种都跑一遍 riscv-tests 的 `rv32ui` 架构测试。

**这能抓到什么？** 参数之间的**意外耦合**——比如"发射队列 8 项 + ROB 16 项"这种组合单看都合法，但配合起来可能死锁。

> **局限**：随机测试不能证明正确性，只能提高发现 bug 的概率。而且 RV32I 只有 40 条指令，不覆盖 M/A/F/D/C 扩展。

### 18.4.3 模块结构

`../materials/src/procyon/rtl/core/` 的模块命名很有规律：

| 前缀 | 含义 | 文件举例 |
|---|---|---|
| `procyon_ccu_*` | 缓存控制单元 | `procyon_ccu_arb.sv`、`procyon_ccu_ifq.sv`、`procyon_ccu_mhq.sv`、`procyon_ccu_vq.sv` |
| `procyon_dcache_*` | 数据缓存 | `procyon_dcache_dt.sv`、`procyon_dcache_dw.sv` |
| `procyon_lsu_*` | 访存单元 | `procyon_lsu_lq.sv`、`procyon_lsu_sq.sv`、`procyon_lsu_am.sv` |
| `procyon_rat*` | 寄存器别名表 | `procyon_rat.sv`、`procyon_rat_entry.sv` |
| `procyon_rob.sv` | 重排序缓冲 | — |

**命名约定**值得学习：`dt`/`dw` 是 data tag / data way，`lq`/`sq` 是 load/store queue，`mhq`/`ifq`/`vq` 是各类队列。

### 18.4.4 非阻塞缓存

普通缓存遇到 miss 就阻塞流水线。**非阻塞缓存**允许 miss 期间继续处理后续不相关的访问。

`procyon_ccu_mhq.sv`（Miss Handling Queue）就是干这个的——记录 outstanding miss，每个 miss 独立等待总线响应。

**收益**：隐藏访存延迟。**代价**：需要处理"返回数据时对应哪次 miss"以及内存序问题。

## 18.5 SoomRV

### 18.5.1 特点

`../materials/src/soomrv/README.md`：

> SoomRV is a simple superscalar out-of-order RISC-V core able to execute up to 4 instructions per cycle and capable of booting Linux.

| 特性 | 值 |
|---|---|
| ISA | RV32IMAC |
| 发射宽度 | **4-wide** |
| 寄存器堆 | **tag-indexed** |
| load 策略 | load after issue |
| 预测器 | **TAGE** + 返回栈恢复 |
| 缓存 | VIPT，2 loads/cycle |
| 内存依赖 | late store data gathering + through-memory 追踪 |
| 特权级 | M/S/U + **虚拟内存** |
| 性能 | 5.42 CoreMark/MHz；4.0–11.8 DMIPS/MHz |

> ⚠️ **性能数字是该仓库声称的**，本地未复现。注意 DMIPS 的范围"4.0 to 11.8 depending on compiler flags"——**同一份 RTL，编译器选项不同，差近 3 倍**（第 13 章 §13.3.3）。

### 18.5.2 配置参数

`../materials/src/soomrv/src/Config.sv`：

```systemverilog
// Branch Target Buffer
`define BTB_ENTRIES 4096
`define BTB_TAG_SIZE 16

// TAGE Predictor
`define BP_BASEP_ID_LEN 12
`define TAGE_CLEAR_ENABLE
`define TAGE_CLEAR_INTERVAL 20
`define TAGE_BASE 4
`define TAGE_STAGES 6
`define TAGE_TABLE_SIZE 256
`define RETURN_SIZE 32
`define RETURN_RQ_SIZE 8

// IFetch
`define FSIZE_E 4
parameter FETCH_BITS = 16 << (`FSIZE_E - 1);
parameter FETCH_WORDS = 1 << (`FSIZE_E - 1);
`define DEC_WIDTH 4

// Memory
`define SQ_SIZE 16
`define LB_SIZE 16
`define LRB_SIZE 4
`define ITLB_SIZE 8
`define ITLB_ASSOC 4
`define DTLB_SIZE 8
`define DTLB_ASSOC 4

// ROB Size
`define ROB_SIZE_EXP 6
`define RF_SIZE_EXP 6
```

### 18.5.3 关键数字解读

| 参数 | 值 | 解读 |
|---|---|---|
| `FETCH_BITS` | 16 << 3 = **128 位** | 每拍取 16 字节 = 4 条指令 |
| `DEC_WIDTH` | 4 | 每拍译码 4 条 |
| `ROB_SIZE_EXP` | 6 | **64 项 ROB**（与 RSD 相同） |
| `RF_SIZE_EXP` | 6 | **64 项寄存器堆**（与 RSD 相同） |
| `SQ_SIZE` / `LB_SIZE` | 16 / 16 | store queue / load buffer 各 16 项 |
| `ITLB_SIZE` / `DTLB_SIZE` | 8 / 8 | **有 TLB → 有虚拟内存** |
| `BTB_ENTRIES` | 4096 | 比 RSD 的 1024 大 4 倍 |
| `TAGE_STAGES` / `TAGE_TABLE_SIZE` | 6 / 256 | 6 级 TAGE，每级 256 项 |

**与 RSD 的规模对比**：

| | RSD | SoomRV |
|---|---|---|
| 取指宽度 | 2 | **4** |
| ROB | 64 | 64 |
| 寄存器堆 | 64 | 64 |
| BTB | 1024 | **4096** |
| 预测器 | gshare（10 位历史） | **TAGE（6 级）** |
| TLB | 无 | **ITLB 8 + DTLB 8** |

**SoomRV 的"宽"体现在取指与预测**，而 ROB/寄存器堆规模与 RSD 相同。这说明**取指宽度翻倍不一定需要更大的 ROB**——取决于程序的指令窗口需求。

### 18.5.4 执行端口

```systemverilog
parameter NUM_AGUS = 2;
parameter NUM_ALUS = 3;
parameter NUM_BRANCH_PORTS = 2;
parameter NUM_PORTS = NUM_AGUS + NUM_ALUS;           // = 5
parameter NUM_PORTS_TOTAL = NUM_ALUS + 2 * NUM_AGUS; // = 7
```

**3 个 ALU + 2 个 AGU（地址生成单元）**。`NUM_PORTS = 5` 是发射端口数；`NUM_PORTS_TOTAL = 7` 额外计入 store 的数据端口。

### 18.5.5 tag-indexed 寄存器堆

普通寄存器堆用**物理寄存器号**做索引：

```text
读 p17 → RF[17]
```

**tag-indexed** 改为用**指令标签**索引：

```text
读 "由 ROB 项 23 产生的值" → 不管它存在哪个物理寄存器
```

**好处**：省掉物理寄存器号的比较逻辑，唤醒路径更短。

**代价**：需要维护标签到存储位置的映射。

### 18.5.6 PMA：物理内存属性

```systemverilog
`define IS_MMIO_PMA(addr) \
    ((addr) < 32'h8000_0000)
`define SYSCON_ADDR 32'h1110_0000
`define MTIME_ADDR  32'h1100_bff8
`define MTIMECMP_ADDR 32'h1100_4000
`define ENTRY_POINT (32'h8000_0000)
```

**地址 `< 0x8000_0000` 都是 MMIO**（第 15 章）。这解决了第 15 章 §15.7.2 提出的"外设区域不可缓存"问题——用 PMA 在地址译码阶段就区分。

内部 MMIO 寄存器：

| 地址 | 用途 |
|---|---|
| `0x1110_0000` | SysCon（系统控制） |
| `0x1100_bff8` | `mtime`（机器定时器） |
| `0x1100_4000` | `mtimecmp`（定时器比较） |

**复位入口 `0x8000_0000`**——与 37F 的 `0x0000_0000` 不同。

### 18.5.7 缓存配置

```systemverilog
`define VIRT_IDX_LEN 12
`define CASSOC 4
`define CACHE_SIZE_E (`VIRT_IDX_LEN + $clog2(`CASSOC))   // = 12 + 2 = 14
`define CLSIZE_E 6
```

| 参数 | 值 | 含义 |
|---|---|---|
| `VIRT_IDX_LEN` | 12 | 虚拟索引 12 位 → 4096 组 |
| `CASSOC` | 4 | 4 路 |
| `CLSIZE_E` | 6 | 行大小 $2^6$ = 64 字节 |

**容量** = 4096 组 × 4 路 × 64 字节 = **1 MiB**。**VIPT**（Virtually Indexed, Physically Tagged）——用虚拟地址索引、物理地址做 tag，避免 TLB 查找与缓存访问串行。

## 18.6 三核对照表

| 维度 | RSD | Procyon | SoomRV |
|---|---|---|---|
| **ISA** | RV32IMAF + Zba/Zicond | RV32I | RV32IMAC |
| **MMU/TLB** | 无 | 无 | **ITLB 8 + DTLB 8，4 路** |
| **取指宽度** | 2 | 可配 | **4** |
| **ROB** | 64 | 可配 | 64 |
| **物理寄存器** | 64 | 可配 | 64 |
| **发射队列** | 16 | 可配 | 按端口分配 |
| **执行端口** | 2 整数 | 可配 | **3 ALU + 2 AGU** |
| **分支预测** | gshare（10 位历史）+ 1024 BTB | 未指定 | **TAGE 6 级 + 4096 BTB + 32 项返回栈** |
| **D$** | 2 路 | 非阻塞，可配 outstanding | VIPT 4 路，1 MiB |
| **总线** | AXI4 | Wishbone | AXI |
| **特色** | 重放机制、四后端 | 参数随机化测试 | tag-indexed RF、PMA、Linux |
| **性能声称** | 未报告 | 未报告 | 5.42 CoreMark/MHz |

> **"未报告"不等于"慢"**——RSD 与 Procyon 的 README 没有给性能数字，可能是没测，也可能是没写。**不要跨核比较未在同一条件下测得的数字**（第 13 章 §13.3.3）。

## 18.7 常见错误

| 错误 | 后果 | 纠正 |
|---|---|---|
| 以为"更宽"的核一定更快 | 忽略配置与负载 | 宽度、ROB、预测器要匹配负载 |
| 拿 SoomRV 的 DMIPS 与别的核直接比 | 编译器选项不同 | 必须注明编译选项 |
| 以为 Procyon 只支持 RV32I 是"功能少" | 误判设计目标 | 它的重点是参数化验证 |
| 以为 RSD 能跑 Linux | 误判能力 | RSD 无 MMU |
| 混淆 VIPT 与 PIPT | 时序分析错 | VIPT 用虚拟索引、物理 tag |
| 忽略 PMA | 外设被缓存 | SoomRV 用 PMA 区分 MMIO |
| **以为 37F/5SP 与这些核同级** | **误判复杂度** | **37F/5SP 是教学核，无乱序** |

## 18.8 练习

> **必做题**：概念题 1、2、3、4；纸面题 1、2；阅读题 1、2、3。参考答案见 `appendix/C-练习参考答案.md` 第 18 章。

### 概念题

1. `[基础]` RSD、Procyon、SoomRV 三者的设计取向各是什么？
2. `[基础]` SoomRV 的 TLB 配置说明它支持什么？RSD 与 Procyon 呢？
3. `[基础]` 什么是 tag-indexed 寄存器堆？它解决了什么问题？
4. `[基础]` Procyon 的"参数随机化测试"能抓到什么？抓不到什么？
5. `[基础]` 什么是 PMA？SoomRV 用它解决什么问题？
6. `[进阶]` VIPT 缓存为什么比 PIPT 快？有什么代价？
7. `[进阶]` SoomRV 的 `NUM_PORTS = 5` 与 `NUM_PORTS_TOTAL = 7` 差在哪？
8. `[进阶]` 非阻塞缓存的收益与代价是什么？
9. `[选做]` 为什么 SoomRV 的取指宽度是 RSD 的两倍，ROB 却一样大？

### 纸面题

1. `[基础]` SoomRV 的缓存：4096 组、4 路、64 字节行。求容量、index/tag/offset 位宽。
2. `[基础]` SoomRV 的 `FETCH_BITS = 16 << 3`，每拍取多少字节、多少条指令？
3. `[进阶]` RSD 与 SoomRV 的 ROB 都是 64 项。若 RSD 每拍取 2 条、SoomRV 每拍取 4 条，ROB 填满分别需要多少拍（假设不退休）？这说明什么？
4. `[进阶]` SoomRV 的 `IS_MMIO_PMA(addr) = addr < 0x8000_0000`。地址 `0x1100_bff8` 与 `0x8000_0000` 分别是 MMIO 还是内存？
5. `[选做]` 设计一个 Procyon 式的参数随机化方案：列出你认为必须随机化的参数与合理范围。

### 阅读题

1. `[基础]` 打开 `../materials/src/soomrv/src/Config.sv`，找出 `ROB_SIZE_EXP`、`RF_SIZE_EXP`、`SQ_SIZE`、`BTB_ENTRIES` 的值。
2. `[基础]` 在同文件找出 `TAGE_STAGES`、`TAGE_TABLE_SIZE`、`RETURN_SIZE`，说明 SoomRV 的预测器配置。
3. `[基础]` 打开 `../materials/src/procyon/README.md`，找出参数随机化测试的 `make` 命令与 `NUM_MODELS` 变量。
4. `[进阶]` 列出 `../materials/src/procyon/rtl/core/` 下的文件，按 `ccu`/`dcache`/`lsu`/`rat`/`rob` 分类。
5. `[进阶]` 在 `../materials/src/soomrv/src/Config.sv` 找出 `NUM_AGUS`、`NUM_ALUS`、`NUM_PORTS`，说明执行端口配置。
6. `[选做]` 在 SoomRV 的 `Config.sv` 找出 PMA 相关的宏与内部 MMIO 地址，说明 `mtime`/`mtimecmp` 的用途。

### 溯源题

1. `[基础]` 阅读 `../materials/src/soomrv/README.md`，记录它声称的性能数字与对应的编译选项说明。
2. `[进阶]` 说明为什么 SoomRV 能启动 Linux 而 RSD 不能（从 MMU/TLB 与特权级角度）。
3. `[选做]` 查 RSD 的 README，确认它的特权级支持（M/S/U，无 MMU），说明它能跑什么类型的操作系统。

## 18.9 本章小结

三个乱序核代表三种取向：**RSD** 做"小而全"（四后端 + 重放机制，无 MMU）；**Procyon** 做"可配"（参数随机化跑架构测试，非阻塞缓存）；**SoomRV** 做"快"（4-wide、TAGE、tag-indexed RF、有 MMU 能跑 Linux）。

**规模对比的一个启示**：RSD 与 SoomRV 的 ROB 都是 64 项、物理寄存器都是 64 个，但 SoomRV 取指宽度翻倍、BTB 扩大 4 倍。**取指宽度与 ROB 容量是两个独立维度**——前者决定"每拍能进多少"，后者决定"能在途多少"。

**SoomRV 的 PMA** 解决了第 15 章留下的"外设不可缓存"问题：地址 `< 0x8000_0000` 全部视为 MMIO。

**性能数字必须谨慎引用**：SoomRV 的 DMIPS 范围 4.0–11.8 取决于编译器选项；RSD 与 Procyon 未报告数字。**跨核比较必须同编译器、同测试、同配置。**

## 术语增量表

本章新引入的术语（完整表见 `GLOSSARY.md`）：

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 物理内存属性 | PMA (Physical Memory Attributes) | 按地址范围定义内存属性的机制 | 第 18 章 |
| 虚索引实标记 | VIPT | 用虚拟地址索引、物理地址做 tag 的缓存 | 第 18 章 |
| 非阻塞缓存 | Non-blocking Cache | 缺失期间继续处理后续访问的缓存 | 第 18 章 |
| 标签索引寄存器堆 | Tag-indexed Register File | 用指令标签而非物理寄存器号索引的寄存器堆 | 第 18 章 |
| 未命中处理队列 | MHQ (Miss Handling Queue) | 记录 outstanding miss 的队列 | 第 18 章 |

## 本章来源与版本

| 内容 | 来源 |
|---|---|
| Procyon 特性与随机化测试 | `../materials/src/procyon/README.md`、`../materials/src/procyon/rtl/core/` |
| SoomRV 特性与性能声称 | `../materials/src/soomrv/README.md` |
| SoomRV 配置参数 | `../materials/src/soomrv/src/Config.sv` |
| RSD 对比数据 | `../materials/src/rsd/Processor/Config/MicroArch.toml`、`../materials/src/rsd/README.md` |

> **本地缺口**：三个核的仿真均未执行；SoomRV 的性能数字为**该仓库声称**，本地未复现；Procyon 与 SoomRV 的子模块未递归采集，可能不完整。

版本：RSD `3ac575a1b997…`；Procyon / SoomRV 本地快照；[SPEC] 2026-11-09；教材修订 2026-12-07。
