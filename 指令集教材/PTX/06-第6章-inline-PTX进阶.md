# 第 6 章 inline PTX 进阶

## 本章材料映射

| 清单编号 | 材料 | 具体位置 | 用法 |
|---|---|---|---|
| 表 2 | Inline PTX Assembly in CUDA | 约束、进阶示例、clobber、陷阱 | 通读 + 查阅 |
| 表 1 | PTX ISA 9.5 | 特殊寄存器、指令语法、内存序相关章节 | 查阅 |
| 表 9 | Handwritten PTX | 工程取舍与案例 | 选读 |

**本章不展开、留待查阅**：完整约束列表（`q`、`C` 等的精确语义）、内存序模型、warp 级原语、tensor core 指令（表 1/表 2 相关章节）。

## 1. 本章学习目标

读完本章，你应能：

1. 使用 `+` 修饰符处理"读写同一个操作数"的场景。
2. 在 asm 内部声明谓词，完成条件选择。
3. 用多条输出操作数写向量加载，并解释为什么必须拆成标量。
4. 读取 `%laneid`、`%clock`、`%clock64` 等特殊寄存器。
5. 解释内存访问 asm 为什么用 `"l"(ptr)` 而不是 `"m"`，以及 `"memory"` 的作用。
6. 用类型映射表检查 C++ 类型、约束字母、PTX 类型是否三者对齐。
7. 识别并修复常见的进阶错误。

## 2. 前置知识

- 第 3 章：`asm()` 的模板、输出、输入、clobber、`volatile`、约束修饰符与约束字母。
- 第 5 章：`setp`、`selp`、`ld`/`st`、特殊寄存器、warp 发散。
- 知道 `float4` 是 CUDA 的向量类型（四个 float）。

## 3. 核心概念

### 3.1 多操作数与读写约束

有些操作既要读旧值，又要写新值。例如"把 `y` 加到 `x` 上"：

```cuda
// 代码 6-1｜使用 + 修饰符的原地加法（片段）
int x = 10;
int y = 3;
asm("add.s32 %0, %0, %1;" : "+r"(x) : "r"(y));  // x = x + y
```

`"+r"` 表示这个操作数既是输入也是输出。不要写成：

```cuda
// 错误示例：输出只写，旧值可能丢失
asm("add.s32 %0, %0, %1;" : "=r"(x) : "r"(y));
```

`"=r"` 只承诺"写"，编译器不保证 `%0` 在写入前保存了 `x` 的旧值。所以原地更新必须用 `"+"`。

多操作数时，`%0`、`%1`… 的顺序由输出列表和输入列表的书写顺序决定：先输出，后输入。不要按"模板里出现的顺序"猜编号。

### 3.2 谓词与条件执行

谓词可以作为 asm 的内部临时值。下面的例子在 asm 内声明一个谓词，计算两个整数的较大值：

```cuda
// 代码 6-2｜在 asm 内使用谓词（片段；a、b 为已定义的 int 变量）
int max;
asm("{ .reg .pred p;"
    "  setp.gt.s32 p, %1, %2;"
    "  selp.b32 %0, %1, %2, p;"
    "}"
    : "=r"(max) : "r"(a), "r"(b));
```

读法：

- `{ ... }` 形成一个局部作用域，里面的 `.reg .pred p` 只在这个 asm 内可见；
- `setp.gt.s32 p, %1, %2;` 计算 `a > b`；
- `selp.b32 %0, %1, %2, p;` 若 `p` 为真取 `%1`，否则取 `%2`；
- `%0` 是输出 `max`，`%1`/`%2` 是输入 `a`/`b`。

**为什么必须用 `{}`？** 这不只是"好习惯"。表 2 的 1.2.1 节指出一个真实问题：如果一个 device 函数被**内联多次**，而 asm 内部直接声明了临时寄存器（如 `reg.u32 t1;`），每次内联都会生成一份同名定义，**编译器会报 duplicate definitions 错误**。用 `{ }` 包起来，每次调用都有独立作用域，问题就消失了。标签（label）同理。

