# 《RISC-V 处理器设计》写作计划

## 一、定位

面向具备 C/C++ 基础、了解基本体系结构概念、但没有 RTL 设计经验的读者。目标是一本可自学、可对照源码、可做仿真实验的处理器设计教材，而不是 ISA 手册或验证方法学教材。

主线：**RV32I → 单周期 → 五级流水 → 异常/CSR → 缓存/SoC → 乱序 → 缓存一致性 → 分支预测**。

**核心原则：主路径今天就能跑。** 第 0–12 章的实验只依赖 Synopsys VCS（本地已装、license 已修复）；GCC/Spike/riscv-tests 移入附录 D 标注选读。

## 二、版本基线

| 层级 | 本地材料 | 版本/commit |
|---|---|---|
| [SPEC] | `../materials/papers/riscv-spec-2026-11-09.pdf` | ratified，2026-11-09 |
| [RTL-PRIMARY] | `../materials/src/basic_rv32s/` | `69f8f12cde96bbcbfbdf5f01dda8d4517d9fccca` |
| [RTL-37F] | `../materials/historical/basic_rv32s_5260df/` | `5260df419896`（第 5–8 章单周期基线） |
| [RTL-5SP] | `../materials/src/basic_rv32s/guidelines/clean_rtl/RV32I46F_5SP/` | 同 [RTL-PRIMARY]（第 9–12 章基线） |
| [RTL-REF] | `../materials/src/cvw/` | `c78e9d24a5eb6e825d63a83e1f2e94560d632db1` |
| [RTL-OOO] | `../materials/src/rsd/` | `3ac575a1b997d826173ef9e7c890a5a1a1a94f32` |
| [RTL-COH] | `../materials/src/culsans/` | `a3d741600d03bba2f21b795eda4f6faf7124a152` |
| [PAPER] | `../materials/papers/` | 5 份 PDF |
| [BOOK] | `../materials/books/` | 仅书目 |

书籍不落地；ISA 契约以 [SPEC] 为准；RTL 事实以固定 commit 为准。完整清单见 `appendix/E-材料与版本基线.md`。

## 三、章节结构

### 第一批：ISA、ABI 与仿真工具（第 0–4 章 + Lab 0）——已完成

| 章 | 主题 | 主源 |
|---|---|---|
| 0 | 导读：约定、章节地图、读前检查 | 本书设计 |
| 1 | RISC-V 是什么：ISA/扩展/特权级/最小状态 | [SPEC] 第 1–2 章；BASIC README |
| 2 | RV32I 指令编码：格式、字段、立即数、**自检脚本** | [SPEC] 第 2 章；BASIC `modules/headers/` |
| 3 | 汇编、ABI、调用约定与裸机程序 | BASIC `guidelines/tutorials.md`；[PSABI] |
| 4 | 仿真工具：VCS 与 Verdi | `SMOKE_TESTS.md`；`synopsys_env.sh` |
| Lab 0 | 从 `.mem` 到波形（30 分钟） | 37F 快照 `testbenches/` |

### 第二批：单周期（第 5–8 章）——已完成

| 章 | 主题 | 主源 |
|---|---|---|
| 5 | 单周期数据通路：五阶段、PC 回路、三条硬边界 | 37F `modules/RV32I37F.v` 及各模块 |
| 6 | 控制单元、ALU 与立即数生成 | `Control_Unit.v`、`ALU_Controller.v`、`Immediate_Generator.v` |
| 7 | 单周期源码逐模块精读 | 37F `modules/` |
| 8 | 验证：testbench、波形、自检测试 | 37F `testbenches/` |

### 第三批：五级流水（第 9–12 章）——已完成

