# 第 3 章 汇编、ABI 与裸机程序

## 3.1 学习目标

读完本章，你应该能：

1. 说出 RV32I 的 32 个通用寄存器及常用 ABI 名称。
2. 区分 caller-saved 与 callee-saved，写出符合调用约定的函数序言/尾声。
3. 读懂常见的 RISC-V 伪指令，并知道它们展开成什么真实指令。
4. 写一个最小的裸机程序：启动代码、栈、`main`。
5. 解释 BASIC_RV32s 的 ROM/RAM 地址映射，并**知道它为什么不适用于 37F 单周期核**（§3.6 为选读）。

**必做题**：§3.9 概念题 1、3；编写题 1；纸面题 1、2、3。

## 3.2 先修知识

- 第 1–2 章的 RV32I 指令与编码。
- 知道函数调用、栈、返回地址是什么。
- 知道 ELF、section、符号的基本概念（不要求会用链接器）。

## 3.3 寄存器与 ABI

RV32I 有 32 个通用寄存器 x0–x31。ABI 给它们起了名字，并规定谁负责保存。

| 寄存器 | ABI 名 | 用途 | 保存责任 |
|---|---|---|---|
| x0 | zero | 恒为 0 | 硬连线 |
| x1 | ra | 返回地址 | caller-saved |
| x2 | sp | 栈指针 | callee-saved |
| x3 | gp | 全局指针 | 保留 |
| x4 | tp | 线程指针 | 保留 |
| x5–x7 | t0–t2 | 临时寄存器 | caller-saved |
| x8 | s0/fp | 保存寄存器/帧指针 | callee-saved |
| x9 | s1 | 保存寄存器 | callee-saved |
| x10–x11 | a0–a1 | 参数/返回值 | caller-saved |
| x12–x17 | a2–a7 | 参数 | caller-saved |
| x18–x27 | s2–s11 | 保存寄存器 | callee-saved |
| x28–x31 | t3–t6 | 临时寄存器 | caller-saved |

规则：

- **caller-saved**：调用者若在调用后还需要这些值，必须自己保存；被调用者可以随意改写。
- **callee-saved**：被调用者若使用，必须在序言保存、尾声恢复；调用者可以假设它们跨调用不变。
- **sp** 必须始终指向合法的栈顶；过程调用时 16 字节对齐。
- **gp/tp** 通常由运行时/启动代码初始化；裸机程序若不用小数据模型，可以不动 gp。

## 3.4 伪指令

汇编器提供伪指令，让代码更好写。它们不是新指令，最终会展开成一条或几条真实指令。

| 伪指令 | 展开/含义 |
|---|---|
| `nop` | `addi x0, x0, 0` |
| `mv rd, rs` | `addi rd, rs, 0` |
| `li rd, imm` | `addi` 或 `lui`+`addi` |
| `la rd, symbol` | `auipc`+`addi`（PC 相对；可能被链接器放松） |
| `j label` | `jal x0, label` |
| `ret` | `jalr x0, 0(x1)` |
| `call symbol` | `auipc x1, ...` + `jalr x1, ...` |
| `tail symbol` | `auipc x6, ...` + `jalr x0, ...` |
| `beqz rs, label` | `beq rs, x0, label` |
| `bnez rs, label` | `bne rs, x0, label` |
| `bgt rs1, rs2, label` | `blt rs2, rs1, label` |
| `ble rs1, rs2, label` | `bge rs2, rs1, label` |
| `not rd, rs` | `xori rd, rs, -1` |
| `neg rd, rs` | `sub rd, x0, rs` |

写教材示例时，我们会混用伪指令与真实指令；看到不认识的助记符，先查它展开成什么。

## 3.5 调用约定

一个符合 ABI 的函数调用：

