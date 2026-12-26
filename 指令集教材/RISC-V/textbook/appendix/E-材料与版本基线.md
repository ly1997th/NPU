# 附录 E 材料与版本基线

> 本附录是**查证者**用的材料清单。第 0 章已把元信息移到这里，正文只保留学习必需的内容。

## E.1 版本基线

本书只依据本地材料写作。引用时写清路径与 commit。

| 层级 | 本地材料 | 版本/commit |
|---|---|---|
| [SPEC] | `../materials/papers/riscv-spec-2026-11-09.pdf` | ratified，release 2026-11-09 |
| [RTL-PRIMARY] | `../materials/src/basic_rv32s/` | `69f8f12cde96bbcbfbdf5f01dda8d4517d9fccca` |
| **[RTL-37F]** | `../materials/historical/basic_rv32s_5260df/` | **`5260df419896`（第 5–8 章单周期基线）** |
| [RTL-5SP] | `../materials/src/basic_rv32s/guidelines/clean_rtl/RV32I46F_5SP/` | 同 [RTL-PRIMARY]（第 9–12 章基线） |
| [RTL-REF] | `../materials/src/cvw/` | `c78e9d24a5eb6e825d63a83e1f2e94560d632db1` |
| [RTL-OOO] | `../materials/src/rsd/` | `3ac575a1b997d826173ef9e7c890a5a1a1a94f32` |
| [RTL-COH] | `../materials/src/culsans/` | `a3d741600d03bba2f21b795eda4f6faf7124a152` |
| [PAPER] | `../materials/papers/` | 5 份 PDF |
| [BOOK] | 仅书目，见 `../materials/books/README.md` | 不保存正文 |
| 工具链 | Synopsys VCS/Verdi O-2018.09-SP2 | license 已修复；37F VCS 编译/运行已通过 |

### 为什么 37F 要用历史快照

HEAD 的 `src/basic_rv32s/modules/RV32I37F.v:84-95` 用 `.branch_taken` / `.imm` 连接 `PCController`，但 HEAD 的 `src/basic_rv32s/modules/PC_Controller.v:1-14` 端口是 `branch_estimation` / `branch_prediction_miss` / `branch_target` / `branch_target_actual` —— **两者不匹配，无法编译**。

已固定到 commit `5260df419896`：该版本的 `PC_Controller.v` 端口是 `branch_taken` / `imm` / `write_done` / `pc_stall`，与当时的 37F 顶层自洽。**VCS 编译/运行已通过**（生成 VCD）。详见 `../materials/historical/README.md`。

## E.2 材料层级

| 标记 | 本地材料 | 回答什么问题 | 本书中的用法 |
|---|---|---|---|
| [SPEC] | ratified ISA 手册 PDF | 架构上必须成立什么 | 第 1–2 章、异常/CSR 章的主源 |
| [RTL] | BASIC_RV32s、CVW、RSD、Culsans | 这份实现怎么做 | 第 5 章起的主源 |
| [PAPER] | 5 份论文/海报 | 设计动机、评估方法 | 第 13、19、20 章的辅助 |
| [BOOK] | Harris 两本（仅书目） | 教学组织、延伸阅读 | 每章"深入阅读" |

冲突时：`[SPEC] > [RTL] > [PAPER] > [BOOK]`。

一条实用规则：**先读规范建立契约，再读 RTL 看实现，最后用仿真验证差异。** 不要从波形开始猜架构。

> **原 `[BLOG]` 层级已移除**：本地未采集博客内容，该标记无对应材料。

## E.3 版本规则

- ISA/特权级契约只来自 [SPEC]。
- 某份 RTL 的行为只来自该仓库固定 commit 的源码。
- 论文数字标"论文声称"，本地复现数字单独记录。
- 书籍只做章节映射与延伸阅读，不复制正文。

## E.4 本地仓库清单

`../materials/src/` 下共 11 个仓库：

