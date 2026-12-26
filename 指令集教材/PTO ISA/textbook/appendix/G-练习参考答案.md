# 附录 G 练习参考答案

## G.0 使用说明

1. **先自己做，再对照**。直接看答案会跳过最有价值的推理过程。
2. **答案给的是"要点 + 依据"，不是完整作文**。如果你的答案比这里更详细，说明你查得更深，是好事。
3. **每条都带依据路径**。如果你认为答案有误，先回到路径核对，再来挑战。
4. **"本地材料未覆盖"是合法答案**。材料没写就写没写，不要用常识补全。
5. **本附录覆盖全书 303 道编号练习题 + 6 道非编号练习题**。

答案标记约定：

- `[架构]` = 架构契约，来自 [SPEC]/[MIRROR]
- `[实现]` = 实现约定，来自 [LIB]
- `[代际]` = 硬件代际约束，来自 [LIB] 实现检查或 [COMMUNITY]
- `[未覆盖]` = 本地材料未覆盖

---

## 第 1 章 PTO 是什么

### 概念题

**1. 用三句话解释 PTO 的四条设计目标。**

- 目标一与二：PTO 是虚拟 ISA，要在硬件代际演进中提供**稳定架构契约**，并**以 Tile 为中心定义语义、显式定义有效区域行为**。
- 目标三：PTO 明确区分**架构定义**与**实现定义**，避免把后端选择当成架构保证。
- 目标四：PTO 在**内建接口、IR 与后端代码生成之间建立可验证桥接**，让同一条指令在三个层次上语义对应。

依据：[MANUAL] `01-overview_zh.md` §1.1。

**2. 为什么"有效区域优先"对 Tile 编程特别重要？如果一条指令不说明有效区域，会带来什么问题？**

- Tile 是固定大小的数据块，但一次计算往往只覆盖其中一部分。如果不说明覆盖范围，"算出来的值"就没有定义边界。
- 不说明有效区域的后果：读者无法判断哪些元素有语义、哪些是填充；跨后端时填充行为可能不同，程序变成不可移植。
- 补充：PTO 的做法是"语义仅在有效域内定义，域外默认未指定"。

依据：[MANUAL] `03-state-and-types_zh.md` §3.5；[LIB] `conventions_zh.md`。

**3. 架构层定义什么、不定义什么？各举两个例子。**

- **定义**：① 有效区域内可观察的指令结果（例：TADD 在有效区域内逐元素相加）；② 必须满足的顺序与同步语义（例：事件建立的顺序点、内存可见性）。
- **不定义**：① 微架构调度细节（例：后端按什么启发式排流水线）；② 片上布局的具体实现（例：Tile 在 UB 里怎么摆）。

依据：[MANUAL] `01-overview_zh.md` §1.3。

### 代码阅读

打开 `pto-isa-v9.2.2/docs/isa/TADD_zh.md`：

**1. 哪一部分是 C++ 内建接口？**

`## C++内建接口` 小节，给出 `TADD` 的模板函数签名。`[实现]`

**2. 哪一部分是"实现检查"，也就是硬件代际约束？**

`## 约束` 小节中按代际分组的"实现检查"段（Atlas A2/A3、Ascend 950PR/950DT、CPU_SIM）。`[代际]`

**3. 哪一部分是数学语义？**

`## 数学语义` 小节：`对每个元素 (i, j) 在有效区域内：dst[i,j] = src0[i,j] + src1[i,j]`。`[实现]`（LIB 的表述；架构层对应表述在 [MIRROR]）

### 纸面实验

**一个 Tile 物理形状 16×16、有效区域 8×8。执行 TADD 后，哪些位置的 `dst` 有定义？哪些没有定义？如果指令没有声明有效区域外的填充行为，应该假设那些位置是什么？**

- 有效区域内（8×8 = 64 个元素）：有定义，等于对应源元素之和。
- 有效区域外（256 − 64 = 192 个元素）：**没有定义**。
- 如果指令没声明填充行为，**必须假设为未指定（unspecified）**，不能假设是 0、不能假设保留原值。

依据：[MANUAL] `03-state-and-types_zh.md` §3.5；[LIB] `conventions_zh.md`（"有效区域外的元素是未指定的，除非指令显式说明（不要假设它们被清零或保留）"）。完整填充语义见 → 第 7B 章 §7B.3。

### 规范溯源

打开 `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`：

**1. `GENERATED FROM` 指向哪个 ASL 文件？**

`asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`。

**2. `Normative ASL source` 指向哪个路径？**

同一条路径：`asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`。两者一致说明这个镜像页面完整派生自该 ASL 单元。

**3. 页面中的 `Reader guide` 是规范性内容还是非规范性解释？**

**非规范性解释**。页面在 `Reader guide` 开头明确写："**Non-normative explanation.** Exact behavior remains owned by the ASL source and generated contract on this page."

依据：[MIRROR] `TADD.md` `Reader guide`。

---

## 第 2 章 执行模型

### 概念题

**1. Host、Device、Core 各自负责什么？为什么 Host 不直接执行 Tile 计算？**

- **Host**：准备负载、提交执行、管理全局资源（构造/加载程序、触发编译/缓存、准备 kernel 参数与全局内存对象、提交任务并等待完成）。
- **Device**：在执行资源间调度 Tile 程序，把工作拆成多个 tile block，可以并行、乱序、映射到不同资源。
- **Core**：执行 Tile/标量指令和同步原语，是最小的逻辑执行代理。
- Host 不直接算 Tile，是因为 Tile 计算发生在片上执行资源上；Host 的职责边界是"送什么程序、带什么参数、什么时候提交"。三个代理是**逻辑概念**，不要求每个芯片都长成这三层。

依据：[MANUAL] `02-machine-model_zh.md` §2.2；[COMMUNITY] `programming_model/machine_model.md`。

**2. 为什么独立 block 可以乱序执行，但程序仍然能保持正确？**

因为 PTO 保证的是**可观察语义不被破坏**，而不是固定调度顺序。独立 block 之间没有数据依赖、没有事件依赖、没有显式同步，所以重排不改变任何可观察结果；只有存在依赖的地方才必须有序。

依据：[MANUAL] `02-machine-model_zh.md` §2.4；[COMMUNITY] `programming_model/execution_model.md`。

**3. 文本顺序、数据依赖顺序、同步顺序有什么区别？各举一个例子。**

- **文本顺序**：你写代码的顺序。例：`TADD(a,...); TADD(b,...)` 两行相邻。
- **数据依赖顺序**：值的使用关系、buffer 读写关系形成的顺序。例：`TLOAD(t, gm)` 写 `t`，`TADD(dst, t, s)` 读 `t` → 后者依赖前者。
- **同步顺序**：显式同步建立的更强顺序边界。例：`set_flag(PIPE_MTE2, PIPE_V, EVENT_ID0); wait_flag(...)` 在两条流水线之间建立顺序点。

关键：文本相邻 ≠ 执行有序。

依据：[COMMUNITY] `programming_model/execution_model.md`；第 2 章 §2.5。

### 代码阅读

**1. 如果 `bid = 3`、`tile_rows = 16`，`base` 是多少？**

`base = 3 * 16 = 48`。

**2. 这段代码假设了 block 之间怎样的数据划分方式？**

假设**连续行分块**：block `i` 负责从第 `i * tile_rows` 行开始的连续 `tile_rows` 行。即每个 block 处理一块连续的、不重叠的行区间。

**3. 如果要进一步在一个 block 内区分 subblock，你会使用哪个接口？**

C++ 侧用 `get_subblockid()` / `get_subblockdim()`；IR 侧对应 `pto.get_subblock_idx` / `pto.get_subblock_num`。

依据：[COMMUNITY] `programming_model/execution_model.md`；`ir/runtime_and_debug_ops.md`。

### 纸面实验

**4 个 tile block 彼此无数据依赖。Device 是否可以只先执行 block 2 和 block 3，再执行 block 0 和 block 1？为什么？如果 block 1 需要读取 block 0 的结果，这个重排还能发生吗？**

- **可以**。四个 block 之间没有数据依赖、没有事件依赖、没有显式同步，PTO 只承诺可观察语义不被破坏，不承诺调度顺序。
- **如果 block 1 需要读 block 0 的结果，则不能重排到 block 0 之前**。这形成了数据依赖（RAW），必须满足 happens-before 关系。

依据：[MANUAL] `02-machine-model_zh.md` §2.4；[COMMUNITY] `execution_model.md`。

### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/02-machine-model_zh.md`：

**1. 三个概念代理的定义** → §2.2（Host machine / Device machine / Core machine）。

**2. 架构可见顺序域的三个层次** → §2.5：程序顺序域、事件/同步域、内存可见性域。

**3. 实现定义边界包含哪些内容** → §2.7：调度启发策略、流水线占用与发射细节、内部缓冲与临时放置、后端支持子集的合法性约束。

**再比较 `cann-920-pto-isa/docs/programming_model/machine_model.md` 对 Host 职责的描述与 MANUAL 的互补关系**：

- MANUAL 给出的是**架构层的抽象三分**（准备/调度/执行）；
- COMMUNITY 给出的是**更具体的职责清单**（构造或加载程序、触发编译/缓存、准备 kernel 参数与全局内存对象、组织 tile 图/任务图、向一个或多个设备实例提交任务并等待完成），并明确"Host 视角不要求文档规定统一的宿主 API；它强调的是职责边界"。
- 两者互补：MANUAL 定边界，COMMUNITY 列动作。

---

## 第 3 章 状态、类型与有效区域

### 概念题

**1. 架构状态包含哪四类对象？为什么后端临时状态通常不在架构状态里？**

四类：① Tile 值及其元数据；② 标量值与立即数属性；③ 全局内存视图与地址；④ 同步/事件相关的可见顺序状态。

后端临时状态（如 C++ 临时变量、寄存器分配、缓存位置）不在架构状态里，因为它们不影响架构可观察行为；**但如果副作用影响可观察结果，就必须被架构语义约束**。

依据：[MANUAL] `03-state-and-types_zh.md` §3.2。

**2. Tile 合法性的四个维度是什么？各举一个可能导致非法的例子。**

| 维度 | 非法例子 |
|---|---|
| 元素类型（dtype） | TADD 的三个操作数元素类型不同 |
| 形状与有效区域兼容性 | `src1` 的运行时有效列比 `dst` 少一列 |
| 位置-意图角色 | TMATMUL 的 A 不是 `Left` 位置 |
| 布局与对齐约束 | A2/A3 上 TADD 用列主序 Tile |

依据：[MANUAL] `03-state-and-types_zh.md` §3.4；[LIB] `TADD_zh.md`、`TMATMUL_zh.md`。

**3. 为什么"有效区域外未指定"比"有效区域外清零"更常见？**

**本题在本地材料中找不到依据。**

材料只规定"语义定义仅作用于声明的有效域索引；有效域之外的值，在未明确说明时为未指定"，并说明 TADD 默认 `PadValue=Null`（未定义）、显式 `Zero/Max/Min` 才是已定义填充。**材料没有讨论"哪种更常见"，也没有给出统计或设计理由。**

正确处理：写"本地材料未覆盖'更常见'的判断"，并说明需要补充哪一层（设计文档或实现统计）。如果你想回答，可以从"未指定让后端自由优化"这一角度推测，但必须标注为推测而非材料结论。

依据缺口：[MANUAL] `03-state-and-types_zh.md` §3.5；[MIRROR] `TADD.md` `State effects`——两处都只给规则，不给频度。

### 代码阅读

阅读 `pto-isa-v9.2.2/docs/isa/TADD_zh.md`：

**1. 迭代域用的是哪个 Tile 的有效行列？**

`dst.GetValidRow()` / `dst.GetValidCol()`。

**2. 三个操作数是否必须使用相同的 C++ Tile 类型？**

**不必须**。页面明确允许 `dst`、`src0`、`src1` 使用不同的 C++ Tile 类型，包括不同的静态或动态 `ValidRow`/`ValidCol` 模板参数；前提是三者元素类型相同。

**3. 运行时有效行列数不匹配会发生什么？**

A2A3、A5 和 CPU_SIM 都要求三个操作数的运行时有效行列数完全相同，**不匹配时触发断言失败**。

依据：[LIB] `TADD_zh.md` "有效区域"段。

### 纸面实验

**1. 一个 RowMajor Tile 物理形状 `[64, 4]`、有效形状 `[64, 1]`、元素类型 64 位。第 3 行的结果元素偏移是多少？**

**索引约定：从 0 开始**（本章 §3.5.1 的例子用偏移 `0, 4, 8, ...` 说明第 0、1、2 行）。

- RowMajor 的步长是 `(Cols, 1) = (4, 1)`；
- `offset(i, j) = i * RowStride + j * ColStride = i * 4 + j * 1`；
- 第 3 行（`i = 3`）、第 0 列（`j = 0`）：`offset = 3 * 4 + 0 = 12`。

**易错点**：如果误把"有效列数 1"当成物理步长，会得到 `3 * 1 = 3`，导致结果写到相邻位置。

依据：[LIB] `conventions_zh.md`。

**2. 一个 8×64 的 FP32 Tile，有效区域 7×60，填充 `Zero`。执行 TADD 后，有多少个元素被定义为 0？如果填充是 `Null`，有多少个元素有定义？**

- 物理元素总数：`8 × 64 = 512`；
- 有效元素数：`7 × 60 = 420`；
- 有效区域外：`512 − 420 = 92` 个元素；
- 填充 `Zero`：**92 个元素被定义为 0**；
- 填充 `Null`：**只有 420 个有效元素有定义**，域外 92 个元素未定义。

依据：[MIRROR] `TADD.md` `State effects`；worked example（8×64 / 7×60 / FP32 / Zero）。

**3. 在上题中，如果 `src0` 的有效区域是 7×60，`src1` 的有效区域是 7×59，TADD 在 A2/A3 上是否合法？为什么？**

**不合法**。A2A3（以及 A5、CPU_SIM）要求三个操作数的运行时有效行列数完全相同；`src1` 的有效列是 59 而 `dst`/`src0` 是 60，触发断言失败。

依据：[LIB] `TADD_zh.md` "有效区域"段。

### 规范溯源

打开 `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`：

**1. `ValidRow` / `ValidCol` 在 worked example 中如何取值？**

`ValidRow = 7`、`ValidCol = 60`（物理形状 8×64，FP32）。

**2. `PadValue` 的 `Zero`、`Max`、`Min`、`Null` 分别意味着什么？**

- `Zero`：域外元素被定义为 0；
- `Max`：域外元素被定义为该类型最大值；
- `Min`：域外元素被定义为该类型最小值；
- `Null`：**域外元素保持未定义**（这是省略 `B.DATR` 时的默认值）。

**3. 这段 worked example 是规范性内容还是非规范性解释？**

**非规范性解释**。它在 `Reader guide` 之内，而 `Reader guide` 明确声明非规范。真正的规范在 `State effects` / `Legality` 小节与 ASL。

依据：[MIRROR] `TADD.md`。

---

## 第 4 章 Tile 与 GlobalTensor

### 概念题

**1. 四层数据对象分别是什么？为什么不能只用 `__gm__` 指针？**

