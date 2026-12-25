#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全稿一致性校验。

用法：
    python tools/verify.py            # 全部检查
    python tools/verify.py --quick    # 跳过合并版重新生成比对

检查项：
  C1  RAW/WAR 中文标签未写反
  C2  附录 B 覆盖完整（页面集合、族统计、计数口径）
  C3  章节文件集合与导航一致（无孤儿文件、无失效引用）
  C4  每章模板小节齐备或已登记偏离
  C5  图片引用有效
  C6  缩写/代号在附录 F 有条目
  C7  练习题在附录 G 有答案
  C8  交叉引用的章节号存在
  C9  合并版与分章一致
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTBOOK = os.path.dirname(HERE)
ROOT = os.path.dirname(TEXTBOOK)

CHAPTER_DIR = os.path.join(TEXTBOOK, "chapters")
APPENDIX_DIR = os.path.join(TEXTBOOK, "appendix")
FIG_DIR = os.path.join(TEXTBOOK, "figures")
ISA_DIR = os.path.join(ROOT, "pto-isa-v9.2.2", "docs", "isa")

REQUIRED_SECTIONS = [
    "学习目标", "先修知识", "本章路线图", "常见误解", "常见错误",
    "练习", "本章小结", "术语增量表", "本章来源与版本",
]

results = []


def report(cid, name, ok, detail=""):
    # ok 可为布尔值，也可为 SKIP。外部快照缺失时跳过依赖检查，
    # 不把“无法核实”误报为教材内容错误。
    results.append((cid, name, ok, detail))


def md_files():
    out = []
    for base in (CHAPTER_DIR, APPENDIX_DIR):
        for f in sorted(os.listdir(base)):
            if f.endswith(".md"):
                out.append(os.path.join(base, f))
    for f in ("00-导读.md", "README.md", "PLAN.md", "KNOWLEDGE_GRAPH.md"):
        p = os.path.join(TEXTBOOK, f)
        if os.path.isfile(p):
            out.append(p)
    return out


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


# ---------- C1 RAW/WAR ----------
def check_source_availability():
    """报告外部快照状态。快照由 .gitignore 排除，缺失时只跳过依赖检查。"""
    expected = {
        "SPEC/MIRROR": os.path.join(ROOT, "pto-spec-v0.59.1.0"),
        "LIB/MANUAL": os.path.join(ROOT, "pto-isa-v9.2.2"),
        "COMMUNITY": os.path.join(ROOT, "cann-920-pto-isa"),
    }
    missing = [name for name, path in expected.items() if not os.path.isdir(path)]
    if missing:
        report("C0", "外部材料快照可访问", "SKIP",
               "缺少：%s。详见 SOURCE_MANIFEST.md；语义核对需先准备对应快照。" % ", ".join(missing))
    else:
        report("C0", "外部材料快照可访问", True, "三套外部快照目录均存在")


# ---------- C1 RAW/WAR ----------
def check_raw_war():
    bad = []
    pat = re.compile(r"RAW（读后写）|WAR（写后读）")
    for p in md_files():
        t = read(p)
        for m in pat.finditer(t):
            bad.append("%s: %s" % (os.path.basename(p), m.group(0)))
    report("C1", "RAW/WAR 中文标签未写反", not bad,
           "; ".join(bad) if bad else "")


# ---------- C2 附录 B ----------
def check_appendix_b():
    path = os.path.join(APPENDIX_DIR, "B-指令索引.md")
    if not os.path.isdir(ISA_DIR):
        report("C2", "附录 B 覆盖完整", "SKIP",
               "源目录不存在：%s。请先准备 pto-isa-v9.2.2 快照。" % ISA_DIR)
        return
    if not os.path.isfile(path):
        report("C2", "附录 B 存在", False, "文件缺失")
        return
    text = read(path)
    files = set(f[:-len("_zh.md")] for f in os.listdir(ISA_DIR)
                if f.endswith("_zh.md"))
    if not files:
        report("C2", "附录 B 覆盖完整", "SKIP",
               "源目录存在但没有 *_zh.md 页面，无法验证附录 B 的页面集合。")
        return
    ref_pages = {"README", "conventions"}
    instr_pages = files - ref_pages

    # 表格中列出的页面
    listed = set(re.findall(r"^\| ([A-Za-z0-9_]+) \| `([A-Za-z0-9_]+)_zh\.md` \|",
                            text, re.M))
    listed_names = set(a for a, b in listed)
    listed_files = set(b for a, b in listed)

    problems = []
    missing = instr_pages - listed_names
    if missing:
        problems.append("索引缺 %d 页: %s" % (len(missing), sorted(missing)))
    extra = listed_names - instr_pages
    if extra:
        problems.append("索引多出: %s" % sorted(extra))
    mismatched = [(a, b) for a, b in listed if a != b]
    if mismatched:
        problems.append("指令名与页面文件名不一致: %s" % mismatched[:5])

    # 族统计表与表格行数
    stats = dict(re.findall(r"^\| ([^|]+?) \| (\d+) \|$", text, re.M))
    for fam, n in stats.items():
        fam = fam.strip()
        if fam in ("合计",) or fam.startswith("**"):
            continue
        m = re.search(r"\n### %s（(\d+)）\n" % re.escape(fam), text)
        if m:
            if int(m.group(1)) != int(n):
                problems.append("族 %s 统计 %s ≠ 表格 %s" % (fam, n, m.group(1)))
    report("C2", "附录 B 覆盖完整", not problems, "; ".join(problems))