```cuda
// 会出问题的写法：函数被内联多次时临时寄存器重复定义
__device__ int cube(int x) {
    int y;
    asm("  reg.u32 t1;\n\t"
        "  mul.lo.u32 t1, %1, %1;\n\t"
        "  mul.lo.u32 %0, t1, %1;\n\t"
        : "=r"(y) : "r"(x));
    return y;
}

// 正确写法：用大括号隔离作用域
__device__ int cube(int x) {
    int y;
    asm("{\n\t"
        "  reg.u32 t1;\n\t"
        "  mul.lo.u32 t1, %1, %1;\n\t"
        "  mul.lo.u32 %0, t1, %1;\n\t"
        "}"
        : "=r"(y) : "r"(x));
    return y;
}
```

这个写法比在 C++ 里写 `a > b ? a : b` 更"底层"，但**不一定更快**；编译器通常已经会生成类似指令。它更适合用来练习"asm 内部临时寄存器/谓词"的写法。

### 3.3 向量类型与多输出

PTX 支持向量加载/存储，例如 `ld.global.v4.f32` 一次读 4 个 float。内联 asm 里可以用多个输出操作数接收：

```cuda
// 代码 6-3｜向量加载（片段；要求 ptr 16 字节对齐）
float4 v;
asm("ld.global.v4.f32 {%0, %1, %2, %3}, [%4];"
    : "=f"(v.x), "=f"(v.y), "=f"(v.z), "=f"(v.w)
    : "l"(ptr));
```

要点：

- 四个 `=f` 输出对应四个 32 位浮点寄存器；
- `%4` 是 `"l"` 约束的 64 位地址；
- `ld.global` 按 global 状态空间解释地址；如果 `ptr` 是泛型指针，可能需要先 `cvta`；
- `.v4.f32` 通常要求 16 字节对齐；不对齐可能报错或性能下降。

**为什么不能直接写 `"=f"(v)`？** 因为 asm 的操作数**必须是标量**。直接传 `float4` 会触发编译器报错（见第 3 章 3.7）：

```text
error: an asm operand must have scalar type
```

所以必须把 `float4` 拆成 `v.x`/`v.y`/`v.z`/`v.w` 四个标量操作数。PTX 侧的 `{%0, %1, %2, %3}` 是一个向量寄存器组，和 C++ 侧的四个标量一一对应。

**向量操作不是"自动更快"。** 它减少指令条数，但也可能增加寄存器压力；是否收益要实测。

### 3.4 特殊寄存器与计时

读特殊寄存器通常用 `mov`，并且往往需要 `volatile`：

```cuda
// 代码 6-4｜读取时钟计数器（片段）
unsigned int t32;
asm volatile("mov.u32 %0, %%clock;" : "=r"(t32));

unsigned long long t64;
asm volatile("mov.u64 %0, %%clock64;" : "=l"(t64));
```

`%clock` 是 32 位，可能回绕；`%clock64` 是 64 位。表 1 的特殊寄存器章节里还有 `%clock_hi`（32 位高位），三者配合可以拼出完整的 64 位计数。**它们都是周期计数器**，具体频率、更新时机和可用性以表 1 为准。

**不要用它们做跨设备或跨版本的绝对时间比较。**

其他常用特殊寄存器：

- `%%laneid`：warp 内 lane 编号；
- `%%warpid`：warp 编号；
- `%%smid`：SM 编号；
- `%%lanemask_lt`：当前 lane 之前的 lane 掩码（常用于 warp 级算法）。

### 3.5 内存访问：用 `"l"(ptr)`，不要用 `"m"`

CUDA 内联 PTX 的官方约束字母是 `h`、`r`、`l`、`q`、`f`、`d`、`n`、`C`。**其中没有 `"m"`**；官方还明确说，使用未列出的约束字符串是未定义行为。

所以，内存访问不要照搬 GCC 内联汇编的 `"m"` 写法。推荐做法是：

- 用 `"l"(ptr)` 传入 64 位地址；
- 在模板里写显式的 `ld.global` / `st.global` / `ld.shared` 等；
- 如果 asm 有隐藏的内存读写，再加 `"memory"` clobber。

一个显式指针的存储例子：

