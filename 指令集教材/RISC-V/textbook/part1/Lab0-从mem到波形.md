# Lab 0 从 `.mem` 到波形

> **预计 30 分钟。** 只依赖 VCS（本地已装、license 已修复）。
> **产出**：一份 VCD 波形 + 一个可验证的结论——`x1 == 0x000002BC`。
> 本 Lab 的每条命令都已实际执行过（2026-12-03），没有"待运行"。

## 0. 为什么先做这个 Lab

第 1–3 章讲的是 ISA、编码、ABI——都是"纸面"知识。**这个 Lab 让你在 30 分钟内看到真实的硬件行为**，之后读第 5–8 章的源码时，脑子里会有波形而不是抽象概念。

它也是本书"今天就能动手"原则的落地点：**不需要 GCC，不需要 Spike，只需要 VCS。**

## 1. 前置检查

```bash
# 在 WSL 中
source "${NPU_ROOT}/指令集教材/RISC-V/materials/synopsys_env.sh"
vcs -ID
```

期望看到 VCS 版本号（O-2018.09-SP2）。如果报 license 错误，先看第 4 章 §4.9。

## 2. 认识被测对象

```bash
cd "${NPU_ROOT}/指令集教材/RISC-V/materials/historical/basic_rv32s_5260df"
ls
```

你会看到：

| 文件 | 作用 |
|---|---|
| `modules/` | 37F 的 RTL 源码（14 个模块 + 头文件） |
| `testbenches/RV32I37F_tb.v` | testbench（时钟、复位、加载程序、生成 VCD） |
| `testbenches/test_code.mem` | 要执行的程序（1024 个 32 位二进制字） |
| `simv_37f` | **上次编译的产物**——证明这个核确实跑过 |

**必须用这个历史快照目录。** HEAD 的 `src/basic_rv32s/modules/RV32I37F.v` 与 HEAD 的 `PC_Controller.v` 端口不匹配，编译会失败。

## 3. 看一眼程序

```bash
head -20 testbenches/test_code.mem
```

```text
// 0x00000000
00101011110000000000000010010011
00000001100000001001000100010011
00000000000000010010000110010011
...
```

每行是一个 32 位**二进制**字（`$readmemb` 格式，不是十六进制）。

用第 2 章的脚本译码前两行：

```bash
python rv32i_codec.py decode 0x2BC00093
# addi x1, x0, 700        → x1 = 0x2BC

python rv32i_codec.py decode 0x01809113
# slli x2, x1, 24         → x2 = 0xBC000000
```

**这就是本 Lab 要验证的两个值。**

> 37F 最多执行 39 条指令（`Instruction_Memory.v:89` 的 `pc[31:2] < 39`）。`test_code.mem` 只有前 37 个字非零——作者很清楚这个上限。

## 4. 编译

```bash
mkdir -p testbenches/results/waveforms

vcs -full64 -sverilog +v2k -debug_access+all -timescale=1ns/1ps \
    modules/RV32I37F.v testbenches/RV32I37F_tb.v -o simv_37f
```

期望：

- 编译成功，无 ERROR。
- **一条 lint warning**：`ByteEnableLogic` 实例端口数少于模块定义，因为 `misaligned` 没连接。这是**预期的**（见第 5 章 §5.8 第 1 条），不是错误。

> 为什么能只列两个文件？因为 `RV32I37F.v` 顶部用 `` `include `` 把 14 个子模块都拉进来了。

## 5. 运行

```bash
./simv_37f
```

期望输出：

```text
==================== RV32I37F Test START ====================

====================  RV32I37F Test END  ====================
$stop at time 410000 ...
```

**`$stop` 会让仿真停在交互模式。** 输入 `finish` 或 `quit` 退出；或在编译时改 testbench 的 `$stop` 为 `$finish`（第 8 章练习题 3）。

时间 410000 ps = 410 ns = 复位 10 ns + 运行 400 ns。

## 6. 检查波形文件

```bash
ls -la testbenches/results/waveforms/
```

期望：`RV32I37F_tb_result.vcd`，约 40 KiB。

## 7. 打开波形，找到三个信号

用任意 VCD 查看器（GTKwave / Surfer / Verdi 导入）：

```bash
gtkwave testbenches/results/waveforms/RV32I37F_tb_result.vcd &
```

在层次树里展开 `rv32i37f`，添加这三个信号：

| 信号 | 层次路径 | 你应该看到 |
|---|---|---|
| `pc` | `rv32i37f.pc` | 复位为 0，之后按 4 递增 |
| `instruction` | `rv32i37f.instruction` | 与 `test_code.mem` 第 N 行一致 |
| `x1` | `rv32i37f.register_file.registers[1]` | 第一个时钟沿后变成 `0x2BC` |

**验收点**：`registers[1]` 从 X 变成 `000002bc`——这就是"程序真的在跑"的第一份证据。

## 8. 加一个自检（让它能判 PASS/FAIL）

现在的 testbench 只检查"能跑到 END"，不检查结果对不对。改成自检：

```bash
cp testbenches/RV32I37F_tb.v testbenches/RV32I37F_tb_selfcheck.v
```

把 `#400;` 之后的内容替换为：

