# 附录 F 缩写与代号速查

本附录解决一个具体问题：**读教材时遇到不认识的大写代号，查这里。**

使用规则：

1. 每条给出"代号 — 含义 — 出处"。**出处为空的条目表示本地材料未给出全称或定义**，只按原代号引用，不要猜测。
2. 代号在材料中的含义可能随上下文变化（例如 `A5`），本附录会标出多种用法。
3. 想查"这条指令是什么"请用附录 B；想查"这个概念是什么"请用附录 A。

## F.1 材料层级与文档标记

| 代号 | 含义 | 出处 |
|---|---|---|
| `[SPEC]` | 最高语义权威：`pto-spec-v0.59.1.0/asl/` | 本书约定；第 0 章 §0.3 |
| `[MIRROR]` | ASL 的生成镜像：`pto-spec-v0.59.1.0/docs/` | 同上 |
| `[LIB]` | 实现库文档与头文件：`pto-isa-v9.2.2/docs/isa/`、`include/` | 同上 |
| `[MANUAL]` | 手册：`pto-isa-v9.2.2/docs/mkdocs/src/manual/` | 同上 |
| `[COMMUNITY]` | 社区文档：`cann-920-pto-isa/` | 同上 |
| `ASL` | 规范的形式化定义语言；一个 `.asl` 文件包含指令头 JSON、NDF 契约块、DOC 函数块 | [SPEC]；第 16 章 §16.3 |
| `NDF` | ASL 中的契约块，用 MUST / MUST NOT 写规范要求 | [SPEC] `TADD.asl`；第 16 章 §16.3.1 |
| `DOC` | ASL 中的函数块，定义 `decode` / `operation` 等函数 | 同上；第 16 章 §16.3.2 |
| `ADR` | Architecture Decision Record，设计决策记录 | [MIRROR] `docs/status/decisions/` |
| `META` | COMMUNITY 快照的元数据目录（含 `doc_version_920.json`） | `cann-920-pto-isa/META/` |
| `SNAPSHOT.json` | 各层快照的版本与 commit 记录 | 各层根目录 |
| `AGENT_PROMPT.md` | 本地材料的写作约定（层级标记、回答契约） | `指令集教材/PTO ISA/AGENT_PROMPT.md` |
| `PTO_INST` | LIB 接口的宏修饰符，标记"这是一个 PTO 指令接口" | [LIB] 各指令页签名 |

## F.2 硬件代际与目标代号

**完整对照表与使用规则见 → 第 14 章 §14.2。** 这里只列代号。

| 代号 | 含义 | 是否有型号对应 |
|---|---|---|
| `A2` | Atlas A2 系列产品（Ascend 910B） | 是（COMMUNITY `doc_version_920.json`） |
| `A3` | Atlas A3 系列产品（Ascend 910C） | 是（同上） |
| `A2A3` | A2/A3 的合写，LIB 中常见 | 部分（材料未明文定义，按 A2/A3 理解） |
| `950` | Ascend 950PR / 950DT | 是（同上） |
| `910` | Atlas 训练系列产品（Ascend 910） | 是（同上） |
| `310p` | Atlas 推理系列产品（Ascend 310P） | 是（同上） |
| `310b` | Atlas 200I/500 A2 推理产品（Ascend 310B） | 是（同上） |
| `A5` | LIB 使用的目标代号；有**两种用法**（实现检查标签 / CPU_SIM 目标架构） | **否**（见第 14 章 §14.2.3） |
| `A6` | LIB 使用的目标代号（`TSHLS`/`TSHL`/`TSHR`/`TSHRS` 的实现检查） | **否** |
| `CPU_SIM` / `CPU sim` / `CPU 模拟器` | CPU 仿真器路径，**不是硬件代际** | 是（是仿真器） |
| `NPU` | 泛指 NPU 目标，未细分代际（7 个页面用作实现检查标题） | 部分 |
| `Costmodel` | LIB 中出现的一个实现检查标签（1 个页面） | **否** |
| `kirin9030` / `kirin9050` | LIB 中出现的目标代号（9 个页面） | **否** |
| `NPU_ARCH 3510` | URMA/RDMA/CCU 要求的架构号 | 部分（材料只给数字） |
| `dav-c310-cube` | A5 上编译纯 cube kernel 用的编译目标名 | **否**（材料只给名字） |

## F.3 片上存储空间与 Tile 位置