| 仓库 | 角色 | 本书使用章节 |
|---|---|---|
| `basic_rv32s` | 教学核（37F/43F/46F/5SP） | 第 1–12 章 |
| `cvw` | 参考实现（缓存、IFU、IEU、LSU） | 第 14–15 章 |
| `rsd` | 乱序核 | 第 17 章 |
| `culsans` | 缓存一致性 | 第 20 章 |
| `spike` | 指令级模拟器（黄金模型） | 附录 D |
| `riscv-tests` | 自检测试套件 | 附录 D |
| `3wide-ooo` | 三发射乱序 | 第 16 章 |
| `procyon` | 对比核 | 第 18 章 |
| `soomrv` | 对比核 | 第 18 章 |
| `tage-predictor` | TAGE 分支预测器 | 第 19 章 |
| `konata` | 流水线可视化工具 | 选读 |

论文（`../materials/papers/`，5 份）：

- `basic_rv32s-arxiv-2510.15887.pdf`
- `culsans-arxiv-2407.19895.pdf`
- `gshare-equivalence-checked-2026.pdf`
- `riscv-spec-2026-11-09.pdf`
- `soomrv-riscv-europe-2024-poster.pdf`

## E.5 仿真环境

- VCS/Verdi 已安装在 WSL：`/home/synopsys/vcs-mx/O-2018.09-SP2`、`/home/synopsys/verdi/Verdi_O-2018.09-SP2`。
- license 已通过 WSL mirrored networking 修复：`lmhostid` 能看到 Windows WLAN MAC `508492a3157e`，`snpslmd` 已 UP。
- 最小 VCS 仿真、FSDB 生成、Verdi checkout 均已跑通。
- **37F 的 VCS 编译/运行已实际执行**（2026-12-03），记录见第 8 章 §8.4.1 与 `../materials/SMOKE_TESTS.md` 第 3、5 节。

环境脚本：`../materials/synopsys_env.sh`；VCS wrapper：`../materials/bin/vcs`；诊断记录：`../materials/SMOKE_TESTS.md`。

> **wrapper 的实际内容**：只追加 `-LDFLAGS "-Wl,--no-as-needed /usr/local/lib/vcs_compat/libpthread_compat.so"`，**不含 Verdi PLI**。FSDB 需要额外传 `-P`，见第 4 章 §4.7.3。

## E.6 工具链状态

| 工具 | 本地状态 | 本书处理 |
|---|---|---|
| Synopsys VCS | ✅ 已安装、license 已修复 | **主路径** |
| Synopsys Verdi | ✅ 已安装 | **主路径** |
| RISC-V GCC | ❌ 未安装 | 选读，见附录 D |
| Spike | ❌ 未安装 | 选读，见附录 D |
| riscv-tests | ❌ 未安装（且子模块未递归采集） | 选读，见附录 D |

## E.7 外部规范

| 标记 | 文档 | URL | 本地状态 |
|---|---|---|---|
| [PSABI] | RISC-V ELF psABI | https://github.com/riscv-non-isa/riscv-elf-psabi-doc | 未快照 |
| [ASM-MANUAL] | RISC-V Assembly Programmer's Manual | https://github.com/riscv-non-isa/riscv-asm-manual | 未快照 |

第 3 章只讲教材所需的常用约定；涉及细节时明确标注"本地未覆盖"。

## E.8 已知缺口

- RISC-V GCC 与 Spike 未安装；附录 D 的命令是模板，标注「未运行（待补）」。
- psABI 与汇编手册为外部规范，本地未快照。
- CVW/Culsans 的子模块未递归采集；涉及集成时标注缺口。
- 书籍只有书目，章节映射待拿到实体书/电子书后补。
- 37F 的 FSDB 版本尚未运行（第 8 章 §8.5.2）；VCD 路径已验证。
- 第 13–20 章尚未写作。

## 本附录来源与版本

材料清单与 commit 来自 `../MATERIALS.md`、`../materials/repos.lock.json`；仓库角色与本地路径来自 `../materials/README.md`；VCS/Verdi 诊断来自 `../materials/SMOKE_TESTS.md`。

版本：[SPEC] 2026-11-09；[RTL-PRIMARY] `69f8f12cde96…`；[RTL-37F] `5260df419896`；教材修订 2026-12-07。
