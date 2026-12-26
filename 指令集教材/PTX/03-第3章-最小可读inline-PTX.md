# 第 3 章 最小可读 inline PTX

## 本章材料映射

| 清单编号 | 材料 | 具体位置 | 用法 |
|---|---|---|---|
| 表 2 | Inline PTX Assembly in CUDA | 全文（语法、约束、volatile、clobber、陷阱、编译器检查） | 通读 |
| 表 1 | PTX ISA 9.5 | 第 5 章（语法）、第 13 章（版本提示） | 查阅 |
| 表 8 | Understanding PTX | 概念与流程部分 | 对照阅读 |

**本章不展开、留待查阅**：谓词/向量/特殊寄存器的进阶用法（第 6 章）、内存操作数与地址空间（第 5、6 章）、ABI（第 7 章）。

## 1. 本章学习目标

读完本章，你应能：

1. 写出一个带输出、输入和 clobber 的 `asm()` 语句。
2. 区分**约束修饰符**（`=`、`+`）与**约束字母**（`h`/`r`/`l`/`q`/`f`/`d`/`n`/`C`），并说明各自的用途。
3. 说明 `volatile` 和 `"memory"` clobber 各自解决什么问题，以及它们**都不是硬件屏障**。
4. 解释内联 PTX 中为什么要写 `%%laneid` 而不是 `%laneid`。
5. 编译并运行一个读取 lane id 的最小示例。
6. 识别本章可判定的 6 个常见陷阱，并说出编译器会报什么错。

## 2. 前置知识

- 第 2 章：读指令四问、类型后缀、五个核心状态空间、特殊寄存器。
- 会写最简单的 CUDA kernel 和 host 代码。
- 知道 `%` 在 C++ 字符串里不是特殊字符，但在内联汇编模板里是操作数占位符。

## 3. 核心概念

### 3.1 为什么从 `asm()` 开始

独立写一个 `.ptx` 文件再编译、链接、加载，步骤多、反馈慢。对初学者来说，**内联 PTX**（inline PTX assembly）是更短的路径：把一小段 PTX 嵌进 C++，编译器负责寄存器分配、函数调用和周边代码。

内联 PTX 的定位是"局部补丁"，不是"用 PTX 重写整个 kernel"。适合的场景：

- 想用一条 C++ 没有直接暴露的指令；
- 想读一个特殊寄存器；
- 想做一个很小的、可验证的底层操作。

不适合的场景：

- 大段逻辑重写；
- 没有测量收益的"优化"；
- 需要跨架构长期维护、却没有测试和回退方案。

### 3.2 `asm()` 的语法骨架

![图3-1 asm() 语句的五个部件](images/fig-3-1-inline-asm.svg)

基本形式：

```cuda
asm [volatile] ( "模板" : 输出操作数 : 输入操作数 : clobber 列表 );
```

四个部分：

1. **模板**：一段 PTX 文本，里面用 `%0`、`%1`… 代表操作数。
2. **输出操作数**：C++ 变量接收结果，通常带 `=` 或 `+` 修饰符。
3. **输入操作数**：C++ 变量提供输入，通常带 `r`、`l`、`f` 等约束字母。
4. **clobber 列表**：告诉编译器这段 asm 会破坏什么，最常见的是 `"memory"`。

`volatile` 是可选的。没有输出、但有副作用的 asm，通常要加 `volatile`，否则编译器可能把它删掉。

一个最小的加法：

```cuda
// 代码 3-1｜32 位整数加法（片段；a、b 为已定义的 int 变量）
int c;
asm("add.s32 %0, %1, %2;" : "=r"(c) : "r"(a), "r"(b));
```

读法：

- `%0` 对应输出 `c`，`"=r"` 表示"只写的 32 位整数寄存器"；
- `%1` 对应输入 `a`，`%2` 对应输入 `b`，约束 `"r"` 表示"只读的 32 位整数寄存器"；
- `add.s32` 是 PTX 指令，表示 32 位有符号加法。

**操作数编号规则**：先输出，后输入，按列表书写顺序编号。`%0` 是第一个输出，之后依次是输入。**不要按"模板里出现的顺序"猜编号**——模板里可以任意顺序引用，例如 `asm("add.s32 %0, %2, %1;" : "=r"(i) : "r"(k), "r"(j))` 是合法的，`%2` 指向 `j`。

冒号的省略规则：

