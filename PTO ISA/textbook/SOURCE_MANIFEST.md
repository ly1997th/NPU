# PTO ISA 原始材料清单与可访问性

审校日期：2026-12-25（Asia/Shanghai）  
审校仓库：`ly1997th/NPU`，目标分支：`main`，审校分支：`review/pto-isa-textbook-audit-2026-12-25`

## 1. 版本基线

下表中的版本标识和提交号来自仓库 `PTO ISA/README.md`、`PTO ISA/AGENT_PROMPT.md` 以及教材导读。它们是教材声明的基线。外部快照目录被仓库根目录 `.gitignore` 排除，公开克隆不会自动包含这些文件。

| 标记 | 材料 | 版本或提交 | 官方入口 | 当前可访问性 |
|---|---|---|---|---|
| `[SPEC]` | `pto-spec` 的 ASL | v0.59.1.0，`a89a53d48f5708328be609fe2e6296ac8bdb4bc2` | [PTO-ISA/pto-spec](https://github.com/PTO-ISA/pto-spec)；[v0.59.1.0 release](https://github.com/PTO-ISA/pto-spec/releases/tag/v0.59.1.0) | 仓库内快照缺失。入口可定位，锁定提交需在具备访问权限的环境中复核 |
| `[MIRROR]` | ASL 生成的 `docs/{arch,block,scalar,tile,...}` | 同上 | `pto-spec` 仓库的 `docs/` | 仓库内快照缺失。`docs/site` 是否随锁定快照提供待核实 |
| `[LIB]` | `pto-isa` 的指令页与头文件 | v9.2.2，`1da1f78246fa94e1ab1122ccb593a65750c67b38` | [CANN pto-isa](https://atomgit.com/cann/pto-isa)；[公开文档页](https://pto-isa.gitcode.com/docs/zh/isa/TADD/) | 仓库内快照缺失。公开页面可定位，但页面与锁定提交的对应关系待核实 |
| `[MANUAL]` | `pto-isa` 的 `docs/mkdocs/src/manual/` | 同 `[LIB]` | 同上 | 仓库内快照缺失，需恢复快照后核对 |
| `[COMMUNITY]` | CANN 9.2.X PTO ISA 文档 | 版本码 920 | [昇腾社区 PTO ISA](https://www.hiascend.com/document/detail/zh/CANNCommunityEdition/920/compiler/ptoisa) | 官方入口可定位。仓库内 `cann-920-pto-isa/` 快照缺失，具体文件集合待核实 |

## 2. 教材仓库内材料

以下材料随仓库可访问，已用于本次结构、链接、来源标注和工具审校。

- 教材入口：`PTO ISA/textbook/README.md`、`PTO ISA/textbook/00-导读.md`
- 章节：`PTO ISA/textbook/chapters/`，18 个逻辑章节，含 7A/7B 与 11A/11B 拆分
- 附录：`PTO ISA/textbook/appendix/`，A–I
- 生成与校验工具：`PTO ISA/textbook/tools/`
- 合并版：`PTO ISA/textbook/PTO-ISA-Textbook.md`
- 仓库来源说明：`PTO ISA/README.md`、`PTO ISA/AGENT_PROMPT.md`

## 3. 可访问性解释

“入口可定位”只表示官方网页或仓库地址可以打开。它不表示当前环境已经取得教材声明的精确提交，也不表示公开文档页面与该提交完全一致。没有精确快照时，本次审校没有擅自改写指令语义、参数、边界条件或代际结论。此类内容在 `REVIEW_REPORT.md` 标为“待核实”。
