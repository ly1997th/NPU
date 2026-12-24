# PTO ISA 入门教材审校报告

审校日期：2026-12-25（Asia/Shanghai）  
目标仓库：`https://github.com/ly1997th/NPU`  
目标路径：`PTO ISA/textbook/`  
基线分支：`main`  
审校分支：`review/pto-isa-textbook-audit-2026-12-25`

## 1. 审校范围与结论

本次审校覆盖教材入口、目录、版本声明、18 个逻辑章节、A–I 附录、来源映射、合并版生成脚本和全稿校验脚本。仓库根目录明确把三个外部材料目录列入 `.gitignore`，当前公开克隆中没有这些快照。因此本次可以完整核对教材内部结构和可追溯性，不能把缺失快照时的语义复核冒充为完成。

结论是教材的学习路径已经覆盖从 Tile 心智模型、执行与内存模型、代表指令、C++/IR 接口、代际约束到 MIRROR/ASL 溯源的主线。要达到“较深入理解 PTO ISA”的验收目标，还需要在恢复锁定快照后完成一次逐条语义复核，重点是指令页、ASL、内存顺序、事件、代际实现检查和 IR 页面。

## 2. 原始材料清单

完整清单和可访问性见 [`SOURCE_MANIFEST.md`](SOURCE_MANIFEST.md)。教材声明的五个材料层级为 `[MANUAL]`、`[LIB]`、`[COMMUNITY]`、`[MIRROR]` 和 `[SPEC]`。本仓库内可访问的是教材本身与仓库来源说明，外部快照当前缺失。

## 3. 问题分类与处理

| 分类 | 发现 | 处理 | 依据或状态 |
|---|---|---|---|
| 确定错误 | `tools/verify.py` 直接列出缺失的 `pto-isa-v9.2.2/docs/isa`，公开克隆运行时抛出 `FileNotFoundError` | 增加 C0 来源状态检查，C2 在源目录缺失或没有 `_zh.md` 时显示 `SKIP`，只有确定失败才返回非零 | 仓库 `.gitignore` 与实际克隆状态 |
| 确定错误 | `tools/gen_appendix_b.py` 在缺少快照时抛出原始 traceback | 增加可操作的目录和 `manifest.yaml` 错误信息并返回 2 | 脚本输入契约与实际目录状态 |
| 确定文档缺陷 | README 和导读把外部目录写成“本地材料”，没有说明公开克隆可能不包含它们 | 在 README、导读、计划、来源映射和合并版前言中说明快照由 `.gitignore` 排除，并链接清单与报告 | 仓库根目录 `.gitignore`、`PTO ISA/README.md` |
| 确定表达冲突 | 导读和来源映射把 `docs/site` 的中文版页面写成可直接使用的锁定材料，仓库来源说明又提示 `docs/site` 可能不完整且不是快照事实源 | 改为可选阅读入口，明确最终语义必须回到 `[SPEC]` ASL，页面数量和版本归属待核实 | `PTO ISA/README.md` 的快照说明与教材原文 |
| 疑似错误 | 各章关于 TADD、TSHRS、TASSIGN、SYNCALL、TPUT/TGET、事件、CPU_SIM、IR 和内存序的具体语义 | 本次不做无来源改写，保留原文并标记为恢复快照后逐条核对 | 精确锁定快照缺失，待核实 |
| 过时内容 | 公开文档页面可能已随版本变化 | 不把当前网页内容倒灌到 v0.59.1.0/v9.2.2 基线 | 页面与锁定提交的对应关系待核实 |
| 缺失关键概念 | 当前教材声明不依赖编译器、CPU 仿真器或 CANN 工具链，读者可能把纸面练习误解为可运行实验 | 在来源清单和审校结论中明确这是纸面/代码阅读教材，恢复工具链后应另做可运行性审校 | 仓库 `PLAN.md` 已声明材料边界 |
| 表达改进 | 个别章节编号使用 7A/7B、11A/11B，且部分小节编号存在跳号 | 本次不重排章节，避免无关交叉引用变更。保留为后续表达改进项 | 章节拆分决策已登记在导读与计划 |