| 代号 | 含义 | 出处 |
|---|---|---|
| `GM` | Global Memory，全局内存（片外可寻址） | 第 0 章 §0.8；[MANUAL] 04 |
| `UB` | Unified Buffer；LIB 中也写作"UB（向量流水线）" | [LIB] `TASSIGN_zh.md`；材料中有 "Unified Buffer" 全称 |
| `L1` | Mat Tile 所在的片上存储空间 | [LIB] `TASSIGN_zh.md` |
| `L0A` | Left Tile 所在的片上存储空间 | 同上 |
| `L0B` | Right Tile 所在的片上存储空间 | 同上 |
| `L0C` | Acc Tile（累加器）所在的片上存储空间 | 同上 |
| `Bias` | Bias Tile 所在的存储空间 | 同上 |
| `FBuffer` | Scaling Tile 所在的存储空间 | 同上 |
| `Vec` / `Mat` / `Left` / `Right` / `Acc` / `Bias` / `Scaling` / `Ctrl` | Tile 的位置-意图角色（`TileType` 枚举值） | [LIB] `TASSIGN_zh.md`；第 1 章 §1.2.1 |
| `loc=` | IR 类型中表示位置空间的属性 | [COMMUNITY] IR 页面；第 13 章 §13.4.1 |

**容量与对齐**见 → 第 11A 章 §11A.2.3。

## F.4 执行单元与流水线

| 代号 | 含义 | 出处 |
|---|---|---|
| `Cube` / `AIC` | 矩阵计算执行部件；COMMUNITY 写作"Cube（AIC）" | [COMMUNITY] `cv_pipe.md`；第 1 章 §1.6 |
| `Vector` / `AIV` | 逐元素/归约/搬运执行部件；COMMUNITY 写作"Vector（AIV）" | 同上 |
| `scalar` / `fix` | 控制、地址计算、辅助计算、部分同步 | 第 1 章 §1.6 |
| `memory` | 全局与片上搬运 | 同上 |
| `MTE` / `MTE1` / `MTE2` | 搬运流水线名。LIB 中出现 `MTE (copy_gm_to_ubuf)`、`PIPE_MTE2`、`MTE1 同步` | [LIB] 多页；第 5 章 §5.6 |
| `PIPE_MTE2` | 搬运流水线（GM→UB）的具体名字，出现在 MGATHER 显式握手示例 | [LIB] `MGATHER_zh.md` |
| `PIPE_V` | 向量流水线的具体名字 | 同上 |
| `EVENT_ID0` | 事件编号；具体可用编号由实现定义 | 同上 |
| `PE` | Processing Element，参与块执行的逻辑处理单元 | [MIRROR] `docs/block/operands/B.IOT.md` |
| `PE_MASK` | PE 参与模式；`B.IOT` 的一条记录里所有 Tile 共用一个 PE_MASK，零 mask 是严格 no-op | [MIRROR] `B.IOT.md`；`TADD.md` |
| `FFTS` | `SYNCALL` Hard 模式使用的硬件旗标机制 | [LIB] `SYNCALL_zh.md`（材料未给全称） |
| `SFU` | 特殊功能单元；`TSORT32` 的底层 SFU 指令是 `VBS32`（`vbitsort`） | [LIB] `TSORT32_zh.md` |
| `VBS32` | `vbitsort`，32 元素块排序的底层指令 | 同上 |
| `dcci` / `dsb` | barrier 前后跨核读写 GM 时需要自行执行的指令；`SYNCALL` 不替代它们 | [LIB] `SYNCALL_zh.md`（材料未给全称） |

## F.5 布局与编码

| 代号 | 含义 | 出处 |
|---|---|---|
| `ND` | 一种张量布局（LIB 的 TLOAD/TSTORE 布局对中出现） | [LIB] `TLOAD_zh.md`、`TSTORE_zh.md` |
| `DN` | 另一种张量布局 | 同上 |
| `NZ` | 分形相关的布局 | 同上 |
| `ZN` | 布局对中出现的变体（Mat 路径 ND→NZ、DN→ZN） | [LIB] `TLOAD_zh.md` |
| `NC1HWC0` / `NDC1HWC0` / `NHWC` / `NCHW` / `NCDHW` | `TSTORE_FP` 等页面出现的布局名 | [LIB] `TSTORE_FP_zh.md` |
| `RowMajor` / `ColMajor` | 块布局（`BLayout` 枚举值）；IR 中为 `blayout=row_major`/`col_major` | 第 3 章 §3.5；第 13 章 §13.4.1 |
| `NoneBox` | 存储布局（`SLayout` 枚举值）；IR 中为 `slayout=none_box` | 第 13 章 §13.4.1 |
| `SFractal` | 分形布局属性；TMATMUL 950 约束中出现 `SFractal == RowMajor`/`ColMajor` | [LIB] `TMATMUL_zh.md` |
| `fractal=` | IR 类型中的分形粒度属性（`512`/`1024`） | 第 13 章 §13.4.1 |
| `CUBE_M16` / `CUBE_M32` | TADD 显式 Layout 的两个合法选择 | [MIRROR] `TADD.md` |
| `CUBE_N8` | TADD 的非法布局 | 同上 |
| `NORM` | TADD 省略 `B.DATR` 时的默认 Layout（= RowMajor） | 同上 |
| `pad=` | IR 类型中的填充值属性 | 第 13 章 §13.4.1 |