- 没有输入操作数时，可以省略最后一个冒号：`asm("mov.s32 %0, 2;" : "=r"(i));`
- 没有输出操作数时，两个冒号相邻：`asm("mov.s32 r1, %0;" :: "r"(i));`
- 有 clobber 但没有输出/输入时，冒号仍要保留。

### 3.3 约束：修饰符与字母是两回事

这是本章最容易被讲混的地方。**官方把 `=`/`+` 称为 modifier，把 `h`/`r`/`l`/`f`/`d` 称为 constraint letter**，两者作用不同：

| 类别 | 写法 | 含义 |
|---|---|---|
| **修饰符** | `=` | 只写：编译器不保证写入前保留旧值 |
| **修饰符** | `+` | 读写：既是输入也是输出 |
| **约束字母** | `h` | 16 位整数寄存器（`.u16`），配 `short` |
| **约束字母** | `r` | 32 位整数寄存器（`.u32`），配 `int` / `unsigned` |
| **约束字母** | `l` | 64 位整数寄存器（`.u64`），配 `long long` / 指针 |
| **约束字母** | `f` | 32 位浮点寄存器（`.f32`），配 `float` |
| **约束字母** | `d` | 64 位浮点寄存器（`.f64`），配 `double` |
| **约束字母** | `n` | 编译期已知的立即数，配常量表达式 |
| **约束字母** | `q` | 128 位寄存器，需平台支持 `__int128` |
| **约束字母** | `C` | 编译期已知的 `const char` 数组，用于按编译期计算定制指令模式 |

**没有 `"m"`。** CUDA 内联 PTX 的官方约束列表里没有 `"m"`，而官方明确说：**使用未列出的约束字符串是未定义行为**。不要照搬 GCC 内联汇编的 `"m"` 写法。内存访问请用 `"l"(ptr)` 加显式 `ld`/`st`，需要时再加 `"memory"` clobber（见 3.5）。

**类型匹配原则**：约束字母的宽度必须和 PTX 指令的类型匹配。

| PTX 指令 | 约束字母 | 典型 C++ 类型 |
|---|---|---|
| `add.s32` / `add.u32` / `add.b32` | `"r"` | `int`、`unsigned` |
| `add.s64` / `add.u64` / `add.b64` | `"l"` | `long long`、指针 |
| `add.f32` | `"f"` | `float` |
| `add.f64` | `"d"` | `double` |
| `add.s16` / `add.u16` | `"h"` | `short` |

宽度不匹配时，**编译器前端会直接报错**（见 3.7），不会静默生成错误代码。

### 3.4 操作数编号与 `%` 转义

内联 PTX 的模板里，`%0`、`%1`… 是编译器替换的操作数占位符。PTX 自己的寄存器/特殊寄存器也以 `%` 开头，例如 `%laneid`。两者冲突怎么办？

规则：**在 `asm()` 模板里，字面 `%` 要写成 `%%`**。例如：

```cuda
// 代码 3-2｜读取 lane id 的核心语句（片段）
unsigned int lane;
asm volatile("mov.u32 %0, %%laneid;" : "=r"(lane));
```

这里 `%0` 是操作数占位符，`%%laneid` 才是 PTX 的特殊寄存器 `%laneid`。如果写成 `%laneid`，编译器会把它当成操作数编号，报错或产生奇怪结果。

独立 `.ptx` 文件不需要双写：那里没有内联汇编的操作数占位符，直接写 `%laneid`。

### 3.5 `volatile` 与 `"memory"` clobber

**`volatile` 解决"别删、别乱动"**：告诉编译器这段 asm 有副作用，不要因为输出没被使用就删除，也不要随意把它移到别的内存操作之前/之后。典型场景：读特殊寄存器、写内存、执行同步指令。

**`"memory"` clobber 解决"编译器不知道你动了内存"**：编译器看不到 asm 模板内部，如果你在里面读写内存，必须用 `"memory"` 告诉它。否则编译器可能把周围的 C++ 内存访问重排到 asm 前后，导致错误。

两者不是一回事：

- `volatile` 主要约束"这段 asm 本身能不能被删除/移动"；
- `"memory"` 主要约束"编译器能不能把其他内存访问跨过这段 asm 重排"。

**`"memory"` 也不是硬件屏障。** 它只影响编译器优化；真正的线程间同步要靠 PTX 的 `bar.sync`、内存序指令等。过度使用 `"memory"` 会限制优化，所以只在确实访问内存、或确实需要阻止 asm 周围的内存优化时加。

### 3.6 编译、运行与观察

一个最小的编译命令：