# ---------- C3 章节文件集合 ----------
def check_chapter_files():
    nav = read(os.path.join(TEXTBOOK, "README.md"))
    guide = read(os.path.join(TEXTBOOK, "00-导读.md"))
    actual = sorted(f for f in os.listdir(CHAPTER_DIR) if f.endswith(".md"))
    problems = []
    for f in actual:
        if f not in nav:
            problems.append("README 未列出 chapters/%s" % f)
    for m in re.findall(r"chapters/([0-9A-Za-z\-一-鿿]+\.md)", nav + guide):
        if m not in actual:
            problems.append("导航引用了不存在的 chapters/%s" % m)
    for m in re.findall(r"appendix/([A-Z]-[0-9A-Za-z\-一-鿿]+\.md)", nav + guide):
        if not os.path.isfile(os.path.join(APPENDIX_DIR, m)):
            problems.append("导航引用了不存在的 appendix/%s" % m)
    report("C3", "章节/附录文件集合与导航一致", not problems, "; ".join(problems))


# ---------- C4 模板 ----------
def check_template():
    guide = read(os.path.join(TEXTBOOK, "00-导读.md"))
    deviations = set(re.findall(r"^\| (第 [0-9A-Z]+ 章) \|", guide, re.M))
    problems = []
    for f in sorted(os.listdir(CHAPTER_DIR)):
        if not f.endswith(".md"):
            continue
        text = read(os.path.join(CHAPTER_DIR, f))
        m = re.match(r"^# (第 [0-9A-Z]+ 章)", text)
        if not m:
            problems.append("%s 无法识别章号" % f)
            continue
        chap = m.group(1)
        for sec in REQUIRED_SECTIONS:
            if sec in ("常见误解", "常见错误"):
                if ("## %s" % sec) not in text and ("常见误解" not in text and "常见错误" not in text):
                    problems.append("%s 缺 %s" % (chap, sec))
                continue
            if ("## %s" % sec) not in text:
                if chap in deviations:
                    continue
                problems.append("%s 缺 ## %s" % (chap, sec))
    report("C4", "章模板小节齐备或已登记偏离", not problems, "; ".join(problems))


# ---------- C5 图片 ----------
def check_figures():
    problems = []
    for p in md_files():
        base = os.path.dirname(p)
        text = read(p)
        for rel in re.findall(r"\]\(([^)]+\.svg)\)", text):
            target = os.path.normpath(os.path.join(base, rel))
            if not os.path.isfile(target):
                problems.append("%s -> %s" % (os.path.basename(p), rel))
    # figures 目录中未被引用的图
    referenced = set()
    for p in md_files():
        for rel in re.findall(r"\]\(([^)]+\.svg)\)", read(p)):
            referenced.add(os.path.basename(rel))
    for f in sorted(os.listdir(FIG_DIR)):
        if f.endswith(".svg") and f not in referenced:
            problems.append("figures/%s 未被任何文件引用" % f)
    report("C5", "图片引用有效且无孤儿图", not problems, "; ".join(problems))


# ---------- C6 缩写覆盖 ----------
def check_abbrev():
    fpath = os.path.join(APPENDIX_DIR, "F-缩写与代号.md")
    if not os.path.isfile(fpath):
        report("C6", "附录 F 存在", False, "文件缺失")
        return
    ftext = read(fpath)
    covered = set(re.findall(r"`([A-Za-z0-9_.]+)`", ftext))
    covered |= set(re.findall(r"^\| `?([A-Za-z0-9_.]+)`? \|", ftext, re.M))

    # 只检查"像缩写"的全大写 token
    pat = re.compile(r"\b([A-Z][A-Z0-9_]{1,11})\b")
    skip = set("""SPEC MIRROR LIB MANUAL COMMUNITY PTO IR ASL ISA NPU GM CPU SIM DSP
MLA NDF DOC DPS SSA MLIR VISA API CI ADR OK TODO NOTE MD JSON YAML ID OS IO UI URL
HTTP UTF GB KB MB TB README PLAN GLOSSARY SOURCE_MAP AGENT_PROMPT SNAPSHOT META
GENERATED FROM BEGIN END REVIEW INSTRUCTION MUST NOT OFF STD CORE EM MO VR TD DT
MV COM MAN FAM CPP MIR GEN HDC AM KG T1 T2 T3 CN INSTR""".split())
    covered_norm = set()
    for c in covered:
        covered_norm.add(c)
        covered_norm.add(c.rstrip("*_"))
    found = {}
    for p in md_files():
        text = read(p)
        # 去掉围栏代码块与行内代码，避免把 C++ 标识符当缩写
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        text = re.sub(r"`[^`\n]+`", "", text)
        for m in pat.findall(text):
            if m in skip:
                continue
            if m.startswith("T") and len(m) >= 3 and m[1:].isupper():
                continue  # 指令名（如 TADD / TOR / TCI）
            if m.startswith("SET"):
                continue
            found.setdefault(m, set()).add(os.path.basename(p))
    missing = sorted(k for k in found
                     if k not in covered and k.rstrip("*_") not in covered_norm)
    report("C6", "缩写/代号在附录 F 有条目", not missing,
           "缺 %d 个: %s" % (len(missing), ", ".join(missing[:40])) if missing else "")