四层：① 全局地址入口（`__gm__` 指针 / `!pto.ptr<T>`）；② 全局张量视图（`GlobalTensor` / `!pto.tensor_view`）；③ 张量局部分区（带偏移的 `GlobalTensor` / `!pto.partition_tensor_view`）；④ 本地 Tile（`Tile<...>` / `!pto.tile_buf`）。

不能只用指针，因为 `__gm__` 指针**只表达全局地址，不携带 shape、stride、切片或 tile 布局**；必须构造 `GlobalTensor`/`tensor_view` 才能表达"这是一块怎样的张量"。

依据：[COMMUNITY] `programming_model/tile_and_tensor_view.md`；第 4 章 §4.2.1。

**2. view 模型和 tile 模型各自关注什么？**

- **view 模型**：关注"全局数据如何被理解和切分"（shape、stride、逻辑分区）。
- **tile 模型**：关注"片上数据如何被放置和使用"（地址空间、元素类型、物理尺寸、有效尺寸、布局/pad/fractal）。

依据：[COMMUNITY] `tile_and_tensor_view.md`；第 4 章 §4.1。

**3. 为什么 TLOAD/TSTORE 的数学语义要写出基础偏移 `r_0`、`c_0`？**

因为搬运不是"整块 memcpy"，而是有明确元素映射：`dst[i,j] = src[r_0+i, c_0+j]`。写出基础偏移才能说明"这次搬的是全局张量的哪一块"，也才能判断多次搬运是否重叠、是否越界。

依据：[LIB] `TLOAD_zh.md`、`TSTORE_zh.md`；第 4 章 §4.6.1。

### 代码阅读

**1. `GT` 和 `TileT` 分别是什么类型？**

- `GT` = `pto::GlobalTensor<float, pto::Shape<1,1,1,32,32>, pto::Stride<1,1,1,32,1>>`：元素类型 float、逻辑形状最后两维 32×32、行步长 32 列步长 1 的全局张量视图。
- `TileT` = `pto::Tile<pto::TileType::Vec, float, 32, 32>`：Vec 位置、float、32×32 的本地 Tile。

**2. `TLOAD(t, gin)` 的源和目标分别属于哪一层？**

源 `gin` 属于第 ② 层（全局张量视图）；目标 `t` 属于第 ④ 层（本地 Tile）。

**3. 示例中 `gout` 的声明被省略了；它应该是什么类型的对象？**

应该是一个 `GlobalTensor`（全局张量视图，第 ② 层），元素类型与 `TileT` 的元素大小兼容；示例片段省略了它的构造。**不要凭空补全具体模板参数**——原片段没给。

**4. 如果 `t` 的有效区域小于 32×32，TLOAD 会搬多少元素？以哪条材料为准？**

参与搬运的元素范围由 Tile 的有效区域和指令约束决定，**不是无条件整块复制**。具体搬多少要看 `TLOAD_zh.md` 的数学语义与约束段（有效区域如何参与搬运），以及目标代际的实现检查。

依据：[LIB] `TLOAD_zh.md`；第 4 章 §4.6.1、§4.7.1。

### 纸面实验

**1. TLOAD 源视图基础偏移 `r_0=4, c_0=8`，Tile 有效区域 2×3。写出 `dst(1,2)` 对应的源坐标。**

`dst[i, j] = src[r_0 + i, c_0 + j]`，代入 `i=1, j=2`：`src[4+1, 8+2] = src[5, 10]`。

**2. TSTORE 源 Tile 有效区域 3×4，目标视图基础偏移 `r_0=0, c_0=2`。写出 `src(2,3)` 写到的目标坐标。**

`dst[r_0 + i, c_0 + j] = src[i, j]`，代入 `i=2, j=3`：`dst[0+2, 2+3] = dst[2, 5]`。

**3. 源 Tile 有效区域 3×4，但目标视图可用区域只有 2×4，这次 TSTORE 是否可能合法？应该先查哪一层材料？**

**可能不合法**。要先查：
1. [LIB] `TSTORE_zh.md` 的约束段（目标 shape、有效区域、布局对要求）——这是"实现约定/代际约束"层；
2. [MANUAL] `04-tiles-and-globaltensor_zh.md` §4.5 的"形状与域兼容性"——这是架构层要求（源域与目标域必须满足指令定义的兼容约束；域外行为必须显式定义或声明未指定）。

不能只凭"看起来会越界"下结论。

依据：[LIB] `TSTORE_zh.md`；[MANUAL] `04-...` §4.5。

### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/04-tiles-and-globaltensor_zh.md`：

**1. GM↔Tile 搬运契约的三条要求**（§4.4）：
① 定义有效域内的元素映射语义；② 在事件/event synchronization 与内存模型约束下的顺序保证；③ 量化/缩放与模式属性的已记录行为。

**2. 形状与域兼容性的三条规则**（§4.5）：
① 源域与目标域必须满足指令定义的兼容约束；② 域外行为必须要么显式定义（如 pad/fill），要么声明为未指定；③ 后端合法性检查必须对不支持的 shape/layout 组合给出确定性拒绝。

**3. 布局变换类操作必须定义的四项内容**（§4.6）：
索引空间映射；有效域映射；部分覆盖域行为；存在硬件差异时的实现定义约束。

**再比较 TLOAD 的数学语义与 C++ 接口**：`TLOAD_zh.md` 的数学语义（`dst[i,j] = src[r_0+i, c_0+j]`）是**元素级映射**；C++ 接口（`TLOAD(dst, src, events...)`）是**调用形态**。前者回答"搬哪些元素、搬到哪"，后者回答"怎么传参、怎么参与事件"。两者不是同一层表述。

---

## 第 5 章 同步与事件

### 概念题

**1. RAW、WAR、WAW 各是什么？各举一个 Tile 场景。**

| 冒险 | 中文标签 | 含义 | Tile 场景 |
|---|---|---|---|
| `RAW` | 写后读 | 后面的读依赖前面的写 | `TLOAD` 写入 Tile 后，`TADD` 读取该 Tile |
| `WAR` | 读后写 | 后面的写不能覆盖前面还没读完的数据 | 消费者还在读某个 Tile，生产者准备复用同一块存储 |
| `WAW` | 写后写 | 两次写之间的顺序必须确定 | 两个生产者先后写同一块 Tile 或同一段 GM |

另有"跨流水线交接冒险"：内存/向量/矩阵域之间的交接（如索引 Tile 从搬运流水线交给向量流水线消费）。

**注意中文标签顺序**：英文缩写是"后发生的操作 / 先发生的操作"，中文标签是"先发生的操作 + 后发生的操作"，两者顺序相反。

依据：[MANUAL] `05-synchronization_zh.md` §5.4。

**2. event synchronization 契约的三条要求是什么？**

① 顺序点之前的操作结果，按照内存模型对顺序点之后的消费者可见；② 优化与降层过程保持同步语义；③ 不支持的同步形式以确定性诊断拒绝。

这三条分别对应"语义""编译正确性""错误处理"。第 ① 条尤其重要：事件不只影响调度，还影响**可见性**。

依据：[MANUAL] `05-synchronization_zh.md` §5.3。

**3. 为什么"顺序点之前的写对之后的消费者可见"属于同步语义，而不只是调度问题？**

因为如果只影响调度，那么"谁先执行"确定了，但"消费者读到的是不是新值"仍取决于缓存/缓冲策略。架构要求的是**可见性**：顺序点之前的写必须在顺序点之后对依赖消费者可见。这把同步与内存顺序模型绑在一起（→ 第 6 章）。

依据：[MANUAL] `05-synchronization_zh.md` §5.3；`10-memory-ordering-and-consistency_zh.md` §10.4。

### 代码阅读

**1. 哪条指令生产 `idx` Tile？哪条指令消费它？**

`TLOAD(idx, idxGM)` 生产；`MGATHER<Coalesce::Row, GatherOOB::Clamp>(dst, tableGM, idx)` 消费。

**2. `set_flag` / `wait_flag` 建立的是哪两个 pipe 之间的顺序？**

`PIPE_MTE2`（搬运流水线）与 `PIPE_V`（向量流水线）之间。

**3. 如果把这两条 flag 语句删掉，`MGATHER` 可能读到什么？这属于哪类冒险？**

可能读到 `idx` 的**旧值或半成品**（搬运尚未完成）。这属于 **RAW（写后读）** 冒险，且是跨流水线交接冒险。

依据：[LIB] `MGATHER_zh.md` §Row Coalesce—Embedding Lookup。

### 纸面实验

**序列：① `TLOAD` 写入 Tile `A`；② `TADD` 读取 `A` 和 `B`，写入 `C`；③ `TSTORE` 把 `C` 写回 GM；④ 另一个生产者准备复用 `A` 的存储。**

| 位置 | 冒险类型 | 是否需要显式同步 |
|---|---|---|
| ① → ②（`A`） | **RAW**：②读 `A` 依赖①写 `A` | Auto 下由工具链推导；Manual 下需显式 |
| ② → ③（`C`） | **RAW**：③读 `C` 依赖②写 `C` | 同上 |
| ② 与 `B` | 无（`B` 的写入未在序列中给出） | — |
| ① → ④（`A` 的存储） | **WAR**：④写 `A` 的存储不能覆盖②还没读完的数据 | **必须显式同步**（Auto 模式也需保证） |
| ③ 之后其他代理读 GM | 可见性问题 | 需要事件/同步边界（→ 第 6 章） |

**可由数据依赖自然保证的**：② 读 `A` 依赖①写 `A`，这是值依赖，工具链可从依赖图推导。

**必须显式的**：④ 复用 `A` 的存储是**资源复用**，不是值依赖——工具链无法从"值"上看出"这块存储要复用"，必须显式表达。

依据：[MANUAL] `05-synchronization_zh.md` §5.4–§5.5。

### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/05-synchronization_zh.md`：

**1. event synchronization 契约的三条要求** → §5.3（见上文概念题 2）。

**2. 冒险类别的四项** → §5.4：RAW、WAR、WAW、跨流水线交接冒险。

**3. Auto/Manual 同步职责的三条** → §5.6：Auto 模式编译器/运行时应当自动插入合法同步；Manual 模式当依赖无法自然保证时程序员必须提供显式同步；工具链必须不删除必要的用户显式同步，除非证明存在等价顺序保持。

**再打开 `MGATHER_zh.md` 找显式握手示例**：它保护的是 `TLOAD`（MTE2）与 `MGATHER`（V）之间的 **RAW / 跨流水线交接冒险**。

---

## 第 6 章 内存顺序与一致性

### 概念题

**1. 什么是"依赖有序一致性"？它和"所有操作全局顺序一致"有什么区别？**

"依赖有序一致性"（Dependency-Ordered Consistency）是 PTO 的基线模型，三条内容：
① 数据依赖与显式同步定义必须满足的可见顺序；② 相互独立操作在内部可以重排；③ 必需同步点必须建立定义的可见性关系。

与"全局顺序一致"的区别：它**不是**所有操作全局顺序一致（那会禁止一切优化），也**不是**完全没有顺序（依赖处必须有序）。它把顺序放在真正需要的地方。

依据：[MANUAL] `10-memory-ordering-and-consistency_zh.md` §10.3。

**2. 内存可见性域包含哪几类对象？**

三类：① Tile 本地值（片上局部数据，通常不直接被其他代理看到）；② 全局内存视图（通过内存操作访问的全局内存）；③ 同步状态（影响可见性边界的 event/token 等）。

后端私有缓存/缓冲属于实现定义，但必须满足架构可见顺序结果。

依据：[MANUAL] `10-...` §10.2。

**3. 未指定行为与实现定义行为有什么区别？各举一个例子。**

| 类别 | 含义 | 例子 |
|---|---|---|
| 未指定（unspecified） | 架构没有规定结果，程序不应依赖 | 在定义域外访问或解释数据（如有效区域外的元素） |
| 实现定义（implementation-defined） | 由具体后端决定，但必须在后端画像中说明 | 时序/缓存策略细节 |

依据：[MANUAL] `10-...` §10.5。

### 代码阅读

**1. 生产者的哪条操作产生数据？消费者的哪条操作读取数据？**

生产者 `TSTORE` 把结果写入 GM；消费者 `TLOAD` 从 GM 读取结果。

**2. 如果消费者在生产者发出信号之前就执行 TLOAD，可能读到什么？**

可能读到**旧值**（GM 上原来的内容），因为架构只保证"必需同步点之后"生产者写入对依赖消费者可见。

**3. 这个例子中，同步点保护的是 RAW、WAR 还是 WAW？**

**RAW（写后读）**：消费者读依赖生产者写。

依据：[MANUAL] `10-...` §10.4；第 6 章 §6.7。

### 纸面实验

**Core A 执行 `TSTORE(gm, tileA)` 然后发出事件；Core B 等待事件后执行 `TLOAD(tileB, gm)`。**

**1. 在事件之前，Core B 读 GM 是否一定看到 `tileA`？为什么？**

**不一定**。架构只保证"在必需同步/顺序点之后，生产者写入对依赖消费者可见"。事件之前没有这个保证；后端私有缓存/缓冲属于实现定义，Core B 可能读到旧值。

**2. 在事件之后，Core B 读 GM 是否一定看到 `tileA`？依据哪条架构保证？**

**一定**（前提是这两个操作确实由该事件建立了依赖关系）。依据 [MANUAL] `10-...` §10.4："在必需同步/顺序点之后，生产者写入对依赖消费者可见"。

**3. 如果 Core A 和 Core B 访问的是不同的 GM 地址，是否还需要这个事件？这取决于什么？**

取决于**这两个地址之间是否存在依赖**：
- 如果 Core B 读的是另一个独立地址，且程序不依赖"先写后读"的顺序，则不需要该事件（独立操作可以重排）；
- 如果程序逻辑上要求"Core A 的写完成后 Core B 才开始"（例如用写完成作为进度信号），则仍需要同步，即使地址不同。

**判断标准**：看生产者/消费者依赖，而不是看地址是否相同。

依据：[MANUAL] `10-...` §10.3–§10.4、§10.6。

### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/10-memory-ordering-and-consistency_zh.md`：

**1. 依赖有序一致性的三条内容** → §10.3（见概念题 1）。

**2. 顺序保证的三条内容** → §10.4：① 在必需同步/顺序点之后，生产者写入对依赖消费者可见；② 显式依赖链中的内存操作保持链路顺序；③ event synchronization 与事件依赖定义的顺序在内存可见性上得到体现。

**3. 未指定与实现定义行为的区别** → §10.5（见概念题 3）。

**再打开 `pto-spec-v0.59.1.0/docs/arch/memory-model/ordering.md`**：只读 `Purpose and scope` 与 `Boundaries` 两节，记录形式化关系名称（`coherence`、`reads-from`、`synchronizes-with`、`preserved program order`）。**不需要理解细节**；完整位置见 → 第 17 章 §17.9。

---

## 第 7A 章 读一条指令页：TADD 的用法与实现检查

### 概念题

**1. 为什么 TADD 适合作为第一条学习的指令？它覆盖了哪些页面结构？**

