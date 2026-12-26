# 张量计算精度实验

MX FP8 矩阵乘八种累加方案的数值精度对比。实验限定为 $M=N=1$ 的单输出长点积，输入为 MX FP8（E4M3/E5M2 + E8M0 块缩放），输出为 FP32；参考值为解码输入的精确 dyadic 和，最终统一做一次 RNE32。

## 报告与代码

- [实验报告总目录](rpt/数值计算实验报告.md)
- [章节正文](rpt/chapters/)
- [报告图片](rpt/figures/)
- [实验代码](experiments/)

报告正文按章节拆分为独立 Markdown 文档，图表编号沿用全文编号。

## 八种方案

八种方案由「块内处理 × 块间累加」组合而成：

| 块内处理 | 块间定点/精确 | 块间浮点 `fpacc` | 块间补码 `TCacc` |
|---|---|---|---|
| 精确 | [精确/定点] | [精确/浮点] | — |
| RNE | [RNE/定点] | [RNE/浮点] | [RNE/补码] |
| 截断 | [截断/定点] | [截断/浮点] | [截断/补码] |

## 主要结论

- [精确/定点] 与独立 RNE32 编码的精确参考逐位一致，ULP max 0.5、失效 0。
- `pw` 是主要精度旋钮；真实切片在 `pw=24–25` 已接近基线，D4 类尖峰重尾需要 `pw=27–28`。
- `fpacc` 在 `aw≥30` 后基本饱和；`TCacc` 的 `aw` 几乎失效，且块序不可交换。
- `TCacc` 的 P99 是 `fpacc` 的 1.53–6.59 倍，并额外引入块序依赖。
- 输入量化误差比累加误差高约 11.3–12.3 个数量级。
- 输出量化为 MX FP8 或 BF16 后，八方案的输出量化误差一致；累加方案的差异在工程上不可见。

## 仓库结构

```text
.
├─ README.md
├─ experiments/          # Python 参考实现、运行脚本与绘图脚本
├─ rpt/                  # 报告、章节与图片
│  ├─ 数值计算实验报告.md
│  ├─ chapters/
│  └─ figures/
└─ results/              # 本地数据，未纳入 Git
```

`results/` 包含约 46 GB 的输入、逐 case 输出和聚合结果，因体积原因不纳入仓库。报告中的图表已经保存在 `rpt/figures/`，可直接阅读报告；若需重新生成数据或图片，需要本地准备 `results/`。

## 快速开始

环境：Python 3.12，主要依赖 NumPy、SciPy、pandas、matplotlib；真实资产读取还需要 PyTorch、safetensors，精确参考计算使用 mpmath。

```bash
pip install numpy scipy pandas matplotlib torch safetensors mpmath

# 查看基础运行入口
python -m experiments.runner --help

# 查看扩展运行入口
python -m experiments.extended_runner --help
```

真实数据相关脚本通过环境变量 `LLM_ROOT` 定位模型资产：

```bash
# Windows PowerShell
$env:LLM_ROOT = "<模型资产目录>"
```

合成数据实验不依赖 `LLM_ROOT`。

## 数据与复现说明

- `results/inputs/`：量化输入与精确参考；
- `results/raw/`：逐 case 输出；
- `results/processed/`：聚合 CSV、JSON 与统计结果；
- `results/manifests/`：运行清单与覆盖率；
- `rpt/figures/`：报告使用的图片。

复现时请先阅读报告第 5、6、8、14 章；完整运行命令以各脚本的 `--help` 和 `results/manifests/` 中的记录为准。

## 说明

- 本仓库只包含代码、报告和图片，不包含 `results/` 及真实模型资产。
- 本轮实验只评估数值精度与位宽影响，未进行 RTL 综合，也未测量面积、延迟或能耗。
