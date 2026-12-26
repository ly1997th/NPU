# PTX 官方材料学习清单（NVIDIA 官方，已验证链接）

- 核查日期：2026-12-03
- 核查方式：逐条抓取 NVIDIA 官方页面，校验 HTTP 200、页面标题中的版本号；PDF 额外校验 `%PDF` 文件头。
- 范围：仅 NVIDIA 官方域名（docs.nvidia.com、developer.nvidia.com、developer.nvidia.cn、developer.download.nvidia.com）。
- 当前主线版本：**PTX ISA 9.5**（对应 CUDA 13.5 文档集）。

## 一、材料总表

| # | 材料名称（中英文） | 官方 URL | 文档类型 | 建议学习阶段 | 版本 / 日期 | 建议离线保存 | 定位 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | PTX ISA 参考手册<br>Parallel Thread Execution ISA Version 9.5 | HTML: https://docs.nvidia.com/cuda/parallel-thread-execution/index.html<br>PDF: https://docs.nvidia.com/cuda/pdf/ptx_isa_9.5.pdf | HTML + PDF | 进阶 / 查阅 | PTX ISA 9.5（随 CUDA 13.5 文档集；具体发布日未确认） | 是（PDF） | **核心必读** | 最权威规范；第 13 章为 Release Notes；9.5 新增 `.2pi`（sin）等特性。HTML 是“当前版”浮动链接，PDF 为固定版本。 |
| 2 | CUDA 内联 PTX 汇编指南<br>Inline PTX Assembly in CUDA | HTML: https://docs.nvidia.com/cuda/inline-ptx-assembly/index.html<br>PDF: https://docs.nvidia.com/cuda/pdf/Inline_PTX_Assembly.pdf | HTML + PDF | 入门 | 13.5（CUDA 13.5 文档集） | 是（PDF） | **核心必读** | 入门首选，篇幅短；`asm()` 语法、操作数约束符、`volatile`/`memory` clobber、常见陷阱。PDF 已验证有效。 |
| 3 | PTX ABI / 互操作指南<br>PTX Interoperability（原名 PTX Writers Guide to Interoperability） | HTML: https://docs.nvidia.com/cuda/ptx-writers-guide-to-interoperability/index.html<br>PDF: https://docs.nvidia.com/cuda/pdf/PTX_Writers_Guide_To_Interoperability.pdf | HTML + PDF | 进阶 | 13.5（CUDA 13.5 文档集） | 是（PDF） | **核心必读**（ABI/链接/调试方向） | 数据表示、函数调用约定、栈帧、参数传递、DWARF 调试信息；做 PTX 与 C/C++ 互操作、独立编译/链接时必读。页面标题为 “PTX Interoperability 13.5”。 |
| 4 | PTX 编译器 API 用户指南<br>PTX Compiler API | HTML: https://docs.nvidia.com/cuda/ptx-compiler-api/index.html<br>PDF: https://docs.nvidia.com/cuda/pdf/PTX_Compiler_API_User_Guide.pdf | HTML + PDF（API 参考） | 进阶 | 13.5（CUDA 13.5 文档集） | 是（PDF） | 辅助查阅 | `nvPTXCompiler*` API：把 PTX 字符串编译为 cubin，可配合 `cuModuleLoadData` / nvJitLink；适用于运行时编译、缓存、自定义 ptxas 选项。 |
| 5 | CUDA 工具包文档首页（PTX 汇总入口）<br>CUDA Toolkit Documentation | https://docs.nvidia.com/cuda/ | HTML | 入门 | 当前版（13.5 文档集） | 否 | **核心入口**（导航） | 首页集中列出四个 PTX 入口：PTX ISA、Inline PTX Assembly、PTX Interoperability、PTX Compiler APIs。 |
| 6 | CUDA 文档归档（旧版 PTX ISA 入口）<br>Archive of NVIDIA CUDA Documentation | 归档首页: https://docs.nvidia.com/cuda/archive/<br>示例 13.2.0: https://docs.nvidia.com/cuda/archive/13.2.0/parallel-thread-execution/index.html<br>示例 12.8.0: https://docs.nvidia.com/cuda/archive/12.8.0/parallel-thread-execution/index.html | 归档 HTML | 查阅 | 示例：13.2.0 → PTX ISA 9.2；12.8.0 → PTX ISA 8.7 | 否 | 辅助查阅 | URL 模式：`/cuda/archive/<版本>/parallel-thread-execution/index.html`。用于版本匹配、复现旧工具链行为、查历史新增特性。归档首页为动态列表，需在页面中选择版本。 |
| 7 | CUDA 工具包归档下载<br>CUDA Toolkit Archive | https://developer.nvidia.com/cuda-toolkit-archive | 归档 / 下载 | 查阅 | 未确认（动态列表） | 否 | 辅助查阅 | 下载旧版 CUDA Toolkit；PTX ISA 版本与 Toolkit 版本绑定，需与文档归档配合使用。 |
| 8 | NVIDIA 官方技术博客（概念入门）<br>Understanding PTX, the Assembly Language of CUDA GPU Computing | 英文: https://developer.nvidia.com/blog/understanding-ptx-the-assembly-language-of-cuda-gpu-computing/<br>中文（官方）: https://developer.nvidia.cn/blog/understanding-ptx-the-assembly-language-of-cuda-gpu-computing/ | 博客 | 入门 | 2025-03-12 | 可选 | 辅助查阅 | 官方博客：C++ → PTX → ptxas → cubin 流程、PTX 作为版本化虚拟 ISA 的定位。**官方中文版**见左列。 |
| 9 | NVIDIA 官方技术博客（实践案例）<br>Advanced NVIDIA CUDA Kernel Optimization Techniques: Handwritten PTX | 英文: https://developer.nvidia.com/blog/advanced-nvidia-cuda-kernel-optimization-techniques-handwritten-ptx/<br>中文（官方）: https://developer.nvidia.cn/blog/advanced-nvidia-cuda-kernel-optimization-techniques-handwritten-ptx/ | 博客 | 进阶 | 2025-07-02 | 可选 | 辅助查阅 | 官方博客：inline PTX 与 `cuda::ptx` 两种方式，CUTLASS 融合 GEMM 中约 7–14% 收益案例；明确“手写 PTX 是最后手段”。**官方中文版**见左列。 |

