# PTO ISA 本地材料快照

采集完成日期：2026-12-03

材料原则：每层固定单一来源；冲突时以 [SPEC] 为准；本地未覆盖的内容不补全。各层来源、版本与校验记录见对应目录的 `SNAPSHOT.json`。

## 1. 快照总览

| 层级 | 本地目录 | 版本 | 内容 | 校验 |
|---|---|---|---|---|
| [SPEC] + [MIRROR] | `pto-spec-v0.59.1.0/` | v0.59.1.0，commit `a89a53d48f5708328be609fe2e6296ac8bdb4bc2` | `asl/` 960 个 ASL；`docs/{arch,block,scalar,tile}/` 共 960 个镜像页；`spec/catalog/` 8 个机器可读目录 | 1928/1928 文件按 GitHub Git blob SHA-1 逐一匹配 |
| [LIB] + [MANUAL] | `pto-isa-v9.2.2/` | v9.2.2，commit `1da1f78246fa94e1ab1122ccb593a65750c67b38` | `docs/isa/` 309 个文件；`docs/mkdocs/` 46 个文件；`include/` 565 个文件 | 浅克隆固定 tag，HEAD 与 tag 一致 |
| [COMMUNITY] | `cann-920-pto-isa/` | CANN 9.2.X（版本码 920） | 23 个原始 Markdown 页面：总体介绍 4、接口说明 2、IR 章节 17 | 页面路由与站内菜单逐项对应；版本元数据已保存 |

补充：
- [MIRROR] 与 [SPEC] 的镜像页数量均为 960，存在一一对应关系。
- [MANUAL] 位于 `pto-isa-v9.2.2/docs/mkdocs/src/manual/`，含 11 章与附录（执行模型、状态与类型、同步、内存序、后端 Profile 等）。
- [LIB] 的 C++ 权威指针为 `pto-isa-v9.2.2/include/pto/common/pto_instr.hpp`。

## 2. 版本与来源

### 2.1 pto-spec（SPEC / MIRROR）

- 来源：`https://github.com/PTO-ISA/pto-spec`，Release `v0.59.1.0`（2026-11-21 发布）。
- 采集时 GitHub 上最新的非预发布 Release 为 `v0.59.1.0`，高于你列出的 `v0.58.1`；开发树中的 0.58.7 草稿未采用。
- 由于源码归档下载中断，未按完整 tarball 落盘；所有纳入索引的 1928 个文件均已用 Git blob SHA-1 对照固定 commit 的 GitHub Trees API 校验，缺失 0、不匹配 0。
- 该目录下其他未列入索引的路径（如 `docs/site/`、`docs/development/`）可能不完整，不是快照的一部分，也不应作为回答依据。

### 2.2 pto-isa（LIB / MANUAL）

- 来源：AtomGit 官方命名空间 `https://atomgit.com/cann/pto-isa`，tag `v9.2.2`（commit 日期 2026-11-06）。
- 采集时最新非预发布 tag 为 `v9.2.2`；`v9.3.0-beta.1` 为预发布，未采用。
- **与来料说明的差异**：AtomGit 上未找到 `v1.0.0`（LTS）tag；唯一 v1.x tag 为 `v1.0.1-standalone`（2026-04-27，早于 v9.2.2）。因此固定 `v9.2.2`。pto-isa 与 pto-spec 版本体系不同，未做对齐。
- 使用 `--depth 1 --branch v9.2.2 --filter=blob:none --sparse` 只取 `docs/isa/`、`docs/mkdocs/`、`include/`；未采集 GitCode/GitHub 镜像。

### 2.3 Ascend 社区文档（COMMUNITY）

- 来源：`https://www.hiascend.com/document/detail/zh/CANNCommunityEdition/920/compiler/ptoisa`，固定版本码 920（版本名 9.2.X）。
- 页面内容取自站点的 `doc_center/source` 原始 Markdown 端点；浏览器渲染仅用于发现阅读顺序中的页面路由。
- 已保存站点返回的硬件代际支持元数据（Ascend 950PR/950DT、Atlas A3、Atlas A2 等，见 `META/doc_version_920.json` 与 `SNAPSHOT.json`）。
- 站内菜单快照见 `META/menu_items.txt`，可用于核对覆盖范围。

## 3. 检索入口

| 问题类型 | 首选材料 | 入口 |
|---|---|---|
| 指令行为、合法性、架构状态、故障、内存序 | [SPEC] | `pto-spec-v0.59.1.0/asl/`（按 arch/block/scalar/tile 分域） |
| 规范的可读镜像 | [MIRROR] | `pto-spec-v0.59.1.0/docs/{arch,block,scalar,tile}/` |
| 指令使用、参数约束、C++ intrinsic | [LIB] | `pto-isa-v9.2.2/docs/isa/` 与 `include/pto/common/pto_instr.hpp` |
| 编程模型、执行模型、同步、内存序叙述 | [MANUAL] | `pto-isa-v9.2.2/docs/mkdocs/src/manual/` |
| 硬件代际支持边界 | [COMMUNITY]（优先）与 [LIB] | `cann-920-pto-isa/docs/ir/`；`pto-isa-v9.2.2/docs/isa/*_zh.md` 的“实现检查”段 |
| C++ 接口与 IR 接口的定位差异 | [COMMUNITY] | `cann-920-pto-isa/docs/menu/interface_comparison_zh.md` |
| 头文件与库文件说明 | [COMMUNITY] | `cann-920-pto-isa/docs/PTO-ISA-Header-and-Library-Description_zh.md` |

### 映射示例：TADD

1. [SPEC] `asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`
2. [MIRROR] `docs/tile/elementwise-tile-tile/arithmetic/TADD.md`
3. [LIB] `pto-isa-v9.2.2/docs/isa/TADD_zh.md`（含 C++ 内建接口与 A2/A3、950 的实现检查）
4. [COMMUNITY] `cann-920-pto-isa/docs/ir/elementwise_binary_ops.md`（IR 层语义与代际约束）

## 4. 去重决策

- 未抓取 `pto-isa.github.io`：其内容与 pto-spec 仓库内 `docs/` 生成镜像同源。
- pto-isa 只取 AtomGit 一份；未同时保留 GitCode/GitHub 镜像。
- COMMUNITY 未抓取 `docs/isa/` 下的逐指令 C++ 页面：这些页面与 [LIB] 的 `docs/isa/` 重复；代际约束在 [LIB] 各指令页的“实现检查”段与 COMMUNITY 的 IR 章节中均有覆盖。
- 未安装 `npu-coding-mcp`：本地材料已覆盖，不作为规范来源。

## 5. 已知缺口

- COMMUNITY 页面引用的图片/图示未下载，正文 Markdown 完整。
- COMMUNITY 的 C++ 逐指令页面未纳入（理由见上）；若需要某一 C++ 指令页的社区版本，可按 `docs/isa/<INSTR>_zh.md` 单独补充。
- pto-spec 目录下存在未索引的额外路径，且可能不完整；仅第 1 节列出的路径经过校验。
- 未采集独立的 backend/profile 二进制或硬件手册；代际信息以 COMMUNITY 元数据与 IR/ISA 页面的“实现检查”为准。

## 6. 使用方式

将 `AGENT_PROMPT.md` 作为系统提示词，替换末尾 `{用户在此处填入具体问题}` 后使用；三个场景变体可直接追加。回答契约要求每条断言标注层级、冲突时以 [SPEC]/[MIRROR] 为准、未覆盖时明确声明。
