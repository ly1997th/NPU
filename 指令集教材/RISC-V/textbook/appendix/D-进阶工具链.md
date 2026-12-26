# 附录 D 进阶工具链：GCC、Spike 与 riscv-tests

> ⚠️ **本附录为选读。** 本地**未安装** RISC-V GCC、Spike、riscv-tests。
> 本书主路径（第 4 章 + Lab 0 + 第 5–12 章）**完全不需要**本附录的任何内容。
> 只有当你自行安装工具链、想从 C 语言出发或做差分测试时才需要读这里。

## D.1 为什么这部分是选读

本书原第 4 章把 GCC/Spike/riscv-tests 与 VCS 混在一起，导致：

1. 主路径上出现"待安装"步骤，自学者无法当天动手；
2. 产出的 `prog.hex`（`$readmemh`）与 37F 实际需要的 `.mem`（`$readmemb`）格式不符；
3. 链接脚本声明的 32 KiB RAM 在 37F 上不存在（见第 5 章 §5.8.2）。

因此本附录保留这些内容的**知识价值**，但把它移出主路径。

## D.2 工具链全景

```text
C 源码
  │  riscv32-unknown-elf-gcc
  ▼
汇编（.s）
  │  as
  ▼
目标文件（.o）
  │  ld + 链接脚本
  ▼
ELF（prog.elf）
  ├─ objdump：反汇编/检查
  ├─ objcopy：转 binary
  └─ Spike：指令级执行（黄金模型）
        │
        ▼
   32 位二进制 .mem  ←──── 主路径从这里接手（见第 4 章 §4.6）
        │  $readmemb
        ▼
   RTL 仿真（VCS）──波形──▶ Verdi
```

| 工具 | 作用 |
|---|---|
| GCC | C 编译器，生成 RV32I 汇编/目标文件 |
| binutils | `as`、`ld`、`objdump`、`objcopy` |
| Spike | 指令级模拟器；黄金模型 |
| riscv-tests | 自检测试套件 |

## D.3 安装 RISC-V GCC

上游工具链是 `riscv-gnu-toolchain`。BASIC_RV32s 教程建议以 RV32I/ilp32 为目标配置（来源：`../materials/src/basic_rv32s/guidelines/tutorials.md` 第 41–46 行）：

```bash
./configure --prefix=/opt/riscv --with-arch=rv32i --with-abi=ilp32
make
```

或使用 multilib 生成器：

```bash
./configure --with-multilib-generator="rv32i-ilp32--"
```

发行版包（包名以 `apt-cache` 为准）：

```bash
sudo apt-get install gcc-riscv64-unknown-elf
```

安装后可能同时提供 `riscv64-unknown-elf-gcc` 与 `riscv32-unknown-elf-gcc`。用 `-march=rv32i -mabi=ilp32` 指定 32 位目标；若工具链没有 RV32 multilib，需要按上面的 `--with-arch/--with-abi` 重新构建。

## D.4 安装 Spike

依赖（见 `../materials/src/spike/README.md`）：

```bash
sudo apt-get install device-tree-compiler
sudo apt-get install libboost-regex-dev libboost-system-dev
mkdir build && cd build
../configure --prefix=$RISCV
make
sudo make install
```

`$RISCV` 是工具链安装前缀；只跑 Spike、不装到系统目录时，可省略 `make install`，直接用 `build/spike`。

## D.5 从 C 到 `.mem`

> **关键提醒**：37F 用 **`$readmemb`**（二进制），不是 `$readmemh`（十六进制）。本节的最后一步必须转成 32 位**二进制**串。

### D.5.1 最小程序

```c
// main.c（本书示例）
volatile int result;
int main(void) {
    int a = 3, b = 4;
    result = a + b;
    return result;
}
```

启动代码与链接脚本见第 3 章 §3.6（注意：**该链接脚本不适用于 37F**）。

```bash
riscv32-unknown-elf-gcc -march=rv32i -mabi=ilp32 \
    -nostdlib -nostartfiles -T link.ld \
    -o prog.elf start.S main.c
```

检查：

```bash
riscv32-unknown-elf-objdump -d prog.elf
riscv32-unknown-elf-readelf -h prog.elf
```

生成 binary：

```bash
riscv32-unknown-elf-objcopy -O binary prog.elf prog.bin
```

### D.5.2 转成 `.mem`（二进制）

```python
# 本书示例：把二进制按小端拆成 32 位字，输出 $readmemb 所需的二进制串
data = open("prog.bin", "rb").read()
data += b"\x00" * ((4 - len(data) % 4) % 4)
with open("prog.mem", "w") as f:
    for i in range(0, len(data), 4):
        word = int.from_bytes(data[i:i+4], "little")
        if i % 64 == 0:
            f.write(f"// 0x{i:08x}\n")     # 地址注释，$readmemb 会跳过
        f.write(f"{word:032b}\n")           # 32 位二进制，不是十六进制
```

说明：

- `-nostdlib -nostartfiles` 表示不使用标准库/默认启动文件；启动代码由我们提供。
- `objdump` 的汇编可能与源码不完全对应（伪指令、优化、链接放松），以 ELF 为准。
- **输出必须是二进制**（`{word:032b}`）。若写成 `{word:08x}` 配合 `$readmemh`，37F 会读成全 X。

### D.5.3 37F 的两个硬限制

即使工具链齐全，把 C 程序喂给 37F 之前必须知道：