```cuda
// 代码 6-5｜用 l 约束写 global 内存（片段）
asm volatile("st.global.u32 [%0], %1;"
             :: "l"(ptr), "r"(value) : "memory");
```

前提是 `ptr` 确实指向 global 空间；如果是泛型指针，先做 `cvta`（表 2 也提醒：传给 asm 的指针是泛型地址，状态空间要自己保证）。`"memory"` 告诉编译器这段 asm 写了内存，防止周围访问被重排。

### 3.6 副作用、屏障与编译器重排

三个概念要分开（第 3 章 3.5 已讲前两个，这里做完整对照）：

1. **`volatile`**：这段 asm 有副作用，别删、别随意移动。
2. **`"memory"` clobber**：这段 asm 可能读写内存，编译器不要把其他内存访问跨过它重排。
3. **硬件同步/内存序**：线程之间真正的可见性与顺序，需要 `bar.sync`、内存序指令等。

`asm volatile` 不是 `bar.sync`，`"memory"` 也不是硬件屏障。它们只约束编译器优化，不保证其他线程立刻看到你的写入。

### 3.7 类型映射表

![图6-1 C++ 类型 ↔ 约束字母 ↔ PTX 类型](images/fig-6-1-type-constraint-map.svg)

| C++ 类型 | 约束字母 | PTX 类型示例 | 备注 |
|---|---|---|---|
| `int` / `unsigned` | `"r"` | `.s32` / `.u32` / `.b32` | 按指令语义选 |
| `long long` / `unsigned long long` | `"l"` | `.s64` / `.u64` / `.b64` | 64 位 |
| `short` / `unsigned short` | `"h"` | `.s16` / `.u16` / `.b16` | 16 位 |
| `float` | `"f"` | `.f32` | 32 位浮点 |
| `double` | `"d"` | `.f64` | 64 位浮点 |
| 指针 | `"l"` | `.u64` / `.b64` | 64 位地址 |
| 立即数 | `"n"` | 由指令决定 | 编译期已知值 |

这张表是"常见匹配"，不是完整规则。约束的精确语义、是否允许某类型、是否可加修饰，以表 2 为准。内存访问没有 `"m"` 可用；用 `"l"(ptr)` 加显式 `ld`/`st`。

### 3.8 常见错误清单

1. 原地更新用 `"=r"`，应该用 `"+r"`。
2. 输出/输入编号顺序写错，导致 `%0` 指向错误变量。
3. 约束字母宽度不匹配（`add.u64` 配 `"r"`）——编译器会直接报错。
4. 模板里 `%` 没双写。
5. 该加 `volatile` 没加，asm 被删。
6. 该加 `"memory"` 没加，内存访问被重排。
7. 把 `"memory"` 当硬件屏障。
8. 泛型指针直接用于 `ld.global`/`st.global`，没做 `cvta`。
9. 向量访问地址未对齐。
10. asm 内部用了未声明的临时寄存器/谓词。
11. **asm 内的临时寄存器没有用 `{}` 隔离**，函数被内联多次时重复定义（见 3.2）。
12. **操作数传了聚合类型**（`float4`、`int4`、`struct`）——报 `an asm operand must have scalar type`。
13. 模板缺少分号或大括号不匹配。
14. 忽略 `ptxas` 的报错行号。

### 3.9 综合示例：用 lanemask 计算 lane id

```cuda
// 代码 6-6｜两条 asm 配合读取特殊寄存器（片段）
__device__ unsigned int lane_id_via_mask() {
    unsigned int mask;
    unsigned int count;
    // %lanemask_lt：当前 lane 之前的 lane 掩码
    asm volatile("mov.u32 %0, %%lanemask_lt;" : "=r"(mask));
    // popc：统计 1 的个数，正好等于 lane id
    asm("popc.b32 %0, %1;" : "=r"(count) : "r"(mask));
    return count;
}
```

这个例子展示了：

- 第一条 asm 读特殊寄存器，需要 `volatile`；
- 第二条 asm 是纯计算，不需要 `volatile`；
- 两条 asm 之间通过普通 C++ 变量 `mask` 传递数据；
- 结果在 0..31 范围内（对 32 lane 的 warp）。