## F.6 Block 与 bundle 字段

**完整解释见 → 第 7B 章 §7B.4。**

| 代号 | 含义 | 出处 |
|---|---|---|
| `BSTART` | 块起始命令；`BSTART.VEC` 开启一个 VEC 块并选定操作 | [MIRROR] `docs/block/encoding/C.BSTART*.md` |
| `BSTOP` | 块结束命令 | 同上 |
| `B.DATR` | Block Data Attributes：锁存本块操作要读的数据属性，不改变状态 | [MIRROR] `docs/block/attributes/B.DATR.md` |
| `B.DIM` | 写一个 bundle-local 维度寄存器 `LB0`/`LB1`/`LB2` | [MIRROR] `docs/block/attributes/B.DIM.md` |
| `B.IOT` | 把 Local Tile 绑定到当前块的操作；自身不执行 | [MIRROR] `docs/block/operands/B.IOT.md` |
| `B.IOR` / `B.IOS` | 另外两类操作数绑定命令；TADD 不接受（出现即 `Fault_TileLegality`） | [MIRROR] `TADD.md` |
| `B.ASSEMBLE` / `B.SUBVIEW` | 修改范围组的头部命令 | [MIRROR] `docs/block/operands/` |
| `LB0` / `LB1` / `LB2` | bundle-local 维度寄存器；**含义由操作 schema 决定**（TADD 读作 ValidCol/ValidRow/Col） | [MIRROR] `B.DIM.md`、`docs/block/model/schema/dimensions.md` |
| `TSize` | 目的 Tile 的容量编码；TADD 的目的物理 Rows 由 `TSize`、`Col`、`DataType` 推导 | [MIRROR] `TADD.asl` |
| `TEPL` | TADD 所属的编码族；`BSTART.VEC` Mode 0 Function 0（TEPL selector `0x000`） | [MIRROR] `TADD.md`、`TADD.asl` |
| `selector` / `mode` / `function` | 选择器编码的三个字段，共同选定一个块操作 | [MIRROR] `TADD.md` |
| `funct3` | `B.IOT` 中选择源生命周期（reuse / last-use）的字段 | [MIRROR] `B.IOT.md` |
| `T#1` / `T#2` | 相对选择器：`T#1` 是最新 T 代，`T#2` 是次新 | [MIRROR] `B.IOT.md` |
| `SizeCode` | 容量编码；`B.IOT` 处理器先检查 SizeCode 编码 | 同上 |

## F.7 数据格式

### F.7.1 位域布局（已核实）

来源：[MIRROR] `pto-spec-v0.59.1.0/docs/arch/data-types/formats/*.md`（中文版同路径前缀）。

| 格式 | carrier | lane | lanes/carrier | 符号位 | 指数位 | 尾数位 | 指数偏置 | 备注 |
|---|---:|---:|---:|---|---|---|---:|---|
| `FP64` | 64 | 64 | 1 | 1 @ 63 | 11（62:52） | 52（51:0） | 1023 | |
| `FP32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 23（22:0） | 127 | |
| `TF32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 10（22:13） | 127 | 另有 13 个必须为 0 的低位 |
| `HF32` | 32 | 32 | 1 | 1 @ 31 | 8（30:23） | 11（22:12） | 127 | 另有 12 个必须为 0 的低位 |
| `FP16` | 16 | 16 | 1 | 1 @ 15 | 5（14:10） | 10（9:0） | 15 | |
| `BF16` | 16 | 16 | 1 | 1 @ 15 | 8（14:7） | 7（6:0） | 127 | 与 FP32 同指数宽度 |
| `E4M3` | 8 | 8 | 1 | 1 @ 7 | 4（6:3） | 3（2:0） | 7 | |
| `E5M2` | 8 | 8 | 1 | 1 @ 7 | 5（6:2） | 2（1:0） | 15 | |
| `E2M1X2` | 8 | 4 | 2 | 1 @ 3 | 2（2:1） | 1（0:0） | 1 | 4 位 lane，每 carrier 打包两个 |
| `E1M2X2` | 8 | 4 | 2 | 1 @ 3 | 0 | 3（2:0） | 0 | 无指数位 |
| `E8M0` | 8 | 8 | 1 | 无 | 8（7:0） | 无 | 127 | 缩放格式，不是普通浮点 |
| `HiF8` | 8 | 8 | 1 | — | 0–4 | 1–3 | 无固定偏置 | 点域解码 |

