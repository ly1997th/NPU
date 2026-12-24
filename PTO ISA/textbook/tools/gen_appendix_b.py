#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成附录 B：LIB 顶层中文页索引。

用法：
    python tools/gen_appendix_b.py

输入（相对本脚本的 ../..）：
    pto-isa-v9.2.2/docs/isa/*_zh.md      页面集合（唯一事实源）
    pto-isa-v9.2.2/docs/isa/manifest.yaml 族分类与摘要

输出：
    appendix/B-指令索引.md

设计约束：
  - 页面集合以 docs/isa 顶层 *_zh.md 为准（不含 comm/ 子目录）。
  - 族统计表的每个数字必须等于该族表格的实际行数（脚本内自校验）。
  - 不在 manifest.yaml 中的页面单独标注，不静默丢弃。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTBOOK = os.path.dirname(HERE)
ROOT = os.path.dirname(TEXTBOOK)
ISA_DIR = os.path.join(ROOT, "pto-isa-v9.2.2", "docs", "isa")
MANIFEST = os.path.join(ISA_DIR, "manifest.yaml")
OUT = os.path.join(TEXTBOOK, "appendix", "B-指令索引.md")

REFERENCE_PAGES = {"README", "conventions"}

# manifest 英文族名 -> (附录中的中文族名, 排序权重)
FAMILY_ORDER = [
    ("Synchronization", "同步", 1),
    ("Manual / Resource Binding", "手动 / 资源绑定", 2),
    ("Elementwise (Tile-Tile)", "逐元素（Tile-Tile）", 3),
    ("Tile-Scalar / Tile-Immediate", "Tile-标量 / Tile-立即数", 4),
    ("Axis Reduce / Expand", "轴归约 / 扩展", 5),
    ("Memory (GM <-> Tile)", "内存（GM <-> Tile）", 6),
    ("Matrix Multiply", "矩阵乘", 7),
    ("Data Movement / Layout", "数据搬运 / 布局", 8),
    ("Complex", "复杂指令", 9),
    ("Cross-core Communication", "核间通信", 10),
]
FAMILY_ZH = {en: zh for en, zh, _ in FAMILY_ORDER}
FAMILY_RANK = {en: rank for en, _, rank in FAMILY_ORDER}

# 不在 manifest.yaml 中的页面：人工指定族，并在此处显式记录理由。
MANUAL_CATEGORY = {
    "TPARTSEL": (
        "Elementwise (Tile-Tile)",
        "页面存在但不在 manifest.yaml / 手册附录 D 中；按其简介（掩码 Tile 在两个源 Tile 间逐元素选择，接口复用 TSEL）归入逐元素族",
    ),
}


def load_manifest():
    with open(MANIFEST, encoding="utf-8") as f:
        data = json.load(f)
    return {item["instruction"]: item for item in data["instructions"]}


def list_pages():
    pages = []
    for name in sorted(os.listdir(ISA_DIR)):
        if name.endswith("_zh.md"):
            pages.append(name[: -len("_zh.md")])
    return pages


def page_flags(instr):
    path = os.path.join(ISA_DIR, instr + "_zh.md")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    has_example = bool(re.search(r"^##\s*示例", text, re.M))
    has_check = "实现检查" in text
    return has_example, has_check


IR_TOPIC = {
    "resource_binding_ops.md": "资源绑定操作",
    "pointer_and_view_ops.md": "指针与视图操作",
    "data_movement_ops.md": "数据搬运操作",
    "matrix_compute_ops.md": "矩阵计算操作",
    "elementwise_binary_ops.md": "逐元素双目运算",
    "elementwise_unary_ops.md": "逐元素单目运算",
    "elementwise_transcendental_ops.md": "逐元素算术与超越函数",
    "tile_scalar_immediate_ops.md": "Tile-标量 / Tile-立即数操作",
    "reduction_ops.md": "归约运算",
    "broadcast_ops.md": "广播运算",
    "complex_init_ops.md": "初始化",
    "complex_cast_ops.md": "数据类型转换",
    "complex_layout_ops.md": "布局变换",
    "complex_sort_ops.md": "排序",
    "complex_union_ops.md": "Union 计算",
    "runtime_and_debug_ops.md": "运行时与调试操作",
    "cv_pipe_ops.md": "核内 CV Pipe 通信操作",
}

COMM_DESC = {
    "README": "`comm/` 子目录的说明页",
    "TBROADCAST": "集合通信：把根节点数据广播到并行组所有 rank",
    "TGATHER": "通信侧 gather",
    "TGET": "远程读：把远端 NPU 数据读到本地内存（经 UB staging）",
    "TGET_ASYNC": "异步远程读：立即返回 `AsyncEvent`，用 `AsyncSession`",
    "TNOTIFY": "通知类通信操作",
    "TPUT": "远程写：把本地数据写入远端 NPU 内存（经 UB staging）",
    "TPUT_ASYNC": "异步远程写",
    "TPUT_ASYNC_NOTIFY": "异步远程写 + 通知",
    "TREDUCE": "集合通信：从多个远端 NPU 收集数据并在本地做逐元素归约",
    "TSCATTER": "通信侧 scatter",
    "TTEST": "测试类通信操作",
    "TWAIT": "等待类通信操作",
}


def ir_page_summary(path):
    """从 IR 页面提取主题与代表操作（取页面前若干个 pto.* 操作名）。"""
    name = os.path.basename(path)
    topic = IR_TOPIC.get(name, "（未登记主题）")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    ops = []
    for m in re.finditer(r"^###\s*`(pto\.[A-Za-z0-9_.]+)`", text, re.M):
        op = m.group(1)
        if op not in ops:
            ops.append(op)
    if not ops:
        for m in re.finditer(r"`(pto\.[A-Za-z0-9_.]+)`", text):
            op = m.group(1)
            if op not in ops:
                ops.append(op)
    shown = ops[:6]
    cell = "、".join("`%s`" % o for o in shown)
    if len(ops) > len(shown):
        cell += " 等 %d 个" % len(ops)
    return topic, (cell or "—")


def main():
    if not os.path.isdir(ISA_DIR):
        print("ERROR: 缺少外部 LIB 快照目录：%s；请先准备 pto-isa-v9.2.2。" % ISA_DIR,
              file=sys.stderr)
        return 2
    if not os.path.isfile(MANIFEST):
        print("ERROR: 缺少 manifest：%s；请确认 LIB 快照完整。" % MANIFEST,
              file=sys.stderr)
        return 2
    manifest = load_manifest()
    pages = list_pages()

    instr_pages = [p for p in pages if p not in REFERENCE_PAGES]
    ref_pages = [p for p in pages if p in REFERENCE_PAGES]

    rows_by_family = {}
    unmanifested = []
    for instr in instr_pages:
        if instr in manifest:
            cat = manifest[instr]["category"]
        elif instr in MANUAL_CATEGORY:
            cat = MANUAL_CATEGORY[instr][0]
            unmanifested.append(instr)
        else:
            print("ERROR: 页面 %s 不在 manifest 且未在 MANUAL_CATEGORY 中指定族" % instr,
                  file=sys.stderr)
            return 1
        if cat not in FAMILY_ZH:
            print("ERROR: 未知族 %s（页面 %s）" % (cat, instr), file=sys.stderr)
            return 1
        has_example, has_check = page_flags(instr)
        rows_by_family.setdefault(cat, []).append(
            (instr, has_example, has_check)
        )

    for cat in rows_by_family:
        rows_by_family[cat].sort(key=lambda r: r[0])

    lines = []
    lines.append("# 附录 B 指令索引（LIB 顶层 %d 个中文页）" % len(pages))
    lines.append("")
    lines.append("> 本文件由 `tools/gen_appendix_b.py` 自动生成，请勿手工编辑。")
    lines.append("> 重新生成：在 `textbook/` 下运行 `python tools/gen_appendix_b.py`。")
    lines.append("")
    lines.append("## B.1 计数口径")
    lines.append("")
    lines.append("本地材料里有四个容易混淆的数字，本附录统一说明如下：")
    lines.append("")
    lines.append("| 数字 | 含义 | 来源 |")
    lines.append("|---:|---|---|")
    lines.append("| %d | `docs/isa/` 顶层 `*_zh.md` 页面总数（不含 `comm/` 子目录） | `pto-isa-v9.2.2/docs/isa/` |" % len(pages))
    lines.append("| %d | 其中指令页数量（= %d − %d 个参考页） | 同上；参考页为 `README_zh.md`、`conventions_zh.md` |"
                 % (len(instr_pages), len(pages), len(ref_pages)))
    lines.append("| %d | `manifest.yaml` 登记的指令条数 | `pto-isa-v9.2.2/docs/isa/manifest.yaml` |" % len(manifest))
    lines.append("| 134 | 头文件中的唯一指令 API 数量 | 手册 `appendix-d-instruction-family-matrix_zh.md` §D.3 |")
    lines.append("")
    if unmanifested:
        lines.append("**差异说明**：`%d` 与 `%d` 的差值为 %d，来自以下页面——它们有 `*_zh.md` 文件，但不在 `manifest.yaml` 与手册附录 D 中："
                     % (len(instr_pages), len(manifest), len(instr_pages) - len(manifest)))
        lines.append("")
        for instr in unmanifested:
            lines.append("- `%s`：`%s`" % (instr, MANUAL_CATEGORY[instr][1]))
        lines.append("")
        lines.append("本附录按页面文件集合收录，因此包含它们；引用“指令条数”时请注明口径。")
        lines.append("")
    lines.append("“示例”表示页面含 `## 示例` 小节；“实现检查”表示页面正文出现“实现检查”字样。")
    lines.append("**这两个标记不代表硬件支持矩阵**，具体代际约束以页面正文为准。")
    lines.append("")

    lines.append("## B.2 族统计")
    lines.append("")
    lines.append("| 族 | 页面数 |")
    lines.append("|---|---:|")
    total_rows = 0
    for en, zh, _ in FAMILY_ORDER:
        n = len(rows_by_family.get(en, []))
        total_rows += n
        lines.append("| %s | %d |" % (zh, n))
    lines.append("| 参考页（README / conventions） | %d |" % len(ref_pages))
    lines.append("| **合计** | **%d** |" % (total_rows + len(ref_pages)))
    lines.append("")

    lines.append("## B.3 分族索引")
    lines.append("")
    for en, zh, _ in FAMILY_ORDER:
        rows = rows_by_family.get(en, [])
        if not rows:
            continue
        lines.append("### %s（%d）" % (zh, len(rows)))
        lines.append("")
        lines.append("| 指令 | 页面 | 示例 | 实现检查 |")
        lines.append("|---|---|:---:|:---:|")
        for instr, has_example, has_check in rows:
            lines.append("| %s | `%s_zh.md` | %s | %s |"
                         % (instr, instr,
                            "是" if has_example else "—",
                            "是" if has_check else "—"))
        lines.append("")

    lines.append("### 参考页（%d）" % len(ref_pages))
    lines.append("")
    lines.append("| 页面 | 说明 |")
    lines.append("|---|---|")
    ref_desc = {
        "README": "LIB 指令参考的目录与族分类（10 类）；附录 B 的族分类以它为准",
        "conventions": "物理形状 / 有效形状 / 步长 / 对齐 / 事件与同步等通用约定",
    }
    for p in ref_pages:
        lines.append("| `%s_zh.md` | %s |" % (p, ref_desc.get(p, "")))
    lines.append("")

    # ---- B.4 IR 页面地图 ----
    ir_dir = os.path.join(ROOT, "cann-920-pto-isa", "docs", "ir")
    if os.path.isdir(ir_dir):
        ir_pages = sorted(f for f in os.listdir(ir_dir) if f.endswith(".md"))
        lines.append("## B.4 IR 页面地图（COMMUNITY %d 个页面）" % len(ir_pages))
        lines.append("")
        lines.append("本表由脚本扫描 `cann-920-pto-isa/docs/ir/` 生成，"
                     "列出每个 IR 页面的主题与代表操作。")
        lines.append("**这是“页面地图”，不是完整指令清单**：每个页面的操作数量、"
                     "变体和代际约束，以页面正文为准。")
        lines.append("")
        lines.append("| IR 页面 | 主题 | 代表操作 |")
        lines.append("|---|---|---|")
        for page in ir_pages:
            topic, ops = ir_page_summary(os.path.join(ir_dir, page))
            lines.append("| `%s` | %s | %s |" % (page, topic, ops))
        lines.append("")

    # ---- B.5 comm/ 子目录 ----
    comm_dir = os.path.join(ISA_DIR, "comm")
    if os.path.isdir(comm_dir):
        comm_pages = sorted(
            f[:-len("_zh.md")] for f in os.listdir(comm_dir) if f.endswith("_zh.md")
        )
        lines.append("## B.5 `comm/` 子目录（%d 个中文页）" % len(comm_pages))
        lines.append("")
        lines.append("**重要**：`docs/isa/comm/` 下的页面**不在 §B.1–§B.3 的 141 个顶层页之内**"
                     "（那三节按约定不含 `comm/` 子目录）。NPU 间通信指令全部位于这里，"
                     "所以在 §B.2/B.3 的族表里找不到 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`。")
        lines.append("")
        lines.append("| 页面 | 说明 |")
        lines.append("|---|---|")
        for p in comm_pages:
            lines.append("| `comm/%s_zh.md` | %s |" % (p, COMM_DESC.get(p, "通信相关指令")))
        lines.append("")
        lines.append("**命名澄清**：§B.3 的“核间通信”族（`TALLOC`/`TFREE`/`TPOP`/`TPUSH`）"
                     "是 **CV Pipe 的核内通道操作**（第 11A 章 §11A.1），"
                     "**不是** NPU 间通信。真正的跨 NPU 通信是本节的 `TPUT`/`TGET`/"
                     "`TBROADCAST`/`TREDUCE` 等（第 11B 章）。")
        lines.append("")

    # ---- 自校验 ----
    errors = []
    if total_rows + len(ref_pages) != len(pages):
        errors.append("表格行数合计 %d ≠ 页面总数 %d" % (total_rows + len(ref_pages), len(pages)))
    listed = set()
    for cat, rows in rows_by_family.items():
        for instr, _, _ in rows:
            listed.add(instr)
    for p in instr_pages:
        if p not in listed:
            errors.append("页面 %s 未出现在任何族表格中" % p)
    for p in listed:
        if p not in instr_pages:
            errors.append("索引中的 %s 没有对应页面文件" % p)
    if errors:
        for e in errors:
            print("SELF-CHECK FAILED: " + e, file=sys.stderr)
        return 1

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    print("已生成 %s" % OUT)
    print("页面总数 %d = 指令页 %d + 参考页 %d" % (len(pages), len(instr_pages), len(ref_pages)))
    print("manifest 条数 %d；未登记页面 %s" % (len(manifest), unmanifested or "无"))
    print("自校验通过：族统计表与表格行数一致，页面集合无遗漏无多余")
    return 0


if __name__ == "__main__":
    sys.exit(main())
