# 教材来源映射

本文件给出章节级来源总览。每章末尾另有"本章来源与版本"段，指向本表。材料层级与版本基线见 `appendix/E-材料与版本基线.md`。

## 章节级映射（第 0–20 章）

| 章 | 主题 | 主源 | 辅助源 | 备注 |
|---|---|---|---|---|
| 0 | 导读 | 本书设计 | `appendix/E-材料与版本基线.md` | 约定、章节地图、读前检查 |
| 1 | RISC-V 是什么 | [SPEC] 第 1–2 章 | BASIC `README.md`；`modules/headers/opcode.vh` | ISA/微架构分工、扩展、特权级、最小状态 |
| 2 | RV32I 指令编码 | [SPEC] 第 2 章 | BASIC `modules/headers/*.vh` | 六种格式、立即数、编码示例、自检脚本 |
| 3 | 汇编/ABI/裸机 | BASIC `guidelines/tutorials.md` | [PSABI]、[ASM-MANUAL]（外部，本地未快照） | 寄存器 ABI、调用约定；§3.6 链接脚本为选读 |
| 4 | 仿真工具 VCS/Verdi | `materials/SMOKE_TESTS.md` | `materials/synopsys_env.sh`、`materials/bin/vcs` | 命令模板、`.mem` 格式、环境 |
| Lab 0 | 从 `.mem` 到波形 | 37F 快照 `testbenches/` | `materials/SMOKE_TESTS.md` 第 3、5 节 | **已实际执行**，30 分钟 |
| 5 | 单周期数据通路 | 37F 快照 `modules/RV32I37F.v` | `Program_Counter.v`、`PC_Aligner.v`、`PC_Controller.v`、`Data_Memory.v`、`Byte_Enable_Logic.v` | 五阶段、load 停顿、39 字上限、地址混叠 |
| 6 | 控制单元与 ALU | `Control_Unit.v`、`ALU_Controller.v`、`ALU.v` | `Branch_Logic.v`、`Instruction_Decoder.v`、`Immediate_Generator.v` | 控制表、ALU 映射、立即数重排、CSR 三处断链 |
| 7 | 37F 源码精读 | 37F 快照 `modules/` | `guidelines/architecture_logics/37F_Architecture/`（HEAD 文档，信号名可能需调整） | 模块层次、信号链、代码阅读练习 |
| 8 | 验证与调试 | `testbenches/RV32I37F_tb.v` | VCS/Verdi 记录、`SMOKE_TESTS.md` | VCD/FSDB、自检、调试流程 |
| 9 | 五级流水：阶段划分 | 5SP `modules/RV32I46F_5SP.v` | `IF_ID_Register.v`、`ID_EX_Register.v`、`EX_MEM_Register.v`、`MEM_WB_Register.v` | 流水线寄存器、阶段切分 |
| 10 | 数据冒险与 forwarding | 5SP `Forward_Unit.v`、`Hazard_Unit.v` | [SPEC] 第 2 章 | 旁路、load-use 停顿 |
| 11 | 控制冒险与 flush | 5SP `Branch_Logic.v`、`Branch_Predictor.v` | `PC_Controller.v` | 分支/跳转、flush、静态预测 |
| 12 | 异常、CSR、精确异常 | 5SP `CSR_File.v`、`Exception_Detector.v`、`Trap_Controller.v` | [SPEC] 特权架构章 | 回填第 5/6 章的边界 |
| 13 | 性能评估 | BASIC `verify_dhrystone.md` | CVW `counter.sv`、SoomRV README | CPI/IPC/DMIPS；不报本地实测数字 |
| 14 | 缓存基础 | CVW `src/cache/`（5 文件 765 行） | BASIC `Instruction_Cache.v`（2 路 256B） | tag/index/offset、LRU、写策略 |
| 15 | SoC/总线/MMIO | BASIC `MMIO_Interface.v` | `46F5SP_SoC_TOP.v`、`46F5SP_MMIO_SoC_TOP.v` | 含 `BUFG`，无法纯仿真 |
| 16 | 乱序执行总览 | RSD `MicroArch.toml` | `RMT.sv`、`ActiveList.sv`、`Scheduler/` | 重命名、ROB、发射队列 |
| 17 | RSD 源码剖析 | RSD `Core.sv`（216 行） | `Pipeline/`、`RenameLogic/`、`Scheduler/`、`Recovery/` | 14+ 级流水线、四后端 |
| 18 | Procyon/SoomRV 对比 | SoomRV `Config.sv` | Procyon `../materials/src/procyon/rtl/core/`、RSD `MicroArch.toml` | 三核取向对比 |
| 19 | 分支预测进阶 | TAGE `tage_predictor.sv` | CVW `ifu/bpred/`（10 文件） | gshare、TAGE、BTB、RAS |
| 20 | 缓存一致性 | Culsans `culsans_pkg.sv` | `culsans_top.sv`（ACE/snoop） | **子模块缺失，无法编译** |

