# 第 1 章 CUDA 执行模型与 PTX 虚拟 ISA 定位

## 本章材料映射

| 清单编号 | 材料 | 具体位置 | 用法 |
|---|---|---|---|
| 表 8 | Understanding PTX | 全文 | 通读 |
| 表 1 | PTX ISA 9.5 | 第 1–2 章（导论、编程模型） | 通读 |
| 表 5 | CUDA Toolkit Documentation | PTX 入口 | 导航 |
| 表 9 | Handwritten PTX | 工程取舍部分 | 选读 |

**本章不展开、留待查阅**：状态空间与类型（第 2、4 章）、指令语义（第 5 章）、内联 PTX（第 3 章）、运行期编译（第 8 章）。

## 1. 本章学习目标

读完本章，你应能：

1. 画出 `CUDA C++ → PTX → ptxas → cubin` 的链路，并说明每一步的输入输出。
2. 用一句话区分 PTX、cubin、SASS。
3. 说出 PTX 为什么被称为"版本化虚拟 ISA"。
4. 解释 grid、block、warp、thread 的包含关系，以及它们在 PTX 中的对应特殊寄存器。
5. 读懂一个最小 PTX 模块的头部和入口声明。
6. 区分三套版本号，判断一个链接是浮动还是固定。
7. 判断什么时候值得看 PTX、什么时候不该手写 PTX。

## 2. 前置知识

- C/C++ 的函数、指针、编译与链接概念。
- 知道 `__global__` 是 CUDA 的 kernel 标记即可；不要求写过 CUDA。
- 建议先读前言，知道表 1–表 9 分别是什么。

## 3. 核心概念

### 3.1 从一个向量加法 kernel 说起

先看一个最常见的 CUDA kernel：

```cuda
// 代码 1-1｜向量加法 kernel（只有 device 端，不可单独运行）
__global__ void vec_add(const float* a, const float* b, float* c, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;  // 全局线程编号
    if (i < n) {                                    // 防止越界
        c[i] = a[i] + b[i];                         // 一个线程算一个元素
    }
}
```

这段 C++ 里没有一行 PTX，但它已经包含了 PTX 需要表达的所有信息：每个线程是谁（`threadIdx`）、属于哪个块（`blockIdx`）、块多大（`blockDim`）、要访问哪块内存（`a`、`b`、`c`）、以及一个边界判断。

编译时，`nvcc` 会把这些信息翻译成 PTX。PTX 里的线程编号不再叫 `threadIdx.x`，而是特殊寄存器 `%tid.x`；块编号是 `%ctaid.x`；块大小是 `%ntid.x`。名字变了，含义没变。第 5 章会把这个 kernel 生成的 PTX 逐行拆开。

### 3.2 四步链路：C++ → PTX → ptxas → cubin

![图1-1 CUDA C++ 到 cubin 的编译链路](images/fig-1-1-pipeline.svg)

| 步骤 | 输入 | 工具 | 输出 |
|---|---|---|---|
| 1 | CUDA C++ 源码 `.cu` | `nvcc`（编译器驱动） | PTX 文本 `.ptx` |
| 2 | PTX 文本 | `ptxas`（PTX 汇编器） | cubin（架构相关二进制） |
| 3 | cubin | 链接/打包工具 | 可被驱动加载的模块映像 |
| 4 | 模块映像 | CUDA 驱动/运行时 | GPU 上可启动的 kernel |

几个容易混淆的点：

- **`nvcc` 不是"一个编译器"**：它是编译器驱动，会协调主机编译器、device 端编译器和 `ptxas`。你不需要记住它内部每一步，只要知道它负责"从 C++ 到 PTX/cubin"。
- **`ptxas` 不是"把 PTX 翻译成另一种高级语言"**：它把 PTX 汇编成目标架构的 cubin，同时做寄存器分配、指令选择和优化。
- **PTX 不是最终产物**：它可以离线编译成 cubin，也可以在运行期由驱动或 PTX Compiler API 编译（第 8 章）。这就是"虚拟 ISA"的价值：同一份 PTX 可以在不同时间、针对不同 GPU 再编译。