整数类型 `S64`/`S32`/`S16`/`S8`/`U64`/`U32`/`U16`/`U8` 见 [MIRROR] `docs/arch/data-types/integer.md`。

### F.7.2 术语

| 代号 | 含义 | 出处 |
|---|---|---|
| `carrier` | 存放一个或多个逻辑 lane 的物理位宽 | [MIRROR] 各格式页面 |
| `lane` | 逻辑元素位宽 | 同上 |
| `MX` | Microscaling，每 32 个元素共享一个指数的量化格式族 | 第 10 章 §10.5.1；[MIRROR] `docs/arch/features/mx-formats.md` |
| `MXFP8` / `MXFP4` | MX 格式的两个具体目标格式（`e4m3` / `e2m1`） | 第 10 章 §10.5.1 |
| `INT8` | 8 位整数；`TQUANT` 的仿射量化目标 | 第 10 章 §10.5.2 |

### F.7.3 三条容易踩的结论

1. **"类型被接受"≠"该类型有定义的元素结果"**。TADD 接受 `TF32`/`HF32`/`E4M3`/`E5M2`，但其浮点逐元素算术 profile 只对 `FP64`/`FP32`/`FP16`/`BF16` 给出元素结果。
2. **`TF32`/`HF32` 不是"32 位容器里的 32 位浮点"**。它们用 32 位 carrier 但只有 10/11 位尾数，低位必须为 0。
3. **`E8M0` 不是数值类型**。8 位全是指数，无符号位与尾数位，用于缩放。

## F.8 同步、顺序与内存

| 代号 | 含义 | 出处 |
|---|---|---|
| `RAW` | Read After Write = **写后读**：后面的读依赖前面的写（真依赖） | 第 5 章 §5.2 |
| `WAR` | Write After Read = **读后写**：后面的写不能覆盖前面未读完的数据（反依赖） | 同上 |
| `WAW` | Write After Write = **写后写**：两次写之间的顺序必须确定 | 同上 |
| `C2V` / `V2C` | CV Pipe 的两个数据流方向（Cube→Vector / Vector→Cube） | [COMMUNITY] `cv_pipe.md` |
| `split` / `nosplit` | CV Pipe 条目的两种语义；两侧必须一致 | 同上 |
| `push` / `pop` / `free` | CV Pipe 条目的三个生命周期动作 | 同上；第 11A 章 §11A.1.3 |
| `PTO-RC` | 形式化内存顺序模型的名称；候选执行是否被"允许"由它判定 | [MIRROR] `docs/arch/memory-model/ordering.md`；第 17 章 §17.9 |
| `coherence` | 同一内存位置上的读写顺序关系 | 同上 |
| `reads-from` | 某个读从哪一次写取值 | 同上 |
| `synchronizes-with` | 同步操作之间建立的顺序关系 | 同上 |
| `preserved program order` | 程序顺序中被保留的部分 | 同上 |

## F.9 通信与引擎

| 代号 | 含义 | 出处 |
|---|---|---|
| `TPUT` / `TGET` | 远程写 / 远程读，经 UB staging | [LIB] `docs/isa/comm/`；第 11B 章 |
| `TGET_ASYNC` | 异步远程读，立即返回 `AsyncEvent` | [LIB] `TGET_ASYNC_zh.md` |
| `AsyncSession` | 异步 DMA 调用共享的引擎无关会话对象；`BuildAsyncSession<engine>()` 构建一次 | 同上 |
| `AsyncEvent` | 异步调用返回的事件句柄；必须显式等待 | 同上 |
| `DMA` | Direct Memory Access，异步传输引擎类别；`DmaEngine` 是其枚举 | [LIB] `TGET_ASYNC_zh.md`（材料未给 `DMA` 全称） |
| `DmaEngine` | 异步 DMA 引擎枚举：`SDMA`（默认）/ `URMA` / `RDMA` | 同上 |
| `SDMA` | 默认 DMA 引擎；**仅支持扁平连续的一维 tensor** | 同上（材料未给全称） |
| `URMA` / `RDMA` | 仅 Ascend 950PR/950DT（NPU_ARCH 3510）；URMA 要求 CANN Toolkit ≥ 9.1.0 | 同上（材料未给全称） |
| `CollEngine` | 集合通信引擎枚举：`AIV`（默认）/ `CCU` | [LIB] `TBROADCAST_zh.md`、`TREDUCE_zh.md` |
| `CCU` | 集合通信引擎之一（950，NPU_ARCH 3510）；需要宿主侧注册/启动 CCU kernel | 同上（材料未给全称） |
| `TBROADCAST` / `TREDUCE` | 广播 / 归约集合通信；**只有根节点执行** | 同上 |
| `ParallelGroup` | 集合通信中指向各 rank 远端缓冲区的张量组 | 同上 |
| `AtomicNone` / `AtomicAdd` | `TPUT`/`TSTORE` 的原子类型取值 | [LIB] `TPUT_zh.md`；规范依据 [MIRROR] `docs/tile/model/memory/atomics.md` |

