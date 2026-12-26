# RISC-V 材料总表

- 收集日期：2026-12-03
- 收集方式：GitHub API 取固定 commit 的文件树，按白名单从 `raw.githubusercontent.com` 下载文本/代码文件；图标、PDF、波形、trace 与单文件 >1 MiB 不收。
- 状态标签：✅ 已本地复现；◐ 已下载未构建；○ 未下载/仅书目。
- 机器可读清单：`repos.lock.json`；逐仓库文件树：`trees/<name>.json`；下载日志：`collect_files.log`。

## 1. 仓库

| 名称 | 上游 | commit | 语言 | 许可证 | 角色 | 本地文件 | 状态 |
|---|---|---|---|---|---|---|---|
| BASIC_RV32s | `RISC-KC/basic_rv32s` | `69f8f12cde96` | Verilog-2001 | MIT | 主读：单周期 → 五级流水 | 258 个 / 2064 KiB | ◐ 已下载，未构建 |
| CORE-V Wally (CVW) | `openhwfoundation/cvw` | `c78e9d24a5eb` | SystemVerilog | Apache-2.0 WITH SHL-2.1 | 对照：五级流水、缓存、分支预测、MMU | 266 个 / 1463 KiB | ◐ 已下载，未构建 |
| RSD | `rsd-devel/rsd` | `3ac575a1b997` | SystemVerilog | Apache-2.0 | 乱序主读 | 441 个 / 3060 KiB | ◐ 已下载，未构建 |
| 3-Wide RISC-V OOO | `aritramanna/3-Wide-RISC-V-OOO-RV32-IM-Processor` | `8d9bac228330` | SystemVerilog | Apache-2.0 | 乱序入门 | 25 个 / 351 KiB | ◐ 已下载，未构建 |
| Procyon | `0ctobyte/procyon` | `1a40ec582b4e` | SystemVerilog | MIT | 乱序对比 | 92 个 / 494 KiB | ◐ 已下载，未构建 |
| SoomRV | `mathis-s/SoomRV` | `e680967754fc` | SystemVerilog | MIT | 乱序对比（4-wide、TAGE） | 181 个 / 1255 KiB | ◐ 已下载，未构建 |
| Culsans | `pulp-platform/culsans` | `a3d741600d03` | SystemVerilog / C | Solderpad 0.51 | 缓存一致性主读 | 442 个 / 1996 KiB | ◐ 已下载，未构建 |
| TAGE predictor (SystemVerilog) | `aaronshappell/tage-predictor` | `aa0186ede2f8` | SystemVerilog | MIT | 分支预测 RTL | 12 个 / 25 KiB | ◐ 已下载，未构建 |
| Spike (riscv-isa-sim) | `riscv-software-src/riscv-isa-sim` | `5d6a5a45bbd7` | C++ | BSD-3-Clause | 指令级黄金模型 | 1833 个 / 2456 KiB | ◐ 已下载，未构建 |
| riscv-tests | `riscv-software-src/riscv-tests` | `9117a35d5a90` | Assembly / C | BSD-3-Clause | 合规与自检测试 | 1355 个 / 2510 KiB | ◐ 已下载，未构建 |
| Konata | `shioyadan/Konata` | `b6dc29449991` | TypeScript | BSD-3-Clause | 乱序流水线可视化 | 21 个 / 272 KiB | ◐ 已下载，未构建 |

## 2. 论文与规范

| 文件 | 标题 | 版本/日期 | 大小 |
|---|---|---|---|
| `materials/papers/basic_rv32s-arxiv-2510.15887.pdf` | BASIC_RV32s: An Open-Source Microarchitectural Roadmap for RISC-V RV32I | 2025 | 8504 KiB |
| `materials/papers/culsans-arxiv-2407.19895.pdf` | Culsans: An Efficient Snoop-based Coherency Unit for the CVA6 Open Source RISC-V Application Processor | 2024 | 486 KiB |
| `materials/papers/gshare-equivalence-checked-2026.pdf` | An Equivalence-Checked RV32IM Pipeline with Integrated gshare Branch Prediction and On-FPGA Visualization | 2026-07 | 659 KiB |
| `materials/papers/riscv-spec-2026-11-09.pdf` | RISC-V Instruction Set Manual（ratified） | 2026-11-09 | 5058 KiB |
| `materials/papers/soomrv-riscv-europe-2024-poster.pdf` | SoomRV: open source out-of-order RISC-V（poster） | 2024 | 330 KiB |

## 3. 书籍

书籍只记录书目，不保存正文。详见 `materials/books/README.md`。

| 书名 | 作者 | 出版 | ISBN | 定位 |
|---|---|---|---|---|
| RISC-V System-on-Chip Design | Harris, Stine, Harris, Thompson | Elsevier/Morgan Kaufmann, 2026 | 978-0-323-99498-9 | 主教材；配套 CVW |
| 数字设计和计算机体系结构（RISC-V 版） | Sarah L. Harris, David Harris | 机械工业出版社, 2025-01 | 978-7-111-76737-4 | 中文前置补充 |

## 4. 历史快照

| 目录 | 上游 | commit | 用途 |
|---|---|---|---|
| `materials/historical/basic_rv32s_5260df/` | `RISC-KC/basic_rv32s` | `5260df419896` | 37F 单周期基线；HEAD 的 37F 顶层与 `PC_Controller` 端口不一致 |

## 5. 未收集与已知缺口

- **E203/e200**：按决定放弃，不采集。
- **riscv-isa-manual 源码**：只收 ratified PDF；未收 64 MB 的 TeX 源码树。
- **riscv-arch-test**：上游约 598 MB，未收；先用 `riscv-tests` 做基础合规。
- **CVW/Culsans 子模块**：未递归下载；CVW 的 cachesim/riscv-arch-test、Culsans 的 CVA6 等需要时再取。
- **TAGE 作者原始 Verilog**：未定位到确切 URL；当前用 `aaronshappell/tage-predictor`。
- **gshare 论文代码**：未找到公开仓库；论文只作评估方法参考。
- **完整仓库 tarball**：本网络下 codeload 极慢且易断，改为精选文件快照；需要完整构建时再按 `repos.lock.json` 的 commit 补取。

## 6. 使用规则

- 读 RTL 时先看固定 commit 的本地快照；引用时写 `文件:行` 与 commit。
- 本地快照缺文件时，不回退到“记忆中的实现”，要么补取，要么标注缺口。
- 书籍只作章节映射与延伸阅读，不复制正文。
- 论文数字标注“论文声称”，本地复现数字单独记录。
