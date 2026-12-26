# 附录 A 术语表（全书）

本表是全书术语的**唯一事实源**。定义均来自对应章节所引材料；首次出现章节指向教材中的解释位置。新增术语时只改本表，不要另建副本（历史副本 `GLOSSARY.md` 已归档到 `_archive/`）。

## A.0 本书译名与手册官方术语对照

[MANUAL] `appendix-a-glossary_zh.md` 给出的是**官方术语**（只 8 条）。本书为了教学需要引入了一些更细的译名。下表说明两者的对应关系，避免读者回查手册时对不上。

| 本书译名 | 手册附录 A 官方术语 | English | 说明 |
|---|---|---|---|
| Tile | Tile | Tile | 一致 |
| GlobalTensor | GlobalTensor | GlobalTensor | 一致 |
| 有效区域 | 有效区域（valid region） | Valid Region | 一致；手册写作 `[Rv, Cv]` |
| 位置-意图模型 | 位置（Location） | Position-Intent Model / Location | **本书译名更宽**：手册的"位置"指存储类别/意图（`Vec`/`Mat`/`Left`/`Right`/`Acc`）；本书的"位置-意图模型"还包含"该位置接受哪类 Tile"的合法性约束 |
| Tile 块 / Tile block | Block | Block | **本书译名不统一**：正文用"Tile block"，术语表用"Tile 块"。手册的 Block 是"并行工作的基本单元，通常由 `block_idx` 标识"；COMMUNITY 用 "tile block"。建议统一写作 **Block（Tile block）** |
| （无对应） | Sub-block | Sub-block | 手册：Block 内部的细分单元；COMMUNITY：C++ `get_subblockid()` / IR `pto.get_subblock_idx`。本书第 2 章直接用英文 |
| （本章未单列） | 流水线（Pipeline） | Pipeline | 手册：对 load/transform/compute/store 等阶段的重叠调度，并通过同步机制协调阶段间依赖。**本书第 5 章引入了 `PIPE_MTE2`/`PIPE_V` 但未定义"流水线"概念，现补入下表** |
| 事件同步 | event synchronization | Event Synchronization | 一致 |
| 宿主机 / 设备机 / 核心机 | （手册无对应） | Host / Device / Core machine | **本书自造译名**。手册与 COMMUNITY 都直接用 Host/Device/Core；建议正文优先用英文，自造译名仅作辅助 |
| 搬运契约 | （手册无对应） | Movement Contract | **本书自造译名**，指 GM↔Tile 的元素映射、顺序与属性行为 |
| 架构契约 | （手册无对应） | Architectural Contract | 本书自造，对应 MANUAL 01 §1.3 的"架构层定义" |
| 读后写 / 写后读 / 写后写 | （材料无中文标签） | WAR / RAW / WAW | **材料只给英文缩写**；本书按通行定义标注，顺序与英文缩写相反（见第 5 章 §5.2 的说明框） |

**使用建议**：写正式文档时优先用**手册官方术语**或**英文原词**；本书的自造译名只在教材内部使用。

## A.1 第一部分术语（第 0–6 章）