## 关键路径

### BASIC_RV32s

- **37F 单周期历史快照（第 5–8 章使用）**：`../materials/historical/basic_rv32s_5260df/`，commit `5260df419896`
- **5SP 五级流水（第 9–12 章使用）**：`../materials/src/basic_rv32s/guidelines/clean_rtl/RV32I46F_5SP/`
- 顶层（HEAD，单周期，端口与 HEAD `PC_Controller` 不一致，**不可编译**）：`../materials/src/basic_rv32s/modules/RV32I37F.v`
- 头文件：`../materials/src/basic_rv32s/modules/headers/`
- 测试：`../materials/src/basic_rv32s/testbenches/`
- 教程：`../materials/src/basic_rv32s/guidelines/tutorials.md`
- 单周期模块说明：`../materials/src/basic_rv32s/guidelines/architecture_logics/37F_Architecture/`
- 五级模块说明：`../materials/src/basic_rv32s/guidelines/architecture_logics/46F_5SP_Architecture/`

### CVW

- 缓存：`../materials/src/cvw/src/cache/`
- 取指/译码/执行：`../materials/src/cvw/src/ifu/`、`../materials/src/cvw/src/ieu/`
- 访存：`../materials/src/cvw/src/lsu/`
- 测试：`../materials/src/cvw/testbench/`

### RSD / Culsans

- RSD 源码：`../materials/src/rsd/Processor/Src/`
- RSD 的 VCS 目标：`../materials/src/rsd/Processor/Src/Makefiles/VCS.mk`（后仿，不是功能仿真）
- Culsans RTL：`../materials/src/culsans/rtl/`
- Culsans 测试：`../materials/src/culsans/tests/`

## 外部规范

| 标记 | 文档 | URL | 本地状态 |
|---|---|---|---|
| [PSABI] | RISC-V ELF psABI | https://github.com/riscv-non-isa/riscv-elf-psabi-doc | 未快照 |
| [ASM-MANUAL] | RISC-V Assembly Programmer's Manual | https://github.com/riscv-non-isa/riscv-asm-manual | 未快照 |

## 重要边界

1. **[SPEC] 与 [RTL] 的关系**：规范定义"必须成立的行为"，RTL 定义"这份实现如何做到"。实现与规范不一致时，写"实现如此，规范要求是……"，不调和。

2. **RV32I 版本**：现代规范把 Zicsr/Zifencei 与 I 分开命名；书中在涉及 CSR/指令流刷新时明确写扩展名。

3. **BASIC_RV32s 的定位**：教学核，不是工业级核。它支持 RV32I + Zicsr + 异常/中断的最小集合，不覆盖 MMU、缓存一致性、乱序。

4. **37F 的三条硬边界**（第 5 章 §5.8 详述）：
   - 指令空间只有 **39 字**可达（`Instruction_Memory.v:89` 的 `pc[31:2] < 39`）；
   - 数据存储器只译码 `alu_result[11:2]`（4 KiB），**高 20 位被忽略 → 地址混叠**；
   - load 期间寄存器堆被**写两次**（`Control_Unit` 未用 `pc_stall` 门控写使能），波形可见但结果正确。

5. **CSR 通路三处断链**（第 6 章 §6.8.1）：`csr_op` 未接、写回 mux 无 `RF_WD_CSR`、`src_A`/`src_B` 多路器不认 `ALU_SRC_A_RS1`/`ALU_SRC_B_CSR`。

6. **VCS/Verdi 状态**：license 已修复，37F VCS 编译/运行**已实际执行**（2026-12-03）；FSDB 版本的 37F 尚未运行，标「未运行（待补）」。

7. **论文数字**：gshare、Culsans 等论文中的频率/面积/IPC 数字标"论文声称"，与本地仿真结果分开。

8. **工具链缺口**：RISC-V GCC、Spike、riscv-tests 本地未安装；相关内容在 `appendix/D-进阶工具链.md`，标注为选读。

## 代码块来源

| 类型 | 来源 | 标注方式 |
|---|---|---|
| 指令编码示例 | 本书按 [SPEC] 第 2 章公式计算 | "本书计算，公式见 [SPEC] 第 2 章"；**已用 `rv32i_codec.py` 复核** |
| RTL 代码块 | 37F / 5SP 快照源码 | 标注 `文件:行号`；可用 `tools/check_refs.py` 校验 |
| 汇编/链接脚本示例 | 本书编写的最小示例 | "本书示例"；链接脚本标注"不适用于 37F" |
| 工具命令 | BASIC tutorials、SMOKE_TESTS | 标注路径；未运行的标「未运行（待补）」 |
| 自检脚本 | 本书编写 | `part1/02-RV32I指令编码.md` §2.11；只依赖 Python 3 |