1. 调用者把参数放进 `a0–a7`（超过 8 个走栈）。
2. 调用者执行 `call`，`ra` 得到返回地址。
3. 被调用者在序言中按需保存 `ra` 和用到的 `s` 寄存器，调整 `sp`。
4. 被调用者把返回值放进 `a0–a1`，恢复 `sp` 和保存的寄存器，执行 `ret`。
5. 调用者从 `a0–a1` 取返回值。

**栈对齐**：在过程调用边界，`sp` 必须是 16 字节对齐。常见做法是序言 `addi sp, sp, -16`，尾声 `addi sp, sp, 16`；如果局部变量更多，用 16 的倍数。

### 叶子函数示例

```asm
# int add2(int a, int b)
# a0 = a, a1 = b, 返回 a0 = a + b
add2:
    add a0, a0, a1
    ret
```

叶子函数不调用别人，不需要保存 `ra`，也不需要栈帧。

### 非叶子函数示例

```asm
# int caller(int x)
# a0 = x
caller:
    addi sp, sp, -16      # 保持 16 字节对齐
    sw   ra, 12(sp)       # 保存返回地址
    sw   s0, 8(sp)        # 保存 callee-saved
    mv   s0, a0           # s0 = x
    li   a1, 1
    call add2             # a0 = add2(x, 1)
    add  a0, a0, s0       # 返回值加上 x
    lw   s0, 8(sp)
    lw   ra, 12(sp)
    addi sp, sp, 16
    ret
```

要点：

- 先减 `sp`，再存；先取，再加 `sp`。
- `ra` 和用到的 `s` 寄存器都要保存/恢复。
- `t`/`a` 寄存器不需要保存；调用后它们的值可能已变。

## 3.6 裸机程序的结构

一个最小裸机程序通常包含：

1. **启动代码**：设置 `sp`，清零 `.bss`，调用 `main`，结束后停在循环或写 `tohost`。
2. **链接脚本**：规定 `.text/.rodata/.data/.bss/.stack` 的地址。
3. **主程序**：不依赖操作系统，直接操作内存映射寄存器或返回结果。

### 启动代码示例

```asm
.section .text.init
.globl _start

_start:
    la   sp, _stack_top      # 设置栈顶
    call main                # 调用 main
1:  j    1b                  # 裸机：停在原地
```

说明：

- `_stack_top` 由链接脚本定义。
- 如果运行在 Spike + pk 之类有代理内核的环境，退出可以用 `li a7, 93; ecall`；纯裸机没有系统调用，`ecall` 会进入异常处理，不能假设它“退出”。
- `main` 的返回值在 `a0`；裸机可以用它写 `tohost`，供测试平台判断 PASS/FAIL。

### 链接脚本示例

> ⚠️ **本节为选读，且不适用于第 5–8 章的 37F 实验。**
>
> 下面的地址空间来自 BASIC_RV32s 教程，对应的是 **SoC / FPGA 版本**。37F 单周期核的实际情况是：
>
> - **指令侧只有 39 字可达**（PC < 156 字节），见第 5 章 §5.8.1；
> - **数据侧只译码 `alu_result[11:2]`**（4 KiB），高 20 位被忽略，**地址会混叠**，见第 5 章 §5.8.2。
>
> 也就是说：把栈顶放在 `0x1000_8000` 在 37F 上会**混叠到 word 0，踩掉 `.data` 的第一个字**。
>
> **37F 实验请直接手写 `.mem` 文件**（见 Lab 0），不要用本节的链接脚本。

BASIC_RV32s 的教程规定：ROM 从 `0x0000_0000` 开始，RAM 从 `0x1000_0000` 开始。对应链接脚本可以写成：

```ld
OUTPUT_ARCH(riscv)
ENTRY(_start)

MEMORY
{
    ROM (rx)  : ORIGIN = 0x00000000, LENGTH = 64K
    RAM (rw)  : ORIGIN = 0x10000000, LENGTH = 32K
}

SECTIONS
{
    .text : {
        *(.text.init)
        *(.text*)
    } > ROM

    .rodata : { *(.rodata*) } > ROM

    .data : { *(.data*) } > RAM
    .bss  : { *(.bss*) *(COMMON) } > RAM

    .stack : {
        . = ALIGN(16);
        . += 4K;
        _stack_top = .;
    } > RAM
}
```