- 数学语义简单（逐元素加法）；
- 页面结构完整（简介、数学语义、C++ 内建接口、约束、示例）；
- 约束足够丰富（数据类型、布局、有效区域、代际差异、运行时断言）；
- 在 MIRROR 中有清晰架构契约可直接对照；
- 是 VEC 逐元素算术族的参考成员（`TSUB`/`TMUL`/`TMAX`/`TMIN` 复用同一套 bundle schema，只改元素运算）。

依据：[LIB] `TADD_zh.md`；[MIRROR] `TADD.md`。

**2. TADD 的迭代域由哪个操作数决定？三个操作数的运行时有效区域必须满足什么关系？**

由**目的 Tile** `dst` 决定（`dst.GetValidRow()` / `dst.GetValidCol()`）。三个操作数的**运行时有效行列数必须完全相同**（A2A3、A5、CPU_SIM 都要求，不匹配触发断言）。

依据：[LIB] `TADD_zh.md` "有效区域"段。

**3. "架构接受集合""实现检查""后端画像"三者是什么关系？各去哪里查？**

**包含关系**：架构接受集合 ⊇ 某一代的实现检查 ⊇ 该后端画像声明的子集。

| 层次 | 查证位置 |
|---|---|
| 架构接受集合 | [SPEC] `asl/`、[MIRROR] `docs/` |
| 实现检查 | [LIB] `docs/isa/*_zh.md` 的"实现检查"段（按代际分小节） |
| 后端画像 | [MANUAL] `11-backend-profiles-and-conformance_zh.md` |

依据：第 7A 章 §7A.7.1；[MANUAL] 11 §11.2。

**4. LIB 页面缺了手册附录 B 模板中的哪三节？这会带来什么后果？**

缺 `Diagnostics`、`Implementation-defined behavior`、`Compatibility` 三节。

后果：**"LIB 没写"不等于"架构没规定"**。填充语义、编码类、故障条件、别名规则等都在 [MIRROR]/[SPEC] 里，必须回去查；不能从"LIB 没提"推断"默认清零""默认有序""默认不检查"。

依据：[MANUAL] `appendix-b-instruction-contract-template_zh.md` §B.2；[LIB] `TADD_zh.md`。

**5. §7A.8 的完整流程里，为什么"没写 `set_flag`/`wait_flag`"不能推出"不需要同步"？**

因为省略同步有两种可能：① 处于 Auto 模式，由工具链推导；② 教学片段省略了上下文。**判断是否需要同步要看生产者/消费者依赖，而不是看示例里有没有某个函数调用**。`TLOAD → TADD → TSTORE` 之间存在 RAW 依赖，这是不变的。

依据：第 5 章 §5.6；第 7A 章 §7A.8.3。

### 代码阅读（Auto 示例）

**1. `TileT` 的元素类型和物理形状是什么？**

`float`，物理形状 16×16（`Tile<TileType::Vec, float, 16, 16>`）。

**2. `TADD(dst, src0, src1)` 的迭代域由谁决定？**

由 `dst` 的运行时有效行列决定。

**3. 如果 `src1` 的运行时有效区域是 15×16，而 `dst` 是 16×16，在 A2/A3 上会发生什么？依据哪条材料？**

**触发断言失败**。依据 [LIB] `TADD_zh.md` "有效区域"段："A2A3、A5 和 CPU_SIM 都要求 `src0`、`src1` 和 `dst` 的运行时有效行列数完全相同，不匹配时触发断言失败。"

### 代码阅读（Manual 示例）

**1. 三次 `TASSIGN` 分别做了什么？它们改变 TADD 的语义了吗？**

分别把 `src0`、`src1`、`dst` 绑定到 `0x1000`、`0x2000`、`0x3000` 三个实现定义的片上地址。**没有改变 TADD 的语义**——只改变了 Tile 位于哪个片上位置。

**2. 如果这段代码在定义了 `__PTO_AUTO__` 的环境下编译，三次 `TASSIGN` 会怎样？**

**全部是空操作**。`TADD` 仍然执行，但 Tile 的放置由工具链决定。

**3. 形式 1 与形式 2 的 `TASSIGN` 有什么区别？哪一种有编译时检查？**

- 形式 1 `TASSIGN(obj, addr)`：运行时地址，**无编译时边界检查**；
- 形式 2 `TASSIGN<Addr>(obj)`：编译时地址（非类型模板参数），**含 `static_assert` 检查**（SA-0351 内存空间存在、SA-0352 Tile 可放入、SA-0353 地址未越界、SA-0354 地址对齐）。

示例用的是形式 1（`TASSIGN(src0, 0x1000)`），所以**没有编译时检查**。

依据：[LIB] `TASSIGN_zh.md`。

### 纸面实验

**1. 有效区域内有多少个元素会被 TADD 计算？**

`7 × 60 = 420` 个。

**2. 物理 Tile 一共有多少个元素？**

`8 × 64 = 512` 个。

**3. 有效区域外有多少个元素？**

`512 − 420 = 92` 个。

**4. 有效区域外的元素一定被写成 0 吗？本章能回答这个问题吗？**

**不一定**。默认填充是 `Null`（未定义），要零填充必须显式选择 `Zero`。

**本章（第 7A 章）不能完整回答**——第 7A 章只讲"怎么用、某代际允许什么"，填充语义在第 7B 章 §7B.3。这是刻意的前向引用。

依据：[MIRROR] `TADD.md` `Defaults and encoded zero` / `State effects`。

### 约束核对

| # | 组合 | 结论 | 依据 |
|---:|---|---|---|
| 1 | Atlas A2/A3，`bfloat16_t`，行主序，有效区域一致 | **不通过**。A2/A3 只允许 `int32_t`、`int16_t`、`half`、`float` | [LIB] `TADD_zh.md` 实现检查（Atlas A2/A3） |
| 2 | Ascend 950PR，`bfloat16_t`，行主序，有效区域一致 | **通过**。950 允许 `bfloat16_t` | 同上（Ascend 950PR/950DT） |
| 3 | CPU_SIM，`float`，列主序，有效区域一致 | **通过**。CPU_SIM 不额外限制为行主序 | 同上（CPU_SIM） |
| 4 | Atlas A2/A3，`float`，行主序，`src1` 有效区域比 `dst` 少一列 | **不通过**（运行时断言失败）。三个操作数运行时有效行列必须完全相同 | 同上"有效区域"段 |

### 规范溯源

打开 `pto-isa-v9.2.2/docs/isa/TADD_zh.md`：

**1. 标出哪些内容是"实现检查"、哪些是语义、哪些是示例。**

- 语义：`## 数学语义`（`dst[i,j] = src0[i,j] + src1[i,j]`，有效区域内）；
- C++ 接口：`## C++内建接口`；
- 实现检查：`## 约束` 下按代际分组的小节；
- 示例：`## 示例`（自动 / 自动混用静态动态有效形状 / 手动）。

**2. 找出该页面没有覆盖、但手册附录 B 模板要求覆盖的章节。**

缺 `Diagnostics`、`Implementation-defined behavior`、`Compatibility`（模板还要求 `Scope`/`Syntax`/`Operands`，LIB 页面用"简介""数学语义""C++内建接口"近似对应）。

**3. 打开手册 `appendix-b-instruction-contract-template_zh.md`，把模板的 10 个必需章节与 TADD 实际页面的章节列成对照表。**

| 模板必需章节 | TADD 页面是否具备 |
|---|---|
| `# <INSTR>` | 有（`# TADD`） |
| `## Scope` | 近似对应 `## 简介` |
| `## Syntax` | 近似对应 `## C++内建接口` |
| `## Operands` | 部分（签名中体现，无独立小节） |
| `## Semantics` | 有（`## 数学语义`） |
| `## Constraints` | 有（`## 约束`） |
| `## Diagnostics` | **缺** |
| `## Implementation-defined behavior` | **缺** |
| `## Compatibility` | **缺** |
| `## Examples` | 有（`## 示例`） |

---

## 第 7B 章 第一次溯源：LIB → MIRROR → ASL

### 概念题

**1. 为什么"C++ 有 TADD 函数"不能推出"架构有一条 TADD 独立操作码"？**

C++ 内建接口是实现库暴露该操作的一种方式；架构层的身份由编码决定。[MIRROR] 明确 `Standalone opcode: no`，TADD 是被 `BSTART.VEC` Mode 0 Function 0 选择的块操作（selector-encoded-block-operation）。

依据：[MIRROR] `TADD.md` `Encoding class`；[LIB] `TADD_zh.md`。

**2. `B.DATR` 与 `B.DIM` 各自在 block 里做什么？它们改变 Tile 状态吗？**

| 命令 | 做什么 | 是否改变状态 |
|---|---|---|
| `B.DATR` | 锁存本块 Tile 操作要读的数据属性：`DataType`、`Layout`、`PadValueOrByteId`、`CMode`、`RMode`、`Sat`、`Canonicalize`，以及 `PredInv`/`Zero` | **否**。它只记录值，不改变任何 Tile、寄存器或内存状态 |
| `B.DIM` | 写一个 bundle-local 维度寄存器 `LB0`/`LB1`/`LB2`（绝对 GPR + 17 位立即数的低 16 位，零扩展） | 写的是**束内维度寄存器**，不是 Tile 状态；且 `B.DIM` 本身不给寄存器含义，含义由操作 schema 决定 |

依据：[MIRROR] `docs/block/attributes/B.DATR.md`、`B.DIM.md`、`docs/block/model/schema/dimensions.md`。

**3. 为什么"类型被接受"与"该类型有定义的元素结果"必须分开看？举 TADD 的例子。**

TADD 的架构接受集合包含 `FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`、`S64`、`S32`、`S16`、`S8`、`U64`、`U32`、`U16`、`U8`；但 TADD 触及的浮点逐元素算术 profile **只对 `FP64`、`FP32`、`FP16`、`BF16` 定义**，对 `TF32`、`HF32`、`E4M3`、`E5M2`，ASL **不给出元素结果**。

也就是说：一个类型可以"通过合法性检查"但"结果没有定义"。

依据：[MIRROR] `TADD.md` `Legality`。

**4. `TF32` 与 `FP32` 都用 32 位 carrier，为什么必须当作不同格式？**

- `FP32`：32 位 carrier，1 符号位（31）、8 指数位（30:23）、**23 尾数位（22:0）**，偏置 127；
- `TF32`：32 位 carrier，1 符号位（31）、8 指数位（30:23）、**10 尾数位（22:13）**，偏置 127，另有 **13 个必须为 0 的低位**。

`TF32` 页面明确说：这些必须为 0 的低位"正是更宽 carrier 必须丢弃的低位"，所以由窄化得到的 carrier 一定能通过编码检查，但两者是不同的格式。

依据：[MIRROR] `docs/arch/data-types/formats/tf32.md`、`fp32.md`。

### 代码阅读

打开 TADD 的 MIRROR 页面：

**1. `GENERATED FROM` 和 `Normative ASL source` 的路径。**

均为 `asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`。

**2. `Standalone opcode` 的值。**

`no`（在 `Encoding class` 小节，值为 `standalone_opcode: false`）。

**3. `PadValue` 的默认值和显式编码。**

- 默认（省略 `B.DATR`）：`PadValue=Null`（未定义），`Layout=NORM (RowMajor)`；
- 显式 `00`/`01`/`10`/`11` → `Zero`/`Max`/`Min`/`Null`。

**4. `Exceptions` 中至少三条故障条件。**

任选三条（全部都会在目的效果之前触发 `Fault_TileLegality`）：
- 缺少 `LB0`；
- `B.IOT` 格式错误（malformed Local B.IOT）；
- 出现 `B.IOR` 或 `B.IOS`；
- 源形状或载体宽度不匹配；
- 源元素未定义（undefined source element）；
- 不支持的 `DataType`；
- 目的容量非法。

**5. 确认 `Reader guide` 开头是否写着非规范声明。**

是。原文："**Non-normative explanation.** Exact behavior remains owned by the ASL source and generated contract on this page."

### 纸面实验

**1. FP32 Tile 物理 8×64、有效 7×60、填充 `Zero`。执行 TADD 后，有多少个元素被计算？多少个被定义为 0？**

- 被计算：`7 × 60 = 420` 个；
- 被定义为 0：`8 × 64 − 420 = 512 − 420 = 92` 个。

**2. 如果填充是 `Null`，有效区域外有多少个元素有定义？**

**0 个**。`Null` 填充保持未定义，所以只有 420 个有效元素有定义。

**3. `src1` 的有效区域是 7×59。按 A2/A3 的实现检查是否合法？按 MIRROR 的合法性要求呢？**

- **A2/A3 实现检查**：不合法（三个操作数运行时有效行列必须完全相同，不匹配触发断言）；
- **MIRROR 合法性要求**：MIRROR 的 `Legality` 要求"Both sources MUST be completely defined and match the destination shape, selected layout, and one supported arithmetic type"——源形状必须与目的形状匹配，7×59 与 7×60 不匹配，因此**同样不合法**，会触发 `Fault_TileLegality`。

两层结论一致，但**依据不同**：LIB 是运行时断言，MIRROR 是架构合法性。

依据：[LIB] `TADD_zh.md`；[MIRROR] `TADD.md` `Legality`；[SPEC] `TADD.asl` NDF。

### 约束核对

判断下列说法属于哪一层：

| # | 说法 | 层次 | 依据路径 |
|---:|---|---|---|
| 1 | 三个操作数运行时有效行列必须一致，不匹配触发断言 | `[实现]` + `[代际]`（A2A3/A5/CPU_SIM 的运行时检查） | [LIB] `TADD_zh.md` "有效区域"段 |
| 2 | 省略 `B.DATR` 时 `PadValue=Null` | `[架构]` | [MIRROR] `TADD.md` `Defaults and encoded zero`；[SPEC] `TADD.asl` NDF |
| 3 | A2/A3 上 TADD 只支持 `int32_t`、`int16_t`、`half`、`float` | `[代际]` | [LIB] `TADD_zh.md` 实现检查（Atlas A2/A3） |
| 4 | 两个源在第一次目的写入前快照 | `[架构]` | [MIRROR] `TADD.md` `Memory effects and ordering`；[SPEC] `TADD.asl` NDF |
| 5 | TADD 没有全局内存副作用 | `[架构]` | [MIRROR] `TADD.md` `Memory effects and ordering`（memory_effects: none） |

### 规范溯源

打开 `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`：

**1. `standalone_opcode` 的值。**

`false`（在 `PTO-INSTRUCTION` JSON 的 `catalog_records[0]` 中）。

**2. 接受的数据类型集合。**

`FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`、`S64`、`S32`、`S16`、`S8`、`U64`、`U32`、`U16`、`U8`。

**3. 一条以 `MUST` 开头的规范性语句。**

例如（NDF 契约块）：

> TADD MUST select VEC Mode 0 Function 0 and MUST consume exactly two ordered Local Tile sources plus one newly allocated Local Tile destination.

**4. `PadValue` 的默认值。**

`Null`（NDF 原文："Omitted B.DATR MUST select Null padding; explicit PadValue 00, 01, 10, and 11 MUST select Zero, Max, Min, and Null respectively."）

