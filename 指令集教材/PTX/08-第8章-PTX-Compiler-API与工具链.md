# 第 8 章 PTX Compiler API 与工具链

> **本章定位：查阅型。** 表 4 是 API 参考，不是教程。本章讲"典型流程 + 什么时候需要它"；真正写代码时，函数签名、参数顺序、返回码、选项字符串必须逐条查表 4。
>
> 本章给出的函数签名**已逐条对照表 4（CUDA 13.5）核实**，但示例程序**未在本机编译运行**（需要 CUDA 驱动上下文与库链接）。

## 本章材料映射

| 清单编号 | 材料 | 具体位置 | 用法 |
|---|---|---|---|
| 表 4 | PTX Compiler API | `nvPTXCompiler*` API 参考、编译流程、错误码 | 查阅 |
| 表 1 | PTX ISA 9.5 | 第 13 章 Release Notes（版本差异） | 查阅 |
| 表 5 | CUDA Toolkit Documentation | 导航入口 | 导航 |
| 表 6、表 7 | 文档归档、Toolkit 归档 | 旧版本/旧工具链 | 查阅 |

**本章不展开、留待查阅**：完整 API 签名、编译选项列表、`nvJitLink` 细节、驱动 API 上下文管理（表 4/官方文档）。

## 1. 本章学习目标

读完本章，你应能：

1. 判断什么时候需要运行时把 PTX 编译成 cubin。
2. 说出 `nvPTXCompiler*` 的典型生命周期：创建、编译、取日志、取产物、销毁。
3. 解释 PTX Compiler API 与 `cuModuleLoadData` / `nvJitLink` 的分工。
4. 设计一个基本的编译缓存键。
5. 说出至少三个版本兼容风险。
6. 知道表 4 中该查哪些函数与错误处理接口。

## 2. 前置知识

- 第 1 章：PTX → ptxas → cubin 的链路。
- 第 3 章：内联 PTX 与独立 PTX 的区别。
- 会写简单的 C++ host 代码，知道句柄（handle）、错误码、资源释放。

## 3. 核心概念

### 3.1 什么时候需要运行时编译

大多数情况下，PTX 在**离线**阶段就被 `ptxas` 编译成 cubin，随程序发布。运行时编译（JIT，just-in-time compilation）适合这些场景：

- 程序在运行时才生成/选择 kernel 代码；
- 需要针对当前 GPU 架构选择不同实现；
- 需要把 PTX 作为可移植中间产物分发，在目标机器上再编译；
- 需要自定义 `ptxas` 选项或缓存策略。

代价也很明显：

- 首次运行有编译延迟；
- 需要处理编译失败、版本不兼容、缓存失效；
- 需要额外的安全与资源管理；
- 不同驱动/工具链的行为可能有差异。

| 维度 | 离线编译 | 运行时编译 |
|---|---|---|
| 首次运行延迟 | 低 | 需要编译，可能较高 |
| 架构适配 | 需预先生成多份 cubin | 可按当前 GPU 现场编译 |
| 版本风险 | 构建时确定 | 受部署环境驱动/工具链影响 |
| 调试难度 | 较低 | 需要日志、缓存、环境信息 |
| 分发体积 | 可能较大 | 可只带 PTX，体积较小 |

**先问一句：能不能离线编译好再发布？** 如果能，通常更简单；只有"必须现场决定代码/架构/选项"时，运行时编译才值得。

### 3.2 `nvPTXCompiler*` 的生命周期

![图8-1 PTX Compiler API 的典型流程](images/fig-8-1-compiler-api.svg)

典型步骤与对应 API（签名对照表 4 核实）：

| 步骤 | API | 作用 |
|---|---|---|
| 1. 创建 | `nvPTXCompilerCreate` | 把 PTX 字符串交给编译器，取得句柄 |
| 2. 编译 | `nvPTXCompilerCompile` | 传入选项数组，**`-arch` 是必填项** |
| 3. 取日志 | `nvPTXCompilerGetErrorLogSize` / `GetErrorLog` | 失败时读错误日志 |
| 3'. 取信息 | `nvPTXCompilerGetInfoLogSize` / `GetInfoLog` | 成功时读警告/信息 |
| 4. 取产物 | `nvPTXCompilerGetCompiledProgramSize` / `GetCompiledProgram` | 先查大小，再取 cubin |
| 5. 销毁 | `nvPTXCompilerDestroy` | 释放资源 |