## F.10 编程模型与接口

| 代号 | 含义 | 出处 |
|---|---|---|
| `SPMD` | Single Program, Multiple Data：所有 block 运行同一入口 | 第 2 章 §2.4.2 |
| `MPMD` | Multiple Program, Multiple Data：不同执行资源执行不同程序阶段 | 第 2 章 §2.4.3 |
| `block_idx` / `subblock_idx` | 逻辑 block 编号 / block 内更细粒度的执行参与者编号 | 第 2 章；[COMMUNITY] `execution_model.md` |
| `get_block_idx()` / `get_subblockid()` / `get_subblockdim()` | C++ 侧取 block/subblock 身份的接口 | [COMMUNITY] `execution_model.md` |
| `pto.get_block_idx` / `pto.get_subblock_idx` / `pto.get_subblock_num` / `pto.get_block_num` | 对应的 IR 操作 | [COMMUNITY] `ir/runtime_and_debug_ops.md` |
| `DPS` | Destination-Passing Style：结果写入 `outs(...)`，不产生 SSA 返回值 | 第 13 章 §13.6 |
| `SSA` | Static Single Assignment：每个值只定义一次 | 第 13 章；第 17 章 §17.2 |
| `MLIR` | IR 的文本装配语法载体 | 第 13 章 |
| `ins(...)` / `outs(...)` | IR 操作的输入 / 输出操作数列表 | 第 2 章 §2.4.1；第 13 章 |
| `!pto.tile_buf<...>` | Tile 的 IR 类型 | 第 13 章 §13.4.1 |
| `!pto.tensor_view<...>` | 全局张量视图的 IR 类型 | 第 4 章 §4.2 |
| `!pto.partition_tensor_view<...>` | 张量分区的 IR 类型 | 同上 |
| `!pto.ptr<T>` | 全局地址入口的 IR 类型 | 同上 |
| `__gm__` | C++ 中标记全局内存指针的修饰符 | 第 4 章 §4.2.1 |
| `Auto` / `Manual` | 两种编程风格 | 第 1 章 §1.2；第 12 章 |
| `__PTO_AUTO__` | 编译宏；定义后 `TASSIGN(tile, addr)` 与 `SYNCALL` 变为空操作 | [LIB] `TASSIGN_zh.md`、`SYNCALL_zh.md` |
| `RecordEvent` | C++ 计算/搬运接口的返回类型 | 第 7A 章 §7A.4 |
| `WaitEvents...` | C++ 接口的可变尾参，用于传入等待事件 | 同上 |
| `kernel_kind` | IR 中标记执行域的函数属性 | 第 2 章 §2.4.1 |
| `pto.section.cube` / `pto.section.vector` | IR 中显式标记执行域的操作 | 同上 |

## F.11 Tile 类型参数与指令参数

