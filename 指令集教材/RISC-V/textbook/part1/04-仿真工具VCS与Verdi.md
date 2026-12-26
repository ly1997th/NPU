# 第 4 章 仿真工具：VCS 与 Verdi

## 4.1 学习目标

读完本章，你应该能：

1. 说清 VCS 与 Verdi 的分工：编译运行 vs 看波形调试。
2. 解释为什么 VCS 编译时要加 `-debug_access+all`。
3. 写出最小可用的编译/运行/看波形命令模板。
4. 读懂 `.mem` 文件的格式要求（`$readmemb` vs `$readmemh`），并自己生成一个。
5. 知道遇到 license / 链接 / 波形为空等问题时该查什么。

**必做题**：§4.9 概念题 1、2；操作题 1、2。做完立刻进 Lab 0。

## 4.2 先修知识

- 第 1–3 章的 ISA、编码、ABI。
- 知道"仿真器"与"波形查看器"是两种不同工具。

## 4.3 工具链全景

先看完整链路，再看本书实际用到哪一段：

```text
C 源码
  │  riscv32-unknown-elf-gcc          ← 选读（本地未安装）
  ▼
汇编（.s）
  │  as
  ▼
目标文件（.o）
  │  ld + 链接脚本
  ▼
ELF（prog.elf）
  ├─ objdump：反汇编/检查                ← 选读
  ├─ objcopy：转 binary                  ← 选读
  └─ Spike：指令级执行（黄金模型）        ← 选读
        │
        ▼
   32 位二进制 .mem  ←─────────────── 本书主路径从这里开始
        │  $readmemb
        ▼
   RTL 仿真（VCS）──波形──▶ Verdi
```

**本书主路径只依赖 VCS**：你手写或用脚本生成 `.mem`，VCS 加载后跑仿真，Verdi 看波形。GCC/Spike/riscv-tests 全部移入 `appendix/D-进阶工具链.md`，标注为选读。

| 工具 | 作用 | 本书中的用途 |
|---|---|---|
| **VCS** | RTL 仿真器 | **编译/运行 RTL + testbench（主路径）** |
| **Verdi** | 波形/调试 | **看信号、源码、层次（主路径）** |
| GCC | C 编译器 | 选读，见附录 D |
| binutils | `as`/`ld`/`objdump`/`objcopy` | 选读，见附录 D |
| Spike | 指令级模拟器 | 选读（黄金模型），见附录 D |
| riscv-tests | 自检测试套件 | 选读，见附录 D |

## 4.4 VCS 与 Verdi 的分工

| | VCS | Verdi |
|---|---|---|
| 做什么 | 把 Verilog 源码编译成可执行文件并运行 | 打开波形数据库，查看信号与源码 |
| 输入 | `.v` / `.sv` 源文件、filelist | `.vcd` / `.fsdb` 波形、`simv.daidir` |
| 输出 | `simv` 可执行文件、波形文件 | GUI 界面 |
| 常用命令 | `vcs ...`、`./simv` | `verdi -ssf x.fsdb`、`verdi -dbdir simv.daidir` |

**为什么要加 `-debug_access+all`？** 默认编译会做优化并丢弃调试信息，Verdi 就看不到信号名与源码对应关系。这个选项保留完整的调试数据库，代价是编译更慢、产物更大。

## 4.5 环境

本机安装在 WSL：

```text
VCS_HOME   = /home/synopsys/vcs-mx/O-2018.09-SP2
VERDI_HOME = /home/synopsys/verdi/Verdi_O-2018.09-SP2
SCL_HOME   = /home/synopsys/scl/2018.06
```

环境脚本：`../materials/synopsys_env.sh`。它设置 `PATH`、`LD_LIBRARY_PATH`、`LM_LICENSE_FILE`，并把 `../materials/bin` 放到 `PATH` 前面。

```bash
source "${NPU_ROOT}/指令集教材/RISC-V/materials/synopsys_env.sh"
vcs -ID          # 确认 VCS 可用
```

VCS wrapper：`../materials/bin/vcs` 自动加：

```bash
-LDFLAGS "-Wl,--no-as-needed /usr/local/lib/vcs_compat/libpthread_compat.so"
```

> **注意 1**：VCS 选项是 `-LDFLAGS`（大写），不是 `-ldflags`；小写会被忽略，链接会报 `libvcsnew.so: undefined reference`。
>
> **注意 2**：这个 wrapper **只加 `-LDFLAGS`，不含 Verdi PLI**。要用 FSDB 必须自己额外传 `-P`（见 §4.8.3）。

**当前状态**：license 已修复，`snpslmd` 已 UP；最小 VCS 仿真、FSDB 生成、Verdi checkout 均已通过。**37F 的 VCS 编译/运行已实际执行**（见第 8 章 §8.4 与 §8.4.1）。

## 4.6 `.mem` 文件格式

这是本书主路径最关键的一个知识点。37F 的存储器用 **`$readmemb`** 加载，**不是** `$readmemh`：

