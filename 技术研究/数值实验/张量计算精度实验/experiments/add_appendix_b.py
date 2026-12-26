"""Insert the output-quantisation tables as appendix B, before the references."""
from pathlib import Path

REPORT = Path("数值计算实验报告.md")
SRC = Path("results/processed/outquant_tables.md")

lines = REPORT.read_text(encoding="utf-8").splitlines()
src = SRC.read_text(encoding="utf-8").splitlines()

TITLES = {
    "输出量化往返精度（3.2–3.9，E4M3）": ("B-1", "输出量化往返精度汇总（block=32）"),
    "输出量化误差 vs 累加误差（同批输出，deep 阶段）":
        ("B-2", "输出量化误差与累加误差的量级对比（deep）"),
    "分块对比：block=32（MX 标准）vs block=1（每输出独立尺度）":
        ("B-3", "分块长度对比：block=32 与 block=1"),
    "分 case_set 明细（deep，block=32）": ("B-4", "分 case_set 明细（deep，block=32）"),
}

out = ["", "# 附录 B 输出量化往返明细", "",
       "本附录收录 8.13 的输出量化往返完整数据。量化算法为 OCP MX 标准选法："
       "$\\mathrm{Sc}=\\mathrm{clamp}(\\lfloor\\log_2 a\\rfloor+119,\\,0,\\,254)$，"
       "E4M3 格点 RNE，饱和值恒为 $\\pm$`0x7E`。", ""]

for ln in src:
    if ln.startswith("### "):
        name = ln[4:].strip()
        if name in TITLES:
            aid, cap = TITLES[name]
            out.append("## %s %s" % (aid, cap))
            out.append("")
        else:
            out.append("## " + name)
            out.append("")
    else:
        out.append(ln)

ref = next(i for i, ln in enumerate(lines) if ln.startswith("# 参考文献"))
lines[ref:ref] = out

REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("inserted appendix B; total lines", len(lines))