**再打开 `docs/block/attributes/B.DIM.md`，确认 `B.DIM` 是否给 `LB0`/`LB1`/`LB2` 赋予固定含义。**

**否**。原文："`B.DIM` gives the register no meaning of its own. The completed operation schema decides whether an `LB` register is a valid column count, a row count, a physical column count, or an M, N, or K extent. For example, `TADD` reads `LB0` as `ValidCol`, `LB1` as `ValidRow`, and `LB2` as `Col`."

---

## 第 8 章 逐元素与标量族

### 概念题

**1. Tile-Tile、Tile-标量、Tile-立即数三类形式的共同点是什么？差异在哪里？**

- **共同点**：都在有效区域内逐元素计算；共享同一套骨架。
- **差异**：第二个操作数从哪里来，以及它带来哪些额外约束。
  - Tile-Tile：两个 Tile（如 TADD、TSUB、TMUL、TMAX、TMIN）；
  - Tile-标量：一个 Tile 与一个标量（如 TADDS、TMULS、TMAXS、TSHRS）；
  - Tile-立即数：一个 Tile 与编码立即数（如 TSHRS 的移位量）。

依据：[MANUAL] `06-instructions_zh.md` §6.2、§6.5.2；[LIB] `TADDS_zh.md`、`TSHRS_zh.md`。

**2. TADDS 与 TSHRS 的标量类型分别来自哪里？为什么这个细节重要？**

- **TADDS**：`typename TileDataSrc::DType` → **源 Tile** 的元素类型；
- **TSHRS**：`typename TileDataDst::DType` → **目的 Tile** 的元素类型。

重要因为：传参类型必须匹配对应 Tile 的元素类型；搞错会导致编译失败或隐式转换错误。而且两条指令的规则**不同**，不能互相外推。

依据：[LIB] `TADDS_zh.md`、`TSHRS_zh.md` 的 C++ 接口。

**3. 为什么 TSHRS 的 A6 行为不能直接套到 A2/A3？**

因为这是**代际语义差异**，不是支持范围差异：
- A2/A3 和 950 的 TSHRS **只接受零和正标量**；
- A6 允许负标量，并把方向反转（按 `|scalar|` 左移）；
- A6 对 64 位类型把移位量截为 `scalar & 63`。

把 A6 的行为套到 A2/A3 会读错语义；反过来把"仅正值"套到 A6 也会读错。

依据：[LIB] `TSHRS_zh.md` 实现检查 (A6)。

### 代码阅读

**1. `TileT` 的元素类型和物理形状是什么？**

`float`，物理形状 16×16。

**2. 标量 `1.0f` 的类型是什么？它对应签名里的哪个模板参数？**

`1.0f` 是 `float`；它对应签名中的 `typename TileDataSrc::DType scalar`（源 Tile 的元素类型）。源 Tile 是 `Tile<TileType::Vec, float, 16, 16>`，所以 `DType = float`，匹配。

**3. 如果源 Tile 的元素类型是 `int16_t`，而标量传 `1.0f`，这个调用是否合理？应该查哪一层材料？**

**不合理**。签名要求标量类型是 `TileDataSrc::DType`（这里是 `int16_t`），传 `1.0f`（`float`）不匹配。

应该查：
- [LIB] `TADDS_zh.md` 的 C++ 接口与约束段（确认标量类型来源与是否允许隐式转换）；
- 目标代际的实现检查（确认 `int16_t` 是否在该代际的支持列表里）。

不要假设"编译器会帮我转"。

### 纸面实验

**1. 4×4 Tile，有效区域 4×4，执行 `TADDS(dst, src, 2)`。写出 `dst(2,3)` 的表达式。**

`dst[i, j] = src[i, j] + scalar` → `dst(2,3) = src(2,3) + 2`。

**2. 4×4 `uint16_t` Tile，有效区域 2×2，执行 `TSHRS(dst, src, 2)`。写出 `dst(1,1)` 的表达式。**

`dst[i, j] = src[i, j] >> scalar` → `dst(1,1) = src(1,1) >> 2`。

**注意**：`(1,1)` 在有效区域 2×2 内（`0 <= i < 2`、`0 <= j < 2`），所以有定义。

**3. 在 A6 上，如果 `scalar = -2`，`TSHRS` 的方向是什么？移位量是多少（以 `uint64_t` 为例）？**

- 方向：**左移**（A6 的负标量使移位方向反转，按 `|scalar|` 左移）；
- 移位量：`|−2| = 2`，但对 64 位类型，A6 把实际移位量截为 `scalar & 63`。注意：页面给的是 `scalar & 63`；若按 `-2 & 63 = 62` 计算，与 `|scalar| = 2` 不同——**材料对"负标量时 `scalar & 63` 是对原值还是绝对值取"没有明确说明**，因此严格答案应写：方向为左移，移位量按 `|scalar| = 2`；64 位截断规则 `scalar & 63` 的具体适用对象材料未澄清，属**本地材料未覆盖的细节**。

依据：[LIB] `TSHRS_zh.md` 实现检查 (A6)。

### 约束核对

| # | 组合 | 结论 | 依据 |
|---:|---|---|---|
| 1 | Atlas A2/A3，`bfloat16_t` 的 TADDS | **不通过**。A2/A3 允许 `int32_t`、`int`、`int16_t`、`half`、`float16_t`、`float`、`float32_t` | [LIB] `TADDS_zh.md` |
| 2 | Ascend 950PR，`bfloat16_t` 的 TADDS | **通过**。950 允许 `bfloat16_t` | 同上 |
| 3 | Atlas A2/A3，`int8_t` 的 TSHRS | **不通过**。A2/A3 只允许 `int32_t`、`int`、`int16_t`、`uint32_t`、`unsigned int`、`uint16_t` | [LIB] `TSHRS_zh.md` |
| 4 | Ascend 950PR，`int8_t` 的 TSHRS | **通过**。950 允许 `int8_t` | 同上 |
| 5 | A6，`scalar = -1` 的 TSHRS | **合法**。A6 允许负标量，方向反转为**左移**，移位量 `|-1| = 1` | 同上（实现检查 A6） |

### 规范溯源

打开 `pto-spec-v0.59.1.0/docs/tile/tile-scalar-and-immediate/arithmetic/TADDS.md` 与 `.../logical/TSHRS.md`：

**1. 两类指令的规范身份** → 各自的 `Normative identity` / `Encoding class` / `Classification and execution engine` 小节。

**2. 接受的数据类型集合** → 各自 `Legality` 小节。

**3. 一条关于标量/立即数约束的规范性语句** → 各自 NDF 契约块中关于标量/立即数的 MUST 语句。

**与 LIB 页面比较**：如果 LIB 的实现检查比 MIRROR 的接受集合更窄，说明这是**层次差异**（架构接受集合 vs 某代实现检查），不是矛盾。

---

## 第 9 章 归约、广播与布局变换

### 概念题

**1. TROWSUM 和 TROWEXPAND 的轴语义分别是什么？各举一个形状例子。**

- **TROWSUM**：`dst[i, 0] = sum_{j=0}^{C-1} src[i, j]`——**固定行、沿列求和**，结果写到目的 Tile 的第 0 列。
  - 例：源 4×5 → 目的 4×1（每行一个和）。
- **TROWEXPAND**：`dst[i, j] = src[i, 0]`——取每行第 0 列，广播到目的行的所有列。
  - 例：源 16×8（有效列 1）→ 目的 16×16，`dst(i,j) = src(i,0)`。

**关键**：TROWSUM 的"按行"是指"每行一个结果"，不是"沿行方向求和"。

依据：[LIB] `TROWSUM_zh.md`、`TROWEXPAND_zh.md`。

**2. 为什么归约/广播/布局变换类指令经常需要 `tmp`？**

**本题在本地材料中找不到依据。**

材料只给出：`TROWSUM`/`TTRANS` 的签名**要求**显式传入 `tmp`；`tmp` 是否被使用、需要多大**按代际不同**（TROWSUM 的 A2/A3 路径会使用，950 可能接受但不使用；TCVT 的 CPU_SIM 接受但不访问存储，950 接受但不使用，A2/A3 只在特定转换中使用；TTRANS 的 `tmp` 大小按元素宽度、形状、路径计算）。

**材料没有解释"为什么需要 tmp"**（例如是否因为中间精度、是否因为分块累加）。

正确处理：写"本地材料未覆盖 tmp 的设计原因"，说明需要补充哪一层（实现库的设计说明或后端文档）。可以观察到的事实是：`tmp` 的使用与代际实现路径强相关，说明它是**实现层需要**而非架构层语义。

依据：[LIB] `TROWSUM_zh.md`、`TTRANS_zh.md`、`TCVT_zh.md`。

**3. TCVT 的 `RoundMode` 与 `SaturationMode` 分别控制什么？**

- **`RoundMode`**：舍入策略（`pto::RoundMode`，如 `CAST_RINT`），决定非精确转换时如何取整；
- **`SaturationMode`**：饱和策略，决定溢出时是钳位到最大/最小有限值还是按其他规则处理。不显式给 `SaturationMode` 时，实现会按具体类型对选择目标定义的默认饱和行为；CPU_SIM 默认 `SaturationMode::OFF`。

依据：[LIB] `TCVT_zh.md`。

### 代码阅读

阅读 §9.1.5 的 TROWSUM 示例：

**1. `SrcT`、`DstT`、`TmpT` 的形状和布局分别是什么？**

- `SrcT` = `Tile<TileType::Vec, float, 16, 16>`：16×16，默认行主序；
- `DstT` = `Tile<TileType::Vec, float, 16, 1, BLayout::ColMajor>`：16×1，**列主序**；
- `TmpT` = `Tile<TileType::Vec, float, 16, 16>`：16×16。

**2. 如果 `src` 的有效区域是 16×16，`dst` 的有效区域应该满足什么关系？**

`src.GetValidRow() == dst.GetValidRow()`（运行时要求），且 `src.GetValidRow() != 0`、`src.GetValidCol() != 0`。目的有效列应为 1（每行一个结果）。

**3. 如果去掉 `tmp` 参数，这个调用还能编译吗？为什么？**

**不能**。签名要求显式传入 `tmp`：

```cpp
template <typename TileDataOut, typename TileDataIn, typename TileDataTmp, typename... WaitEvents>
PTO_INST RecordEvent TROWSUM(TileDataOut &dst, TileDataIn &src, TileDataTmp &tmp, WaitEvents &... events);
```

`tmp` 是接口的一部分，不是可选装饰。

依据：[LIB] `TROWSUM_zh.md`。

### 纸面实验

**1. 4×5 源 Tile，有效区域 4×5，执行 TROWSUM。写出 `dst(2,0)` 的表达式。**

`dst[i, 0] = sum_{j=0}^{C-1} src[i, j]`，`C = 5`，`i = 2`：
`dst(2,0) = src(2,0) + src(2,1) + src(2,2) + src(2,3) + src(2,4)`。

**2. 4×5 源 Tile，有效区域 4×5，执行 TROWEXPAND。写出 `dst(2,3)` 的表达式。**

`dst[i, j] = src[i, 0]` → `dst(2,3) = src(2,0)`。

**注意**：不是把整行复制过去，而是取每行第 0 列。

**3. 4×4 源 Tile，有效区域 4×4，执行 TTRANS。写出 `dst(1,2)` 对应的源坐标。**

`dst[i, j] = src[j, i]` → `dst(1,2) = src(2,1)`。

### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | A2/A3 上 TROWSUM 支持 `int64_t` 吗？ | **不支持**。A2/A3 支持 `half`、`float`、`int32_t`、`int16_t` | [LIB] `TROWSUM_zh.md` |
| 2 | 950 上 TROWSUM 支持 `int64_t` 吗？ | **支持**。950 支持 `half`、`float`、`int32_t`、`int64_t`、`uint64_t`、`int16_t` | 同上 |
| 3 | A2/A3 上 TROWEXPAND 支持 `int64_t` 吗？ | **不支持**。A2/A3 支持 `int8_t`、`uint8_t`、`int16_t`、`uint16_t`、`int32_t`、`uint32_t`、`half`、`bfloat16_t`、`float` | [LIB] `TROWEXPAND_zh.md` |
| 4 | 950 上 TROWEXPAND 支持 `int64_t` 吗？ | **支持**。950 在 A2/A3 基础上增加 `int64_t`、`uint64_t` | 同上 |
| 5 | A2/A3 上 TTRANS 的源布局必须是什么？ | **行主序**。A2/A3 明确要求源布局必须是行主序 | [LIB] `TTRANS_zh.md` |

### 规范溯源

打开以下 MIRROR 页面，找到规范身份和数据类型/形状约束：

- `pto-spec-v0.59.1.0/docs/tile/reduce-and-expand/row-reduction/TROWSUM.md`
- `pto-spec-v0.59.1.0/docs/tile/reduce-and-expand/row-expansion/TROWEXPAND.md`
- `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/format-conversion/TCVT.md`

**与 LIB 页面比较**：哪些约束是架构接受集合，哪些是实现检查？

判断方法：MIRROR 的 `Legality` 小节给的是**架构接受集合**；LIB 页面"实现检查"段按代际给的是**实现检查**。若某类型/布局在 MIRROR 中合法但不在某代际的 LIB 实现检查里，就是"架构接受但该代际不检查/不支持"。

---

## 第 10 章 数据搬运、矩阵与复杂运算

### 概念题

**1. TMATMUL 的 `M/K/N` 分别取自哪个操作数的哪个有效维度？**

- `M = aMatrix.GetValidRow()`（A 的有效行）
- `K = aMatrix.GetValidCol()`（A 的有效列）
- `N = bMatrix.GetValidCol()`（B 的有效列）

依据：[LIB] `TMATMUL_zh.md` 数学语义。

**2. 为什么 TMATMUL 需要累加器步幅约束？它解决什么问题？**

约束是 `((m + 15) / 16) * 16 == TileRes::Rows`（`m = TileLeft::ValidRow`；TGEMV 的 `m = 1`；非 TGEMV 路径下 `m == 1` 会被提升为 16）。

**它解决的问题**：`mad` 写回累加器块列时的**间距**，必须与读取方按 `TileRes::Rows` 推导的间距一致。间距对不上，即使形状"看起来对"也会失败。

**注意**：条件中不涉及 `TileRes::ValidRow`；只要间距对得上，`ValidRow` 小于 `Rows` 的 Tile 是合法的。

依据：[LIB] `TMATMUL_zh.md`。

**3. MGATHER 的 Row Coalesce 与 Element Coalesce 有什么区别？**

- **Row Coalesce**：按行合并访问；
- **Element Coalesce**：按元素随机访问。

两者的 C++ 形式按 CPU、A2/A3、950 分别定义，参数和约束不完全相同；读它时先确认目标平台形式，再看 Tile 约束和越界策略。

依据：[LIB] `MGATHER_zh.md`。

**4. TQUANT 的 MX 与 INT8 两条路径在分组方式上有什么不同？**