| 代号 | 含义 | 出处 |
|---|---|---|
| `TileType` | Tile 位置枚举：`Vec`/`Mat`/`Left`/`Right`/`Acc`/`Bias`/`Scaling`/`Ctrl` | 第 11A 章 §11A.2.3 |
| `BLayout` | 块布局枚举：`RowMajor`/`ColMajor` | 第 3 章 §3.5 |
| `SLayout` | 存储布局枚举：`NoneBox`/`RowMajor`/… | 第 13 章 §13.4.1 |
| `SFractalSize` | 分形粒度模板参数 | 同上 |
| `PadVal` / `PadValue` | 填充值：`Zero`/`Max`/`Min`/`Null` | 第 3 章；第 7B 章 §7B.3 |
| `Rows` / `Cols` | 物理形状 | 第 3 章 §3.5 |
| `ValidRow` / `ValidCol` | 有效形状模板参数；`-1` 表示动态 | 第 3 章 §3.5；第 7A 章 §7A.5.2 |
| `GetValidRow()` / `GetValidCol()` | 运行时取有效行列 | 第 3 章 §3.5 |
| `Rv` / `Cv` | 有效行数 / 有效列数的标准记号 | 第 3 章 §3.6 |
| `CompactMode` | TMATMUL 累加器步幅约束中的条件项（`CompactMode::Null`） | [LIB] `TMATMUL_zh.md` |
| `AccPhase` | TMATMUL 的累加阶段模板参数 | 同上 |
| `Coalesce` | MGATHER 的合并方式：`Row` / `Element` | [LIB] `MGATHER_zh.md` |
| `GatherOOB` | MGATHER 的越界策略：`Clamp` / `Wrap` / `Undefined` | 同上 |
| `RoundMode` | TCVT 的舍入模式（如 `CAST_RINT`） | [LIB] `TCVT_zh.md` |
| `SaturationMode` | TCVT 的饱和模式（`OFF` 等） | 同上 |
| `SyncCoreType` | SYNCALL 的参与者集合：`AIVOnly`/`AICOnly`/`Mix` | [LIB] `SYNCALL_zh.md` |
| `SyncAllMode` | SYNCALL 的实现路径：`Hard`/`Soft` | 同上 |
| `ConvTile` | Tile 的一种（含卷积相关配置） | [LIB] `TASSIGN_zh.md` |

## F.12 工具链、验证与诊断

| 代号 | 含义 | 出处 |
|---|---|---|
| `AS` | 用于验证与变换的强类型结构化表示 | [MANUAL] 08 §8.3；第 17 章 §17.2 |
| `结构验证器` | 目标无关的 schema/类型/属性验证 | [MANUAL] 08 §8.4；第 17 章 §17.3 |
| `目标合法性验证器` | 按后端画像检查 dtype/layout/location/shape | 同上 |
| `后端画像` | 后端对外声明的能力契约 | [MANUAL] 11 §11.2；第 14 章 §14.1.1 |
| `Level 0`–`Level 3` | 一致性等级：解析/形态、指令族合法性、指令语义、跨层稳定性 | [MANUAL] 11 §11.5；第 17 章 §17.6.2 |
| `PARSE_*` | 解析诊断类别（token 形态、文法、字面量/属性语法） | [MANUAL] 附录 C §C.3.1 |
| `STRUCT_*` | 结构诊断类别（元数、必需属性、类型类别） | [MANUAL] 附录 C §C.3.2 |
| `LEGAL_*` | 合法性诊断类别（不支持的 dtype/layout/location/shape、模式组合、指令变体） | [MANUAL] 附录 C §C.3.3 |
| `Fault_TileLegality` | Tile 合法性故障（操作数/编码/形状/类型不合法） | [MIRROR] `TADD.md`；第 7B 章 |
| `Fault_BundleControl` | 束控制故障（头部命令位置或次数违规） | [MIRROR] `B.DATR.md`；第 7B 章 |
| `SA-0351`–`SA-0354` | `TASSIGN` 形式 2 的四个 `static_assert` 断言 ID | [LIB] `TASSIGN_zh.md` |
| `Costmodel` | LIB 中的一个实现检查标签 | [LIB]（1 个页面） |

## F.13 指令族分类的三套说法

| 出处 | 分类数 | 分类 |
|---|---:|---|
| [MANUAL] `06-instructions_zh.md` §6.2 | 8 | 同步与资源绑定；Tile-Tile 逐元素；Tile-标量与 Tile-立即数；轴归约与扩展；内存操作；矩阵乘与 GEMV；数据搬运与布局变换；不规则/复杂操作 |
| [LIB] `docs/isa/README_zh.md`（附录 B 采用） | 10 | 同步；手动/资源绑定；逐元素（Tile-Tile）；Tile-标量/Tile-立即数；轴归约/扩展；内存（GM↔Tile）；矩阵乘；数据搬运/布局；复杂指令；核间通信 |
| [MANUAL] `01-overview_zh.md` §1.5 | 7 | 同步与资源绑定；逐元素与标量/Tile 运算；归约/扩展；内存搬运与索引内存操作；矩阵/向量矩阵运算；布局与数据搬运变换；不规则与复杂操作 |

**注意**：**核间通信（`TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`）只在 LIB 的 10 类中出现**，不在 MANUAL 的 8 族/7 类里。第 11B 章讲的就是这一族。

## F.14 本地材料未给出全称或定义的代号

以下代号在材料中作为**名字**使用，但没有给出英文全称或精确定义。**按原代号引用，不要猜测**：