## 4. 已修改文件

- `PTO ISA/textbook/README.md`
  - 增加审校报告和来源清单入口。
  - 说明外部快照被 `.gitignore` 排除。
  - 将校验规则改为区分 `PASS`、`FAIL`、`SKIP`。
- `PTO ISA/textbook/00-导读.md`
  - 修正“本地材料”表述。
  - 降级 `docs/site` 为可选阅读入口，明确 ASL 的语义权威地位。
- `PTO ISA/textbook/PLAN.md`
  - 记录快照缺失时的核验边界。
- `PTO ISA/textbook/appendix/D-来源映射.md`
  - 移除未经当前快照验证的中文版页面数量断言。
- `PTO ISA/textbook/tools/verify.py`
  - 新增 C0 来源状态检查并让 C2 可跳过。
- `PTO ISA/textbook/tools/gen_appendix_b.py`
  - 增加缺失输入的清晰诊断。
- `PTO ISA/textbook/tools/build_merged.py`
  - 在合并版中保留快照可访问性边界。
- `PTO ISA/textbook/SOURCE_MANIFEST.md`
  - 新增原始材料清单、入口、版本、访问状态和待核实规则。
- `PTO ISA/textbook/REVIEW_REPORT.md`
  - 新增本审校报告。
- `PTO ISA/textbook/PTO-ISA-Textbook.md`
  - 由生成脚本重新生成。

## 5. 验证结果

在当前公开克隆、未恢复外部快照的条件下：

- `python3 PTO ISA/textbook/tools/build_merged.py` 应成功生成合并版，并检查图片路径。
- `python3 PTO ISA/textbook/tools/verify.py` 将把来源状态和附录 B 快照依赖显示为 `SKIP`，其余内部一致性项目继续执行。
- `python3 PTO ISA/textbook/tools/gen_appendix_b.py` 在缺失快照时给出明确错误，不再产生无法定位的 traceback。
- 章节文件、附录、图片、缩写、练习答案和交叉引用属于仓库内可验证范围。

恢复三套精确快照后必须补跑：

1. `python3 PTO ISA/textbook/tools/gen_appendix_b.py`，确认附录 B 页面集合、族统计和 manifest 一致。
2. `python3 PTO ISA/textbook/tools/verify.py`，确认 C0/C2 由 `SKIP` 变为 `PASS`。
3. 按每章来源表逐条核对指令格式、参数类型、有效区域、填充、异常、事件、内存顺序、代际实现检查和示例代码。

## 6. 覆盖评估

| 能力目标 | 当前覆盖 | 说明 |
|---|---|---|
| 入门心智模型 | 已覆盖 | 第 1–6 章建立执行、状态、Tile、同步和内存序模型 |
| 代表指令使用 | 已覆盖，语义复核待补 | 第 7A–12 章按族讲解，具体断言需回到锁定 LIB/MIRROR |
| C++ 与 IR 接口 | 已覆盖，版本复核待补 | 第 13–15 章覆盖接口映射、IR 页面读法和代际约束 |
| 规范溯源 | 已覆盖 | 第 7B、16、17、18 章给出从 LIB 到 MIRROR/ASL 的路径 |
| 可运行实践 | 有意不承诺 | 现稿是纸面、代码阅读和规范溯源教材，缺少工具链不应宣称可运行 |
| 较深入理解 | 基本满足学习路径，尚未完成最终语义验收 | 结构完整，但必须恢复精确快照并完成逐条核对后才能宣称全部确定错误已排除 |

## 7. 未解决项与所需来源

- 需要 `pto-spec-v0.59.1.0` 的锁定提交，核对 `[SPEC]` ASL 和 `[MIRROR]` 生成页。
- 需要 `pto-isa-v9.2.2` 的锁定提交，核对所有 `_zh.md`、`manifest.yaml`、头文件和手册。
- 需要 `cann-920-pto-isa` 的 920 快照，核对社区 IR、接口说明和代际元数据。
- 需要可选的构建或仿真环境，才能把纸面示例升级为编译、运行和结果验证。

本次没有删除原有引用，也没有改写无法由当前可访问材料证明的指令语义。