- **MX**：每 **32 个元素**共享一个指数，分三阶段（组内最大绝对值 → 计算指数与缩放 → 缩放并转换到 MXFP8 e4m3 / MXFP4 e2m1）；
- **INT8 仿射量化**：`q_i = round(x_i / scale) + offset`，`q_i ∈ [-128, 127]`，**没有分组结构**；`scale` 和可选 `offset` 是每 Tile 的标量/向量，输入必须是 `FP32`。

依据：[LIB] `TQUANT_zh.md`。

### 代码阅读

阅读 §10.3.5 的 TMATMUL 示例：

**1. `A`、`B`、`C` 分别是什么角色类型？**

- `A` = `TileLeft<half, 16, 16>` → **Left** 角色；
- `B` = `TileRight<half, 16, 16>` → **Right** 角色；
- `C` = `TileAcc<float, 16, 16>` → **Acc** 角色（累加器）。

**2. 如果 `A` 的有效行是 16、有效列是 16，`B` 的有效列是 16，`C` 的形状应该满足什么关系？**

- `M = 16`、`K = 16`、`N = 16`；
- 静态形状要求：`TileLeft::Rows == TileRes::Rows`（16 == 16 ✓）、`TileLeft::Cols == TileRight::Rows`（16 == 16 ✓）、`TileRight::Cols == TileRes::Cols`（16 == 16 ✓）；
- 累加器步幅：`((16 + 15) / 16) * 16 = 16 == TileRes::Rows = 16` ✓。

**3. 在 A2/A3 上，`half/half -> float` 是否在支持的三元组里？**

**是**。A2/A3 支持 `(float, half, half)`，即 C=float、A=half、B=half。

依据：[LIB] `TMATMUL_zh.md`。

### 纸面实验

**1. 16×16 的 A、16×16 的 B，执行 TMATMUL。写出 `C(2,3)` 的求和表达式。**

`C[i, j] = sum_{k=0}^{K-1} A[i, k] * B[k, j]`，`K = 16`，`i = 2`、`j = 3`：
`C(2,3) = A(2,0)*B(0,3) + A(2,1)*B(1,3) + ... + A(2,15)*B(15,3)`。

**2. `TileRes::Rows = 32` 的累加器，`TileLeft::ValidRow = 16`。累加器步幅约束是否满足？**

`((m + 15) / 16) * 16 = ((16 + 15) / 16) * 16 = (31/16) * 16 = 1 * 16 = 16`。
需要 `== TileRes::Rows = 32`。**16 ≠ 32，不满足**。

（注意整数除法：`31 / 16 = 1`。）

**3. TSORT32 的 `src` 是 4×32 的 float，3 参数形式。`dst` 至少需要多少个元素？**

`dst` 存储**值-索引对**，大小按类型扩展：**float 为 `R × 2C`**。
`R = 4`、`C = 32` → `4 × 2 × 32 = 256` 个元素。

3 参数形式还要求 `validCol % 32 == 0`（`32 % 32 == 0` ✓）。

依据：[LIB] `TSORT32_zh.md`。

### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | A2/A3 上 `(float, bfloat16_t, bfloat16_t)` 的 TMATMUL 是否支持？ | **支持**。A2/A3 的四组三元组之一 | [LIB] `TMATMUL_zh.md` |
| 2 | 950 上 `(int32_t, int8_t, int8_t)` 的 TMATMUL 是否支持？ | **支持**。950 要求累加器是 `int32_t` 或 `float`；`int32_t` 时要求 `AType == int8_t` 且 `BType == int8_t` | 同上 |
| 3 | A2/A3 上 TMATMUL 的 `m/k/n` 允许范围是多少？ | `[1, 4095]` | 同上 |
| 4 | TQUANT 的 INT8 路径输入必须是什么类型？ | **`FP32`** | [LIB] `TQUANT_zh.md` |

### 规范溯源

打开以下 MIRROR 页面，找到规范身份与操作数/类型约束：

- `pto-spec-v0.59.1.0/docs/tile/matrix-and-matrix-vector/matrix-matrix/TMATMUL.md`
- `pto-spec-v0.59.1.0/docs/tile/memory-and-data-movement/irregular/MGATHER.md`

**与 LIB 页面比较**：MIRROR 的 `Legality` / `Operands and results` 给架构契约（操作数角色、接受类型集合）；LIB 的"实现检查"按代际给实现检查（具体三元组、布局、步幅、运行时范围）。

**补充**：`TMATMUL` 在 MIRROR 中有 6 个变体页面（`TMATMUL` / `TMATMUL_ACC` / `TMATMUL_BIAS` / `TMATMUL_MX` / `TMATMUL_MX_ACC` / `TMATMUL_MX_BIAS`），LIB 页面把它们合并在一页里按重载区分——这是"一页多指令"与"一页一指令"的组织差异。

---

## 第 11A 章 核内与核间：CV Pipe、TASSIGN、SYNCALL

### 概念题

**1. 核内与核间分别适合用什么原语？`SYNCALL` 属于哪一层？**

- **核内**（同一个 Core 里的 Cube 与 Vector）：**CV Pipe**；
- **核间**（同一个 NPU 上的多个 Core）：**`SYNCALL`**；
- **NPU 间**：TPUT/TGET/TBROADCAST/TREDUCE（→ 第 11B 章）。

`SYNCALL` 属于**核间**层。

依据：第 11A 章 §11A.1、§11A.3；[COMMUNITY] `cv_pipe.md`。

**2. `TASSIGN` 的两种形式有什么区别？自动模式下 Tile 的 `TASSIGN` 行为是什么？**

- 形式 1 `TASSIGN(obj, addr)`：运行时地址，无编译时边界检查；
- 形式 2 `TASSIGN<Addr>(obj)`：编译时地址（非类型模板参数），含四个 `static_assert` 检查（SA-0351–SA-0354）。

**自动模式（定义了 `__PTO_AUTO__`）下 `TASSIGN(tile, addr)` 是空操作。**

依据：[LIB] `TASSIGN_zh.md`。

**3. `SYNCALL` 的 Hard 与 Soft 语义相同吗？实现路径有什么区别？**

**语义相同**（都是 barrier 到达关系），**实现路径不同**：
- `Hard`：FFTS 硬件旗标，无 workspace 重载；
- `Soft`：GM 共享原子计数器，带 workspace 重载（`gmWorkspace` 只用首个 `int32` 作为共享到达计数器，首次使用前必须清零）。

依据：[LIB] `SYNCALL_zh.md`。

**4. 为什么 `SYNCALL` 不能替代数据可见性同步？它的架构依据定义的是什么？**

- `SYNCALL` **只保证 barrier 到达**：它不参与 PTO 的 Event 自动依赖编排（不接受 `WaitEvents`，也不返回 `RecordEvent`）；不会等待本核前序数据指令（如 `TSTORE`）落地；Hard 与 Soft 都不刷业务数据的 cache；barrier 前后跨核读写 GM 需自行 `dcci`/`dsb`。
- 它的架构依据是 [MIRROR] `docs/arch/state/core-synchronization.md` 与 `docs/scalar/sys/SYNC.CORE.md`，定义的是**核级同步状态**与**集体相位屏障**，不是内存可见性边界。内存可见性由第 6 章的内存顺序模型与事件同步负责。

依据：[LIB] `SYNCALL_zh.md`；[MIRROR] `arch/state/core-synchronization.md`、`scalar/sys/SYNC.CORE.md`。

**5. 什么情况下不需要 CV Pipe？**

普通的全局内存读写、本地 Tile 计算或常规 `TLOAD`/`TSTORE` 流程**通常不需要** CV Pipe。COMMUNITY 明确说明不要为了"看起来高级"而引入不必要的通道。

依据：[COMMUNITY] `cv_pipe.md`。

### 代码阅读

阅读 §11A.2.5 的 `TASSIGN` 示例：

**1. `TASSIGN(a, 0x1000)` 属于哪种形式？有没有编译时边界检查？**

**形式 1**（运行时地址），**没有编译时边界检查**。

**2. 如果这段代码在 `__PTO_AUTO__` 下编译，三次 `TASSIGN` 会做什么？**

**全部是空操作**。`TADD(c, a, b)` 仍然执行，但 Tile 的放置由工具链决定。

**3. `TADD(c, a, b)` 依赖 `TASSIGN` 的什么效果？**

依赖 `TASSIGN` 把 `a`、`b`、`c` 绑定到**确定的片上地址**（Manual 模式下）。TADD 的语义不依赖具体地址，但**正确性依赖"三个 Tile 位于不重叠的合法位置"**。

**4. 如果改用形式 2 `TASSIGN<0x1000>(a)`，会多出哪四项检查？**

SA-0351 内存空间存在（`capacity > 0`）；SA-0352 Tile 可放入内存（`tile_size <= capacity`）；SA-0353 地址未越界（`Addr + tile_size <= capacity`）；SA-0354 地址对齐（`Addr % alignment == 0`）。

### 纸面实验

**1. 一个 Vec Tile 在 A2/A3 上需要 200KB 空间，`TASSIGN<0x0>(tile)` 是否能通过静态检查？为什么？**

**不能**。A2/A3 的 Vec（UB）容量是 **192KB**，而 Tile 需要 200KB：
- SA-0351（`capacity > 0`）：通过（192KB > 0）；
- **SA-0352（`tile_size <= capacity`）：失败**（200KB > 192KB）；
- SA-0353、SA-0354：因 SA-0352 已失败，不需再判。

**注意**：950 的 Vec 容量是 256KB，在 950 上这个 Tile 可以通过。

依据：[LIB] `TASSIGN_zh.md` 容量表。

**2. 一个 Soft `SYNCALL` 使用 4 个核，但某个核只调用了 3 次，其他核调用了 4 次。可能发生什么？**

**错轮并可能卡死**。Soft 模式按到达次数推算轮次；某个核多进或少进一次，后续 barrier 的轮次就会错位，参与核互相等待对方，可能永久卡住。

依据：[LIB] `SYNCALL_zh.md`。

**3. 一个 CV Pipe 的 Cube 侧用 `id=0`、方向 C2V，Vector 侧用 `id=1`、方向 C2V。哪几条约束被违反？**

违反 **1 条**：两侧 `id` 必须一致（`0 ≠ 1`）。
方向（C2V = C2V）、条目类型（未提及，假设一致）、`split`/`nosplit`（未提及）未违反。

依据：[COMMUNITY] `cv_pipe.md`。

### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | `TASSIGN` 形式 2 的四个静态检查分别是什么？ | SA-0351 内存空间存在；SA-0352 Tile 可放入内存；SA-0353 地址未越界；SA-0354 地址对齐 | [LIB] `TASSIGN_zh.md` |
| 2 | Soft `SYNCALL` 的 `gmWorkspace` 首次使用前必须做什么？ | **必须清零**（它只用首个 `int32` 作为共享到达计数器） | [LIB] `SYNCALL_zh.md` |
| 3 | A2/A3 上 `Acc` 类型 Tile 的容量是多少？950 上呢？ | A2/A3：**128KB**；950：**256KB**（对齐均为 32B） | [LIB] `TASSIGN_zh.md` |
| 4 | `SYNCALL` 在 auto 构建路径下的行为是什么？CPU_SIM 下呢？ | auto 构建路径（`__PTO_AUTO__`）：**no-op**；CPU_SIM：所有 `SYNCALL` 重载当前都是**兼容性空操作** | [LIB] `SYNCALL_zh.md` |

### 规范溯源

**1. 打开 `arch/features/tile-allocation.md`，找出 Tile 分配在架构层由谁定义、`TASSIGN` 的"实现定义地址"属于哪一类陈述。**

- Tile 分配在架构层由该单元定义（它是"Tile 分配"这个架构概念的 owner）；
- `TASSIGN` 把 Tile 绑定到"实现定义的片上地址"——这属于**实现约定**，不是架构契约。架构层定义"分配"这个概念与容量约束，具体地址由实现定义。

**2. 打开 `arch/state/core-synchronization.md` 与 `scalar/sys/SYNC.CORE.md`，说明 `SYNCALL` 的"barrier 到达"语义在规范中的位置，以及为什么它不涉及业务数据可见性。**

- `core-synchronization.md` 定义**核级同步状态**；`SYNC.CORE.md` 是对应的标量指令单元；设计意图见 `status/decisions/ADR-SCALAR-0007-sync-core-collective-phase-barrier.md`（集体相位屏障）。
- 它定义的是"核之间的到达关系"，**不涉及内存可见性**——可见性由 `docs/arch/memory-model/ordering.md` 与事件同步负责。因此 `SYNCALL` 不能替代数据可见性同步。

**3. 打开 `tile/model/capacity/local.md`，核对 §11A.2.3 容量表的架构依据。**

该页面给本地容量的架构模型；LIB 的 `TASSIGN_zh.md` 容量表是它在具体代际上的取值。两者是"架构模型 vs 实现取值"的关系。

---

## 第 11B 章 NPU 间通信（选读）

### 概念题

**1. `TPUT` 与 `TGET` 的方向分别是什么？为什么需要 UB staging？**

- **`TPUT`**：远程写，把**本地**数据写入**远端** NPU 内存；
- **`TGET`**：远程读，把**远端** NPU 数据读到**本地**内存。

需要 UB staging，因为远程传输的实现路径是"先把数据放到本地 UB Tile，再由引擎搬运"；staging Tile 必须预先在 UB 中分配。

依据：[LIB] `docs/isa/comm/TPUT_zh.md`、`TGET_zh.md`。

**2. 什么是二维滑动？什么时候会触发？**

当 `GlobalTensor` 超出 UB Tile 容量时，`TPUT`/`TGET` 会自动执行**二维滑动**：沿行和列分块，并遍历外层维度。

**3. `AsyncSession` 的作用是什么？为什么构建一次就可以复用？**

`AsyncSession` 是引擎无关的会话对象，用 `BuildAsyncSession<engine>()` 构建一次，再传给所有异步调用和事件等待。复用是因为它承载的是与具体调用无关的引擎/会话配置，而不是每次传输的状态。

依据：[LIB] `TGET_ASYNC_zh.md`。

**4. 为什么"只有根节点执行"是 `TBROADCAST`/`TREDUCE` 的硬约束？**

LIB 页面明确：**只有根节点需要执行；非根节点调用属于未定义行为**。这是集合通信的语义约定（根节点负责发起并写出数据），非根节点参与会被视为未定义行为。

依据：[LIB] `TBROADCAST_zh.md`、`TREDUCE_zh.md`。

### 代码阅读

对照 §11B.4 选型表：

**1. 把本地 32×32 的 float Tile 写到另一张卡的 GM。** → `TPUT`。关键约束：源/目的 `RawDType` 一致、`layout` 一致、方向正确、staging Tile 预先在 UB 分配。

**2. 从另一张卡读回 1×1024 的连续 float 数组，且不想阻塞当前核。** → `TGET_ASYNC` + `AsyncSession`。关键约束：SDMA 路径**仅支持扁平连续的一维 tensor**（1×1024 连续满足）；必须显式等待返回的 `AsyncEvent`。

**3. 把根节点的权重广播到 8 张卡。** → `TBROADCAST`。关键约束：**只有根节点执行**；`ParallelGroup` 中 tensor 指向各 rank 远端缓冲区；所有源/目的 tensor 形状与步幅相同。

