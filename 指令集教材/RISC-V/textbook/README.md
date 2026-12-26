# RISC-V 处理器设计：从单周期到乱序

这是一本基于本地材料快照编写的中文教材。目标读者具备 C/C++ 基础、了解寄存器/内存/指令等基本概念，但不要求预先写过 RTL。

## 当前进度

**第一批（第 0–4 章，ISA、ABI 与仿真工具）已完成**：

- `00-导读.md`
- `part1/01-RISC-V是什么.md`
- `part1/02-RV32I指令编码.md`
- `part1/03-汇编ABI与裸机.md`
- `part1/04-仿真工具VCS与Verdi.md`
- `part1/Lab0-从mem到波形.md`

**第二批（第 5–8 章，单周期）已完成**：

- `part2/05-单周期数据通路.md`
- `part2/06-控制单元与ALU.md`
- `part2/07-37F源码精读.md`
- `part2/08-验证与调试.md`

**第三批（第 9–12 章，五级流水）已完成**：以 `guidelines/clean_rtl/RV32I46F_5SP/` 为基线。

**第四批（第 13–15 章，存储与系统）已完成**：性能评估、缓存基础、SoC/总线/MMIO。

**第五批（第 16–20 章，进阶）已完成**：乱序执行、RSD 源码、Procyon/SoomRV 对比、分支预测进阶、缓存一致性。

完整章节计划见 `PLAN.md`。

**附录**：

- `appendix/A-宏编码速查.md`
- `appendix/B-指令编码速查卡.md`
- `appendix/C-练习参考答案.md`
- `appendix/D-进阶工具链.md`
- `appendix/E-材料与版本基线.md`
- `appendix/F-常见误区总表.md`

**校验工具**：`tools/check_refs.py`（校验 `文件:行号` 引用、路径存在性、GLOSSARY 一致性）。

> **37F 版本已解决**：HEAD 的 `modules/RV32I37F.v` 与 `modules/PC_Controller.v` 端口不一致；已固定到 commit `5260df419896` 的历史快照（`../materials/historical/basic_rv32s_5260df/`），VCS 编译/运行已通过。第 5–8 章使用该单周期基线；第 9–12 章切回 `46F_5SP`/clean 5SP。详见 `../materials/historical/README.md` 与 `../materials/SMOKE_TESTS.md` 第 5 节。

## 版本基线

| 层级 | 本地材料 | 版本/commit |
|---|---|---|
| [SPEC] | `../materials/papers/riscv-spec-2026-11-09.pdf` | ratified，release 2026-11-09 |
| [RTL-PRIMARY] | `../materials/src/basic_rv32s/` | `69f8f12cde96bbcbfbdf5f01dda8d4517d9fccca` |
| [RTL-37F] | `../materials/historical/basic_rv32s_5260df/` | `5260df419896`（37F 单周期基线） |
| [RTL-REF] | `../materials/src/cvw/` | `c78e9d24a5eb6e825d63a83e1f2e94560d632db1` |
| [RTL-OOO] | `../materials/src/rsd/` | `3ac575a1b997d826173ef9e7c890a5a1a1a94f32` |
| [RTL-COH] | `../materials/src/culsans/` | `a3d741600d03bba2f21b795eda4f6faf7124a152` |
| [PAPER] | `../materials/papers/` | 5 份 PDF，见 `../MATERIALS.md` |
| [BOOK] | 仅书目，见 `../materials/books/README.md` | 不保存正文 |
| 工具链 | Synopsys VCS/Verdi O-2018.09-SP2 | license 已修复；最小 VCS/FSDB/Verdi 已通过；37F VCS 编译/运行已通过 |

## 材料层级

- **[SPEC]**：RISC-V ratified ISA 手册，回答架构契约。
- **[RTL]**：BASIC_RV32s、CVW、RSD、Culsans 等固定 commit 的源码，回答实现事实。
- **[PAPER]**：设计动机、评估方法；论文数字标“论文声称”。
- **[BOOK]**：教学组织与延伸阅读；不复制正文。

冲突时：`[SPEC] > [RTL] > [PAPER] > [BOOK]`。本地材料未覆盖的问题，书中直接写“本地材料未覆盖”。

> 原 `[BLOG]` 层级已移除：本地未采集博客内容，该标记无对应材料。

## 阅读顺序

1. 第 0 章：本书约定、章节地图、读前检查。（材料层级与版本基线见 `appendix/E-材料与版本基线.md`）
2. 第 1–2 章：RISC-V/RV32I 的指令集与编码。第 2 章附零依赖自检脚本。
3. 第 3 章：汇编/ABI/裸机程序（§3.6 链接脚本为选读，不适用于 37F）。
4. 第 4 章 + Lab 0：VCS/Verdi 仿真工具，30 分钟跑通第一个波形。
5. 第 5–8 章：单周期数据通路、控制单元、37F 源码、验证与调试。
6. 第 9–12 章：五级流水、数据冒险、控制冒险、异常/CSR。
7. 第 13–15 章：性能评估、缓存基础、SoC/总线/MMIO。
8. 第 16–20 章：乱序执行、RSD 源码、Procyon/SoomRV 对比、分支预测进阶、缓存一致性。

**本书主路径只依赖 VCS。** GCC/Spike/riscv-tests 属选读，见 `appendix/D-进阶工具链.md`。

## 实验说明

- 仿真工具为 **Synopsys VCS + Verdi**；license 已修复，`snpslmd` 已 UP，最小 VCS/FSDB/Verdi 冒烟已通过。
- 37F 单周期核（历史快照 `5260df419896`）的 VCS 编译/运行**已实际执行并通过**（2026-12-03）；见第 8 章 §8.4。
- **本书主路径只依赖 VCS**：手写 `.mem` → `$readmemb` → VCS → 看波形（见 `part1/Lab0-从mem到波形.md`）。
- RISC-V GCC、Spike、riscv-tests **本地未安装**；相关内容已移入 `appendix/D-进阶工具链.md`，标注为选读。
- 工具链检查脚本：`../materials/toolchain_check.sh`；环境脚本：`../materials/synopsys_env.sh`。
- 书中代码块标注来源；未执行的命令明确标注「未运行（待补）」，不写虚构结果。
- 不做 FPGA 上板；不包含 E203 案例。

## 目录

```text
textbook/
├── README.md
├── PLAN.md
├── SOURCE_MAP.md
├── GLOSSARY.md
├── 00-导读.md
├── part1/
│   ├── 01-RISC-V是什么.md
│   ├── 02-RV32I指令编码.md
│   ├── 03-汇编ABI与裸机.md
│   ├── 04-仿真工具VCS与Verdi.md
│   └── Lab0-从mem到波形.md
├── part2/          # 第 5–8 章：单周期
├── part3/          # 第 9–12 章：五级流水
├── part4/          # 第 13–20 章：性能/缓存/SoC/乱序/预测/一致性
├── appendix/       # 附录 A–F
└── tools/
    └── check_refs.py
```