```bash
nvcc -arch=sm_<NN> lane_id.cu -o lane_id   # <NN> 换成你的实际架构
./lane_id
```

想看生成的 PTX，可以用 `nvcc -ptx`。观察时重点看：

- `asm` 模板有没有出现在 PTX 里；
- 操作数有没有被分配到合理宽度的寄存器；
- 有没有因为缺少 `volatile` 而被删除。

### 3.7 编译器会检查什么：三条真实报错

很多新手不知道编译器前端会对 `asm()` 做哪些检查。表 2 的 1.3 节列得很清楚，这里直接给出真实报错文本，遇到时可以对号入座。

**检查一：一个操作数只能有一个约束字母。**

```cuda
asm("add.s32 %0, %1, %2;" : "=r"(i) : "rf"(j), "r"(k));
```

```text
error: an asm operand may specify only one constraint letter in a __device__/__global__ function
```

**检查二：操作数只能是标量，聚合类型不允许。**

```cuda
int4 i4;
asm("add.s32 %0, %1, %2;" : "=r"(i4) : "r"(j), "r"(k));
```

```text
error: an asm operand must have scalar type
```

这条很实用：它解释了为什么第 6 章的向量加载要把 `float4` 拆成 `v.x`/`v.y`/`v.z`/`v.w` 四个操作数，而不能直接传 `v`。

**检查三：约束隐含的类型和大小必须与操作数匹配。**

```cuda
char ci;
asm("add.s32 %0,%1,%2;" : "=r"(ci) : "r"(j), "r"(k));
```

```text
error: asm operand type size(1) does not match type/size implied by constraint 'r'
```

```cuda
float fi;
asm("add.s32 %0,%1,%2;" : "=r"(fi) : "r"(j), "r"(k));
```

```text
error: asm operand type size(4) does not match type/size implied by constraint 'r'
```

`char` 的解决方式是先转成 `int` 再参与 asm，用完再转回去：

```cuda
int temp = ci;
asm("add.s32 %0,%1,%2;" : "=r"(temp) : "r"((int)cj), "r"((int)ck));
ci = temp;
```

**还有一条编译器不会检查、但必须知道的**：编译器前端**不解析 asm 模板字符串**，它不知道里面是不是合法 PTX。所以模板里的语法错误**要到 `ptxas` 阶段才暴露**——C++ 编译通过不代表你的 PTX 是对的。

## 4. 示例

### 代码 3-3 ✅ 可运行｜读取 lane id

> 本机已验证：WSL2 Ubuntu 20.04 + NVIDIA GeForce RTX 4070 Ti，nvcc 13.5.37（CUDA 13.5），`-arch=sm_89 -O2`。完整记录见[示例验证记录](19-示例验证记录.md)。

```cuda
// 本机验证：WSL2 Ubuntu 20.04 + NVIDIA GeForce RTX 4070 Ti
// 工具链：nvcc 13.5.37（CUDA 13.5），-arch=sm_89 -O2
// 运行输出见代码块下方；不同环境只可能有调度差异，lane id 应为 0..31。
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

__global__ void lane_id_kernel(int* out) {
    unsigned int lane;
    // %0：输出操作数；%%laneid：内联 PTX 中字面 % 需双写
    asm volatile("mov.u32 %0, %%laneid;" : "=r"(lane));
    out[threadIdx.x] = static_cast<int>(lane);
}

int main() {
    constexpr int kThreads = 32;   // 本机 32 lane：一个 block = 一个 warp
    int* d_out = nullptr;
    CUDA_CHECK(cudaMalloc(reinterpret_cast<void**>(&d_out),
                          kThreads * sizeof(int)));

    lane_id_kernel<<<1, kThreads>>>(d_out);
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaDeviceSynchronize());

    int h_out[kThreads] = {};
    CUDA_CHECK(cudaMemcpy(h_out, d_out, sizeof(h_out),
                          cudaMemcpyDeviceToHost));

    for (int i = 0; i < kThreads; ++i) {
        std::printf("%d ", h_out[i]);
    }
    std::printf("\n");

    CUDA_CHECK(cudaFree(d_out));
    return 0;
}
```

**本机验证命令**：

```bash
nvcc -arch=sm_89 -O2 lane_id.cu -o lane_id
./lane_id
```

**本机运行输出**：

```text
0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31
```

逐行要点：