**4. 把 8 张卡的梯度收集到一张卡上做求和。** → `TREDUCE`。关键约束同上；引擎可选 `CollEngine::AIV`（默认）或 `CollEngine::CCU`（950，NPU_ARCH 3510）。

### 纸面实验

**1. 一个 `TPUT` 的源 `GlobalTensor` 在本地、目的在远端；如果把方向反过来，语义变成什么？**

方向写反会导致语义错误：变成"把远端地址当作本地源、把本地地址当作远端目的"，实际效果与 `TGET` 混淆。LIB 明确要求 `dstGlobalData`/`srcGlobalData` 的本地/远端方向必须正确。

**2. 一个 64×64 的 `GlobalTensor` 要经 16×16 的 UB Tile 做 `TGET`。大致需要多少个分块？**

沿行和列分块：行方向 `64 / 16 = 4` 块，列方向 `64 / 16 = 4` 块，**共 16 个分块**（假设整除）。

**注意**：LIB 只说"自动执行二维滑动，沿行和列分块，并遍历外层维度"，**没有给出具体分块算法与边界处理规则**；若尺寸不能整除，行为需查具体页面。属实现细节。

**3. 如果源/目的 tensor 的步幅不同，`TBROADCAST` 会怎样？应该先查什么？**

LIB 明确："所有源/目的 tensor 假定形状和步幅相同"。步幅不同属于违反前提，行为未在材料中定义 → 应先查 [LIB] `TBROADCAST_zh.md` 的约束段确认是否有显式检查，再判断是断言失败还是未定义行为。

### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | `TGET_ASYNC` 的 SDMA 路径支持二维布局吗？ | **不支持**。SDMA 目前仅支持扁平连续的一维 tensor | [LIB] `TGET_ASYNC_zh.md` |
| 2 | `TPUT` 的 `atomicType` 支持哪些取值？规范依据在哪里？ | `AtomicNone` 和 `AtomicAdd`；规范依据 [MIRROR] `docs/tile/model/memory/atomics.md`、`atomic-tstore.md` | [LIB] `TPUT_zh.md`；[MIRROR] |
| 3 | URMA/RDMA 需要什么代际与工具链版本？ | 仅 Ascend 950PR/950DT（NPU_ARCH 3510）；URMA 要求 CANN Toolkit `>= 9.1.0`；RDMA 的平台/网卡限制以 LIB 页面为准 | [LIB] `TGET_ASYNC_zh.md` |
| 4 | `TBROADCAST` 在非根节点上调用是什么行为？ | **未定义行为**（只有根节点需要执行） | [LIB] `TBROADCAST_zh.md` |

### 规范溯源

**1. 打开 [MIRROR] `docs/tile/model/memory/atomics.md`，找出 `AtomicNone`/`AtomicAdd` 的规范依据。**

该页面定义 Tile 内存操作的原子语义；`atomic-tstore.md` 是 `TSTORE` 的原子变体。`TPUT` 的 `atomicType` 取值在 LIB 侧给出，其架构依据在此。

**2. 打开 [MIRROR] `docs/tile/model/memory/load-store.md` 与 `restart.md`，说明 GM↔Tile 搬运与重启语义。**

`load-store.md` 给出 GM↔Tile 的架构层搬运契约（元素映射、顺序、属性行为）；`restart.md` 给出中断后如何重启（对应 `CompleteBundleAtWithAcceptedApplicabilityRules` 一类的重启契约）。

**3. 对 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`：记录"本地镜像未覆盖"，并说明需要补充哪一层材料。**

已核实：`pto-spec-v0.59.1.0/docs/` 下没有这些指令的独立镜像页面。需要补充 COMMUNITY 的通信编程模型文档，或 LIB `docs/isa/comm/` 之外的规范材料。

---

## 第 12 章 Auto 与 Manual 编程

### 概念题

**1. Auto 与 Manual 的职责边界分别是什么？**

| 模式 | 工具链职责 | 程序员职责 |
|---|---|---|
| **Auto** | 自动推导合法放置、顺序与调度；生成代码保持虚拟 ISA 语义；等价源码/选项下用户可见行为保持确定性 | 表达清楚数据流、Tile、view、输入输出关系 |
| **Manual** | 保留用户显式编写的依赖与顺序点；非法手工配置以可执行诊断失败 | 显式控制放置、同步、流水线安全调度 |

依据：[MANUAL] `07-programming_zh.md` §7.2。

**2. 为什么 Auto 模式下 `TASSIGN`/`SYNCALL` 可能是空操作？这对跨模式复用有什么影响？**

- `__PTO_AUTO__` 下 `TASSIGN(tile, addr)` 是**空操作**；auto 构建路径下 `SYNCALL` 是 **no-op**。
- 影响：同一段带 `TASSIGN`/`SYNCALL` 的代码，在 Auto 与 Manual 下实际行为可能不同；不能因为"写了"就认为放置/同步一定生效；跨模式复用必须确认目标模式。

依据：[LIB] `TASSIGN_zh.md`、`SYNCALL_zh.md`。

**3. 四条可移植安全编程规则分别针对什么问题？**

| 规则 | 针对的问题 |
|---|---|
| 保持在文档定义的指令族合法域内 | 使用未文档化的类型/布局/位置组合 |
| 避免依赖实现定义副作用 | 实现细节随代际/后端变化 |
| 在数据流无法保证顺序时显式使用同步 | 假设隐式全局顺序 |
| 将 dtype/layout/location 组合限制在后端交集画像内 | 跨后端代码落在非共同支持集合里 |

依据：[MANUAL] `07-programming_zh.md` §7.3。

### 代码阅读

对照 §12.2 差异表与第 7A 章 §7A.5：

**1. 两段代码的 TADD 语义是否相同？依据是什么？**

**相同**。两段都执行 `dst[i,j] = src0[i,j] + src1[i,j]`，迭代域都是 `dst` 的有效行列。Manual 版本只多了三次 `TASSIGN`（放置），不改变语义。依据 [LIB] `TADD_zh.md`（两段示例逐字引自该页）。

**2. Manual 版本多了哪些操作？这些操作在 Auto 模式下会怎样？**

多了三次 `TASSIGN(src0/src1/dst, 0x1000/0x2000/0x3000)`。在 `__PTO_AUTO__` 下这三次都是**空操作**。

**3. 如果这段代码要在 Auto/Manual 两种模式下都正确，应该怎么处理显式放置/同步？**

- **放置**：不要依赖 `TASSIGN` 在 Auto 下生效。若需要确定的放置，用条件编译（`#ifndef __PTO_AUTO__`）隔离，或确认目标模式后分别维护。
- **同步**：Auto 下由工具链推导；Manual 下必须显式提供。跨模式代码要保证"两种模式下依赖都被满足"，而不是"两种模式下都写了同一个函数"。

### 纸面实验

**1. 一个程序依赖 `TASSIGN` 把两个 Tile 放在不重叠的地址；如果在 `__PTO_AUTO__` 下编译，这个依赖还成立吗？**

**不成立**。Auto 下 `TASSIGN(tile, addr)` 是空操作，Tile 放置由工具链决定，"不重叠"这个前提不再由你的代码保证。若程序正确性依赖不重叠，必须改用条件编译或在 Manual 模式下运行。

**2. 一个程序依赖 `SYNCALL` 建立跨核顺序；如果在 Auto 路径下编译，顺序还成立吗？应该查哪一层材料确认？**

**不成立**。auto 构建路径下 `SYNCALL` 是 no-op。应该查：
- [LIB] `SYNCALL_zh.md` 的约束段（确认 auto 路径行为）；
- [MIRROR] `docs/arch/state/core-synchronization.md` 与 `docs/scalar/sys/SYNC.CORE.md`（确认 barrier 的架构语义）；
- 若需要跨核顺序，改用事件同步（第 5 章）或内存顺序机制（第 6 章）。

**3. 一个后端特化使用了某代际独有的布局；按四条可移植规则，应该先做什么？**

先做**能力门控**：检查后端画像是否支持该布局（[MANUAL] 11 §11.2）；支持则走特化路径，不支持则走显式定义的回退路径。同时把 dtype/layout/location 组合限制在后端交集画像内（规则四），避免依赖实现定义副作用（规则二）。

依据：[MANUAL] `07-programming_zh.md` §7.3–§7.4。

### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | Auto 模式下工具链是否必须保留用户显式编写的同步？ | **必须**。工具链必须不删除必要的用户显式同步，除非证明存在等价顺序保持 | [MANUAL] `05-synchronization_zh.md` §5.6；`07-programming_zh.md` §7.2 |
| 2 | Manual 模式下非法手工配置应该怎样失败？ | **以可执行诊断失败**（不是静默接受、不是未定义行为） | [MANUAL] `07-programming_zh.md` §7.2 |
| 3 | `TASSIGN` 在手动模式和自动模式下的行为分别是什么？ | 手动模式（未定义 `__PTO_AUTO__`）：`addr` 必须是整数类型并被重新解释为 Tile 的存储地址；自动模式：`TASSIGN(tile, addr)` 是**空操作** | [LIB] `TASSIGN_zh.md` |
| 4 | `SYNCALL` 在 auto 构建路径下的行为是什么？ | **no-op**（真实同步只在 manual kernel 中发生） | [LIB] `SYNCALL_zh.md` |

### 规范溯源

打开 `pto-isa-v9.2.2/docs/mkdocs/src/manual/07-programming_zh.md`：

**1. Auto/Manual 的分工** → §7.2（见概念题 1）。

**2. 四条可移植规则** → §7.3（见概念题 3）。

**3. 四种反模式** → §7.5：
① 将有效域外值当作有意义数据读取；② 依赖未文档化流水线时序行为；③ 在无依赖定义时假设隐式顺序；④ 未经画像门控直接编码后端特定假设。

**4. 五步调试流程** → §7.6：结构正确性检查 → 合法域检查 → 同步检查 → 后端一致性检查 → 跨代表目标差分行为检查。

**再打开 LIB 的 `TASSIGN`/`SYNCALL` 页面找"自动模式空操作"原文**：`TASSIGN_zh.md` 约束段（自动模式下 `TASSIGN(tile, addr)` 是空操作）；`SYNCALL_zh.md` 约束段（auto 构建路径下 `SYNCALL` 为 no-op）。

---

## 第 13 章 C++ 与 IR 两个接口面

### 概念题

**1. C++ 与 IR 的定位差异是什么？各自面向谁？**

| | C++ 接口 | IR 接口 |
|---|---|---|
| 形态 | C++ 模板函数，统一入口头文件 `<pto/pto-inst.hpp>` | `pto.*` 操作的文本装配形式 |
| 面向 | 编写 kernel/算子的开发者 | 编写或阅读编译器前端、查看指令汇编形态的工程师 |
| 结果传递 | 出参引用 `dst`，返回 `RecordEvent` | DPS，结果写入 `outs()` |
| 文档粒度 | 一条指令一页 | 一组操作一页，页内按 `pto.xxx` 分段 |

依据：[COMMUNITY] `menu/interface_comparison_zh.md`。

**2. 为什么 IR 使用 DPS，而 C++ 使用出参 + `RecordEvent`？**

- **IR 用 DPS**：计算/搬运类操作把结果写入 `outs(...)`，不产生 SSA 返回值；只有产生句柄或做查询的操作（`pto.alloc_tile`、`pto.load`、`pto.tpop_from_*`、`pto.get_block_idx`）返回 SSA 值。这符合 MLIR 的 SSA 约定。
- **C++ 用出参 + `RecordEvent`**：Tile 对象由调用者提供（引用参数），接口不负责分配；返回值用于回传事件句柄以参与依赖编排。

**关键**：两者是**接口形态差异**，不是语义差异。架构上的顺序要求仍然一致。

依据：[COMMUNITY] `interface_comparison_zh.md`；第 13 章 §13.6。

**3. `TPUSH` 在 IR 中为什么有两个方向名？**

因为 IR 把**方向烘焙进操作名**（方向特化）：C++ 的一个多态接口 `TPUSH` → IR 的 `pto.tpush_to_aiv` / `pto.tpush_to_aic`。它们不是两条不同指令，而是同一条指令的方向特化。`TPOP`/`TALLOC`/`TFREE` 同理。

依据：[COMMUNITY] `interface_comparison_zh.md`；第 13 章 §13.3.3。

### 代码阅读

阅读 §13.2 的 TMUL 示例：

**1. C++ 例子中三个 Tile 的类型是什么？**

都是 `Tile<TileType::Vec, float, 16, 16>`（Vec 位置、float、16×16）。

**2. IR 例子中 `ins(...)` 有几个输入？`outs(...)` 的结果类型是什么？**

`ins(...)` 有 **2 个输入**（`%a`、`%b`），类型都是 `!pto.tile_buf<loc=vec, dtype=f32, rows=16, cols=16, v_row=16, v_col=16, blayout=row_major, slayout=none_box, fractal=512, pad=0>`；`outs(...)` 的结果类型相同（`%c`）。

**3. 两侧的数学语义是否相同？依据是什么？**

**相同**。COMMUNITY 页面明确："两章描述同一套架构语义；对有效区域内每个 `(i, j)` 的行为定义完全一致，差异只在接口形态与承载方式。" 两侧都是 `dst[i,j] = src0[i,j] * src1[i,j]`。

### 纸面实验

**1. 把 `TMATMUL_ACC` 映射到 IR 操作名。**

`pto.tmatmul.acc`（C++ 用下划线后缀，IR 用点号后缀）。

**2. 把 `pto.tmatmul.mx` 映射回 C++ 名称。**

`TMATMUL_MX`。

**3. 把 `TLOAD` 映射到 IR 操作名。**

`pto.tload`（PascalCase → 小写 + `pto.` 前缀）。

**4. 把 `pto.tpop_from_aic` 映射回 C++ 接口名（提示：方向特化）。**

`TPOP`（方向特化：C++ 用一个多态接口配合方向模板参数，IR 把方向烘焙进操作名）。

### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | C++ 的 `TileType::Vec` 对应 IR 的哪个 `loc` 值？ | `loc=vec` | [COMMUNITY] `interface_comparison_zh.md` |
| 2 | C++ 的 `ValidRow`/`ValidCol` 对应 IR 的哪些参数？ | `v_row` / `v_col` | 同上 |
| 3 | C++ 的动态有效形状 `-1` 在 IR 中如何表达？ | 类型中写 `v_row=?` / `v_col=?`，由 `pto.alloc_tile` 的 `valid_row` / `valid_col` 操作数在创建处提供实际值 | 同上；第 15 章 §15.3 |
| 4 | `TCVT` 的可选 `tmp` 在 IR 中如何表达？ | `pto.tcvt ins(<src>[, <tmp>] ...)`，`tmp` 作为可选操作数 | 同上 |

### 规范溯源

打开 `cann-920-pto-isa/docs/menu/interface_comparison_zh.md`：

**1. 定位差异表** → 页面开头的对照表（见概念题 1）。

**2. TMUL 的两种写法** → 页面的 C++ 与 IR 示例（第 13 章 §13.2 逐字引用）。

