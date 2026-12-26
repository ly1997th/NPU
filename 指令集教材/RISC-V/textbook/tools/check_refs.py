#!/usr/bin/env python3
"""教材引用校验工具（只依赖 Python 3 标准库）

校验三件事：
  1. 正文中的 `文件:行号` 引用是否能在源码对应行找到
  2. 正文中的相对路径是否真实存在
  3. GLOSSARY.md 与各章术语增量表是否一致

用法：
    python tools/check_refs.py            # 全量校验
    python tools/check_refs.py --refs     # 只校验行号引用
    python tools/check_refs.py --paths    # 只校验路径
    python tools/check_refs.py --glossary # 只校验术语表
    python tools/check_refs.py -v         # 显示通过项
"""

import os
import re
import sys
from pathlib import Path

TEXTBOOK = Path(__file__).resolve().parent.parent
MATERIALS = TEXTBOOK.parent / "materials"
SNAPSHOT_37F = MATERIALS / "historical" / "basic_rv32s_5260df"
SNAPSHOT_5SP = MATERIALS / "src" / "basic_rv32s" / "guidelines" / "clean_rtl" / "RV32I46F_5SP"
BASIC = MATERIALS / "src" / "basic_rv32s"
RSD_SRC = MATERIALS / "src" / "rsd" / "Processor" / "Src"
CULSANS_RTL = MATERIALS / "src" / "culsans" / "rtl"
PROCYON_CORE = MATERIALS / "src" / "procyon" / "rtl" / "core"
SOOMRV_SRC = MATERIALS / "src" / "soomrv" / "src"
TAGE_SRC = MATERIALS / "src" / "tage-predictor" / "src" / "v"
CVW_SRC = MATERIALS / "src" / "cvw" / "src"

# 行号引用：匹配形如 `File.v:88-95` 或 `File.v:176`
REF_PATTERN = re.compile(r"`?([A-Za-z0-9_./-]+\.(?:v|vh|sv|md|mem))`?:(\d+)(?:-(\d+))?")
# 路径引用：只认带扩展名或以 / 结尾、且含目录分隔符的写法
PATH_PATTERN = re.compile(
    r"`((?:\.{1,2}/)[A-Za-z0-9_./-]+|[A-Za-z0-9_-]+/[A-Za-z0-9_./-]+"
    r"(?:\.(?:v|vh|sv|md|mem|sh|py|pdf|json|tsv|txt)|/))`")

# 模块名 -> 实际文件名（正文常按模块名引用）
MODULE_TO_FILE = {
    "BranchLogic.v": "Branch_Logic.v",
    "ImmediateGenerator.v": "Immediate_Generator.v",
    "InstructionDecoder.v": "Instruction_Decoder.v",
    "InstructionMemory.v": "Instruction_Memory.v",
    "ControlUnit.v": "Control_Unit.v",
    "ALUController.v": "ALU_Controller.v",
    "RegisterFile.v": "Register_File.v",
    "DataMemory.v": "Data_Memory.v",
    "ByteEnableLogic.v": "Byte_Enable_Logic.v",
    "ProgramCounter.v": "Program_Counter.v",
    "PCController.v": "PC_Controller.v",
    "PCAligner.v": "PC_Aligner.v",
    "PCPlus4.v": "PC_Plus_4.v",
    "HazardUnit.v": "Hazard_Unit.v",
    "ForwardUnit.v": "Forward_Unit.v",
    "BranchPredictor.v": "Branch_Predictor.v",
    "CSRFile.v": "CSR_File.v",
    "ExceptionDetector.v": "Exception_Detector.v",
    "TrapController.v": "Trap_Controller.v",
    "IF_ID_Register.v": "IF_ID_Register.v",
}

# 已知无需校验的伪路径（外部仓库、占位）
PATH_IGNORE_PREFIX = ("http", "C:", "/mnt/", "/home/", "/opt/", "riscv-software-src")


def iter_md_files():
    for p in sorted(TEXTBOOK.rglob("*.md")):
        if p.name in ("REVIEW_PLAN.md",):
            continue
        yield p


def candidate_sources(fname):
    """返回所有可能的源文件路径（按优先级）。"""
    base = os.path.basename(fname)
    base = MODULE_TO_FILE.get(base, base)
    roots = [
        SNAPSHOT_37F / "modules", SNAPSHOT_37F / "testbenches", SNAPSHOT_37F,
        SNAPSHOT_5SP, SNAPSHOT_5SP / "modules",
        BASIC / "modules", BASIC / "modules" / "headers", BASIC,
        BASIC / "guidelines", MATERIALS,
        # 第 13–20 章的仓库（递归搜一层子目录）
        RSD_SRC, CULSANS_RTL / "src", CULSANS_RTL / "include",
        PROCYON_CORE, SOOMRV_SRC, TAGE_SRC, CVW_SRC,
        MATERIALS / "src" / "cvw" / "src" / "cache",
        MATERIALS / "src" / "cvw" / "src" / "ifu" / "bpred",
        MATERIALS / "src" / "cvw" / "src" / "generic",
        MATERIALS / "src" / "tage-predictor" / "src" / "include",
    ]
    out = []
    for r in roots:
        p = r / base
        if p.is_file() and p not in out:
            out.append(p)
    # 兜底：在几个大仓库里递归找同名文件
    if not out:
        for big in (MATERIALS / "src" / "rsd", MATERIALS / "src" / "culsans",
                    MATERIALS / "src" / "cvw", MATERIALS / "src" / "soomrv",
                    MATERIALS / "src" / "procyon", MATERIALS / "src" / "tage-predictor"):
            if big.is_dir():
                for hit in big.rglob(base):
                    if hit.is_file():
                        out.append(hit)
                        break
    return out