- `asm volatile(...)`：读特殊寄存器有副作用，且结果必须保留，所以加 `volatile`。
- `%0`：对应 `lane`；`"=r"` 表示只写 32 位整数寄存器。
- `%%laneid`：PTX 特殊寄存器 `%laneid` 的转义写法。
- `out[threadIdx.x]`：每个线程把 lane id 写到对应位置。
- `CUDA_CHECK`：失败时打印错误并退出，避免"看起来跑了，其实没跑"。

### 代码 3-4 ✅ 可运行｜缺 `volatile` 会发生什么

> **未在本机验证**：本示例用于演示编译器的删除行为，逻辑与代码 3-3 相同但去掉了 `volatile`。请在你的环境跑一遍，用 `nvcc -ptx` 对比两段输出。

这个对照实验是本章最核心概念的实证：把 `asm volatile` 改成 `asm`，并且**让输出不被使用**，看编译器会不会把它删掉。

```cuda
// 未在本机验证：请在你的环境编译并用 nvcc -ptx 观察
// 编译：nvcc -ptx -arch=sm_<NN> volatile_test.cu -o volatile_test.ptx
#include <cstdio>
#include <cuda_runtime.h>

// 版本 A：有 volatile
__global__ void with_volatile(int* out) {
    unsigned int lane;
    asm volatile("mov.u32 %0, %%laneid;" : "=r"(lane));
    out[threadIdx.x] = static_cast<int>(lane);
}

// 版本 B：无 volatile，且结果不被使用
__global__ void without_volatile(int* out) {
    unsigned int lane;
    asm("mov.u32 %0, %%laneid;" : "=r"(lane));   // lane 之后没人用
    out[threadIdx.x] = 0;                        // 故意写 0
}

int main() {
    // 这个 main 只保证两个 kernel 都被编译进 PTX，不关心运行结果
    return 0;
}
```

**观察方法**：编译后打开生成的 `.ptx`，分别搜索 `with_volatile` 和 `without_volatile` 两个入口。

**预期观察**（请以你自己的输出为准，不要照抄）：

- `with_volatile` 里应该能看到读取 lane id 的 `mov.u32 ..., %laneid;` 指令；
- `without_volatile` 里这条指令**可能消失**，因为它的输出没有被使用、也没有声明副作用。

**如果 `without_volatile` 里的指令没有消失**，说明你的编译选项（优化等级）还没激进到删除它。可以试 `-O3`，或者在 C++ 里让 `lane` 彻底不被引用。**关键不是"一定会被删"，而是"有可能被删"——所以有副作用的 asm 必须写 `volatile`。**

### 代码 3-5｜64 位加法（片段）

```cuda
// a、b 为已定义的 unsigned long long 变量
unsigned long long c;
asm("add.u64 %0, %1, %2;" : "=l"(c) : "l"(a), "l"(b));
```

`add.u64` 配 `"l"`（64 位整数寄存器）。不要用 `"r"`，否则宽度不匹配。

### 代码 3-6｜浮点加法（片段）

```cuda
// a、b 为已定义的 float 变量
float c;
asm("add.f32 %0, %1, %2;" : "=f"(c) : "f"(a), "f"(b));
```

`add.f32` 配 `"f"`。浮点指令常带舍入/饱和等修饰符，具体语义查表 1 对应指令页。

## 5. 常见误区与调试建议

### 5.1 本章可判定的 6 个陷阱

这 6 条只用到本章和第 2 章的概念，现在就能判断。

1. **缺少 `volatile`**：asm 没有输出，或有副作用但结果未使用，被编译器删除。**自查**：用 `nvcc -ptx` 看 asm 还在不在（见代码 3-4）。
2. **约束字母宽度不匹配**：`add.u64` 用 `"r"`，或 `add.f32` 用 `"r"`。**自查**：编译器直接报 `asm operand type size(...) does not match type/size implied by constraint`。
3. **`%` 没转义**：模板里写 `%laneid`，编译器当成操作数编号。**自查**：编译报操作数编号错误，或结果奇怪。
4. **一个操作数写了两个约束字母**：如 `"rf"`。**自查**：报 `an asm operand may specify only one constraint letter`。
5. **操作数用了聚合类型**：如直接传 `int4`、`float4`、`struct`。**自查**：报 `an asm operand must have scalar type`。
6. **`=` 与 `+` 用错**：既要读又要写的变量用 `"=r"`，旧值可能丢失。**自查**：原地更新（模板里出现 `%0` 既作源又作目的）就必须用 `"+"`。

### 5.2 进阶陷阱（学完第 5、6 章再回来读）

这 4 条依赖后面章节的概念，现在只需要知道"存在"。