### 3.3 PTX 的定位：版本化虚拟 ISA

PTX 是 NVIDIA 定义的**虚拟 ISA**。把它拆成两个词：

- **虚拟**：它不是某一代 GPU 的物理指令集，而是编译器面向的抽象指令集。具体硬件执行什么，由 `ptxas` 或运行期编译器决定。
- **ISA**：它仍然是一套完整的指令集架构，有指令、寄存器、类型、状态空间、调用约定和版本规范。

"版本化"意味着 PTX 不是一成不变的。PTX ISA 9.5 是当前主线版本，新增特性会在 Release Notes（表 1 第 13 章）中记录。你写的 PTX 模块头部会有 `.version`，它声明"我按哪个 PTX 版本写"。版本太低可能用不了新指令；版本太高可能旧工具链不认识。

一个类比：PTX 像一份"通用装配图纸"，cubin/SASS 像"按某家工厂设备调整后的生产指令"。图纸可以给不同工厂用，但每个工厂仍要按自己的设备再翻译一次。

### 3.4 PTX、cubin、SASS：三层不要混

![图1-2 PTX 在软件栈中的位置](images/fig-1-2-layers.svg)

| 名称 | 形态 | 是否架构相关 | 你能做什么 |
|---|---|---|---|
| PTX | 文本（汇编形式） | 相对不相关，受版本/特性约束 | 阅读、手写、用 `ptxas` 编译 |
| cubin | 二进制容器 | 相关 | 加载到 GPU；可用工具反汇编观察 |
| SASS | GPU 机器指令 | 强相关 | 通常只读；不同架构可能不同 |

**这一节是全书最重要的一条边界**：PTX 的 `add.s32` 不保证对应一条硬件加法，`ptxas` 可能合并、重排或选择别的指令。所以"看懂 PTX"不等于"看懂硬件会怎么执行"。cubin 是二进制，不是给人读的源文件；SASS 随架构变化，不适合作为跨代编程接口。

PTX 明确**不保证**四件事：不保证一条 PTX 指令对应一条 SASS 指令；不保证不同 GPU 上性能一致；不保证旧 PTX 能用新特性、也不保证新 PTX 能被旧工具链接受；不保证跨厂商可移植。

### 3.5 执行模型最小集：grid、block、warp、thread

![图1-3 CUDA 执行模型](images/fig-1-3-execution.svg)

CUDA 的执行模型可以先用四层理解：

- **Thread（线程）**：最小的执行单位，有自己的寄存器和局部状态。
- **Warp（线程束）**：一组线程，当前 NVIDIA GPU 上通常是 32 个。同一 warp 的线程以 SIMT（单指令多线程）方式执行同一条指令，活跃掩码决定哪些 lane 真正生效。
- **Block（线程块，PTX 中常称 CTA）**：一组 warp，可以共享 shared memory，用 `bar.sync` 做块内同步。
- **Grid（网格）**：一次 kernel 启动对应的所有 block。

在 CUDA C++ 里，你用 `threadIdx.x`、`blockIdx.x`、`blockDim.x`、`gridDim.x` 取这些编号。在 PTX 里，对应的特殊寄存器是：

| CUDA C++ | PTX 特殊寄存器 | 含义 |
|---|---|---|
| `threadIdx.x` | `%tid.x` | 线程在 block 内的编号 |
| `blockDim.x` | `%ntid.x` | block 的线程数 |
| `blockIdx.x` | `%ctaid.x` | block 在 grid 内的编号 |
| `gridDim.x` | `%nctaid.x` | grid 的 block 数 |

还有 `%laneid`（线程在 warp 内的编号）等特殊寄存器，完整列表见第 2 章。

### 3.6 一个 PTX 模块的骨架

一个最小的 PTX 模块长这样：

```ptx
// 代码 1-2｜最小 PTX 模块骨架（结构示意）
.version 9.5                 // 按 PTX ISA 9.5 写
.target sm_<NN>              // 目标架构，<NN> 需替换为实际值
.address_size 64             // 64 位地址

.visible .entry my_kernel() { // 导出入口，可被 host 启动
    ret;                      // 返回
}
```

