# 术语总表

| 中文 | English | 本书定义 | 首次出现 |
|---|---|---|---|
| 指令集架构 | Instruction Set Architecture (ISA) | 软件与硬件之间的契约：指令、寄存器、内存访问、异常与特权级的可见行为 | 第 1 章 |
| 微架构 | Microarchitecture | 某一份 RTL 如何实现 ISA：流水线、旁路、缓存、预测器等 | 第 1 章 |
| 基础整数指令集 | Base Integer ISA | RISC-V 的最小整数指令集；本书使用 RV32I | 第 1 章 |
| 扩展 | Extension | 在基础 ISA 之上增加的功能集合，如 M/A/F/D/C/Zicsr | 第 1 章 |
| 特权级 | Privilege Level | M/S/U 三级；裸机程序通常运行在 M 模式 | 第 1 章 |
| 控制状态寄存器 | Control and Status Register (CSR) | 独立的 12 位地址空间，保存特权级、异常、计数器等状态 | 第 1 章 |
| 程序计数器 | Program Counter (PC) | 指向当前指令的地址；RISC-V 中不是通用寄存器 | 第 1 章 |
| 零寄存器 | x0 / zero | 恒为 0 的通用寄存器；写入被忽略 | 第 1 章 |
| 加载-存储架构 | Load-Store Architecture | 只有 load/store 访问内存，算术指令只操作寄存器 | 第 1 章 |
| 哈佛结构 | Harvard Architecture | 指令与数据分开存储；37F 用两个独立数组实现 | 第 1 章 |
| 指令格式 | Instruction Format | R/I/S/B/U/J 六种 32 位编码布局 | 第 2 章 |
| 操作码 | Opcode | 指令低 7 位，决定指令大类 | 第 2 章 |
| 功能码 | funct3 / funct7 | 在操作码内进一步区分具体指令的字段 | 第 2 章 |
| 立即数 | Immediate | 编码在指令中的常数；需按格式重组并符号扩展 | 第 2 章 |
| 符号扩展 | Sign Extension | 把较短的有符号数高位复制符号位到目标宽度 | 第 2 章 |
| 字节序 | Endianness | 多字节数据在内存中的字节排列；本书实现按小端 | 第 2 章 |
| 自然对齐 | Natural Alignment | 访问地址是访问宽度的整数倍；非对齐行为由实现/平台约定 | 第 2 章 |
| 原始立即数 | raw_imm | 译码器**已重排**但**尚未符号扩展**的 20 位立即数 | 第 5 章 |
| 移位量 | shamt | 移位指令的位移位数；RV32 取 `imm[4:0]` 或 `rs2[4:0]` | 第 2 章 |
| 应用程序二进制接口 | Application Binary Interface (ABI) | 寄存器用途、调用约定、栈布局、参数传递等二进制级约定 | 第 3 章 |
| 调用者保存 | Caller-saved | 函数调用可能被破坏、调用者需自行保存的寄存器 | 第 3 章 |
| 被调用者保存 | Callee-saved | 被调用函数必须保持原值的寄存器 | 第 3 章 |
| 伪指令 | Pseudo-instruction | 汇编器提供、映射到一条或几条真实指令的写法，如 `li`、`mv`、`ret` | 第 3 章 |
| 裸机程序 | Bare-metal Program | 不依赖操作系统、直接操作寄存器和内存的程序 | 第 3 章 |
| 链接脚本 | Linker Script | 规定各 section 的装载地址、内存区域与符号布局 | 第 3 章 |
| 启动代码 | Startup Code | 复位后最先执行的代码：设置栈、清零 bss、调用 main | 第 3 章 |
| 目标文件 | ELF | 包含代码、数据、符号与重定位信息的可执行/可链接格式 | 第 4 章 |
| 黄金模型 | Golden Model | 用作比对基准的指令级模拟器，如 Spike | 第 4 章 |
| 测试虚拟机器 | Test Virtual Machine (TVM) | riscv-tests 定义的测试运行环境，如 `rv32ui` | 第 4 章 |
| 被测设计 | Design Under Test (DUT) | 正在被验证的 RTL 顶层 | 第 4 章 |
| 波形 | Waveform | 随时间变化的信号记录；VCS 可生成 VPD，Verdi 可读 FSDB/VPD | 第 4 章 |
| 仿真器 | Simulator | 执行 RTL 模型的工具；本书使用 Synopsys VCS | 第 4 章 |
| 调试器 | Debugger | 查看波形、源码、信号与事务的工具；本书使用 Verdi | 第 4 章 |
| 控制信号 | Control Signal | 控制单元输出的多路选择/写使能等信号 | 第 6 章 |
| 数据通路 | Datapath | 寄存器、ALU、存储器与多路选择器组成的数据流 | 第 5 章 |
| 控制单元 | Control Unit | 把 opcode/funct3 翻译成控制信号 | 第 5 章 |
| 写回 | Writeback | 把结果写回寄存器堆 | 第 5 章 |
| 变长周期 | Variable-latency | 不同指令占用不同周期数 | 第 5 章 |
| 零标志 | Zero Flag | ALU 结果是否为 0 | 第 5 章 |
| 立即数重排 | Immediate Reassembly | 把打散的指令位重组成规范顺序 | 第 6 章 |
| 锁存器推断 | Latch Inference | 组合逻辑未覆盖所有分支时综合出锁存器 | 第 6 章 |
| 模块层次 | Module Hierarchy | 顶层例化子模块形成的树 | 第 7 章 |
| 信号链 | Signal Chain | 从状态/输入到状态/输出的组合路径 | 第 7 章 |
| 字节掩码 | Byte Mask | 控制部分写的 4 位掩码 | 第 7 章 |
| 握手信号 | Handshake | 如 `read_done`/`pc_stall` 的完成/等待信号 | 第 7 章 |
| 自检测试 | Self-checking Test | 能自动判断 PASS/FAIL 的 testbench | 第 8 章 |
| 差分测试 | Differential Testing | 用黄金模型与 RTL 比对 | 第 8 章 |
| 断言 | Assertion | 对期望行为的显式检查 | 第 8 章 |
| 流水线寄存器 | Pipeline Register | 阶段之间的寄存器，切分组合逻辑路径 | 第 9 章 |
| 流水级 | Pipeline Stage | 取指/译码/执行/访存/写回五个阶段之一 | 第 9 章 |
| 停顿 | Stall | 冻结 PC 与部分流水级，等待条件满足 | 第 9 章 |
| 冲刷 | Flush | 把已进入流水线的错误路径指令作废 | 第 9 章 |
| 空泡 | Bubble / NOP | 被冲刷后填入的 `addi x0,x0,0`（`32'h0000_0013`） | 第 9 章 |
| 数据冒险 | Data Hazard | 后一条指令依赖前一条尚未写回的结果 | 第 10 章 |
| 旁路 | Forwarding / Bypassing | 把结果从后级直接送到前级，不等写回 | 第 10 章 |
| 装载-使用冒险 | Load-use Hazard | load 结果紧接被下一条指令使用，需停顿 | 第 10 章 |
| 写后读 | RAW (Read After Write) | 五级流水中唯一需要处理的数据依赖 | 第 10 章 |
| 控制冒险 | Control Hazard | 分支/跳转导致后续取指地址不确定 | 第 11 章 |
| 静态预测 | Static Prediction | 编译期或设计期固定的分支方向假设 | 第 11 章 |
| 动态预测 | Dynamic Prediction | 用运行时历史信息预测分支方向 | 第 11 章 |
| 饱和计数器 | Saturating Counter | 到达边界后不再变化的计数器 | 第 11 章 |
| 预测失败 | Prediction Miss | 预测方向与实际不符 | 第 11 章 |
| 异常 | Exception | 指令执行中检测到的同步事件 | 第 12 章 |
| 中断 | Interrupt | 与当前指令无关的异步事件 | 第 12 章 |
| 精确异常 | Precise Exception | 异常发生前的指令全部完成、之后的全部作废 | 第 12 章 |
| 陷入 | Trap | 异常或中断触发的控制权转移 | 第 12 章 |
| 异常向量 | Trap Vector | `mtvec` 指向的异常处理入口地址 | 第 12 章 |
| 每指令周期数 | CPI (Cycles Per Instruction) | 平均每条指令消耗的时钟周期数 | 第 13 章 |
| 每周期指令数 | IPC (Instructions Per Cycle) | 平均每个时钟周期完成的指令数 | 第 13 章 |
| 性能计数器 | Performance Counter | 统计周期数、指令数等事件的硬件计数器 | 第 13 章 |
| 阿姆达尔定律 | Amdahl's Law | 局部优化对整体加速比的限制 | 第 13 章 |
| 基准程序 | Benchmark | 用于衡量性能的标准程序 | 第 13 章 |
| 缓存 | Cache | 位于 CPU 与主存之间的小容量快速存储 | 第 14 章 |
| 局部性 | Locality | 程序访问的时间与空间聚集倾向 | 第 14 章 |
| 缓存行 | Cache Line | 缓存与下级交换数据的最小单位 | 第 14 章 |
| 组相联 | Set-Associative | 每组多路、并行比较 tag 的缓存组织 | 第 14 章 |
| 命中 | Hit | 访问的数据在缓存中 | 第 14 章 |
| 缺失 | Miss | 访问的数据不在缓存中 | 第 14 章 |
| 脏位 | Dirty Bit | 标记缓存行是否被修改过 | 第 14 章 |
| 伪 LRU | Pseudo-LRU | 近似 LRU 的低代价替换策略 | 第 14 章 |
| 片上系统 | SoC (System on Chip) | 集成处理器、存储、外设与互连的完整系统 | 第 15 章 |
| 总线 | Bus | 组件之间交换地址与数据的通道 | 第 15 章 |
| 内存映射 I/O | MMIO | 把外设寄存器映射到地址空间 | 第 15 章 |
| 通用异步收发器 | UART | 异步串行通信接口 | 第 15 章 |
| 波特率 | Baud Rate | 每秒传输的符号数；UART 中即每秒位数 | 第 15 章 |
| 乱序执行 | Out-of-Order Execution | 指令不按程序顺序执行，只按依赖关系 | 第 16 章 |
| 寄存器重命名 | Register Renaming | 把架构寄存器映射到更多物理寄存器 | 第 16 章 |
| 重排序缓冲 | ROB (Reorder Buffer) | 记录在途指令、保证按序提交 | 第 16 章 |
| 发射队列 | Issue Queue | 保存已重命名但未执行的指令 | 第 16 章 |
| 唤醒 | Wakeup | 操作数就绪时通知等待的指令 | 第 16 章 |
| 退休 | Commit / Retire | 指令从 ROB 头部按序提交到架构状态 | 第 16 章 |
| 内存依赖预测 | Memory Disambiguation | 预测 load 是否依赖前面的 store | 第 16 章 |
| 架构寄存器 | Architectural Register | ISA 定义的 x0–x31 | 第 16 章 |
| 物理寄存器 | Physical Register | 实际存储数据的寄存器，数量更多 | 第 16 章 |
| 后端 | Back End | 乱序核中执行指令的部分；RSD 有四条 | 第 17 章 |
| 前端 | Front End | 乱序核中取指、译码、重命名的部分 | 第 17 章 |
| 重放 | Replay | 推测执行失败后重新执行指令 | 第 17 章 |
| 接口 | Interface | SystemVerilog 的接口类型；RSD 用它传递跨阶段信号 | 第 17 章 |
| 退休映射表 | Retirement RMT | 保存已退休架构映射，用于恢复 | 第 17 章 |
| 写回策略 | Write-Back Policy | 只写缓存、标 dirty、被替换时才写回下级 | 第 14 章 |
| 物理内存属性 | PMA (Physical Memory Attributes) | 按地址范围定义内存属性的机制 | 第 18 章 |
| 虚索引实标记 | VIPT | 用虚拟地址索引、物理地址做 tag 的缓存 | 第 18 章 |
| 非阻塞缓存 | Non-blocking Cache | 缺失期间继续处理后续访问的缓存 | 第 18 章 |
| 标签索引寄存器堆 | Tag-indexed Register File | 用指令标签而非物理寄存器号索引的寄存器堆 | 第 18 章 |
| 未命中处理队列 | MHQ (Miss Handling Queue) | 记录 outstanding miss 的队列 | 第 18 章 |
| 全局历史寄存器 | GHR (Global History Register) | 记录最近若干分支方向的移位寄存器 | 第 19 章 |
| 模式历史表 | PHT (Pattern History Table) | 存预测计数器的表 | 第 19 章 |
| 分支目标缓冲 | BTB (Branch Target Buffer) | 缓存分支目标地址 | 第 19 章 |
| 返回地址栈 | RAS (Return Address Stack) | 用栈记录调用地址，供 `ret` 预测 | 第 19 章 |
| 双模预测器 | Bimodal Predictor | 按 PC 索引的 2 位饱和计数器表 | 第 19 章 |
| 有用位 | Useful Bit (u) | TAGE 中标记表项价值的位 | 第 19 章 |
| 几何历史长度 | Geometric History Length | TAGE 中按几何级数增长的历史长度序列 | 第 19 章 |
| 缓存一致性 | Cache Coherence | 保证多核看到同一地址的一致值 | 第 20 章 |
| 内存序 | Memory Ordering | 多地址读写之间的顺序约束 | 第 20 章 |
| 监听协议 | Snoop Protocol | 所有核监听总线事务的一致性协议 | 第 20 章 |
| 目录协议 | Directory Protocol | 用目录记录副本位置的一致性协议 | 第 20 章 |
| 写无效 | Write-Invalidate | 写前使其他副本失效 | 第 20 章 |
| 一致性互连单元 | CCU | 管理 snoop 事务的互连部件 | 第 20 章 |
| 共享区域 | Shared Region | 需要一致性保证的地址范围 | 第 20 章 |