它不是"更快的 laneid"，只是练习特殊寄存器和多条 asm 的组合。实际读 lane id 直接用 `%%laneid` 更简单。

### 3.10 提交前的最小检查表

- [ ] 每个 `asm` 都有明确目的，能用高层写法替代的已经替代。
- [ ] 输出/输入编号与约束匹配，原地更新用 `+`。
- [ ] 约束字母的宽度与 PTX 指令类型一致（对照 3.7 的表）。
- [ ] 内联模板里的字面 `%` 已写成 `%%`。
- [ ] 读特殊寄存器/有副作用的 asm 加了 `volatile`。
- [ ] 访问内存的 asm 加了 `"memory"`，并确认地址空间。
- [ ] 泛型指针已按需 `cvta`，向量访问已对齐。
- [ ] asm 内的临时寄存器/谓词/标签用 `{}` 隔离了作用域。
- [ ] 操作数都是标量（聚合类型必须拆分）。
- [ ] 有正确性测试和至少一个性能基线。
- [ ] 记录了 CUDA/PTX 版本、目标架构和回退路径。

## 4. 示例

### 代码 6-7 ✅ 可运行｜组合 lane id 与 clock

> 本机已验证：WSL2 Ubuntu 20.04 + NVIDIA GeForce RTX 4070 Ti，nvcc 13.5.37（CUDA 13.5），`-arch=sm_89 -O2`。完整记录见[示例验证记录](19-示例验证记录.md)。

```cuda
// 本机验证：WSL2 Ubuntu 20.04 + NVIDIA GeForce RTX 4070 Ti
// 工具链：nvcc 13.5.37（CUDA 13.5），-arch=sm_89 -O2
// lane[0] 固定为 0；clock[0] 每次可能不同。
#include <cstdio>
#include <cstdlib>
#include <cuda_runtime.h>

#define CUDA_CHECK(call)                                                      \
    do {                                                                      \
        cudaError_t err = (call);                                             \
        if (err != cudaSuccess) {                                             \
            std::fprintf(stderr, "CUDA error: %s\n",                          \
                         cudaGetErrorString(err));                            \
            std::exit(EXIT_FAILURE);                                          \
        }                                                                     \
    } while (0)

__global__ void probe_kernel(unsigned int* lanes, unsigned int* clocks) {
    unsigned int lane;
    unsigned int clock;
    asm volatile("mov.u32 %0, %%laneid;" : "=r"(lane));
    asm volatile("mov.u32 %0, %%clock;" : "=r"(clock));
    lanes[threadIdx.x] = lane;
    clocks[threadIdx.x] = clock;
}

int main() {
    constexpr int kThreads = 32;
    unsigned int* d_lanes = nullptr;
    unsigned int* d_clocks = nullptr;
    CUDA_CHECK(cudaMalloc(reinterpret_cast<void**>(&d_lanes),
                          kThreads * sizeof(unsigned int)));
    CUDA_CHECK(cudaMalloc(reinterpret_cast<void**>(&d_clocks),
                          kThreads * sizeof(unsigned int)));

    probe_kernel<<<1, kThreads>>>(d_lanes, d_clocks);
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaDeviceSynchronize());

    unsigned int h_lanes[kThreads] = {};
    unsigned int h_clocks[kThreads] = {};
    CUDA_CHECK(cudaMemcpy(h_lanes, d_lanes, sizeof(h_lanes),
                          cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(h_clocks, d_clocks, sizeof(h_clocks),
                          cudaMemcpyDeviceToHost));

    std::printf("lane[0]=%u, clock[0]=%u\n", h_lanes[0], h_clocks[0]);

    CUDA_CHECK(cudaFree(d_lanes));
    CUDA_CHECK(cudaFree(d_clocks));
    return 0;
}
```

**本机验证命令**：

```bash
nvcc -arch=sm_89 -O2 probe.cu -o probe
./probe
```

**本机运行输出（一次实际运行）**：

```text
lane[0]=0, clock[0]=3946552747
```