逐行看：

- `.version 9.5`：声明 PTX ISA 版本。它不是 CUDA Toolkit 版本。
- `.target sm_<NN>`：声明目标架构。`sm_<NN>` 是占位符，实际写 `sm_90` 之类的值。
- `.address_size 64`：地址是 64 位。大多数现代环境都是 64 位。
- `.visible .entry`：定义一个对外可见的入口（kernel）。`.entry` 和 `.func` 是两类入口，前者通常是 kernel，后者通常是 device 函数。
- `ret;`：从入口返回。

上面的骨架没有用寄存器，所以省略了 `.reg` 声明。这不是编译器逐字输出，而是"能表达最小结构"的示意。第 4 章会逐行解剖一个更完整的模块。

### 3.7 三套版本号：别混在一起

初学者最容易把三个数字混在一起：

| 名称 | 本书基线 | 含义 | 从哪里看 |
|---|---|---|---|
| CUDA Toolkit 版本 | 13.5 | 你安装的工具链版本 | `nvcc --version` |
| PTX ISA 版本 | 9.5 | PTX 规范的版本，写在 `.version` 里 | PTX 模块头部、表 1 页面标题 |
| 文档集版本 | 13.5 | 官方文档对应的 CUDA 版本 | 文档首页、页面 `<title>` |

它们相关，但不能互相替代：

- 说"我用 CUDA 13.5"不等于"我写的是 PTX 9.5"，要看模块里的 `.version`。
- 说"PTX 9.5"也不等于"所有 CUDA 13.5 工具都支持所有 9.5 特性"，还要看具体指令和目标架构。

配套的还有两类链接，**引用前必须分清**：

- **浮动 HTML**（如 `docs.nvidia.com/cuda/parallel-thread-execution/index.html`）是"当前版"，会随 CUDA 发布变化。引用前看页面 `<title>`，例如 "PTX ISA 9.5 documentation"。
- **固定 PDF**（如 `ptx_isa_9.5.pdf`）是固定快照。CUDA 升级后要重新获取新 PDF，不能把旧 PDF 当成永远最新。

第 9 章会展开版本管理、归档 URL 模式和升级演练。

### 3.8 什么时候需要看 PTX、什么时候需要写 PTX

**值得看 PTX 的场景**：

- 想知道某个 C++ 写法被编译成什么；
- 想确认内联 PTX 有没有被优化掉或重排；
- 想理解一个 kernel 为什么用了 local memory、为什么多了分支；
- 想核对编译器是否生成了你期望的指令。

**值得写 PTX 的场景**：

- C++ 和现有库确实表达不了某个能力；
- 你需要精确控制某条指令或某个特殊寄存器；
- 你已经做了 profile，确认瓶颈就在这一小段；
- 你愿意承担版本、架构、可维护性和测试成本。

**不值得写 PTX 的场景**：

- 只是"听说手写汇编更快"；
- 编译器/库已经能做好，且你没有测量数据；
- 你需要长期跨架构维护，但没有回退路径；
- 你还没有理解 PTX 的语义，只想复制网上的 snippet。

## 4. 示例

```ptx
// 代码 1-3｜PTX 里的线程编号（假设 %r1、%r2、%r3 已声明为 .b32 寄存器）
mov.u32 %r1, %tid.x;      // r1 = threadIdx.x
mov.u32 %r2, %ntid.x;     // r2 = blockDim.x
mov.u32 %r3, %ctaid.x;    // r3 = blockIdx.x
```

这三条 `mov` 只是把特殊寄存器的值搬到普通寄存器。它们不访问内存，也不做算术；真正的地址计算通常还要乘加和类型转换（第 5 章）。

生成 PTX 文本的常见方式：

```bash
# 代码 1-4｜生成 PTX 文本
nvcc -ptx code.cu -o code.ptx
```

`-ptx` 是常见的"输出 PTX"选项，但架构、优化等级等参数会随环境变化。完整选项看 `nvcc --help`。