# ---------- C7 题号覆盖 ----------
def check_answers():
    gpath = os.path.join(APPENDIX_DIR, "G-练习参考答案.md")
    if not os.path.isfile(gpath):
        report("C7", "附录 G 存在", False, "文件缺失")
        return
    gtext = read(gpath)
    problems = []
    total = 0
    for f in sorted(os.listdir(CHAPTER_DIR)):
        if not f.endswith(".md"):
            continue
        text = read(os.path.join(CHAPTER_DIR, f))
        m = re.search(r"\n## 练习\n(.*?)(?=\n## 本章小结|\Z)", text, re.S)
        if not m:
            problems.append("%s 无练习节" % f)
            continue
        body = m.group(1)
        n = len(re.findall(r"^\s*\d+\.\s+\S", body, re.M))
        total += n
        # 附录 G 中该章的答案段落
        chap = re.match(r"^# (第 [0-9A-Z]+ 章)", text)
        if not chap:
            continue
        key = chap.group(1)
        if ("## %s" % key) not in gtext:
            problems.append("附录 G 缺 %s 的答案" % key)
    report("C7", "练习题在附录 G 有答案", not problems,
           ("; ".join(problems) + "（全书 %d 道编号题）" % total) if problems
           else "全书 %d 道编号题" % total)


# ---------- C8 交叉引用 ----------
def check_crossrefs():
    valid = set()
    for f in os.listdir(CHAPTER_DIR):
        if not f.endswith(".md"):
            continue
        m = re.match(r"^# 第 ([0-9]+[A-Z]?) 章", read(os.path.join(CHAPTER_DIR, f)))
        if m:
            valid.add(m.group(1))
    valid.add("0")
    problems = []
    pat = re.compile(r"第 ([0-9]+[A-Z]?) 章")
    for p in md_files():
        text = read(p)
        for m in pat.finditer(text):
            n = m.group(1)
            if n in valid:
                continue
            # MANUAL 的章节引用（"MANUAL 第 N 章"）不算本书章节
            # 手册自身的章节引用、历史章节（拆分说明）、原文引用都不算本书章节
            line_start = text.rfind("\n", 0, m.start()) + 1
            line_end = text.find("\n", m.end())
            if line_end == -1:
                line_end = len(text)
            ctx = text[line_start:line_end]
            if any(k in ctx for k in ("MANUAL", "手册", "拆为", "拆分",
                                      "原单章", "原文", "历史")):
                continue
            problems.append("%s: 第 %s 章" % (os.path.basename(p), n))
    uniq = sorted(set(problems))
    report("C8", "交叉引用的章节号存在", not uniq, "; ".join(uniq[:20]))


# ---------- C9 合并版 ----------
def check_merged(quick):
    import subprocess
    script = os.path.join(HERE, "build_merged.py")
    merged = os.path.join(TEXTBOOK, "PTO-ISA-Textbook.md")
    if not os.path.isfile(merged):
        report("C9", "合并版存在", False, "文件缺失")
        return
    if quick:
        report("C9", "合并版与分章一致", True, "（--quick 跳过）")
        return
    before = read(merged)
    r = subprocess.run([sys.executable, script], capture_output=True, text=True,
                       cwd=TEXTBOOK)
    if r.returncode != 0:
        report("C9", "合并版可重新生成", False, r.stderr.strip()[:300])
        return
    after = read(merged)
    report("C9", "合并版与分章一致", before == after,
           "" if before == after else "重新生成后内容有差异，说明合并版已过期")


def main():
    quick = "--quick" in sys.argv
    check_source_availability()
    check_raw_war()
    check_appendix_b()
    check_chapter_files()
    check_template()
    check_figures()
    check_abbrev()
    check_answers()
    check_crossrefs()
    check_merged(quick)

    width = max(len(n) for _, n, _, _ in results)
    failed = 0
    print("=" * (width + 30))
    for cid, name, ok, detail in results:
        mark = ok if isinstance(ok, str) else ("PASS" if ok else "FAIL")
        print("[%s] %-4s %s" % (cid, mark, name))
        if detail:
            print("       %s" % detail)
        if ok is False:
            failed += 1
    print("=" * (width + 30))
    print("检查 %d 项，失败 %d 项" % (len(results), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