| 章 | 主题 | 主源 |
|---|---|---|
| 9 | 五级流水：阶段划分与流水线寄存器 | 5SP `RV32I46F_5SP.v`、`IF_ID_Register.v` 等 |
| 10 | 数据冒险：forwarding 与 load-use stall | 5SP `Forward_Unit.v`、`Hazard_Unit.v` |
| 11 | 控制冒险：分支/跳转、flush、静态预测 | 5SP `Branch_Logic.v`、`Branch_Predictor.v` |
| 12 | 异常、中断、CSR 与精确异常 | 5SP `CSR_File.v`、`Exception_Detector.v`、`Trap_Controller.v` |

### 第四批：存储与系统（第 13–15 章）——已完成

| 章 | 主题 | 主源 |
|---|---|---|
| 13 | 性能评估：CPI、IPC、DMIPS、瓶颈 | BASIC Dhrystone、CVW `counter.sv` |
| 14 | 缓存基础：直接映射、组相联、替换/写策略 | CVW `src/cache/`、BASIC `Instruction_Cache.v` |
| 15 | SoC、总线、MMIO 与 UART（仅仿真） | BASIC `46F5SP_SoC_TOP.v`、`MMIO_Interface.v` |

### 第五批：进阶（第 16–20 章）——已完成

| 章 | 主题 | 主源 |
|---|---|---|
| 13 | 性能评估：CPI、IPC、DMIPS、瓶颈 | BASIC Dhrystone、CVW |
| 14 | 缓存基础：直接映射、组相联、替换/写策略 | CVW `../materials/src/cvw/src/cache/` |
| 15 | SoC、总线、MMIO 与 UART（仅仿真） | BASIC SoC、CVW |
| 16 | 乱序执行总览：ROB、保留站、重命名 | 3-Wide OOO、RSD |
| 17 | RSD 源码剖析 | RSD |
| 18 | Procyon / SoomRV 对比 | 两仓库 |
| 19 | 分支预测进阶：gshare、TAGE | TAGE RTL、gshare 论文 |
| 20 | 缓存一致性：MOESI、ACE、snoop | Culsans |

### 附录

| 附录 | 内容 |
|---|---|
| A | 宏编码速查（`alu_src_select`/`rf_wd_select`/`alu_op`/`opcode`/`funct3` 全部取值） |
| B | 指令编码速查卡（六种格式位图、立即数公式、常用机器码） |
| C | 练习参考答案 |
| D | 进阶工具链：GCC / Spike / riscv-tests（选读） |
| E | 材料与版本基线 |
| F | 常见误区总表 |

## 四、每章固定模板

1. 学习目标（含**必做题**指明）
2. 先修知识
3. 概念图/类比 + 为什么需要
4. 核心概念（术语中英，**首次出现加粗**）
5. 最小示例（标注来源）
6. 机制/指令表（宽表拆分，附推导过程）
7. 常见错误/误解
8. 练习（标 `[基础]`/`[进阶]`/`[选做]`）
9. **波形观察点**（第 5–12 章）
10. 本章小结
11. 术语增量表（**只列本章新术语**）
12. 本章来源与版本（**指向 `SOURCE_MAP.md`，不重复列表**）

## 五、陈述纪律

- 架构契约只来自 [SPEC]，写清章节/页码/路径。
- 实现事实只来自 [RTL]，写清 `文件:行号` 与 commit。**行号引用必须可用 `tools/check_refs.py` 校验通过。**
- 论文数字标"论文声称"，本地只报告自己跑出的数。
- 书籍只作章节映射与延伸阅读，不复制正文。
- 外部规范（psABI、汇编手册）标注 [PSABI]/[ASM-MANUAL] 与 URL；本地未快照时明确写"本地未覆盖"。
- 未运行的仿真命令标「未运行（待补）」，不写虚构输出。
- 不用"通常/可能"调和规范与实现的冲突。
- **实现与规范不一致时两方都写**：如 R 型移位量（规范 `rs2[4:0]` vs 37F 完整 32 位）。

## 六、当前状态

**已完成**：

