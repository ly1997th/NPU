# -*- coding: utf-8 -*-
from pathlib import Path

root = Path(__file__).resolve().parents[1]
p9 = root / "chapters" / "09_结果_3.2-3.5.md"
p8 = root / "chapters" / "08_实验计划与过程.md"

t = p9.read_bytes().decode("utf-8").replace("\r\n", "\n")

start = t.index("## 9.1 结果总览与报告口径")
end = t.index("## 9.2 ", start)
sec = t[start:end]

keep = sec.split("主要观察：")[0]
keep_body = keep.split("\n", 1)[1].strip()
t = t.replace(sec, keep_body + "\n\n", 1)

# Renumber the remaining sections 9.2..9.8 -> 9.1..9.7.
for i in range(2, 9):
    old = "## 9.%d " % i
    new = "## 9.%d " % (i - 1)
    assert old in t, old
    t = t.replace(old, new, 1)

new_summary = """## 9.7 本章小结

1. **3.2 精确基线成立**：与独立 RNE32 编码的参考逐位一致，ULP max 0.5、失效 0；S7 的 122880 次独立有理数比较全部一致。
2. **3.5 的 `aw` 饱和**：`aw=36` 时与 3.2 的 P99、L2、ULP、有符号均值逐项相同；`aw=26–29` 有可见退化，`aw≥30` 后 P99/ULP 基本平坦，`aw=30` 与 `aw=44` 的 P99 相对差小于 2%。
3. **`pw` 是主要精度旋钮**：D4/E4M3 的 3.3 P99 从 `pw=20` 的 $7.90\\times10^{-5}$ 降到 `pw=24` 的 $1.67\\times10^{-6}$、`pw=28` 的 $5.43\\times10^{-8}$，跨约三个数量级；DS20/GLM40 在 `pw=24–25` 已接近基线。
4. **RNE 与截断的差异局部且依赖分布**：`pw=20` 时 RNE 在 8/8 个 case_set 上降低 P99 25%–35%，`pw=24` 时 0.3%–27%（6/8 显著），`pw=28` 时多数逐位相同；D5 是唯一截断点估计略低的数据（0.16%）。
5. **数据差异大于方案差异**：同一方案跨分布可达近三十倍；D4 是最坏分布，真实切片整体接近 D1；真实跨 6 层中 3.3 的 P99 比值为 1.06–1.60、3.4 为 1.09–1.91，3.5 在所有层上与 3.2 重合。
6. **K 扫描中 L2/SNR 平坦，P99 随 K 增长**：D4/E4M3 的 3.3/3.4 斜率为 $+0.333$/$+0.357$，16 倍 K 约 2.5–2.7 倍 P99；3.2/3.5 保持基线；K>16384 未覆盖，不能直接外推。
"""
s_start = t.index("## 9.7 本章小结")
s_end = t.index("\n---\n\n[返回总目录](../数值计算实验报告.md)", s_start)
t = t[:s_start] + new_summary + t[s_end:]

p9.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))

# Chapter 8 referenced the old 9.1; point at the intro table instead.
t8 = p8.read_bytes().decode("utf-8").replace("\r\n", "\n")
old8 = "相关 case_set 的最终状态以 manifest 与第 9.1 节为准。"
new8 = "相关 case_set 的最终状态以 manifest 与第 9 章开头的表 9-1 为准。"
assert old8 in t8
t8 = t8.replace(old8, new8, 1)
p8.write_bytes(t8.replace("\n", "\r\n").encode("utf-8"))

print("Ch9 sections:", [l for l in t.splitlines() if l.startswith("## 9.")])
print("intro has table:", "**表 9-1**" in t.split("## 9.1 ")[0])