| 系统任务 | 格式 | 每行内容 | 37F 是否使用 |
|---|---|---|---|
| `$readmemb` | **二进制** | 32 个 `0`/`1` 字符 | ✅ 全部三个存储器都用它 |
| `$readmemh` | 十六进制 | 8 个十六进制字符 | ❌ 本书不使用 |

`test_code.mem` 的实际样子（每 16 行一个地址注释）：

```text
// 0x00000000
00101011110000000000000010010011
00000001100000001001000100010011
00000000000000010010000110010011
...
// 0x00000010
...
```

用第 2 章 §2.11 的脚本验证第一行：

```bash
python rv32i_codec.py decode 0x2BC00093   # 需要先看机器码
# 实际上第一行 00101011110000000000000010010011 = 0x2BC00093
# -> addi x1, x0, 700   （即 x1 = 0x2BC）
```

> **`//` 注释行是合法的**，`$readmemb` 会跳过它们。这也是 `test_code.mem` 能自带地址标注的原因。

### 4.6.1 自己生成 `.mem`

用第 2 章的 `rv32i_codec.py` 加上一点胶水代码：

```python
# gen_mem.py —— 本书示例：从汇编助记符列表生成 .mem
import sys
sys.path.insert(0, ".")
from rv32i_codec import encode

PROG = [
    ("addi", "x1", "x0", "700"),   # x1 = 0x2BC
    ("slli", "x2", "x1", "24"),    # x2 = 0xBC000000
    ("add",  "x3", "x1", "x2"),
    ("jal",  "x0", "0"),           # 原地循环
]

with open("my_prog.mem", "w") as f:
    for i, ins in enumerate(PROG):
        if i % 16 == 0:
            f.write(f"// 0x{i*4:08x}\n")
        f.write(f"{encode(*ins):032b}\n")
    # 补齐到 1024 字（37F 数组大小）
    for i in range(len(PROG), 1024):
        if i % 16 == 0:
            f.write(f"// 0x{i*4:08x}\n")
        f.write("0" * 32 + "\n")
```

> ⚠️ **37F 最多只能执行 39 条指令**（`Instruction_Memory.v:89` 的 `pc[31:2] < 39` 守卫）。超出部分会取回 `32'b0`，译码器无 `default` → 输出锁存，表现为"跑飞"。详见第 5 章 §5.8.1。**你的程序请控制在 39 条以内。**

## 4.7 VCS 最小命令模板

### 4.7.1 编译

```bash
vcs -full64 -sverilog +v2k -debug_access+all -kdb \
    -timescale=1ns/1ps \
    -f filelist.f -top tb_top -o simv
```

| 选项 | 作用 |
|---|---|
| `-full64` | 64 位编译 |
| `-sverilog +v2k` | 启用 SystemVerilog / Verilog-2001 |
| `-debug_access+all` | 保留调试信息，供 Verdi 使用 |
| `-kdb` | 生成 Verdi 知识数据库（KDB） |
| `-timescale=1ns/1ps` | 默认时间单位/精度 |
| `-f filelist.f` | 源文件列表 |
| `-top tb_top` | 顶层 testbench 名 |
| `-o simv` | 输出可执行名 |

> `-kdb` 在 O-2018.09 上若不可用，退回只用 `-debug_access+all`；已验证可用的最小组合见 `../materials/SMOKE_TESTS.md` 第 3 节。

### 4.7.2 运行

```bash
./simv
```

传 plusarg：

```bash
./simv +TEST_NAME=rv32ui-p-add
```

### 4.7.3 看波形

testbench 里已用 `$dumpfile`/`$dumpvars` 生成 VCD：

```bash
# 任意 VCD 查看器（GTKwave、Surfer 等）
gtkwave RV32I37F_tb_result.vcd
```

testbench 里用 `$fsdbDumpfile`/`$fsdbDumpvars` 生成 FSDB：

```bash
verdi -ssf waveform.fsdb &
```

只打开 VCS 调试数据库：

```bash
verdi -dbdir simv.daidir &
```

**FSDB 需要额外链接 Verdi PLI**（wrapper 不含）：

```bash
vcs -full64 -sverilog +v2k -debug_access+all -kdb \
    -P $VERDI_HOME/share/PLI/VCS/LINUX64/novas.tab \
       $VERDI_HOME/share/PLI/VCS/LINUX64/pli.a \
    -f filelist.f -top tb_top -o simv
```

> FSDB 的 PLI 链接方式随 Verdi 版本变化。最小 FSDB + Verdi 冒烟已通过，记录见 `../materials/SMOKE_TESTS.md` 第 4 节。**37F 的 FSDB 版本尚未运行**，标「未运行（待补）」；Lab 0 用已验证的 **VCD 路径**。

## 4.8 版本记录

每次实验记录以下内容，写入 `../materials/SMOKE_TESTS.md`：

| 项 | 命令/示例 |
|---|---|
| VCS 版本 | `vcs -ID` |
| Verdi 版本 | `timeout 5 verdi -licdebug -version`（O-2018.09 的 `verdi -version` 可能启动 GUI 并挂住） |
| 编译选项 | 完整 `vcs` 命令 |
| 运行命令 | `./simv +TEST_NAME=...` |
| 结果 | PASS/FAIL、周期数、波形路径与大小 |