**3. 命名映射规则** → 基本规则（PascalCase ↔ `pto.` 小写）、变体后缀（`_ACC` ↔ `.acc`）、方向特化（`TPUSH` ↔ `pto.tpush_to_aiv`/`pto.tpush_to_aic`）。

**4. 结果传递与同步的差异** → C++ 返回 `RecordEvent` + `WaitEvents&&...`；IR 为 DPS + 显式 SSA 句柄/令牌（`pto.get_buf`/`pto.rls_buf`）。

**再打开 `cann-920-pto-isa/docs/PTO-ISA-Header-and-Library-Description_zh.md`**：C++ 接口的总体说明（统一入口头文件 `<pto/pto-inst.hpp>`、声明位置 `include/pto/common/pto_instr.hpp`）。

---

## 第 14 章 硬件代际约束

### 概念题

**1. 架构接受集合、实现检查、后端画像三者有什么区别？**

| 层次 | 谁定义 | 回答什么问题 | 查证位置 |
|---|---|---|---|
| 架构接受集合 | [SPEC]/[MIRROR] | 架构上允许哪些类型、形状、布局、编码 | `asl/`、`docs/` |
| 实现检查 | [LIB] 页面"实现检查"段 | 某一代实现实际检查/支持哪些子集 | `docs/isa/*_zh.md` |
| 后端画像 | [MANUAL] 11 | 一个后端整体支持哪些能力子集、一致性等级 | `11-backend-profiles-and-conformance_zh.md` |

**包含关系**：架构接受集合 ⊇ 某一代的实现检查 ⊇ 该后端画像声明的子集。

**2. 为什么 MIRROR 的 TADD 类型集合比 LIB 的 A2/A3 列表大？**

因为两者是不同层次：MIRROR 定义**架构接受集合**（16 种类型）；LIB 的"实现检查"定义**某一代实现实际检查/支持的范围**（A2/A3 只允许 4 种）。这是层次差异，不是矛盾。

**3. A6 的 TSHRS 与 A2/A3 的差异属于"支持范围"还是"语义"？**

属于**语义差异**。A2/A3 和 950 只接受零和正标量；A6 允许负标量并**反转移位方向**（按 `|scalar|` 左移），且对 64 位类型把移位量截为 `scalar & 63`。这改变了运算结果，不是"能不能跑"的问题。

### 代码阅读

阅读 §14.3.2 的 TSHRS 表：

**1. 在 A2/A3 上，`scalar = -1` 是否合法？**

**不合法**。A2/A3（和 950）只支持零和正值。

**2. 在 A6 上，`scalar = -1` 的行为是什么？**

**合法**，方向反转为**左移**，移位量按 `|−1| = 1`；64 位类型的移位量按 `scalar & 63` 截断。

**3. 在 950 上，`int8_t` 是否支持？**

**支持**。950 的 TSHRS 元素类型包括 `int8_t`。

### 纸面实验

**1. 一个 A2/A3 程序使用 TADD 的 `bfloat16_t`。按 LIB 实现检查，它是否合法？按 MIRROR 架构集合呢？**

- **LIB A2/A3 实现检查**：**不合法**（A2/A3 只允许 `int32_t`、`int16_t`、`half`、`float`）；
- **MIRROR 架构集合**：**合法**（`BF16` 在 TADD 的接受集合里，且 TADD 的浮点逐元素算术 profile 对 `BF16` 给出元素结果）。

**结论**：架构上允许，A2/A3 实现上不支持。写跨代代码时必须查目标代际。

**2. 一个 950 程序使用 TMATMUL 的 `(int32_t, int8_t, int8_t)`。是否合法？**

**合法**。950 要求累加器是 `int32_t` 或 `float`；`int32_t` 时要求 `AType == int8_t` 且 `BType == int8_t`。

**3. 一个 A2/A3 程序使用 TLOAD 的 64 位元素、ND→NZ 路径。是否合法？**

**不合法**。A2/A3 的 TLOAD 64 位特殊要求是"**仅支持 ND→ND 或 DN→DN**"，ND→NZ 不在其中。

依据：[LIB] `TLOAD_zh.md`；第 14 章 §14.3.3。

### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | A2/A3 的 TADD 支持 `bfloat16_t` 吗？ | **不支持** | [LIB] `TADD_zh.md` |
| 2 | 950 的 TADD 支持 `bfloat16_t` 吗？ | **支持** | 同上 |
| 3 | A2/A3 的 TMATMUL 支持 `(float, bfloat16_t, bfloat16_t)` 吗？ | **支持**（四组三元组之一） | [LIB] `TMATMUL_zh.md` |
| 4 | 950 的 TMATMUL 支持 `int32_t` 累加器配 `int8_t` 吗？ | **支持**（`int32_t` 时要求 A、B 都是 `int8_t`） | 同上 |

### 规范溯源

打开以下材料，找出至少一条"架构接受集合"与"实现检查"不同的断言：

- `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md`
- `pto-isa-v9.2.2/docs/isa/TADD_zh.md`
- `pto-isa-v9.2.2/docs/isa/TSHRS_zh.md`

**记录格式**：差异是什么、属于哪一层、在哪个代际成立。

**示例（三条）**：

| # | 差异 | 层次 | 代际 |
|---:|---|---|---|
| 1 | `bfloat16_t`：MIRROR 接受（架构集合），LIB A2/A3 不允许（实现检查） | 架构 vs 实现 | A2/A3 |
| 2 | `PadValue` 默认值：LIB 页面未展开，MIRROR 明确省略 `B.DATR` → `Null` | LIB 覆盖缺口 | 全部 |
| 3 | `TSHRS` 负标量：LIB A6 允许并反转方向，A2/A3/950 只允许零和正值 | 代际语义差异 | A6 vs A2/A3/950 |

---

## 第 15 章 IR 页面怎么读

### 概念题

**1. IR 的 DPS 与 C++ 的出参 + `RecordEvent` 有什么区别？**

- **IR（DPS）**：计算/搬运类操作把结果写入 `outs(...)`，**不产生 SSA 返回值**；只有 `alloc_tile`、`load`、`tpop_from_*`、`get_block_idx` 等产生句柄/查询的操作返回 SSA 值。
- **C++**：结果写入出参引用 `dst`，返回 `RecordEvent`；通过 `WaitEvents&&...` 可变尾参建立依赖。

**架构上的顺序要求一致**，差异只在承载方式。

**2. `pto.alloc_tile` 的静态/动态有效形状规则是什么？为什么是双向约束？**

- 结果类型的 `v_row` 为**动态（`?`）**时**必须**提供 `valid_row`；为**静态**时**不得**提供；
- `v_col` 同理。

**双向**是因为：动态不传就无法确定形状（编译/验证失败）；静态还传则与类型声明矛盾（验证失败）。两条都会报错，但错误方向不同。

依据：[COMMUNITY] `ir/resource_binding_ops.md`。

**3. 为什么 17 个 IR 页面不等于完整支持矩阵？**

- 页面只覆盖该页所列操作；
- 每个操作的约束可能因变体/类型/布局不同；
- 页面没有列出的代际/组合，不能从"页面提到了 A2/A3/950"推断支持；
- C++ 页面可能包含 IR 页面没有的代际分支（例如 `TSHRS` 的 A6 语义）。

**4. IR 页面没列 A6，是否说明 A6 不支持该操作？**

**否**。只说明该 IR 页面**没有覆盖 A6 分支**。IR 页面多只列 A2/A3 与 950；LIB 的 C++ 页面可能有 A6 等额外分支。"未覆盖"不等于"不支持"。

### 代码阅读

阅读 §15.4 的 `pto.tshrs` 示例：

**1. `src` 和 `dst` 的 `loc`、`dtype`、`blayout` 分别是什么？**

都是 `loc=vec`、`dtype=i32`、`blayout=row_major`（另有 `slayout=none_box`、`fractal=512`、`pad=0`、`rows=16`、`cols=16`、`v_row=16`、`v_col=16`）。

**2. 这个例子在 A2/A3 上是否合法？在 950 上呢？**

- **A2/A3**：**合法**。A2/A3 要求元素类型是 `i16` 或 `i32`；这里是 `i32` ✓；`loc=vec` ✓；`blayout=row_major` ✓；有效区域相同 ✓。
- **950**：**合法**。950 允许 `i8`/`i16`/`i32`，其余约束同 A2/A3。

**3. 如果把 `dtype=i32` 改成 `i8`，在 A2/A3 上是否合法？为什么？**

**不合法**。A2/A3 的 `pto.tshrs` 只允许 `i16`、`i32`；`i8` 只在 950 的约束里出现。

**4. `scalar` 的类型是 `i32`；它对应 C++ 签名里的哪个模板参数？**

对应 `typename TileDataDst::DType scalar`——**目的 Tile** 的元素类型（`TSHRS` 用目的 Tile 类型，与 `TADDS` 用源 Tile 类型不同）。

依据：[LIB] `TSHRS_zh.md`；第 8 章 §8.3.2。

### 纸面实验

**1. 把 `pto.tadds` 映射回 C++ 接口名。**

`TADDS`。

**2. 把 `pto.tmatmul.acc` 映射回 C++ 接口名。**

`TMATMUL_ACC`（IR 点号后缀 → C++ 下划线后缀）。

**3. 把 `pto.tpop_from_aic` 映射回 C++ 接口名。**

`TPOP`（方向特化：IR 把方向烘焙进操作名，C++ 用一个多态接口）。

**4. 写出一个动态有效形状的 `pto.alloc_tile` 类型（`v_row=?`、`v_col=?`）。**

```mlir
!pto.tile_buf<loc=vec, dtype=f32, rows=16, cols=256,
              v_row=?, v_col=?, blayout=row_major,
              slayout=none_box, fractal=512, pad=0>
```

（属性值可自选，但 `v_row`/`v_col` 必须是 `?`，且使用该类型时 `alloc_tile` 必须提供 `valid_row` 与 `valid_col` 操作数。）

### 约束核对

根据附录 B.4 的页面地图：

**1. 哪个页面讲 `pto.trowsum`？该页面共列了多少个操作？**

`reduction_ops.md`；该页面共列 **12 个**操作（`pto.trowsum`、`pto.trowprod`、`pto.trowmax`、`pto.trowmin`、`pto.trowargmax`、`pto.trowargmin` 等）。

**2. 哪个页面讲 `pto.tsort32`？**

`complex_sort_ops.md`（该页列 `pto.tsort32`、`pto.tmrgsort`、`pto.thistogram`）。

**3. 哪个页面讲 `pto.aic_initialize_pipe`？**

`cv_pipe_ops.md`（该页共 16 个操作）。

**4. 哪个页面讲 `pto.get_block_idx`？该页面有没有"实现检查"小节？**

`runtime_and_debug_ops.md`（该页共 9 个操作）。**没有**"实现检查"小节——17 个 IR 页面中只有它例外，需按页面正文判断。

### 规范溯源

打开 `cann-920-pto-isa/docs/ir/resource_binding_ops.md` 与 `.../tile_scalar_immediate_ops.md`：

**1. `pto.alloc_tile` 的静态/动态示例** → `resource_binding_ops.md` 的示例小节（静态无需 `valid_row`/`valid_col`；动态需提供）。

**2. `pto.tshrs` 的 A2/A3 与 950 约束** → `tile_scalar_immediate_ops.md` 的约束小节（A2/A3：`i16`/`i32`；950：`i8`/`i16`/`i32`；均要求 `loc=vec`、`blayout=row_major`、有效区域相同）。

**3. 至少一条 `valid row == dst valid row` 的约束** → 在 `tile_scalar_immediate_ops.md` 的 `pto.tshrs` 约束中（有效区域必须相同）。

**4. 两个页面各自的"实现检查"小节覆盖了哪些代际** → 均覆盖 **A2/A3 与 950**（不覆盖 A6）。

---

## 第 16 章 如何读规范（进阶）

### 概念题

**1. MIRROR 页面中哪些小节是规范性的，哪些是非规范性的？**

- **非规范**：`Reader guide`、`Examples`；
- **元数据**：`GENERATED FROM`、`Normative ASL source`；
- **规范身份**：`Normative identity`；
- **契约（规范摘要）**：`Classification and execution engine`、`Assembly`、`Encoding`、`Encoding class`、`Operands and results`、`Block composition`、`Defaults and encoded zero`、`Legality`、`State effects`、`Memory effects and ordering`、`Exceptions`；
- **规范片段**：`Decode`、`Operation`（从 ASL 生成的函数片段）。

**最终权威仍是 ASL**（MIRROR 是派生文档）。

**2. 为什么不能从 ASL 入门？**

ASL 是形式化定义，面向实现、验证和规范维护者。直接读会遇到三个问题：
① 不知道这条指令"用来干什么"；
② 不知道哪些字段是实现细节、哪些是架构契约；
③ 不知道当前读的函数是否真的参与执行。

正确顺序：先用 LIB 学会用，再用 MIRROR 看契约摘要，最后用 ASL 确认关键 MUST。

**3. NDF 契约块与 DOC 函数块各起什么作用？**

- **NDF 契约块**（`NDF-BEGIN ... NDF-END`）：用 MUST/MUST NOT 语句写规范要求——这是"架构必须满足"的条文；
- **DOC 函数块**（`DOC-BEGIN: decode` / `operation` 等）：定义 decode/operation 函数，说明"这条指令在 ASL 里如何被识别、检查、执行"。

**注意**：DOC 函数是 ASL 中的定义方式，架构契约以 MUST 语句和整体语义为准；不要把 DOC 函数当成"架构必须这样实现"。

### 代码阅读

打开 TADD 的 MIRROR 页面：

**1. `GENERATED FROM` 和 `Normative ASL source` 的路径。**

均为 `asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`。

**2. `Standalone opcode` 的值。**

`no`（`standalone_opcode: false`）。

**3. `PadValue` 的默认值和显式编码。**

默认 `Null`；显式 `00`/`01`/`10`/`11` → `Zero`/`Max`/`Min`/`Null`。

**4. `Exceptions` 中至少三条故障条件。**

任选三条：缺少 `LB0`；`B.IOT` 格式错误；出现 `B.IOR`/`B.IOS`；源形状或载体宽度不匹配；源元素未定义；不支持的 `DataType`；目的容量非法。

### 纸面实验

**1. 从 LIB 的 TADD 页面找出 A2/A3 支持的元素类型。**

`int32_t`、`int16_t`、`half`、`float`。

**2. 从 MIRROR 的 TADD 页面找出架构接受的数据类型集合。**

`FP64`、`FP32`、`TF32`、`HF32`、`FP16`、`BF16`、`E4M3`、`E5M2`、`S64`、`S32`、`S16`、`S8`、`U64`、`U32`、`U16`、`U8`（共 16 种）。

**3. 从 ASL 的 NDF 契约块找出关于 LB0/LB1/LB2 的 MUST 语句。**

> LB0 MUST provide nonzero ValidCol; omitted LB1 MUST select ValidRow=1; omitted LB2 MUST select Col=ValidCol. Omitted B.DATR MUST select Null padding; explicit PadValue 00, 01, 10, and 11 MUST select Zero, Max, Min, and Null respectively.

**4. 把这三条信息写成一张"层次—来源—结论"表。**