## 二、推荐学习顺序（4 步）

1. **入门（半天）**：先读《Inline PTX Assembly in CUDA》（表 2），同时读官方博客《Understanding PTX》（表 8，可看中文版）。目标是能写出并读懂一段 `asm()` 内联汇编。
2. **建立体系（1–2 周，通读）**：通读 PTX ISA 9.5 第 1–5 章（导论、编程模型、机器模型、状态空间与类型、语法）——表 1 的 HTML/PDF。
3. **进阶（按需精读）**：按目标领域读 ISA 指令章节（算术/内存/控制流/tensor core 等）；做 ABI、独立编译、链接或调试时读《PTX Interoperability》（表 3）；配合博客《Handwritten PTX》（表 9）理解工程取舍。
4. **工具链与版本管理**：需要运行时编译/缓存时读《PTX Compiler API》（表 4）；遇到版本差异查 ISA 第 13 章 Release Notes（表 1），旧环境用文档归档（表 6）与 Toolkit 归档（表 7）。

## 三、先通读 vs 当手册查阅

- **适合先通读**：
  - 《Inline PTX Assembly in CUDA》（表 2，短小）；
  - PTX ISA 9.5 第 1–5 章（表 1）；
  - 两篇官方博客（表 8、表 9）。
- **适合当手册查阅**：
  - PTX ISA 指令参考、特殊寄存器、指令语法表（表 1 的 9–12 章等）；
  - 《PTX Interoperability》（表 3，做 ABI/链接/调试时查）；
  - 《PTX Compiler API》（表 4，API 参考）；
  - 文档归档与 Toolkit 归档（表 6、表 7，按版本查）。

## 四、需要重点校验“是否仍为最新版”的链接