`FFTS`、`dcci`、`dsb`、`SDMA`、`URMA`、`RDMA`、`CCU`、`SFU`、`MTE`/`MTE1`/`MTE2`、`A5`、`A6`、`kirin9030`、`kirin9050`、`Costmodel`、`NPU_ARCH 3510`、`dav-c310-cube`、`TEPL`、`GPR`、`HiF8`、`E1M2X2`

其中 `A5`/`A6`/`kirin*`/`Costmodel` 的型号对应关系同样缺失，详见 → 第 14 章 §14.2。

## F.16 补充代号与写法约定

以下代号在正文中出现，但不适合归入前面某一类；或属于"写法约定"而非实体代号。

### F.16.1 工具链与版本

| 代号 | 含义 | 出处 |
|---|---|---|
| `CANN` | 昇腾计算架构；本地 COMMUNITY 快照为 CANN 9.2.X（版本码 920）；URMA 要求 CANN Toolkit `>= 9.1.0` | `cann-920-pto-isa/`；[LIB] `TGET_ASYNC_zh.md` |
| `NPU_ARCH` | 架构号；`NPU_ARCH 3510` 对应 Ascend 950PR/950DT，是 URMA/RDMA/CCU 的前置条件 | [LIB] `TGET_ASYNC_zh.md`、`TBROADCAST_zh.md` |
| `SVG` | 教材配图的文件格式；`figures/` 下全部为 SVG | 本书 |

### F.16.2 指令名与变体后缀

| 代号 | 含义 | 出处 |
|---|---|---|
| `GEMM` | 矩阵乘矩阵并产生累加器/输出 Tile | 第 10 章；附录 A |
| `GEMV` | 矩阵乘向量 | 同上；指令名 `TGEMV` |
| `GPU` | 通用 GPU ISA；MANUAL 01 §1.2 用它作对比基准 | [MANUAL] `01-overview_zh.md` §1.2 |
| `MGATHER` / `MSCATTER` | 索引访存指令 | [LIB] `MGATHER_zh.md`、`MSCATTER_zh.md` |
| `MGATHER_<OP>` / `MSCATTER_<OP>` | 索引访存的原子/归约变体。`<OP>` 取值：`ADD`、`AND`、`CAS`、`DEC`、`EXCH`、`INC`、`MASK`、`MAX`、`MIN`、`OR`、`XOR`、`POPC`（MSCATTER 侧） | [MIRROR] `docs/tile/memory-and-data-movement/irregular/` |
| `FMATRIX` | 为类 IMG2COL 操作设置的寄存器；对应指令 `SETFMATRIX` | [LIB] `SETFMATRIX_zh.md` |
| `IMG2COL` | 图像到列的变换；对应指令 `TIMG2COL`、`SET_IMG2COL_PADDING`、`SET_IMG2COL_RPT` | [LIB] 对应页面 |
| `TCI` / `TTRI` / `TRANDOM` / `TPRINT` | 初始化（常量/三角）、随机数、调试打印 | [LIB] 对应页面；附录 B |
| `TOR` / `TAND` / `TXOR` / `TNOT` | 逐元素按位或/与/异或/取反 | [LIB] 对应页面；附录 B |
| `TABS` / `TNEG` / `TEXP` / `TLOG` / `TPOW` / `TREM` / `TSQRT` / `TRSQRT` / `TRECIP` | 单目与超越函数 | 同上 |

### F.16.3 Tile 位置与布局的大写写法

正文中有时用大写形式指代 Tile 位置或布局，它们与 §F.3、§F.5 的枚举值是同一批东西，只是大小写不同：

| 大写写法 | 对应枚举值 | 含义 |
|---|---|---|
| `VEC` / `Vec` | `TileType::Vec` | 向量位置（UB） |
| `MAT` / `Mat` | `TileType::Mat` | 矩阵位置（L1） |
| `LEFT` / `Left` | `TileType::Left` | 左操作数位置（L0A） |
| `RIGHT` / `Right` | `TileType::Right` | 右操作数位置（L0B） |
| `ACC` / `Acc` | `TileType::Acc` | 累加器位置（L0C） |
| `BIAS` / `Bias` | `TileType::Bias` | 偏置位置 |
| `SCALAR` / `scalar` / `fix` | — | 标量/控制执行部件 |
| `CUBE` / `Cube` | — | 矩阵计算执行部件（AIC）；也指 `CUBE_M16`/`CUBE_M32`/`CUBE_N8` 一类布局 |
| `CV` | `CV Pipe` | Cube-Vector 核内通道的简称 |

### F.16.4 Block 命令的片段写法

正文中常把 `B.DATR` 写成 `DATR`、把 `B.IOT` 写成 `IOT`。它们指同一个命令：

