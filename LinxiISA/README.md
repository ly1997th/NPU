# LinxiISA 灵犀指令集架构

这里是 NPU 仓库中的 LinxiISA 学习与教材目录。教材以公开规范站点的 v0.58 架构合约为主线，面向从未系统阅读 ISA 文档的读者。

LinxiISA 将程序组织为带有边界和属性的块。块把控制流、数据流、执行资源和恢复上下文放在一个架构对象中。学习时应先建立执行模型，再阅读助记符和编码字段。

## 教材入口

- [教材总览](textbook/README.md)
- [00 总览与学习路线](textbook/00-总览与学习路线.md)
- [01 从程序到块执行](textbook/01-从程序到块执行.md)
- [02 块指令与执行生命周期](textbook/02-块指令与执行生命周期.md)
- [03 架构状态与寄存器](textbook/03-架构状态与寄存器.md)
- [04 编码与指令族](textbook/04-编码与指令族.md)
- [05 控制流、程序序与异常](textbook/05-控制流程序序与异常.md)
- [06 标量、向量、Tile 与数据搬运](textbook/06-标量向量Tile与数据搬运.md)
- [07 特权级、中断与系统寄存器](textbook/07-特权级中断与系统寄存器.md)
- [08 汇编、工具链与调试](textbook/08-汇编工具链与调试.md)
- [09 综合项目与规范溯源](textbook/09-综合项目与规范溯源.md)
- [10 v0.58 架构契约](textbook/10-v0.58架构契约.md)
- [11 从 ISA 到微架构](textbook/11-从ISA到微架构.md)
- [12 练习参考与核验清单](textbook/12-练习参考与核验清单.md)
- [术语表](textbook/术语表.md)

## 阅读原则

1. 先确认目标版本，再阅读字段和编码。
2. 先问一条操作改变了哪些架构状态，再问它由哪个执行单元完成。
3. 将块头、块体、寄存器、内存、程序序和异常放在同一条执行路径上理解。
4. 不用其他架构的经验补齐 LinxiISA 没有明确规定的语义。
5. 机器可读定义与目标版本的规范页面优先于历史文章和实现猜测。

## 版本与来源

教材以 [linxisa.github.io](https://linxisa.github.io/) 为主要公开资料入口。v0.58 架构合约页面说明，机器可读的唯一权威来源是 `isa/v0.58/linxisa-v0.58.json` 以及同目录下的状态和发布文件。公共标量、块和 Tile 指令需要与 PTO ISA 0.58 保持一致，LinxISA 额外保留两级向量架构。

- [v0.58 架构合约](https://linxisa.github.io/architecture/v0.58-architecture-contract/)
- [总体架构](https://linxisa.github.io/isa/arch/)
- [块指令定义](https://linxisa.github.io/isa/arch/bisa/)
- [执行模型](https://linxisa.github.io/isa/arch/execute/)
- [执行机制](https://linxisa.github.io/isa/arch/executemachine/)
- [程序序](https://linxisa.github.io/isa/arch/prgorder/)
- [中断异常](https://linxisa.github.io/isa/arch/exception/)
- [上游 linx-isa 仓库](https://github.com/LinxISA/linx-isa)