**每一步都要检查返回码。** 返回类型是 `nvPTXCompileResult`，取值包括：

```text
NVPTXCOMPILE_SUCCESS
NVPTXCOMPILE_ERROR_INVALID_COMPILER_HANDLE
NVPTXCOMPILE_ERROR_INVALID_INPUT
NVPTXCOMPILE_ERROR_COMPILATION_FAILURE
NVPTXCOMPILE_ERROR_INTERNAL
NVPTXCOMPILE_ERROR_OUT_OF_MEMORY
NVPTXCOMPILE_ERROR_COMPILER_INVOCATION_INCOMPLETE
NVPTXCOMPILE_ERROR_UNSUPPORTED_PTX_VERSION
NVPTXCOMPILE_ERROR_UNSUPPORTED_DEVSIDE_SYNC
NVPTXCOMPILE_ERROR_CANCELLED
NVPTXCOMPILE_PARSE_ONLY_SUCCESS
```

其中 `NVPTXCOMPILE_ERROR_UNSUPPORTED_PTX_VERSION` 值得特别注意——它直接对应第 9 章的版本兼容问题。

表 4 还提供了查询能力：`nvPTXCompilerGetNumSupportedVersions` / `nvPTXCompilerGetSupportedVersions`（当前库支持哪些 PTX ISA 版本）和 `nvPTXCompilerGetSupportedArchs`（支持哪些架构）。**做启动自检时这两个很有用**。

### 3.3 编译选项、日志与错误处理

编译选项以字符串数组传入。**表 4 明确注明：`-gpu-name`（`-arch`）是必填选项**，不传会编译失败。可用选项的完整列表、格式和默认值以表 4 与 `ptxas` 文档为准。

错误处理建议：

- **每次 API 调用都检查返回码**；
- 编译失败时先读错误日志，不要只看返回码；
- 信息日志可能包含警告，不要忽略；
- 记录输入 PTX、选项、CUDA/驱动版本，方便复现；
- 对日志做长度限制，避免异常输入撑爆内存。

### 3.4 从 cubin 到模块：`cuModuleLoadData` 与 `nvJitLink`

`nvPTXCompiler*` 负责"PTX → cubin"。要把 cubin 变成可启动的 GPU 模块，通常还要走 CUDA 驱动 API：

- `cuModuleLoadData`：把模块映像加载到当前上下文；
- `cuModuleGetFunction`：取 kernel 函数句柄；
- `cuLaunchKernel`：启动 kernel（本书不展开）。

`nvJitLink` 是另一条相关路径：它用于 JIT 链接（例如把多个 PTX/模块链接成一个 cubin）。它和 `nvPTXCompiler*` 的分工、输入输出、版本要求，以表 4/官方文档为准。**不要把两者混为一谈**：

- **PTX Compiler API**：编译 PTX；
- **nvJitLink**：链接（JIT link）；
- **驱动 API**：加载模块、取函数、启动。

### 3.5 缓存策略

运行时编译通常要配缓存，否则每次启动都编译，延迟不可接受。一个实用的缓存键至少包含：

- PTX 文本的哈希；
- 编译选项；
- 目标架构；
- CUDA/驱动/工具链版本；
- 影响代码生成的编译宏/环境。

缓存设计要点：

- 先查缓存，命中则直接加载 cubin；
- 未命中则编译，成功后原子写入缓存；
- **编译失败不要写"坏缓存"**；
- 缓存要能失效/清理；
- 多进程/多线程并发时加锁，或使用"临时文件 + 重命名"；
- 不要缓存不可信来源的代码而不做校验。

### 3.6 版本兼容与部署

运行时编译把"版本问题"带到了运行现场。至少关注：