| 层次 | 来源 | 结论 |
|---|---|---|
| 实现约定（代际） | [LIB] `TADD_zh.md` 实现检查（Atlas A2/A3） | A2/A3 只允许 `int32_t`、`int16_t`、`half`、`float` |
| 架构契约 | [MIRROR] `TADD.md` `Legality` | 接受 16 种类型；但浮点逐元素 profile 只对 `FP64`/`FP32`/`FP16`/`BF16` 给出元素结果 |
| 架构契约（条文） | [SPEC] `TADD.asl` NDF | `LB0` 必须提供非零 `ValidCol`；省略 `LB1` → `ValidRow=1`；省略 `LB2` → `Col=ValidCol`；省略 `B.DATR` → `Null` 填充 |

### 规范溯源

打开 `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl`：

**1. 摘录一条以 `MUST` 开头的语句。**

例如：

> TADD MUST select VEC Mode 0 Function 0 and MUST consume exactly two ordered Local Tile sources plus one newly allocated Local Tile destination.

**2. 找到 `TADDDataTypeLegal` 调用的函数名。**

`TileVecArithmeticDataTypeSupported`。

**3. 找到 `ExecuteTADD` 调用的函数名。**

`ExecuteTileBinary`。

**4. 说明 `Reader guide` 与这些 MUST 的关系。**

`Reader guide` 是**非规范解释**，帮助理解设计意图；MUST 语句是**规范要求**。`Reader guide` 不能推翻 `Legality`/`Exceptions`/ASL 的 MUST；最终行为由 ASL 拥有。

---

## 第 17 章 字节码、工具链与后端画像（选读）

### 概念题

**1. 虚拟 ISA、AS、后端降层三层各自负责什么？**

- **虚拟 ISA 层**：架构可见语义；
- **AS 层**：用于验证与变换的结构化强类型表示（模块与符号契约、函数/基本块结构及顺序、SSA 值拓扑、操作 schema、显式同步与内存副作用）；
- **后端降层层**：目标相关合法化与代码生成。

**底线**：后端特化必须保持虚拟 ISA 可观察行为。

依据：[MANUAL] `08-virtual-isa-and-ir_zh.md` §8.2–§8.3。

**2. 结构验证器与目标合法性验证器的区别是什么？**

| 验证器 | 负责什么 | 是否目标相关 |
|---|---|---|
| 结构验证器（IR 层） | 操作 schema、元数、类型类别、必需属性 | **必须与目标无关** |
| 目标合法性验证器（后端层） | 选定后端画像下的 dtype/layout/location/shape 组合 | **目标相关**；对不支持组合输出确定性诊断 |

**解释了一个常见现象**：一段 IR 可能"结构合法"但在某个后端上"目标不合法"。

**3. 降层必须保持哪三个不变量？**

① 有效区域语义；② 显式顺序依赖（`event`、event synchronization、内存顺序点）；③ 架构定义域内的操作语义。

**同时**：降层**不得**将实现定义行为静默改写为架构定义行为。

### 代码阅读

阅读 §17.5.2 的验证流水：

**1. 哪些步骤属于结构验证？**

第 2 步（IR 序列化为字节码之前运行结构验证器）与第 5 步（字节码反序列化后再次运行结构验证器）。

**2. 哪一步是可选的？**

第 6 步（可选运行目标合法性验证器）。

**3. CI 应覆盖哪几步？**

**前 1–5 步**：前端生成 PTO IR → 运行结构验证器 → IR 序列化为字节码 → 字节码反序列化为 IR → 再次运行结构验证器。第 6 步（目标合法性验证器）不在 CI 必覆盖范围内。

### 纸面实验

**1. 一段 IR 通过了结构验证，但使用了某后端不支持的 layout。它会在哪一层被拒绝？**

在**目标合法性验证器**（后端层）被拒绝，输出确定性诊断。结构验证器是目标无关的，不检查具体后端的 layout 支持。

**2. 字节码序列化无法保留 SSA 拓扑时，按 v1 契约应该怎么做？**

**必须确定性失败**（fail-closed）。v1 模块必须保留操作/基本块/函数顺序、SSA 定义-使用拓扑、操作数/结果类型信息、必需属性与模式元数据、符号与入口身份；**无法无损保留时序列化必须确定性失败**——"宁可不写，也不写错"。

**3. 一个后端从 Level 2 退化到 Level 1，按变更管理应该怎么处理？**

- 画像文档必须在**同一变更集**中更新；
- 必须说明一致性影响；
- **对已发布等级的回归必须视为发布阻断**，除非有明确豁免和理由。

### 约束核对

| # | 问题 | 结论 | 依据 |
|---:|---|---|---|
| 1 | 后端画像必须记录哪五类内容？ | ① 支持的指令族与操作形式；② 支持的 dtype/layout/location/shape 组合；③ 同步与内存顺序限制；④ 实现定义行为边界；⑤ 对不支持特性的诊断策略 | [MANUAL] `11-backend-profiles-and-conformance_zh.md` §11.2 |
| 2 | 四个一致性维度是什么？ | 语义一致性（指令行为）、合法性一致性（契约验证）、顺序一致性（同步与内存可见性）、诊断一致性（确定性且可执行错误） | 同上 §11.4 |
| 3 | Level 3 的含义是什么？ | **跨层稳定性**：AS/字节码/后端转换后语义、顺序、诊断保持稳定 | 同上 §11.5 |
| 4 | 未知必需字段/未知可选字段/未知操作的默认处理策略分别是什么？ | 未知**必需**字段：**拒绝**；未知**可选**字段：除非兼容模式显式允许，否则**拒绝**；未知**操作**：以确定性"未支持操作"诊断**拒绝** | [MANUAL] `09-bytecode-and-toolchain_zh.md` §9.4 |

### 规范溯源

打开以下 MANUAL 章节整理：

- `08-virtual-isa-and-ir_zh.md`：三层契约（§8.2）、AS 对象模型（§8.3）、验证边界（§8.4）、降层不变量（§8.5）；
- `09-bytecode-and-toolchain_zh.md`：表示层次（§9.2）、v1 模块契约、验证流水（§9.4）、诊断/兼容/往返；
- `11-backend-profiles-and-conformance_zh.md`：画像（§11.2）、能力门控、四个一致性维度（§11.4）、四个等级（§11.5）、测试矩阵与变更管理。

**补充**：形式化内存顺序见 [MIRROR] `pto-spec-v0.59.1.0/docs/arch/memory-model/ordering.md` 与 [SPEC] `asl/arch/memory-model/ordering.asl`（第 17 章 §17.9）。

---

## 第 18 章 综合案例工作坊

### 概念题

**1. 用知识图谱解释"Tile → 有效区域 → TADD → 同步 → 内存顺序"的学习依赖。**

- `Tile` 是计算对象；`有效区域` 定义 Tile 上"哪些元素有语义"；
- `TADD` 的语义建立在 Tile 与有效区域之上（迭代域取 `dst` 的有效行列）；
- `同步` 决定 TADD 与前后操作（`TLOAD`/`TSTORE`）之间的执行顺序与可见性；
- `内存顺序` 决定跨代理的可见性边界——同步点之前写 GM，同步点之后才能被依赖消费者看到。

**依赖方向**：Tile → 有效区域 → 指令族/TADD ← 同步 ← 内存顺序（同步与内存顺序是 TADD 的约束来源，不是它的前置）。

**注意**：知识图谱是**教学组织图**，边表示学习依赖，不表示硬件数据流或架构强制关系。

**2. 为什么设计审查要按"数据层—有效区域—类型/布局—同步—代际—规范"的顺序？**

因为这个顺序对应**成本递增、影响递减**的排查逻辑：
- 数据层错（把指针当 Tile、view 与 tile 混用）→ 后面全错；
- 有效区域错 → 结果错但编译过；
- 类型/布局错 → 通常编译期或验证期报错；
- 同步错 → 结果不稳定、跨后端不一致；
- 代际错 → 只在特定目标上失败；
- 规范层 → 只在 LIB 与 MIRROR 说法不一致时才需要。

先查前面的层，能避免在后面的层做无效排查。

**3. 如果 LIB 与 MIRROR 对 TADD 的类型集合不同，应该怎样写结论？**

写成**层次差异**，不写成矛盾：

> TADD 的**架构接受集合**（[MIRROR] `TADD.md` `Legality`）包含 `BF16`；但 **A2/A3 的实现检查**（[LIB] `TADD_zh.md`）只允许 `int32_t`、`int16_t`、`half`、`float`。因此 `bfloat16_t` 在架构上合法，在 A2/A3 上不通过实现检查。

**不要**写成"两个文档不一致"或"以 LIB 为准"。

### 代码阅读

阅读 §18.1 的审查对象（完整逐步拆解见第 7A 章 §7A.8）：

**1. `gin`/`gout` 与 `src0`/`src1`/`dst` 分别属于哪一层？**

`gin`/`gout` 属于第 ② 层（全局张量视图）；`src0`/`src1`/`dst` 属于第 ④ 层（本地 Tile）。

**2. TLOAD 的源/目的分别是什么？TSTORE 呢？**

- `TLOAD(src0, gin)`：源 = GlobalTensor（全局视图），目的 = Tile；
- `TSTORE(gout, dst)`：源 = Tile，目的 = GlobalTensor。

**3. TADD 的迭代域由谁决定？三个操作数的运行时有效区域应满足什么关系？**

由 `dst` 的有效行列决定；三个操作数的**运行时有效行列数必须完全相同**（A2A3/A5/CPU_SIM）。

**4. 这段代码缺少哪些同步信息？在 Auto/Manual 下分别意味着什么？**

缺少：生产者/消费者之间的显式事件（`set_flag`/`wait_flag`）、跨代理可见性边界、`gout` 的构造。

- **Auto**：工具链可推导 `TLOAD → TADD → TSTORE` 之间的 RAW 依赖；但跨代理可见性仍需按第 6 章建立。
- **Manual**：程序员必须显式提供同步；`TASSIGN` 用于放置（Manual 下有效，Auto 下空操作）。

**关键**：示例没写同步 ≠ 不需要同步。

### 纸面实验

**1. `dst` 有效区域 32×32，`src0` 32×32，`src1` 31×32。TADD 在 A2/A3 上是否合法？为什么？**

**不合法**。A2A3（以及 A5、CPU_SIM）要求三个操作数的运行时有效行列数完全相同；`src1` 的有效行是 31 而 `dst`/`src0` 是 32，触发断言失败。

**2. `src0`/`src1`/`dst` 都是 `float` 行主序，但 `src1` 的布局是列主序。TADD 在 A2/A3 上是否合法？**

**不合法**。A2/A3 的 TADD 实现检查要求三个 Tile 的布局都必须是行主序（`TileData::isRowMajor`）；`src1` 是列主序，不满足。

**注意**：CPU_SIM 不额外限制为行主序，所以同一段代码在 CPU_SIM 上可能通过——**这是 CPU_SIM 与硬件的差异，不能反推硬件合法**。

**3. 目标代际是 A6，`TSHRS` 使用 `scalar=-1`。行为是什么？如果目标换成 A2/A3 呢？**

- **A6**：**合法**，负标量使方向反转为**左移**，移位量 `|-1| = 1`；64 位类型移位量按 `scalar & 63` 截断。
- **A2/A3**：**不合法**。A2/A3 和 950 只支持零和正标量。

依据：[LIB] `TSHRS_zh.md` 实现检查 (A6)。

### 规范溯源

选择本案例中的一条断言（例如"TADD 有效区域外默认 Null"），完成：

**1. LIB 页面有没有直接说明？**

**没有**。`TADD_zh.md` 完全没提填充规则（这正是 LIB 缺 `Implementation-defined behavior` 章节的表现）。

**2. MIRROR 页面在哪一小节说明？**

两处：
- `Defaults and encoded zero`："Omitted B.DATR selects PadValue=Null"；
- `State effects`："Null padding remains undefined while Zero, Max, and Min padding are defined"。

**3. ASL 的哪条 MUST 语句说明？**

NDF 契约块：

> Omitted B.DATR MUST select Null padding; explicit PadValue 00, 01, 10, and 11 MUST select Zero, Max, Min, and Null respectively.

**4. 写出"断言—层级—路径"的三行记录。**

| 断言 | 层级 | 路径 |
|---|---|---|
| TADD 省略 `B.DATR` 时有效区域外默认 `Null`（未定义） | [MIRROR] | `pto-spec-v0.59.1.0/docs/tile/elementwise-tile-tile/arithmetic/TADD.md` §`Defaults and encoded zero` / §`State effects` |
| 同上 | [SPEC] | `pto-spec-v0.59.1.0/asl/tile/elementwise-tile-tile/arithmetic/TADD.asl` NDF 契约块 |
| LIB 页面未覆盖该断言 | [LIB] | `pto-isa-v9.2.2/docs/isa/TADD_zh.md`（无填充相关小节） |

---

## G.9 覆盖统计

| 章 | 概念题 | 代码阅读 | 纸面实验 | 约束核对 | 规范溯源 | 小计 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 3 | 1 | — | 3 | 10 |
| 2 | 3 | 3 | 1 | — | 3 | 10 |
| 3 | 3 | 3 | 3 | — | 3 | 12 |
| 4 | 3 | 4 | 3 | — | 3 | 13 |
| 5 | 3 | 3 | 4 | — | 3 | 13 |
| 6 | 3 | 3 | 3 | — | 3 | 12 |
| 7A | 5 | 6 | 4 | 4 | 3 | 22 |
| 7B | 4 | 5 | 3 | 5 | 4 | 21 |
| 8 | 3 | 3 | 3 | 5 | 3 | 17 |
| 9 | 3 | 3 | 3 | 5 | 3 | 17 |
| 10 | 4 | 3 | 3 | 4 | 3 | 17 |
| 11A | 5 | 4 | 3 | 4 | 3 | 19 |
| 11B | 4 | 4 | 3 | 4 | 3 | 18 |
| 12 | 3 | 3 | 3 | 4 | 4 | 17 |
| 13 | 3 | 3 | 4 | 4 | 4 | 18 |
| 14 | 3 | 3 | 3 | 4 | 3 | 16 |
| 15 | 4 | 4 | 4 | 4 | 4 | 20 |
| 16 | 3 | 4 | 4 | — | 4 | 15 |
| 17 | 3 | 3 | 3 | 4 | 3 | 16 |
| 18 | 3 | 4 | 3 | — | 4 | 14 |
| **合计** | | | | | | **309** |

**说明**：303 道编号题 + 6 道非编号题（第 1、2 章的纸面实验各 1 道；第 9、10、14、17 章的规范溯源各 1 组，本附录按组给出答案）。第 9 章规范溯源、第 14 章规范溯源、第 17 章规范溯源按"整组"作答，不逐条编号。

## G.10 维护说明

新增或修改练习题时：
1. 同步更新本附录对应章节的答案；
2. 保持"要点 + 依据"格式，依据必须是可核对的路径；
3. 材料未覆盖的题目，答案必须写"本地材料未覆盖"并说明需要补哪一层，不要编造；
4. 更新 §G.9 的覆盖统计。