7. **缺少 `"memory"`**：asm 访问内存，但编译器把周围访问重排（第 6 章 3.6）。
8. **把 asm 当屏障**：`asm` 本身不是 `bar.sync`，也不自动保证线程间可见性（第 5 章 3.5）。
9. **指针地址空间不匹配**：把泛型指针直接给 `ld.global`/`st.global`，可能要先 `cvta`（第 5 章 3.4）。
10. **用 `"m"` 约束**：CUDA 官方约束列表没有 `"m"`，用它属于未定义行为（第 6 章 3.5）。

### 5.3 调试建议

- 先写最小可运行版本，确认 asm 真的执行了（例如把结果打印出来）。
- 把 `asm` 模板单独抽出来看：操作数编号是否连续、约束是否匹配、`%` 是否转义。
- 用 `nvcc -ptx` 看生成的 PTX；如果 asm 消失了，先查 `volatile`。
- C++ 编译通过不等于 PTX 正确——模板里的语法错误要到 `ptxas` 才暴露，看 `ptxas` 的第一条错误和行号。
- 不确定约束时回表 2，不要猜。

### 5.4 什么时候不该用内联 PTX

- 纯算术/逻辑能用 C++ 或 intrinsics 表达时，优先用高层写法。
- 编译器已经生成理想代码、你只是"想确认"时，先看 PTX，不要先改写。
- 没有正确性测试和性能基线时，不要把手写 asm 放进生产路径。
- 需要跨架构长期维护、又没有 fallback 时，不要用。

内联 PTX 是工具，不是目标；能用更简单的方式解决问题，就用更简单的方式。

## 6. 动手练习

1. **改错题**：下面的代码有什么问题？编译器会报什么错？
   ```cuda
   unsigned int lane;
   asm("mov.u32 %0, %laneid;" : "=r"(lane));
   ```
2. **约束题**：把 `add.s32`、`add.u64`、`add.f32` 分别配上正确的约束字母，并说明原因；再说明 `=` 和 `+` 与这些字母的区别。
3. **报错题**：下面这段为什么编译不过？给出编译器报错文本，并写出改法。
   ```cuda
   float fi;
   asm("add.s32 %0,%1,%2;" : "=r"(fi) : "r"(j), "r"(k));
   ```
4. **实验题**：把代码 3-3 的 block 大小改成 64，预测 `%laneid` 的输出会是什么样，并解释"lane"和"threadIdx"的区别。
5. **可执行题**：跑通代码 3-4，用 `nvcc -ptx` 分别查看 `with_volatile` 和 `without_volatile` 两个入口，记录你观察到的差异（指令是否被删除）。如果没被删除，试着加 `-O3` 再看一次。

> 答案提示见[附录 F](16-附录F-练习答案提示.md)。

## 7. 本章小结

- `asm()` 由模板、输出、输入、clobber 和可选的 `volatile` 组成；操作数按"先输出后输入"的列表顺序编号。
- **约束修饰符**（`=` 只写 / `+` 读写）与**约束字母**（`h`/`r`/`l`/`q`/`f`/`d`/`n`/`C`）是两回事；官方列表**没有 `"m"`**。
- 内联 PTX 中字面 `%` 写成 `%%`；独立 `.ptx` 文件不需要。
- `volatile` 防删除/乱动；`"memory"` 防编译器跨 asm 重排内存访问；两者都不是硬件屏障。
- 编译器会检查三件事：一个操作数只能一个约束字母、操作数必须是标量、约束隐含的类型尺寸必须匹配。
- 编译器前端不解析 asm 模板，PTX 语法错误要到 `ptxas` 才暴露。

## 8. 延伸阅读

- 表 2 · Inline PTX Assembly in CUDA（浮动 HTML）：https://docs.nvidia.com/cuda/inline-ptx-assembly/index.html
- 表 2 · Inline PTX Assembly in CUDA（固定 PDF）：https://docs.nvidia.com/cuda/pdf/Inline_PTX_Assembly.pdf
- 表 1 · PTX ISA 9.5（浮动 HTML）：https://docs.nvidia.com/cuda/parallel-thread-execution/index.html
- 表 8 · Understanding PTX（固定日期博客，英文）：https://developer.nvidia.com/blog/understanding-ptx-the-assembly-language-of-cuda-gpu-computing/

> 本章的约束列表、编译器检查与陷阱均对照表 2 第 1.1–1.3 节。约束的完整集合与精确语义以表 2 为准。