1. **PTX ISA 版本**：PTX 模块的 `.version` 是否被当前工具链支持（对应 `NVPTXCOMPILE_ERROR_UNSUPPORTED_PTX_VERSION`）。
2. **目标架构**：cubin 是否适用于当前 GPU；架构不匹配可能无法加载。
3. **驱动/运行时版本**：旧驱动可能不支持新 PTX 特性。
4. **编译选项**：不同版本的选项可能变化。
5. **ABI**：模块与 host 侧的类型/调用约定是否一致（第 7 章）。

部署建议：在目标环境做启动自检；保留"离线 cubin"作为回退；记录编译日志与版本；对旧环境查表 6/表 7。

部署自检清单：

- [ ] 目标 GPU 架构与 cubin/PTX 目标一致。
- [ ] 驱动版本支持该 PTX ISA 版本（可用 `nvPTXCompilerGetSupportedVersions` 自检）。
- [ ] 编译选项在目标工具链中可用，且**包含必填的 `-arch`**。
- [ ] 首次运行有超时/失败处理，不会无限等待编译。
- [ ] 缓存目录可写、可清理，并发写入安全。
- [ ] 记录 PTX 哈希、选项、架构、工具链版本，便于复现。
- [ ] 有离线 cubin 或旧版本回退路径。

**最小验证路径**（出问题时最容易定位）：先用 `ptxas` 离线编译同一份 PTX，确认语法和版本没问题；再用 PTX Compiler API 在目标环境编译；最后用 `cuModuleLoadData` 加载并跑一个最小 kernel。**三步分开**，出错时更容易判断是"PTX 本身""编译器 API"还是"加载/运行环境"的问题。

## 4. 示例

### 代码 8-1｜运行时编译的最小流程

> **签名已对照表 4 核实；程序未在本机编译运行**（需要 CUDA 驱动上下文与库链接）。实际工程还要处理上下文、异常与完整错误分支。

```cpp
// 未在本机验证：签名对照表 4（CUDA 13.5）核实
// 编译示意：nvcc -arch=sm_<NN> jit.cu -o jit -lcuda -lnvPTXCompiler
#include <nvPTXCompiler.h>
#include <cuda.h>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>

// 假设 ptx 是已经准备好的 PTX 字符串
std::string ptx = "...你的 PTX 文本...";

nvPTXCompilerHandle compiler = nullptr;

// 1. 创建：nvPTXCompilerCreate(handle*, ptxCodeLen, ptxCode)
nvPTXCompileResult res =
    nvPTXCompilerCreate(&compiler, ptx.size(), ptx.c_str());
if (res != NVPTXCOMPILE_SUCCESS) {
    std::fprintf(stderr, "nvPTXCompilerCreate failed: %d\n", res);
    return 1;
}

// 2. 编译：-arch 是必填选项
const char* options[] = {"-arch=sm_89", "-O3"};
int num_options = 2;
res = nvPTXCompilerCompile(compiler, num_options, options);

// 3. 读错误日志（长度查询 + 取日志）
size_t error_size = 0;
nvPTXCompilerGetErrorLogSize(compiler, &error_size);
if (error_size > 0) {
    std::vector<char> error(error_size);
    nvPTXCompilerGetErrorLog(compiler, error.data());
    std::fprintf(stderr, "PTX compile error:\n%s\n", error.data());
}
if (res != NVPTXCOMPILE_SUCCESS) {
    nvPTXCompilerDestroy(&compiler);
    return 1;
}

// 4. 取 cubin（先查大小，再取数据）
size_t cubin_size = 0;
res = nvPTXCompilerGetCompiledProgramSize(compiler, &cubin_size);
if (res != NVPTXCOMPILE_SUCCESS || cubin_size == 0) {
    nvPTXCompilerDestroy(&compiler);
    return 1;
}
std::vector<char> cubin(cubin_size);
res = nvPTXCompilerGetCompiledProgram(compiler, cubin.data());

// 5. 销毁句柄
nvPTXCompilerDestroy(&compiler);
if (res != NVPTXCOMPILE_SUCCESS) {
    return 1;
}

// 6. 加载模块（驱动 API；上下文与错误处理此处省略）
CUmodule module = nullptr;
CUresult cu_res = cuModuleLoadData(&module, cubin.data());
if (cu_res != CUDA_SUCCESS) {
    std::fprintf(stderr, "cuModuleLoadData failed: %d\n", cu_res);
    return 1;
}
```