1. **指令空间只有 39 字**（`Instruction_Memory.v:89` 的 `pc[31:2] < 39`）。任何超过 39 条指令的程序会在第 40 条起取回 `32'b0`，译码器锁存。详见第 5 章 §5.8.1。
2. **数据存储器只译码 `alu_result[11:2]`**（4 KiB），高 20 位被忽略 → 地址混叠。第 3 章 §3.6 链接脚本里的 `0x1000_0000` 与 `0x1000_8000` 在 37F 上是**同一块存储**。详见第 5 章 §5.8.2。

> 结论：**37F 适合手写短汇编做教学实验，不适合跑编译出来的 C 程序。** 这也是本书把主路径定为"手写 `.mem`"的根本原因。

## D.6 Spike：黄金模型

Spike 是 RISC-V 的指令级模拟器，常被用作"黄金模型"：同一份 ELF，Spike 的结果作为参照，RTL 仿真结果与它比对。

### D.6.1 带代理内核的程序

```bash
spike pk hello
```

`pk` 是 RISC-V proxy kernel，提供最小系统调用环境。本地材料未收 `riscv-pk`；需要时从 `riscv-software-src/riscv-pk` 构建，并注意 RV32/RV64 目标要匹配。

### D.6.2 裸机 ELF

带 `tohost` 符号的裸机 ELF（riscv-tests 的约定）可直接执行：

```bash
spike --isa=RV32I prog.elf
```

`tohost` 是测试框架报告 PASS/FAIL 的约定地址；没有它，Spike 不知道程序何时"结束"。具体地址与宏由 riscv-tests 的 `riscv_test.h` 定义。

### D.6.3 Spike 的定位

- 它**不模拟**你的 RTL 微架构（流水线、缓存、分支预测），只模拟 ISA 可见行为。
- 适合回答"这条指令的结果应该是什么"，不适合回答"我的流水线为什么少了一个周期"。
- 差分测试：同一程序分别跑 Spike 与 RTL，比对寄存器/内存的最终状态。

## D.7 riscv-tests：自检测试

riscv-tests 用 TVM（Test Virtual Machine）组织测试。RV32I 用户级整数测试的 TVM 是 `rv32ui`，目标环境常见为 `p`（虚拟内存关闭、只有核 0 启动）。

构建（见 `../materials/src/riscv-tests/README.md`）：

```bash
autoconf
./configure --prefix=$RISCV/target
make
make install
```

> 本地快照未递归下载子模块；若构建报缺文件，按 README 的 `git submodule update --init --recursive` 补取，或从上游完整克隆。

测试程序结构：

- `RVTEST_CODE_BEGIN` 开始；
- 执行被测指令；
- 用 `RVTEST_PASS` / `RVTEST_FAIL` 报告结果；
- 通过 `tohost` 把结果写给测试平台。

跑一个测试：

```bash
spike --isa=RV32I rv32ui-p-add
```

在 RTL 仿真中，testbench 通常监视 `tohost` 地址：写入 1 表示 PASS，其他值表示 FAIL。第 8 章 §8.7.3 讨论了 37F 的适配问题（它没有 MMIO/`tohost` 映射）。

## D.8 常见错误

| 错误 | 后果 | 纠正 |
|---|---|---|
| `-march/-mabi` 与工具链 multilib 不匹配 | 链接找不到库/非法指令 | 用 RV32I/ilp32 构建或安装对应 multilib |
| 忘记 `-nostdlib -nostartfiles` | 链接进不存在的 C 库/启动文件 | 裸机程序显式关闭 |
| 链接地址与 RTL 内存映射不一致 | 取指/访存错位 | 对照 BASIC 教程的 ROM/RAM 地址；**37F 见第 5 章 §5.8.2** |
| **产出 hex 给 `$readmemh`** | **37F 读成全 X** | **37F 只用 `$readmemb`；输出 32 位二进制串** |
| **把编译出的 C 程序直接喂给 37F** | **超 39 字上限 → 跑飞** | **见 §D.5.3** |
| 没有 `tohost` 就指望 Spike 退出 | Spike 一直跑 | 用 riscv-tests 约定或加退出机制 |
| 快照缺子模块当成"测试不存在" | 误判 | 按 README 补 `git submodule` |

## D.9 练习

1. `[选做]` 安装 RISC-V GCC，编译 D.5.1 的 `main.c`，用 `objdump` 确认生成的指令。
2. `[选做]` 把 D.5.1 的程序转成 `.mem`，数一数它有多少条指令——是否超过 39 字上限？
3. `[选做]` 安装 Spike，跑一个 `rv32ui-p-*` 测试，记录 PASS/FAIL。
4. `[选做]` 用 Spike 与 37F 做差分：同一程序两边跑，比对最终寄存器状态。
5. `[选做]` 说明为什么本书把这条路径降为选读，而不是删掉。

## 本附录来源与版本

GCC 配置、ROM/RAM 映射来自 `../materials/src/basic_rv32s/guidelines/tutorials.md` 第 28–46、154–165 行；Spike 构建与 `spike pk hello` 来自 `../materials/src/spike/README.md`；riscv-tests 构建与 `rv32ui` TVM 来自 `../materials/src/riscv-tests/README.md`。本地**均未安装**这些工具，命令为模板。

版本：BASIC `69f8f12cde96…`；Spike `5d6a5a45bbd7…`；riscv-tests `9117a35d5a90…`；教材修订 2026-12-07。
