# RISC-V 处理器设计：材料、教材与实验

本目录用于建设一套中文、可复现、来源可追溯的 RISC-V 处理器设计内容，主线：

> RV32I 基础 → 单周期 → 五级流水线 → 异常/CSR → 缓存与 SoC → 乱序执行 → 缓存一致性 → 分支预测

当前状态：**阶段 0（材料收集）已完成**（2026-12-03）；**教材第 0–8 章初稿已完成**；**VCS/Verdi license 已修复，最小 VCS/FSDB/Verdi 流程已跑通**；**37F 单周期基线已固定到历史 commit 并跑通 VCS**。已落盘 11 个仓库的精选源码快照（4,926 个文件，约 16 MiB）和 5 份 PDF。

> 说明：完整仓库 tarball 在当前网络下不可行，`materials/src/` 是按固定 commit 下载的文本/代码快照，不含图片、PDF、波形、trace 与 >1 MiB 的文件。缺口见 `MATERIALS.md` 第 4 节。

## 目录

```text
RISC-V/
├── README.md          # 本文件
├── PLAN.md            # 建设方案与批次
├── MATERIALS.md       # 材料总表（生成）
├── materials/
│   ├── README.md      # 采集说明与重跑方法
│   ├── SMOKE_TESTS.md # 冒烟测试记录（待工具链）
│   ├── src/           # 固定 commit 的精选源码快照
│   ├── papers/        # 公开论文与 ratified ISA 手册
│   ├── books/         # 书籍书目（不含正文）
│   ├── trees/         # GitHub 文件树 JSON（来源凭证）
│   ├── repos.lock.json
│   ├── collect_files.py
│   ├── fetch_papers.sh
│   ├── collect_sources.sh  # 已废弃的 codeload 方案，仅存档
│   └── make_manifest.py
├── textbook/          # 第 0–8 章初稿；第 9–20 章待写
├── labs/              # 后续：Lab 0–6
└── appendix/
```

## 阅读顺序（计划）

1. 先读 `PLAN.md`，了解取舍与批次。
2. 读 `MATERIALS.md`，确认每个材料的 commit、许可证与本地状态。
3. 打开 `textbook/README.md`，从第 0 章开始；第 0–8 章已初稿。
4. 教材后续：五级流水（9–12）→ 性能/缓存/SoC（13–15）→ 乱序/一致性/预测（16–20）。

## 已确认取舍

- **放弃 E203 案例**：不采集 e203/e200 相关材料，不设 E203 章节与 Lab。
- **放弃 FPGA 条件**：不做上板流程；全部实验以仿真与源码阅读为准。
- **先收集材料**：材料落盘后再写正文；仿真结果与正文分开记录。
- **书籍不落地**：只记录书目与章节映射，不复制正文/图。

## 材料使用规则

- 架构契约以 `materials/papers/riscv-spec-2026-11-09.pdf` 为准。
- 实现事实以 `materials/src/<repo>/` 的固定 commit 为准；引用写 `文件:行` + commit。
- 论文数字标“论文声称”；本地复现数字单独记录。
- 本地快照缺文件时不凭记忆补全，要么补取，要么标注缺口。

## 下一步

1. ~~完成 `materials/src/` 的精选快照并生成 `MATERIALS.md` / `repos.lock.json`。~~（已完成）
2. ~~修复 VCS/Verdi license。~~（已完成：WSL mirrored networking + `snpslmd` 启动；最小 VCS/FSDB/Verdi 流程已跑通，见 本地 `materials/SMOKE_TESTS.md`（外部材料未纳入 Git 仓库））
3. ~~解决 BASIC `RV32I37F.v` 与 `PC_Controller.v` 的端口不一致。~~（已解决：固定到 commit `5260df419896` 的历史快照 `materials/historical/basic_rv32s_5260df/`；VCS 编译/运行通过）
4. 为 37F 历史快照写 VCS filelist 与 `run_vcs.sh`；安装 RISC-V GCC 与 Spike。
5. 根据冒烟结果，把仓库分为“可构建/仅阅读”，更新 `MATERIALS.md` 状态。
6. 第 5–8 章（单周期）已完成初稿；下一步写第 9–12 章（以 `guidelines/clean_rtl/RV32I46F_5SP/` 为基线）与 Lab 0–2。
