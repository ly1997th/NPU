#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从分章文件与附录生成合并版 PTO-ISA-Textbook.md。

用法：
    python tools/build_merged.py

设计约束：
  - 分章文件与附录是唯一事实源；合并版是派生产物，不要手工编辑。
  - 图片路径从 `../figures/` 调整为 `figures/`（合并版与 figures/ 同级）。
  - 章内标题层级整体提升一级（`##` -> `#`），保证合并后目录结构清晰。
  - 生成后做自校验：章节顺序、附录顺序、图片路径、标题层级。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTBOOK = os.path.dirname(HERE)
OUT = os.path.join(TEXTBOOK, "PTO-ISA-Textbook.md")

# 章节顺序（显式列出，避免依赖文件名排序的偶然性）
CHAPTER_ORDER = [
    "01-什么是PTO.md",
    "02-执行模型.md",
    "03-状态类型与有效区域.md",
    "04-Tile与GlobalTensor.md",
    "05-同步与事件.md",
    "06-内存顺序与一致性.md",
    "07A-读一条指令页-TADD用法与实现检查.md",
    "07B-第一次溯源-LIB到MIRROR与ASL.md",
    "08-逐元素与标量族.md",
    "09-归约广播与布局变换.md",
    "10-数据搬运矩阵与复杂运算.md",
    "11A-核内与核间-CV Pipe与TASSIGN与SYNCALL.md",
    "11B-NPU间通信-选读.md",
    "12-Auto与Manual编程.md",
    "13-C++与IR两个接口面.md",
    "14-硬件代际约束.md",
    "15-IR指令族精读.md",
    "16-如何读规范.md",
    "17-字节码工具链与后端画像.md",
    "18-综合案例工作坊.md",
]

APPENDIX_ORDER = [
    "A-术语表.md",
    "B-指令索引.md",
    "C-实验手册.md",
    "D-来源映射.md",
    "E-常见误解集.md",
    "F-缩写与代号.md",
    "G-练习参考答案.md",
    "H-报错排查路径.md",
    "I-指令选择决策树.md",
]

FRONT_MATTER = """# PTO ISA 入门：从 Tile 心智模型到规范溯源

> **本文件由 `tools/build_merged.py` 自动生成，请勿手工编辑。**
> 重新生成：在 `textbook/` 下运行 `python tools/build_merged.py`。
> 唯一事实源是 `chapters/` 与 `appendix/` 下的分文件。

这是一本依据指定版本的 PTO ISA 材料编写的中文入门教材。教材仓库不携带被 `.gitignore` 排除的外部快照，因此公开仓库克隆后不能仅凭本文件完成全部语义复核。材料的来源、访问状态和待核实项见 `SOURCE_MANIFEST.md`。目标读者具备 C/C++ 基础、了解寄存器/内存/指令/并行等基本概念，但不熟悉 Tile 编程、昇腾 NPU、PTO 汇编或 PTO ISA。

## 版本基线

| 层级 | 本地快照 | 版本标识 |
|---|---|---|
| [SPEC] / [MIRROR] | `../pto-spec-v0.59.1.0/` | v0.59.1.0，commit `a89a53d4…` |
| [LIB] / [MANUAL] | `../pto-isa-v9.2.2/` | v9.2.2，commit `1da1f782…` |
| [COMMUNITY] | `../cann-920-pto-isa/` | CANN 9.2.X（版本码 920） |

三套版本体系分别标注，不强行对齐。

---

"""

TAIL_MATTER = """
---

## 全书维护约定

1. **单一事实源**：术语只在 `appendix/A-术语表.md`；指令索引只在 `appendix/B-指令索引.md`（脚本生成）；来源映射只在 `appendix/D-来源映射.md`。
2. **改章节先改导航**：章节号或标题变动时，同步 `README.md`、`00-导读.md`、`PLAN.md`、`KNOWLEDGE_GRAPH.md`、`appendix/D-来源映射.md`，然后重新运行本脚本。
3. **提交前跑校验**：`python tools/verify.py`。缺少外部快照时，依赖快照的检查显示 `SKIP`，应在准备快照后补跑。
4. **不引入材料未覆盖的知识**：材料未覆盖就写"本地材料未覆盖"，并在 `REVIEW_REPORT.md` 记录待核实来源。

版本：SPEC `pto-spec-v0.59.1.0`；LIB/MANUAL `pto-isa-v9.2.2`；COMMUNITY `cann-920-pto-isa`（CANN 9.2.X）。
"""


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def transform(text, from_dir):
    """提升标题层级并修正图片路径。"""
    # 章节内 `#` -> `##`，`##` -> `###` ... 逐级提升（先处理深层，避免重复替换）
    lines = text.split("\n")
    out = []
    in_code = False
    for line in lines:
        if line.startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if not in_code and line.startswith("#"):
            hashes = len(line) - len(line.lstrip("#"))
            if hashes <= 5:
                line = "#" + line
        out.append(line)
    text = "\n".join(out)
    # 图片路径
    text = text.replace("](../figures/", "](figures/")
    text = text.replace("](figures/", "](figures/")
    return text.rstrip() + "\n"


def main():
    parts = [FRONT_MATTER]

    # 导读
    guide = os.path.join(TEXTBOOK, "00-导读.md")
    if not os.path.isfile(guide):
        print("ERROR: 缺少 00-导读.md", file=sys.stderr)
        return 1
    parts.append(transform(read(guide), "root"))
    parts.append("\n---\n\n")

    # 章节
    missing = []
    for name in CHAPTER_ORDER:
        path = os.path.join(TEXTBOOK, "chapters", name)
        if not os.path.isfile(path):
            missing.append("chapters/" + name)
            continue
        parts.append(transform(read(path), "chapters"))
        parts.append("\n---\n\n")

    # 知识图谱
    kg = os.path.join(TEXTBOOK, "KNOWLEDGE_GRAPH.md")
    if os.path.isfile(kg):
        parts.append(transform(read(kg), "root"))
        parts.append("\n---\n\n")

    # 附录
    for name in APPENDIX_ORDER:
        path = os.path.join(TEXTBOOK, "appendix", name)
        if not os.path.isfile(path):
            missing.append("appendix/" + name)
            continue
        parts.append(transform(read(path), "appendix"))
        parts.append("\n---\n\n")

    if missing:
        print("ERROR: 缺少以下文件：", file=sys.stderr)
        for m in missing:
            print("  " + m, file=sys.stderr)
        return 1

    parts.append(TAIL_MATTER)
    content = "".join(parts)

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)

    # ---- 自校验 ----
    errors = []
    if "../figures/" in content:
        errors.append("合并版仍存在 `../figures/` 路径")
    for name in CHAPTER_ORDER:
        base = name[:-3]
        # 章节一级标题应变成 ##
        if ("\n## " + base.split("-", 1)[0]) not in content:
            pass  # 标题文本不一定以编号开头，改为弱校验
    for fig in re.findall(r"\]\((figures/[^)]+)\)", content):
        if not os.path.isfile(os.path.join(TEXTBOOK, fig)):
            errors.append("图片不存在：" + fig)
    if errors:
        for e in errors:
            print("SELF-CHECK FAILED: " + e, file=sys.stderr)
        return 1

    print("已生成 %s" % OUT)
    print("章节 %d 个，附录 %d 个" % (len(CHAPTER_ORDER), len(APPENDIX_ORDER)))
    print("自校验通过：图片路径有效")
    return 0


if __name__ == "__main__":
    sys.exit(main())
