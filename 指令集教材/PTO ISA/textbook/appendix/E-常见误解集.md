# 附录 E 常见误解集

本附录汇总全书反复出现的误解。每条给出“误解—纠正—依据”。依据使用章节号与材料路径，便于回查。

| # | 常见误解 | 纠正 | 依据 |
|---|---|---|---|
| 1 | PTO 是一种硬件 ISA。 | PTO 是虚拟指令集架构（Virtual ISA）；微架构调度、片上布局实现、后端优化不属于架构定义。 | 第 1 章；MANUAL 01 §1.3 |
| 2 | Tile 就是一个大寄存器。 | Tile 带元素类型、物理形状、有效区域、位置-意图角色、布局/对齐等属性，合法性是多维度的。 | 第 1、3 章；MANUAL 03 §3.4 |
| 3 | Auto 模式没有规则。 | Auto 只是把放置/顺序/调度更多交给工具链；生成代码仍必须保持虚拟 ISA 语义。 | 第 1、12 章；MANUAL 01 §1.2、07 §7.2 |
| 4 | C++ 接口就是架构契约。 | C++ 接口是实现库的暴露方式；架构契约在 SPEC/MIRROR。 | 第 1、7 章；MANUAL 01 §1.4 |
| 5 | 代码里相邻就是有序。 | PTO 只保证数据依赖、事件依赖和显式同步定义的顺序。 | 第 2、5 章；MANUAL 02 §2.5 |
| 6 | 所有 block 按固定编号顺序执行。 | 独立 block 可以并行、乱序、映射到不同资源；PTO 承诺可观察语义不被破坏。 | 第 2 章；COMMUNITY machine_model |
| 7 | `block_idx` 与 `subblock_idx` 是一回事。 | `block_idx` 是逻辑 block 编号；`subblock_idx` 是 block 内更细粒度的执行参与者编号。 | 第 2 章；COMMUNITY machine_model |
| 8 | 所有数据交换都要用 CV Pipe。 | 普通 GM 读写、本地 Tile 计算或常规 TLOAD/TSTORE 通常不需要 CV Pipe。 | 第 2、11A 章；COMMUNITY cv_pipe |
| 9 | 物理形状就是有效形状。 | `Rows/Cols` 是物理存储形状；`GetValidRow()/GetValidCol()` 是有效区域；改变有效形状不改变物理步长。 | 第 3 章；LIB conventions_zh |
| 10 | 有效区域外一定是 0 或被保留。 | 默认未指定；TADD 默认 `Null`，显式 `Zero/Max/Min` 才是已定义填充。 | 第 3、7 章；MIRROR TADD |
| 11 | TADD 三个操作数必须使用完全相同的 C++ Tile 类型。 | TADD 允许不同 C++ Tile 类型，只要元素类型相同、运行时有效行列一致。 | 第 3、7 章；LIB TADD_zh |
| 12 | 合法类型在所有代际都一样。 | 类型支持分“架构接受集合”和“实现检查”；A2/A3、950、A6、CPU_SIM 可能不同。 | 第 7、14 章；LIB TADD_zh、TSHRS_zh |
| 13 | TADD 是一条独立机器指令。 | MIRROR 明确 `Standalone opcode: no`；TADD 由 `BSTART.VEC` 选择。 | 第 7、16 章；MIRROR TADD |
| 14 | MIRROR 的 `Reader guide` 是规范。 | `Reader guide` 明确是非规范性解释；最终行为由 ASL 拥有。 | 第 16 章；MIRROR TADD |
| 15 | TADD 会写全局内存。 | MIRROR 明确 TADD 的 memory effects 为 none；它只写目的 Tile。 | 第 7B 章；MIRROR TADD |
| 16 | 示例没写事件，就说明不需要同步。 | 示例可能是 Auto 风格；依赖是否存在、是否需要显式同步，要看生产者/消费者边界。 | 第 5、7、12 章；LIB TADD_zh、MANUAL 05/07 |
| 17 | `SYNCALL` 能保证数据可见性。 | `SYNCALL` 只保证 barrier 到达；业务数据的顺序与可见性要调用方自己保证（含 `dcci`/`dsb`）。 | 第 11A 章；LIB SYNCALL_zh |
| 18 | `TASSIGN` 在任何模式下都生效。 | 自动模式（`__PTO_AUTO__`）下 Tile 的 `TASSIGN` 是空操作。 | 第 11、12 章；LIB TASSIGN_zh |
| 19 | Auto 与 Manual 是两种语言。 | 它们是同一执行模型下的两种使用方式，最终都必须满足数据依赖、资源位置、同步边界清晰。 | 第 2、12 章；COMMUNITY execution_model |
| 20 | `docs/isa/` 的 141 个中文页都是指令页。 | 141 个顶层中文页 = 139 个指令页 + `README_zh.md`/`conventions_zh.md` 两个参考页。 | 附录 B；本地 `docs/isa/` |
| 21 | 在单后端能跑就代表可移植。 | 可移植性要求落在后端交集画像内，并做能力门控/回退；单后端结果不够。 | 第 12、14、17 章；MANUAL 07/11 |
| 22 | 本地材料没写就可以用预训练知识补全。 | 本地材料未覆盖就写“本地材料未覆盖”，并说明需要补充哪一层。 | 第 0 章；本书约定 |

## 使用建议

- 读完一章后，回到本表找对应条目，用自己的话复述“误解—纠正—依据”。
- 做设计审查时，把本表当作检查清单：如果代码/文档出现表中说法，先停下来查材料。
- 发现新的常见误解，补充到本表，并写明依据路径。
