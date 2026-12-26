# NPU

个人 NPU / AI 加速器学习与实验资料集合。

## 项目分类

| 分类 | 内容 |
|---|---|
| [体系结构](体系结构/README.md) | 乱序 NPU、Tile 架构、存储系统 |
| [指令集教材](指令集教材/README.md) | RISC-V、PTX、PTO ISA、LinxiISA |
| [硬件工程](硬件工程/README.md) | 微架构设计、RTL 实现、功能验证 |
| [技术研究](技术研究/README.md) | 论文分析、性能建模、技术评审、数值实验 |
| [项目管理](项目管理/README.md) | 规划、版本管理、交付文档 |

分类目录用于组织新成果与现有内容入口。既有教材和实验保留原路径，避免破坏链接或重复维护。

## 已有教材与实验

| 目录 | 内容 |
|---|---|
| [张量计算精度实验](张量计算精度实验/README.md) | MX FP8 矩阵乘八种累加方案的数值实验、代码与报告 |
| [PTX 教材](PTX/README.md) | 自编 PTX 入门教材与示例笔记 |
| [RISC-V 教材](RISC-V/textbook/README.md) | 自编 RISC-V 处理器设计教材与实验计划 |
| [PTO ISA 教材](<PTO ISA/textbook/README.md>) | 自编 PTO ISA 入门教材与材料索引 |
| [LinxiISA 教材](LinxiISA/README.md) | LinxiISA 教材与学习页面 |

## 快速入口

- [实验报告总目录](张量计算精度实验/rpt/数值计算实验报告.md)
- [实验代码](张量计算精度实验/experiments/)
- [张量计算精度实验 README](张量计算精度实验/README.md)

## 仓库说明

- `张量计算精度实验/results/` 体积过大，不纳入仓库；报告图片已保存在 `rpt/figures/`。
- 从 GitHub 或其他站点下载/克隆的外部材料、参考材料与第三方仓库不纳入本仓库。
- 本仓库以自编教材、实验代码和报告为主；外部材料请从各自上游来源获取。