| 片段 | 完整命令 | 含义 |
|---|---|---|
| `DATR` | `B.DATR` | 块数据属性 |
| `DIM` | `B.DIM` | 写束内维度寄存器 |
| `IOT` | `B.IOT` | 绑定 Local Tile 操作数 |
| `IOR` | `B.IOR` | 另一类操作数绑定（TADD 不接受） |
| `IOS` | `B.IOS` | 另一类操作数绑定（TADD 不接受） |
| `ASSEMBLE` | `B.ASSEMBLE` | 修改范围组的头部命令 |
| `SUBVIEW` | `B.SUBVIEW` | 同上 |
| `LB` | `LB0`/`LB1`/`LB2` | 束内维度寄存器的泛称 |

### F.16.5 数据格式补充

| 代号 | 含义 | 出处 |
|---|---|---|
| `E2M3` / `E3M2` | 8 位数值格式；`TileNumericEncodingValid` 对 `E3M2` 与 `E2M3` 在 `value[7:6]` 非零时返回 FALSE | [MIRROR] `docs/arch/data-types/formats/{e2m3,e3m2}.md`；`docs/arch/features/mx-formats.md` |
| `S4X2` / `U4X2` / `HiF4X2` | 打包类型：每字节两个四位元素 | [MIRROR] `docs/tile/model/legality/dtype-layout.md` |
| `HiF4X2` | 同上，HiF4 的打包形式 | 同上 |

### F.16.6 指令参数与模式

| 代号 | 含义 | 出处 |
|---|---|---|
| `RINT` | 舍入模式 `RoundMode::CAST_RINT`（最近舍入，中点取偶数） | [LIB] `TCVT_zh.md`；[COMMUNITY] `interface_comparison_zh.md` |
| `MIX` | `SyncCoreType::Mix`（AIC+AIV 参与者集合） | [LIB] `SYNCALL_zh.md` |
| `DYNAMIC` | TMATMUL 累加器步幅约束中的取值之一；出现时不做步幅校验 | [LIB] `TMATMUL_zh.md` |
| `SYNC` | `SYNC.CORE` 标量指令的片段 | [MIRROR] `docs/scalar/sys/SYNC.CORE.md` |
| `SA` | `static_assert` 断言 ID 的前缀（`SA-0351`–`SA-0354`） | [LIB] `TASSIGN_zh.md` |
| `RC` | `PTO-RC` 的片段；形式化内存顺序模型的名称 | [MIRROR] `docs/arch/memory-model/ordering.md` |

### F.16.7 规范关键字

| 代号 | 含义 | 出处 |
|---|---|---|
| `MUST` / `MUST NOT` | 规范性要求（强制） | [SPEC] NDF 契约块；[MANUAL] 各章 |
| `SHOULD` / `SHOULD NOT` | 建议性要求（非强制，但需理由） | [MANUAL] 附录 C §C.2、§C.5 |
| `TRUE` / `FALSE` | ASL 中的布尔字面量 | [SPEC] 各 `.asl` 文件 |
| `INSTR` | 指令文档模板中的占位符（`<INSTR>` = 指令名） | [MANUAL] `appendix-b-instruction-contract-template_zh.md` |

### F.16.8 诊断类别前缀

§F.12 列出了五个诊断类别。**正文中有时省略末尾的 `*`**，例如写 `PARSE_` 而不是 `PARSE_*`。两者指同一类：

| 完整形式 | 简写 | 含义 |
|---|---|---|
| `PARSE_*` | `PARSE_` | 解析诊断 |
| `STRUCT_*` | `STRUCT_` | 结构诊断 |
| `LEGAL_*` | `LEGAL_` | 合法性诊断 |
| `ORDER_*` | `ORDER_` | 顺序诊断 |
| `BCODE_*` | `BCODE_` | 字节码诊断 |

### F.16.9 非缩写（避免误查）

以下 token 会在正文出现，但**不是缩写**，不要来本附录查：

| token | 实际是什么 |
|---|---|
| `GT` | 第 4 章示例中的 C++ 类型别名（`using GT = pto::GlobalTensor<...>`） |
| `CN` | 路径 `zh-CN` 的一部分（中文语言代码） |
| `TileT` / `SrcT` / `DstT` / `TmpT` | 示例中的 C++ 类型别名 |

## F.17 维护说明

新增缩写时：
1. 先在本地材料中确认它的含义与出处；材料未给全称就写"本地材料未给出全称"。
2. 保持"代号—含义—出处"三列格式。
3. 如果同一个代号有多种用法（如 `A5`），必须把每种用法单列一行并注明差异。
4. 本附录与附录 A（术语表）分工：附录 A 收**概念**，本附录收**代号与缩写**。