这是**示意脚本**，具体语法与段名要按工具链调整。关键点：

- `.text.init` 放在 ROM 最前面，保证复位后第一条就是 `_start`。
- `.stack` 放在 RAM 末尾，`_stack_top` 指向高地址；栈向低地址增长。
- `.data` 的初值需要启动代码从 ROM 复制到 RAM（如果 ROM 是只读的）；`.bss` 需要清零。上面的最小启动代码省略了这两步，正式程序要补。
- **再次提醒**：这段脚本描述的 32 KiB RAM 在 37F 上不存在。第 5 章会详细说明 37F 实际能区分的地址范围。

## 3.7 一个完整的汇编小程序

下面的程序计算 `sum = 1 + 2 + ... + n`，按 ABI 返回：

```asm
# int sum_to_n(int n)
# a0 = n, 返回 a0 = 1 + ... + n
sum_to_n:
    li   t0, 0          # sum = 0
    li   t1, 1          # i = 1
loop:
    bgt  t1, a0, done   # if i > n goto done
    add  t0, t0, t1
    addi t1, t1, 1
    j    loop
done:
    mv   a0, t0
    ret
```

这段代码只用 `t` 寄存器和 `a0`，是叶子函数，不需要栈帧。`bgt` 是伪指令，展开为 `blt a0, t1, done`。

## 3.8 常见错误

| 错误 | 后果 | 纠正 |
|---|---|---|
| 非叶子函数不保存 `ra` | `ret` 跳回错误地址 | 序言 `sw ra, ...`，尾声 `lw ra, ...` |
| `sp` 不是 16 字节对齐 | ABI 不满足；某些库/编译器假设被破坏 | 栈帧大小取 16 的倍数 |
| 调用后还使用 `t`/`a` 寄存器 | 值被被调用者改写 | 需要跨调用就放进 `s` 或栈 |
| 使用 `s` 寄存器不保存 | 违反 callee-saved | 序言保存、尾声恢复 |
| 链接地址与 RTL 内存不匹配 | 取指/访存落到错误地址 | 对照 BASIC 教程的 ROM/RAM 映射 |
| **把 §3.6 的链接脚本用在 37F 上** | **栈混叠到 word 0，踩掉 `.data`** | **37F 只译码 `alu_result[11:2]`，见 §5.8.2** |
| `.bss` 没清零 | 全局变量初值随机 | 启动代码清零 `.bss` |
| `.data` 初值没复制 | 全局变量初值错误 | 启动代码从 ROM 复制到 RAM |
| 在纯裸机里用 `ecall` 退出 | 进入异常，不是“程序结束” | 用 `tohost` 或死循环 |
| **用 `$readmemh` 加载 `.mem`** | **指令全 X** | **37F 用 `$readmemb`（二进制），见 Lab 0** |
| **在 37F 上写超过 39 条指令的程序** | **第 40 条起取回 0，译码锁存** | **见 §5.8.1** |
| **以为 RV32I 有乘法** | **编译/手写时找不到 `mul`** | **乘除属 M 扩展；乘 2 用 `add rd,rs,rs` 或 `slli rd,rs,1`** |

## 3.9 练习

> **必做题**：概念题 1、3；编写题 1；纸面题 1、2、3。参考答案见 `appendix/C-练习参考答案.md` 第 3 章。

### 概念题

1. `[基础]` 为什么 `ra` 是 caller-saved，但非叶子函数还要保存它？
2. `[基础]` 为什么 `sp` 要求 16 字节对齐？
3. `[基础]` `s0` 与 `t0` 在函数调用中的区别是什么？
4. `[进阶]` 为什么叶子函数不需要保存 `ra`？什么情况下这个结论会失效？
5. `[进阶]` §3.6 的链接脚本声明 RAM 有 32 KiB，但 37F 只能区分 4 KiB。为什么这不构成"文档错误"，而只是"适用对象不同"？