第 8 章 §8.4.1 给出了一份**真实填好的记录**，可作为模板。

## 4.9 常见错误

| 错误 | 后果 | 纠正 |
|---|---|---|
| **用 `$readmemh` 加载 `.mem`** | **指令全 X** | **37F 只用 `$readmemb`（二进制），见 §4.6** |
| **把 39 条以上的程序喂给 37F** | **第 40 条起取回 0，译码锁存** | **见 §4.6.1 与第 5 章 §5.8.1** |
| VCS 未加 `-debug_access+all` | Verdi 看不到信号 | 重新编译 |
| VCS 用 `-ldflags`（小写） | 链接报 `libvcsnew.so: undefined reference` | 用 `-LDFLAGS`（大写），或直接用 `materials/bin/vcs` |
| 缺 `libpthread_compat.so` | 链接报 `undefined reference to pthread_yield` | 用 `materials/bin/vcs`，它自动加 compat 库 |
| **以为 `bin/vcs` 自带 Verdi PLI** | **FSDB 生成失败** | **它只加 `-LDFLAGS`；PLI 要手动传 `-P`，见 §4.7.3** |
| VCS license 未启动 | `Could not checkout license` | 修 hostid/license server；不要伪造 license |
| Verdi 找不到 FSDB | 波形为空 | 检查 `$fsdbDumpfile` 与 PLI 链接 |
| `$dumpfile` 目录不存在 | VCD 打不开 | 先 `mkdir -p` 对应目录 |
| `$readmemb` 路径错 | 指令全 0/X | 从快照根目录运行 |

## 4.10 练习

> **必做题**：概念题 1、2；操作题 1、2。参考答案见 `appendix/C-练习参考答案.md` 第 4 章。

### 概念题

1. `[基础]` VCS 与 Verdi 各自负责什么？为什么 VCS 编译时要加调试选项？
2. `[基础]` `$readmemb` 与 `$readmemh` 的区别是什么？37F 用哪一个？
3. `[基础]` 为什么 `bin/vcs` 包装脚本存在？它加了什么、**没加**什么？
4. `[进阶]` 为什么本书把 GCC/Spike 降为选读？如果只用 VCS，验证能力会缺什么？

### 操作题

1. `[基础]` `source` 环境脚本后运行 `vcs -ID`，记录版本号。
2. `[基础]` 用第 2 章的 `rv32i_codec.py` 生成一个 5 条指令的 `.mem`，检查它的格式（每行 32 个 `0`/`1`）。
3. `[进阶]` 写一个 20 条指令的程序，覆盖 `add/sub/and/or/xor/sll/srl/sra/slt/sltu` 各一次，生成 `.mem`。
4. `[进阶]` 故意生成一个 45 条指令的 `.mem`，说明它在 37F 上会发生什么（对照第 5 章 §5.8.1）。
5. `[选做]` 按 §4.7.3 的 FSDB 模板改写 37F 的 testbench，验证 PLI 链接（本节标「未运行（待补）」）。

### 溯源题

1. `[基础]` 在 `../materials/SMOKE_TESTS.md` 第 3 节找到最小 VCS 仿真的命令与结果。
2. `[进阶]` 在 `../materials/bin/vcs` 中确认它到底加了哪些参数。
3. `[选做]` 在 `../materials/synopsys_env.sh` 中找到 `LM_LICENSE_FILE` 的设置，说明为什么用 `127.0.0.1` 而不是 `localhost`。

## 本章小结

VCS 负责编译运行，Verdi 负责看波形调试。**本书主路径只需要这两个工具**：手写 `.mem`（二进制，`$readmemb`）→ VCS → VCD/Verdi。GCC/Spike 属选读，见附录 D。记住两个坑：37F 只用 `$readmemb`（不是 `$readmemh`），且最多执行 39 条指令。

## 术语增量表

本章新引入的术语（完整表见 `GLOSSARY.md`）：

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 仿真器 | Simulator | 执行 RTL 模型的工具；本书使用 Synopsys VCS | 第 4 章 |
| 调试器 | Debugger | 查看波形、源码、信号与事务的工具；本书使用 Verdi | 第 4 章 |
| 波形 | Waveform | 随时间变化的信号记录；VCS 可生成 VCD，Verdi 可读 FSDB/VCD | 第 4 章 |
| 被测设计 | DUT | 正在被验证的 RTL 顶层 | 第 4 章 |

## 本章来源与版本

VCS/Verdi 安装、license 诊断与冒烟记录见 `../materials/SMOKE_TESTS.md`、`../materials/toolchain_check.sh`、`../materials/synopsys_env.sh`。`.mem` 格式依据 `../materials/historical/basic_rv32s_5260df/modules/Instruction_Memory.v:16` 与 `testbenches/RV32I37F_tb.v:19`。逐条断言与路径的对应关系见 `SOURCE_MAP.md` 第 4 章。

版本：VCS/Verdi O-2018.09-SP2；BASIC `69f8f12cde96…`；37F 快照 `5260df419896`；教材修订 2026-12-07。