def chapter_of(path):
    m = re.search(r"(?:^|[/\\])(\d{2})-[^/\\]+\.md$", str(path))
    if m:
        return m.group(1).lstrip("0")
    if "Lab0" in str(path):
        return "lab0"
    return None


def check_refs(verbose=False):
    errors, checked = [], 0
    for md in iter_md_files():
        text = md.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in REF_PATTERN.finditer(line):
                fname, start, end = m.group(1), int(m.group(2)), m.group(3)
                end = int(end) if end else start
                loc = f"{md.relative_to(TEXTBOOK)}:{lineno}"
                cands = candidate_sources(fname)
                if not cands:
                    errors.append(f"[引用] {loc} 找不到源文件 {fname}")
                    continue
                checked += 1
                ok = False
                totals = []
                for src in cands:
                    total = len(src.read_text(encoding="utf-8", errors="replace").splitlines())
                    totals.append(f"{src.name}={total}")
                    if 1 <= start and end <= total:
                        ok = True
                        if verbose:
                            print(f"  OK {loc} -> {src.name}:{start}-{end}")
                        break
                if not ok:
                    errors.append(
                        f"[引用] {loc} {fname}:{start}-{end} 越界（候选: {', '.join(totals)}）")
    print(f"行号引用：校验 {checked} 处，{len(errors)} 个问题")
    return errors


def check_paths(verbose=False):
    errors, checked = [], 0
    # 正文里的裸相对路径（modules/xxx.v、Pipeline/xxx.sv）默认相对源码快照根目录
    snapshot_roots = [SNAPSHOT_37F, SNAPSHOT_5SP, BASIC, MATERIALS,
                      RSD_SRC, CULSANS_RTL, PROCYON_CORE, SOOMRV_SRC, TAGE_SRC, CVW_SRC,
                      MATERIALS / "src" / "rsd" / "Processor",
                      MATERIALS / "src" / "cvw" / "src" / "cache",
                      MATERIALS / "src" / "cvw" / "src" / "ifu" / "bpred",
                      MATERIALS / "src" / "tage-predictor" / "src"]
    for md in iter_md_files():
        text = md.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in PATH_PATTERN.finditer(line):
                raw = m.group(1)
                if raw.startswith(PATH_IGNORE_PREFIX):
                    continue
                if "…" in raw or "*" in raw or "{" in raw or "//" in raw:
                    continue
                # 跳过可执行文件名（./simv 之类，是产物不是路径引用）
                if raw.startswith("./") and "." not in Path(raw).name:
                    continue
                checked += 1
                loc = f"{md.relative_to(TEXTBOOK)}:{lineno}"
                # 约定：正文路径一律相对 textbook/ 根目录（见 00-导读.md §0.5）
                cands = [TEXTBOOK / raw, TEXTBOOK.parent / raw]
                # 裸相对路径（modules/xxx.v、Pipeline/xxx.sv）相对源码快照根目录
                cands += [r / raw for r in snapshot_roots]
                if not any(c.exists() for c in cands):
                    errors.append(f"[路径] {loc} 路径不存在: {raw}")
                elif verbose:
                    print(f"  OK {loc} -> {raw}")
    print(f"路径引用：校验 {checked} 处，{len(errors)} 个问题")
    return errors


def parse_glossary():
    g = TEXTBOOK / "GLOSSARY.md"
    terms = {}
    if not g.is_file():
        return terms
    for line in g.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 4 or cells[0] in ("中文", "---") or set(cells[0]) <= {"-"}:
            continue
        terms[cells[0]] = cells[3]
    return terms


def check_glossary(verbose=False):
    errors, checked = [], 0
    glossary = parse_glossary()
    # 各章术语增量表：记录术语 -> 声明的首次出现章
    declared = {}
    for md in iter_md_files():
        text = md.read_text(encoding="utf-8")
        if "术语增量表" not in text:
            continue
        block = text.split("术语增量表", 1)[1]
        # 只取到下一个 ## 标题
        block = block.split("\n## ", 1)[0]
        ch = chapter_of(md) or "?"
        for line in block.splitlines():
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 4 or cells[0] in ("中文", "---") or set(cells[0]) <= {"-"}:
                continue
            checked += 1
            term, first = cells[0], cells[3]
            if term in declared and declared[term] != first:
                errors.append(
                    f"[术语] 「{term}」首次出现冲突：{declared[term]} vs {md.name} 的 {first}")
            declared[term] = first
            if term not in glossary:
                errors.append(f"[术语] 「{term}」在 {md.name} 出现但不在 GLOSSARY.md")
            elif verbose:
                print(f"  OK {term} ({first})")
    # GLOSSARY 里声明的章 vs 章节表声明
    for term, first in glossary.items():
        if term in declared and declared[term] != first:
            errors.append(
                f"[术语] 「{term}」GLOSSARY 记 {first}，章节表记 {declared[term]}")
    print(f"术语表：校验 {checked} 条，{len(errors)} 个问题")
    return errors


def main():
    args = set(sys.argv[1:])
    verbose = "-v" in args
    do_all = not (args & {"--refs", "--paths", "--glossary"})
    errors = []
    if do_all or "--refs" in args:
        errors += check_refs(verbose)
    if do_all or "--paths" in args:
        errors += check_paths(verbose)
    if do_all or "--glossary" in args:
        errors += check_glossary(verbose)

    print()
    if errors:
        print(f"共 {len(errors)} 个问题：")
        for e in errors:
            print("  " + e)
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