**与旧写法相比的关键修正**：

- **编译选项必须包含 `-arch`（`-gpu-name`）**，表 4 明确说这是 mandatory option；
- **每一步都检查 `nvPTXCompileResult`**，失败时先读日志再决定；
- 销毁句柄放在所有提前返回的路径上，避免泄漏。

### 代码 8-2｜缓存键的组成

```text
cache_key = hash(
    ptx_text +
    options +
    target_arch +
    cuda_driver_version +
    toolkit_version
)
```

哈希算法、缓存位置、并发策略由你的工程决定；关键是把"会影响 cubin 的所有输入"纳入键中。

## 5. 常见误区与调试建议

- **误区：PTX Compiler API 能直接启动 kernel。** 它负责编译；加载/启动通常还要驱动 API。
- **误区：`nvJitLink` 就是 `nvPTXCompiler`。** 一个是链接，一个是编译；职责不同。
- **误区：编译选项可以不传 `-arch`。** 表 4 明确说 `-gpu-name`/`-arch` 是必填项。
- **误区：编译成功就一定能加载。** 还要看架构、上下文、ABI、驱动版本。
- **误区：缓存键只用 PTX 文本。** 选项、架构、版本变了，cubin 也可能变。
- **误区：错误日志可看可不看。** 编译失败时，日志通常比返回码更有信息。
- **误区：运行时编译没有安全风险。** 输入来源、日志长度、缓存写入都要防护。

调试建议：

1. 先确认输入 PTX 本身能被 `ptxas` 编译（离线验证）。
2. 再确认选项字符串合法，且包含 `-arch`。
3. 失败时打印错误日志与版本信息。
4. 加载失败时检查 cubin 架构与当前 GPU。
5. 用最小 PTX 做端到端测试，再逐步加复杂度。

## 6. 查阅导航（本章不设练习）

本章定位为查阅型。按下表定位到表 4：

| 你遇到的问题 | 去表 4 查什么 |
|---|---|
| 不知道某个函数怎么调用 | API 参考的函数签名与参数说明 |
| 编译失败，返回码看不懂 | `nvPTXCompileResult` 枚举 |
| 想知道当前库支持哪些 PTX 版本/架构 | `nvPTXCompilerGetSupportedVersions` / `GetSupportedArchs` |
| 不知道有哪些编译选项 | 编译选项列表（链接到 `ptxas` 选项） |
| 需要在编译过程中做钩子 | `nvPTXCompilerSetFlowCallback` |
| 多个模块要链接成一个 | `nvJitLink` 相关文档 |

## 7. 本章小结

- 运行时编译适合动态代码、架构适配、可移植分发；代价是延迟、版本和安全成本。
- `nvPTXCompiler*` 的典型生命周期：创建 → 编译 → 日志 → 取 cubin → 销毁；**`-arch` 是必填编译选项**。
- `nvPTXCompiler*` 编译 PTX；`nvJitLink` 做 JIT 链接；驱动 API 负责加载/启动。
- 缓存键要覆盖 PTX、选项、架构、版本等所有影响产物的输入。
- 每一步都要检查 `nvPTXCompileResult`，失败时先读日志。

## 8. 延伸阅读

- 表 4 · PTX Compiler API（浮动 HTML）：https://docs.nvidia.com/cuda/ptx-compiler-api/index.html
- 表 4 · PTX Compiler API（固定 PDF）：https://docs.nvidia.com/cuda/pdf/PTX_Compiler_API_User_Guide.pdf
- 表 1 · PTX ISA 9.5（浮动 HTML）：https://docs.nvidia.com/cuda/parallel-thread-execution/index.html
- 表 6 · CUDA 文档归档（归档）：https://docs.nvidia.com/cuda/archive/
- 表 7 · CUDA Toolkit Archive（动态列表）：https://developer.nvidia.com/cuda-toolkit-archive

> 本章的 API 名称、签名、参数顺序、返回码枚举均对照表 4（CUDA 13.5）核实。选项字符串的完整列表以表 4 为准。