### 编写题

1. `[基础]` 写一个 `max3(a, b, c)`，返回值放在 `a0`；只用 `a`/`t` 寄存器，不用栈。
2. `[进阶]` 写一个非叶子函数 `twice_add2(x, y)`：先调用 `add2(x, y)`，再把结果乘 2；遵守 ABI。

   > **提示**：RV32I **没有**乘法指令（`mul` 属 M 扩展）。用 `add a0, a0, a0` 或 `slli a0, a0, 1`。
3. `[进阶]` 把 `sum_to_n` 改成递归版本，写出序言/尾声。
4. `[选做]` 写一个 `strlen`（C 字符串长度），只用 RV32I 指令，注意 `lbu` 与 `lb` 的区别。

### 阅读题

1. `[基础]` 打开 `../materials/src/basic_rv32s/guidelines/tutorials.md` 第 154–165 行，抄下 ROM/RAM 地址。
2. `[基础]` 在 `../materials/src/basic_rv32s/guidelines/verify_dhrystone.md` 中找到 C 程序编译/链接的步骤，记录它使用的 `-march/-mabi`。
3. `[进阶]` 在 [SPEC] 第 2 章找到 `jal/jalr` 的语义，确认 `ret` 的展开。
4. `[选做]` 打开 `../materials/historical/basic_rv32s_5260df/testbenches/test_code.mem`，用第 2 章 §2.11 的脚本译码前 16 行，观察它用了哪些寄存器。

### 纸面题

给定 `sp = 0x1000_8000`，执行 `addi sp, sp, -32` 后：

1. `[基础]` `sp` 是多少？
2. `[基础]` 若 `ra` 存在 `28(sp)`，它落在哪个绝对地址？
3. `[基础]` 这个栈帧是否满足 16 字节对齐？
4. `[进阶]` **在 37F 上**，`0x1000_8000` 与 `0x1000_801C` 分别会混叠到数据存储器的哪个 word？这两个地址在 37F 上是同一块存储吗？（提示：见 §5.8.2）

## 本章小结

ABI 是“函数调用层面的契约”：哪些寄存器传参、谁保存、栈怎么长。汇编伪指令只是写法，最终都要落到 RV32I 的真实指令。裸机程序的关键不是 `main`，而是启动代码、链接脚本和内存映射三者对齐。

## 术语增量表

本章新引入的术语（完整表见 `GLOSSARY.md`）：

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 应用程序二进制接口 | ABI | 寄存器用途、调用约定、栈布局等二进制级约定 | 第 3 章 |
| 调用者保存 | Caller-saved | 调用后可能被破坏的寄存器 | 第 3 章 |
| 被调用者保存 | Callee-saved | 被调用者必须保持的寄存器 | 第 3 章 |
| 伪指令 | Pseudo-instruction | 汇编器提供的简写，映射到真实指令 | 第 3 章 |
| 裸机程序 | Bare-metal Program | 不依赖操作系统的程序 | 第 3 章 |
| 链接脚本 | Linker Script | 规定 section 地址与符号布局 | 第 3 章 |
| 启动代码 | Startup Code | 复位后最先执行的代码 | 第 3 章 |

## 本章来源与版本

寄存器 ABI、调用约定、栈对齐来自 [PSABI]（外部规范，本地未快照）；伪指令展开来自 [ASM-MANUAL]（外部，本地未快照）；ROM/RAM 映射来自 `../materials/src/basic_rv32s/guidelines/tutorials.md` 第 28–46、154–165 行。逐条断言与路径的对应关系见 `SOURCE_MAP.md` 第 3 章。

版本：[SPEC] 2026-11-09；BASIC `69f8f12cde96…`；ABI/汇编手册为外部规范，本地未快照；教材修订 2026-12-07。