`lane[0]` 恒为 0；`clock[0]` 的实际值每次运行都可能不同（另一次运行为 `3154741768`）。编译运行后请以你自己的输出为准；不要用 `%clock` 做绝对时间比较。

## 5. 常见误区与调试建议

- **误区：`+` 和 `=` 只是写法不同。** 对原地更新，`=` 可能丢失旧值。
- **误区：asm 里的临时寄存器会自动声明。** 需要在模板里用 `.reg` 声明，并且**用 `{}` 隔离作用域**，否则函数被内联多次时会重复定义。
- **误区：`"memory"` 能替代 `bar.sync`。** 前者只约束编译器，后者才是 CTA 内同步。
- **误区：向量加载一定更快。** 可能增加寄存器压力、对齐限制，收益要实测。
- **误区：`%clock` 是纳秒。** 单位和频率以实现为准；不要做绝对时间假设。
- **误区：可以直接把 `float4` 传给 asm。** 操作数必须是标量，必须拆成四个标量。

调试建议：

1. 先检查操作数编号：输出在前、输入在后，按列表顺序编号。
2. 再检查约束：读写用 `+`，只写用 `=`，宽度匹配。
3. 再检查模板：分号、大括号、`%%` 转义。
4. 再检查副作用：是否需要 `volatile`、`"memory"`。
5. 最后检查地址空间与对齐。

## 6. 动手练习

1. **约束题**：把 `x = x + y` 写成内联 PTX，分别用 `"=r"` 和 `"+r"` 试一遍，解释前者为什么危险。
2. **谓词题**：用 `setp` + `selp` 写一个"取最小值"的 asm 片段。
3. **向量题**：写一个 `ld.global.v4.f32` 的 asm 片段，说明对齐要求和地址来源；再解释为什么不能写 `"=f"(v)`。
4. **副作用题**：解释 `volatile`、`"memory"`、`bar.sync` 三者的区别，各举一个使用场景。
5. **综合题**：把代码 6-6 改成直接读 `%%laneid`，比较两种写法的可读性和必要性。
6. **可执行题**：把代码 6-2 的 `cube` 函数（3.2 节的"会出问题的写法"）放进一个 `.cu` 文件，在两个不同的地方调用它，看编译器是否报 duplicate definitions；然后改成带 `{}` 的版本，确认错误消失。

> 答案提示见[附录 F](16-附录F-练习答案提示.md)。

## 7. 本章小结

- `+` 修饰符用于读写同一操作数；`=` 只写。
- 谓词可在 asm 内部声明，配合 `setp`/`selp` 做条件选择；**临时寄存器必须用 `{}` 隔离作用域**，否则函数内联多次会重复定义。
- 向量加载用多个输出操作数；**操作数必须是标量**，聚合类型要拆开；对齐和地址空间要确认。
- 特殊寄存器常用 `mov` 读取；`%clock`/`%clock_hi`/`%clock64` 是周期计数器，频率/更新时机以表 1 为准。
- 内存访问用 `"l"(ptr)` 加显式 `ld`/`st`；官方约束列表没有 `"m"`。
- `volatile`、`"memory"`、`bar.sync` 解决不同层次的问题，不能互相替代。

## 8. 延伸阅读

- 表 2 · Inline PTX Assembly in CUDA（浮动 HTML）：https://docs.nvidia.com/cuda/inline-ptx-assembly/index.html
- 表 2 · Inline PTX Assembly in CUDA（固定 PDF）：https://docs.nvidia.com/cuda/pdf/Inline_PTX_Assembly.pdf
- 表 1 · PTX ISA 9.5（浮动 HTML）：https://docs.nvidia.com/cuda/parallel-thread-execution/index.html
- 表 9 · Handwritten PTX（固定日期博客，英文）：https://developer.nvidia.com/blog/advanced-nvidia-cuda-kernel-optimization-techniques-handwritten-ptx/
- 表 9 · 同上（NVIDIA 官方中文博客）：https://developer.nvidia.cn/blog/advanced-nvidia-cuda-kernel-optimization-techniques-handwritten-ptx/

> 约束列表、`{}` 作用域隔离、指针为泛型地址等要点均对照表 2 第 1.1–1.3 节。