```systemverilog
        #400;

        if (rv32i37f.register_file.registers[1] !== 32'h000002BC) begin
            $display("FAIL: x1=%h expected 000002BC",
                     rv32i37f.register_file.registers[1]);
            $finish;
        end
        if (rv32i37f.register_file.registers[2] !== 32'hBC000000) begin
            $display("FAIL: x2=%h expected BC000000",
                     rv32i37f.register_file.registers[2]);
            $finish;
        end
        $display("PASS: x1=000002BC x2=BC000000");
        $finish;
```

重新编译运行：

```bash
vcs -full64 -sverilog +v2k -debug_access+all -timescale=1ns/1ps \
    modules/RV32I37F.v testbenches/RV32I37F_tb_selfcheck.v -o simv_check
./simv_check
```

期望最后一行是 `PASS: x1=000002BC x2=BC000000`。

> 用 `!==` 而不是 `!=`：`!==` 能正确处理 X（未知值），`!=` 遇到 X 会得到 X 而非真值。

## 9. 故意改错，确认自检有效

```bash
cp testbenches/test_code.mem /tmp/test_code_backup.mem
# 把第 1 条指令的立即数从 0x2BC 改成 0x2BD
sed -i '2s/001010111100/001010111101/' testbenches/test_code.mem
```

重新跑 `./simv_check`：

```text
FAIL: x1=000002bd expected 000002BC
```

**自检生效了。** 恢复：

```bash
cp /tmp/test_code_backup.mem testbenches/test_code.mem
```

## 10. 三个值得在波形里看的现象

跑通之后，在波形里找这三个现象。它们是第 5–8 章的重点，**现在先建立直觉**：

### 10.1 load 的双重写回

找一条 `lw` 指令，观察 `register_file.registers[rd]`：

- 第一拍：写入一个**垃圾值**（陈旧的 `read_data`）
- 第二拍：被**正确值覆盖**

**这是正常现象，不是 bug。** 原因见第 5 章 §5.7.2。

### 10.2 39 字上限

把 `pc` 拖到 `0x9C`（第 39 字）之后，观察 `instruction`：

它会变成 `0x00000000`（非法指令）。译码器无 `default` → 输出锁存 → 寄存器不再更新，但 `pc` 还在递增。

### 10.3 `pc_stall` 握手

观察 `pc_stall` 与 `read_done`：

- load 时 `pc_stall` 先为 1（等待同步读），`read_done` 变 1 后 `pc_stall` 归 0
- `read_done` 在复位期间就已被清零（`Data_Memory.v:33-36` 的 else 分支），不会传播 X

## 11. 本 Lab 的验收清单

- [ ] `vcs -ID` 能打印版本号
- [ ] 编译成功，只有 `misaligned` 一条 lint warning
- [ ] 运行到 `$stop at time 410000`
- [ ] 生成 `RV32I37F_tb_result.vcd`（约 40 KiB）
- [ ] 波形里 `registers[1]` 变成 `000002bc`
- [ ] 自检版本输出 `PASS`
- [ ] 改错指令后自检输出 `FAIL`

**全部打勾，恭喜——你已经具备读第 5–8 章所需的全部工具能力。**

## 12. 如果卡住了

| 症状 | 检查 |
|---|---|
| `Could not checkout license` | `source` 环境脚本了吗？`LM_LICENSE_FILE` 是否为 `27000@127.0.0.1`？ |
| 链接报 `libvcsnew.so: undefined reference` | 用了 `-ldflags`（小写）？改用 `-LDFLAGS` 或直接用 `materials/bin/vcs` |
| 指令全是 X | `$readmemb` 路径不对；必须从快照根目录运行 |
| VCD 没生成 | `mkdir -p testbenches/results/waveforms` 了吗？ |
| 端口不匹配编译失败 | 你在 HEAD 目录而不是历史快照目录 |
| `x1` 一直是 X | 程序超 39 条指令了？见 §10.2 |

## 13. 下一步

- **第 5 章**：单周期数据通路——现在你知道 `pc`、`instruction`、`registers[1]` 在波形里长什么样，读数据通路会轻松很多。
- **第 8 章**：验证与调试——本 Lab 的自检只是最简版本，第 8 章会讲差分测试与系统化调试流程。

## 本 Lab 的来源与版本

| 项 | 值 |
|---|---|
| RTL 基线 | `materials/historical/basic_rv32s_5260df/`，commit `5260df419896` |
| 编译/运行 | **已实际执行**，2026-12-03 |
| 详细记录 | `materials/SMOKE_TESTS.md` 第 3、5 节；第 8 章 §8.4.1 |
| VCS / Verdi | O-2018.09-SP2 |

版本：教材修订 2026-12-07。