| 中文 | English | 定义 | 首次出现 |
|---|---|---|---|
| PTO | Parallel Tile Operation | Ascend CANN 定义的面向 Tile 编程的虚拟指令集架构 | 第 1 章 |
| 虚拟指令集架构 | Virtual ISA (VISA) | 由架构定义、可在不同实现上保持可观察语义的指令集契约 | 第 0 章 |
| 架构契约 | Architectural Contract | 架构保证的可观察行为、顺序与合法性边界 | 第 1 章 |
| 实现定义 | Implementation-Defined | 由具体后端决定、但不得改变架构可观察语义的行为 | 第 1 章 |
| Tile | Tile | 片上固定大小的数据块对象，带形状、有效区域、位置与布局属性 | 第 0 章 |
| 全局内存 | Global Memory (GM) | 片外可寻址内存，通过全局张量视图访问 | 第 0 章 |
| 有效区域 | Valid Region | 指令语义实际覆盖的行列范围，记作 `Rv × Cv` | 第 0 章 |
| 有效行 / 有效列 | `Rv` / `Cv` | 有效区域的行数 / 列数 | 第 3 章 |
| 物理形状 | Physical Shape | Tile 的实际存储行列数，决定步长与分配 | 第 3 章 |
| 有效形状 | Valid Shape | 本次计算真正覆盖的行列范围 | 第 3 章 |
| 步长 | Stride | 相邻行/列元素在存储中的间隔 | 第 3 章 |
| 填充 | Padding | 有效区域外物理元素的写入语义（Zero/Max/Min/Null） | 第 3 章 |
| 填充值 | PadValue | 有效区域外元素的填充选择 | 第 7B 章 |
| 位置-意图模型 | Position-Intent Model | 用 `Mat/Left/Right/Acc/Bias/Scale` 等角色参与 Tile 合法性约束的模型 | 第 1 章 |
| 自动模式 | Auto Mode | 工具链承担更多放置、顺序与调度推导的编程风格 | 第 0 章 |
| 手动模式 | Manual Mode | 程序员显式控制放置、同步与顺序的编程风格 | 第 0 章 |
| 宿主机 | Host machine | 准备负载、提交执行、管理全局资源的逻辑代理 | 第 2 章 |
| 设备机 | Device machine | 在执行资源间调度 Tile 程序的逻辑代理 | 第 2 章 |
| 核心机 | Core machine | 执行 Tile/标量指令和同步原语的最小逻辑执行代理 | 第 2 章 |
| Tile 块 | Tile block | Device 上处理一部分输入/输出区域的工作单元 | 第 2 章 |
| 单程序多数据 | SPMD | 所有 block 运行同一入口、处理不同数据分片 | 第 2 章 |
| 多程序多数据 | MPMD | 不同执行资源执行不同程序阶段/职责 | 第 2 章 |
| 执行域 | Execution Domain | cube/vector 等逻辑执行范围 | 第 2 章 |
| CV Pipe | Cube-Vector Pipe | Cube（AIC）与 Vector（AIV）之间的核内数据通道 | 第 2 章 |
| 架构状态 | Architectural State | 架构可见的 Tile、标量、全局内存视图、同步/事件状态 | 第 3 章 |
| 类型类别 | Type Class | 架构层对操作数/结果可接受类型的分类 | 第 3 章 |
| 全局地址入口 | Global Address Entry | 只表达全局地址、不携带 shape/stride 的入口 | 第 4 章 |
| 全局张量视图 | Global Tensor View | 按 shape/stride 解释全局内存的对象 | 第 4 章 |
| 张量分区 | Tensor Partition | 从全局视图中切出的局部子区域 | 第 4 章 |
| 本地 Tile | Local Tile | 已进入片上、可直接参与计算的 Tile | 第 4 章 |
| 搬运契约 | Movement Contract | GM↔Tile 的元素映射、顺序与属性行为 | 第 4 章 |
| 写后读 | RAW (Read After Write) | 后面的读依赖前面的写（真依赖） | 第 5 章 |
| 读后写 | WAR (Write After Read) | 后面的写不能覆盖前面未读完的数据（反依赖） | 第 5 章 |
| 写后写 | WAW | 两次写之间的顺序必须确定 | 第 5 章 |
| 顺序点 | Ordering Point | 事件/同步建立的架构可见顺序边界 | 第 5 章 |
| 事件同步 | Event Synchronization | 用事件在生产者和消费者之间建立顺序点 | 第 5 章 |
| 握手 | Handshake | 生产者发出完成信号、消费者等待该信号的同步模式 | 第 5 章 |
| 内存顺序 | Memory Ordering | 多个代理对同一内存对象读写时的可见顺序规则 | 第 6 章 |
| 依赖有序一致性 | Dependency-Ordered Consistency | 依赖和显式同步定义必须满足的可见顺序模型 | 第 6 章 |
| 可见性 | Visibility | 一个代理的写入何时能被另一个代理观察到 | 第 6 章 |
| 未指定行为 | Unspecified Behavior | 架构没有规定、程序不应依赖的行为 | 第 6 章 |
| 实现定义行为 | Implementation-Defined Behavior | 由后端决定但必须记录的行为 | 第 6 章 |
| 内建接口 | Intrinsic | 实现库提供的、可在 C++ 中直接调用的指令接口 | 第 7A 章 |
| 选择器编码 | Selector-Encoded | 指令没有独立操作码，由 bundle 中的 selector/function/mode 选择 | 第 7B 章 |
| 预检 | Preflight | 在产生目的效果之前完成的合法性检查 | 第 7B 章 |
| 别名 | Aliasing | 源和目的指向同一块 Tile/存储的情况 | 第 7B 章 |
| Tile 合法性故障 | Fault_TileLegality | 操作数/编码/形状/类型等不合法时触发的故障 | 第 7B 章 |
| 束控制故障 | Fault_BundleControl | 头部命令位置或次数违规时触发的故障 | 第 7B 章 |
| 块 | Block | 由 `BSTART` 开启、`BSTOP` 结束的指令束；TADD 是一个 block 操作 | 第 7B 章 |
| 块数据属性 | Block Data Attributes (`B.DATR`) | 锁存本块操作要读的数据属性的头部命令，不改变状态 | 第 7B 章 |
| 束内维度寄存器 | Bundle-local Dimension (`LB0`/`LB1`/`LB2`) | 由 `B.DIM` 写入、含义由操作 schema 决定的维度寄存器 | 第 7B 章 |
| 载体 | Carrier | 存放一个或多个逻辑 lane 的物理位宽 | 第 7B 章 |
| 迭代域 | Iteration Domain | 指令逐元素计算所覆盖的索引范围，TADD 取 `dst` 的有效行列 | 第 7A 章 |
| 后备类型 | Backing Type | Tile 描述符里存的 `data_type` | 第 3 章 |
| 操作类型 | Operation Type | 指令用来解释元素的类型；bundle 操作通常来自 `BSTART` 的 `DataType` | 第 3 章 |
| 已定义元素位图 | Defined Elements Bitmap | 每元素一位、跟踪"哪些元素已定义"的状态；`contents_defined` 表示有效区域是否全部已定义 | 第 3 章 |
| 流水线 | Pipeline | 对 load/transform/compute/store 等阶段的重叠调度，并通过同步机制协调阶段间依赖 | 第 5 章 |
| Block（Tile block） | Block | 并行工作的基本单元，通常由 `block_idx` 标识 | 第 2 章 |
| Sub-block | Sub-block | Block 内部的细分单元；C++ `get_subblockid()` / IR `pto.get_subblock_idx` | 第 2 章 |