1. https://docs.nvidia.com/cuda/parallel-thread-execution/index.html —— “当前版”浮动链接，会随 CUDA 发布自动指向新版；**PDF `ptx_isa_9.5.pdf` 是固定版本，升级后需重新取新 PDF**。
2. https://docs.nvidia.com/cuda/inline-ptx-assembly/index.html —— 同样浮动；归档版本才固定。
3. https://docs.nvidia.com/cuda/ptx-writers-guide-to-interoperability/index.html —— 浮动。
4. https://docs.nvidia.com/cuda/ptx-compiler-api/index.html —— 浮动。
5. https://docs.nvidia.com/cuda/ —— 首页；用于发现最新文档集版本。
6. 两篇博客日期固定（2025-03-12 / 2025-07-02），**不覆盖 PTX 9.5 的最新特性**，仅作概念与实践参考。

**快速判断方法**：看页面 `<title>`，例如 “PTX ISA 9.5 documentation”“Inline PTX Assembly in CUDA 13.5 documentation”；或查看 PTX ISA 第 13 章 Release Notes 的最新条目。

## 五、核验记录（2026-12-03）

- 四个当前文档页均 HTTP 200，标题确认版本：
  - PTX ISA 9.5 documentation
  - Inline PTX Assembly in CUDA 13.5 documentation
  - PTX Interoperability 13.5 documentation
  - PTX Compiler API 13.5 documentation
- 四个 PDF 均 HTTP 200，且文件头为 `%PDF-1.5`：
  - `ptx_isa_9.5.pdf`、`Inline_PTX_Assembly.pdf`、`PTX_Writers_Guide_To_Interoperability.pdf`、`PTX_Compiler_API_User_Guide.pdf`
- 归档示例均 HTTP 200：`archive/13.2.0/...`（PTX ISA 9.2）、`archive/12.8.0/...`（PTX ISA 8.7）、`archive/11.8.0/...`（页面存在）。
- 官方博客：英文两篇 HTTP 200；NVIDIA 中国官网（developer.nvidia.cn）中文版两篇 HTTP 200，日期与英文版一致。
- **已排除的失效链接**：`developer.download.nvidia.com/compute/DevZone/docs/html/C/doc/Using_Inline_PTX_Assembly_In_CUDA.pdf`（2011 年旧版应用说明 DA-05713-001）现返回 **404**，不列入清单；如需要旧文，请用文档归档入口检索。
- **官方中文文档**：未找到。`docs.nvidia.cn/cuda/parallel-thread-execution/`、`/inline-ptx-assembly/`、`/ptx-compiler-api/` 均返回 “Page not found”；仅官方博客有中文版（表 8、表 9）。网上中文资料（如以 `docs.nvda.net.cn` 等非 nvidia 域名提供的镜像）**非官方**，未纳入本清单。

## 六、本地副本（2026-12-03 已下载）

全部材料已保存至本目录下：

```
PTX/
├─ PTX官方学习材料清单.md      # 本文件
├─ _meta/                      # 教材编写方案（作者/审校用，非学习内容）
├─ images/                     # 教材插图（15 张 SVG）
├─ 00-前言.md … 19-示例验证记录.md   # 教材正文与附录
└─ materials/
   ├─ README.md                # 本地副本索引、来源 URL、使用建议
   ├─ SHA256SUMS               # 17 个文件的 SHA-256 校验清单
   ├─ 01_PTX_ISA_9.5/          # PTX ISA 9.5（HTML + PDF）
   ├─ 02_Inline_PTX_Assembly_13.5/
   ├─ 03_PTX_Interoperability_13.5/
   ├─ 04_PTX_Compiler_API_13.5/
   ├─ 05_CUDA_Docs_Index/
   ├─ 06_Archive/              # 归档首页 + PTX ISA 9.2 / 8.7 页面
   ├─ 07_Toolkit_Archive/
   └─ 08_Blogs/                # 两篇官方博客（英文 + 官方中文）
```

- 文件明细与官方来源 URL 对照：见 `materials/README.md`。
- 完整性复核：`cd materials && sha256sum -c SHA256SUMS`。
- 注意：HTML 为单页快照，未抓取原站 CSS/JS/图片，正文完整但离线样式缺失；**优先阅读同目录 PDF**。