- 第 0–12 章正文 + Lab 0 + 附录 A–F
- 材料快照与 PDF；VCS/Verdi license 修复与最小冒烟
- 37F 历史基线（commit `5260df419896`）VCS 编译/运行**已实际执行**
- 全量审核与修订（2026-12-07）：修正 10 项事实性错误、3 项阻断自学的硬错误
- `tools/check_refs.py` 引用校验脚本

**2026-12-07 审核修正的关键错误**：

1. 指令存储器实际只有 **39 字**可达（原写 1024 字/4 KiB）
2. 37F 只用 `$readmemb`（原多处写 `$readmemh`）
3. 第 3 章链接脚本在 37F 上**地址混叠**，不可用
4. `materials/bin/vcs` **不含** Verdi PLI（原描述错误）
5. `read_done` 不会传播 X（原结论错误）
6. CSR 通路有**三处**断链（原只写两处）
7. 元文档状态过期 6 处（license、章节状态、`[BLOG]` 等）
8. GLOSSARY 冲突 3 处、缺失 4 条
9. 悬空引用「Lab 0」（现已真实创建）
10. 术语：「上位立即数」→「高位立即数」；I 型移位 `funct7` → `imm[11:5]`

**2026-12-07 第二轮：第 13–20 章已写完**

| 章 | 主题 | 主要材料 |
|---|---|---|
| 13 | 性能评估 | BASIC `verify_dhrystone.md`、CVW `counter.sv`、SoomRV README（声称数字） |
| 14 | 缓存基础 | BASIC `Instruction_Cache.v`（2 路 256B）、CVW `cache.sv`（218 行 + 4 子模块） |
| 15 | SoC/总线/MMIO | BASIC `MMIO_Interface.v`、`46F5SP_SoC_TOP.v`、`46F5SP_MMIO_SoC_TOP.v` |
| 16 | 乱序执行总览 | RSD `MicroArch.toml`、`RMT.sv`、`ActiveList.sv` |
| 17 | RSD 源码剖析 | RSD `Core.sv`（14+ 级流水线）、`Pipeline/` 18 文件、`Scheduler/` 13 文件 |
| 18 | Procyon/SoomRV 对比 | Procyon `../materials/src/procyon/rtl/core/`、SoomRV `Config.sv` |
| 19 | 分支预测进阶 | CVW `bpred/`（10 文件）、TAGE `tage_predictor.sv`（几何历史 5/15/44/130） |
| 20 | 缓存一致性 | Culsans `culsans_pkg.sv`、`culsans_top.sv`（ACE + snoop） |

**待做**：

1. 为 37F 补 FSDB 版本验证（第 8 章 §8.5.2 现标「未运行（待补）」）。
2. 跑 5SP 仿真（需先修 `RV32I46F_5SP_Debug.v` 的绝对路径 include）。
3. 补 Culsans 的 `ace/`、`axi/`、`register_interface/` 子模块（当前缺失，无法编译）。
4. 请自学者试读第 0–12 章，收集卡点反馈。

## 七、已知缺口

- RISC-V GCC 与 Spike 未安装；附录 D 的命令是模板，标「未运行（待补）」。
- psABI 与汇编手册为外部规范，本地未快照；第 3 章只讲教材所需的常用约定。
- CVW/Culsans 的子模块未递归采集；涉及集成时标注缺口。
- 书籍只有书目，章节映射待拿到实体书/电子书后补。
- 37F 的 FSDB 版本尚未实际运行；VCD 路径已验证。
- 5SP 五级流水的 VCS 仿真尚未执行；第 9–12 章的命令标「未运行（待补）」。
- RSD / Procyon / SoomRV / TAGE 的仿真均未执行；第 16–19 章标「未运行（待补）」。
- **Culsans 缺 `ace/`、`axi/`、`register_interface/` 子模块，无法本地编译**；第 20 章只讲结构与配置。
- CVW 子模块未递归采集，`cvw_t` 包定义可能不完整。
- 第 13–20 章的性能数字全部标注来源，SoomRV 的 CoreMark/DMIPS 为**该仓库声称**，本地未复现。