## 第二批、第三批术语

| 中文 | English | 定义 | 首次出现 |
|---|---|---|---|
| Tile-标量运算 | Tile-Scalar Operation | 一个 Tile 与一个标量逐元素计算 | 第 8 章 |
| Tile-立即数运算 | Tile-Immediate Operation | 一个 Tile 与编码立即数逐元素计算 | 第 8 章 |
| 标量方向反转 | Scalar Direction Reversal | A6 的 TSHRS 中负标量使右移变为左移 | 第 8 章 |
| 轴归约 | Axis Reduction | 沿某一轴把多个元素归约成一个结果 | 第 9 章 |
| 轴广播 | Axis Expansion | 把一个值/一行/一列复制到更大区域 | 第 9 章 |
| 类型转换 | Type Conversion | 带舍入/饱和策略的元素类型转换 | 第 9 章 |
| 转置 | Transpose | 在有效转置域上交换行列索引 | 第 9 章 |
| 临时 Tile | Temporary Tile | 指令执行所需的暂存 Tile | 第 9 章 |
| 矩阵乘 | GEMM | 矩阵乘矩阵并产生累加器/输出 Tile | 第 10 章 |
| 累加器步幅 | Accumulator Stride | 累加器块列写回/读取必须一致的间距 | 第 10 章 |
| 索引访存 | Indexed Access | 按索引从全局表取值的访存方式 | 第 10 章 |
| 微缩放 | Microscaling (MX) | 每 32 个元素共享指数的量化格式族 | 第 10 章 |
| 仿射量化 | Affine Quantization | `round(x/scale)+offset` 的 INT8 量化 | 第 10 章 |
| 值-索引对 | Value-Index Pair | 排序后同时保留值与原始索引的输出形式 | 第 10 章 |
| 资源绑定 | Resource Binding | 把 Tile 绑定到实现定义的片上地址 | 第 7A、11A 章 |
| 参与者集合 | Participant Set | 由 kernel 编译与启动方式决定的、参与 barrier 的核集合 | 第 11A 章 |
| 硬件屏障路径 | Hard Mode | 用 FFTS 硬件旗标实现的 `SYNCALL` 路径 | 第 11A 章 |
| 软件屏障路径 | Soft Mode | 用 GM 共享原子计数器实现的 `SYNCALL` 路径 | 第 11A 章 |
| 核内数据通道 | CV Pipe | Cube（AIC）与 Vector（AIV）之间的核内数据通道 | 第 2、11A 章 |
| 二维滑动 | 2D Sliding | 数据超出单个 UB Tile 容量时，沿行和列分块并遍历外层维度 | 第 11B 章 |
| 暂存 Tile | Staging Tile | 远程传输时预先在 UB 中分配的中间 Tile | 第 11B 章 |
| 根节点 | Root Rank | 集合通信中唯一需要执行指令的参与者 | 第 11B 章 |
| 乒乓 | Ping-Pong | 用两块不重叠 UB Tile 交替做 staging 的形式 | 第 11B 章 |
| 异步会话 | AsyncSession | 异步 DMA 调用共享的引擎无关会话对象 | 第 11B 章 |
| 跨核屏障 | Cross-Core Barrier | 参与者汇合后再继续的同步原语 | 第 11A 章 |
| 远程写/读 | Remote Write/Read | 经 UB staging 在 NPU 间搬运数据 | 第 11B 章 |
| 异步会话 | AsyncSession | 异步 DMA 调用共享的引擎无关会话对象 | 第 11B 章 |
| 集合通信 | Collective Communication | 广播、归约等多参与者通信 | 第 11B 章 |
| 接口面 | Interface Surface | C++ 或 IR 呈现同一套指令语义的方式 | 第 13 章 |
| 目标传递风格 | Destination-Passing Style (DPS) | 结果写入 `outs()`、不产生 SSA 返回值的 IR 风格 | 第 13 章 |
| 方向特化 | Direction Specialization | 把方向烘焙进 IR 操作名的做法 | 第 13 章 |
| 执行域标记 | Execution Domain Marker | IR 中显式标记 cube/vector 的机制 | 第 13 章 |
| 架构接受集合 | Architecture-Accepted Set | MIRROR/ASL 规定的完整类型/形状集合 | 第 14 章 |
| 实现检查 | Implementation Check | LIB 页面按代际列出的实际检查范围 | 第 14 章 |
| 后端画像 | Backend Profile | 描述后端能力子集与一致性等级的契约 | 第 14 章 |
| 代际语义差异 | Generation Semantic Difference | 同一指令在不同代际上语义细节不同 | 第 14 章 |
| 操作地图 | Operation Map | 按 IR 页面组织的一组操作清单 | 第 15 章 |
| Tile 缓冲句柄 | Tile Buffer Handle | `pto.alloc_tile` 返回的 `!pto.tile_buf<...>` 值 | 第 15 章 |
| 动态有效形状 | Dynamic Valid Shape | IR 中用 `v_row=?`/`v_col=?` 表示、运行时提供 | 第 15 章 |
| 无符号整型 | Signless Integer | IR 中 `i8/i16/i32` 等整型类型 | 第 15 章 |
| 结构化表示 | AS | 用于验证与变换的强类型表示 | 第 17 章 |
| 结构验证器 | Structural Verifier | 目标无关的 schema/类型/属性验证 | 第 17 章 |
| 目标合法性验证器 | Target Legality Verifier | 按后端画像检查 dtype/layout/location/shape | 第 17 章 |
| 字节码模块 | Bytecode Module | IR 的序列化交换形态 | 第 17 章 |
| 能力门控 | Capability Gating | 按画像决定是否允许某特化 | 第 17 章 |
| 一致性等级 | Conformance Level | 后端验证覆盖程度的等级（0–3） | 第 17 章 |
| 生成镜像 | Generated Mirror | 从 ASL 生成的可读派生文档 | 第 16 章 |
| 规范性 ASL 源 | Normative ASL Source | 拥有最终语义的 ASL 文件 | 第 16 章 |
| 读者指南 | Reader Guide | MIRROR 中的非规范性解释 | 第 16 章 |
| NDF 契约块 | NDF Contract Block | ASL 中用 MUST/MUST NOT 写规范要求的块 | 第 16 章 |
| DOC 函数块 | DOC Function Block | ASL 中定义 decode/operation 等函数的块 | 第 16 章 |
| 设计审查 | Design Review | 按数据、区域、类型/布局、同步、代际、规范逐层检查 | 第 18 章 |
| 断言溯源 | Claim Tracing | 为每条实质性断言记录层级与路径 | 第 18 章 |

## 维护说明

全书术语已汇总到本表。新增术语时，保持“中文—英文—定义—首次出现章节”的格式，并确保定义能回溯到具体材料。