## 5. 常见误区与调试建议

- **误区：PTX 越新越好。** 新版本可能带来新指令，但也可能让旧工具链/旧驱动不认识。版本要与工具链匹配。
- **误区：`.target` 可以随便写。** 目标架构决定了可用指令和编译结果；写错会编译失败或生成不合适的代码。
- **误区：PTX 可移植 = 性能可移植。** 同一份 PTX 在不同 GPU 上都能编译，不代表性能一样。
- **误区：看到 PTX 就能推断 SASS。** `ptxas` 会做优化，SASS 可能和 PTX 差别很大（见 3.4）。
- **误区：`nvcc` 只做一件事。** 它是驱动，内部会调用多个工具；出错时要看完整错误链。

调试建议：

1. 先确认 `.version`、`.target`、CUDA Toolkit 版本三者匹配。
2. 编译失败时，从 `ptxas` 的第一条错误开始读，不要只看最后一行。
3. 想看 PTX 时，先用最简单的 kernel，避免优化把结构打乱。
4. 不要用"PTX 看起来更短"判断性能，必须实测。

## 6. 动手练习

1. **链路题**：不看书画出 `CUDA C++ → PTX → ptxas → cubin`，并在每一步旁写出输入/输出。
2. **概念题**：用自己的话解释"PTX 是虚拟 ISA"和"cubin 是架构相关产物"为什么不矛盾。
3. **对照题**：写出 `threadIdx.x`、`blockIdx.x`、`blockDim.x`、`gridDim.x` 对应的 PTX 特殊寄存器。
4. **版本题**：解释 CUDA Toolkit 13.5、PTX ISA 9.5、文档集 13.5 的区别；给定 `ptx_isa_9.5.pdf` 和 PTX ISA 的 HTML 首页，判断哪个是固定版本，为什么。
5. **判断题**：你的 kernel 比库函数慢 3%，同事建议"手写 PTX 优化"。请列出至少三个应该先做的检查，再决定是否写 PTX。
6. **可执行题**：把代码 1-1 存成 `vec_add.cu`（只写 kernel，不写 `main`），执行 `nvcc -ptx -arch=<你的架构> vec_add.cu -o vec_add.ptx`，打开生成的 `.ptx` 文件，找到 `.version`、`.target`、`.visible .entry vec_add` 三行并抄下来。暂时看不懂其余部分没关系，第 5 章会逐行拆。

> 答案提示见[附录 F](16-附录F-练习答案提示.md)。

## 7. 本章小结

- 主链路：CUDA C++ → PTX（`nvcc`）→ cubin（`ptxas`）→ GPU。
- PTX 是版本化虚拟 ISA；cubin/SASS 是架构相关产物，三者不能混。
- 执行模型：grid → block（CTA）→ warp → thread；PTX 用 `%tid.x`、`%ctaid.x` 等特殊寄存器表达线程/块编号。
- 最小 PTX 模块需要 `.version`、`.target`、`.address_size` 和入口声明。
- 三套版本号（Toolkit / PTX ISA / 文档集）相关但不同；HTML 浮动、PDF 固定。
- 看 PTX 是学习与诊断手段；写 PTX 是最后手段，先测量再决定。

## 8. 延伸阅读

- 表 1 · PTX ISA 9.5（浮动 HTML）：https://docs.nvidia.com/cuda/parallel-thread-execution/index.html
- 表 1 · PTX ISA 9.5（固定 PDF）：https://docs.nvidia.com/cuda/pdf/ptx_isa_9.5.pdf
- 表 8 · Understanding PTX（固定日期博客，英文）：https://developer.nvidia.com/blog/understanding-ptx-the-assembly-language-of-cuda-gpu-computing/
- 表 8 · 同上（NVIDIA 官方中文博客）：https://developer.nvidia.cn/blog/understanding-ptx-the-assembly-language-of-cuda-gpu-computing/
- 表 9 · Handwritten PTX（固定日期博客，英文）：https://developer.nvidia.com/blog/advanced-nvidia-cuda-kernel-optimization-techniques-handwritten-ptx/
