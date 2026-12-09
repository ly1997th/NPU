"""Figure 3-1: five hardware stages of the generic MAC flow."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 9,
})

fig, ax = plt.subplots(figsize=(12.4, 3.6))
ax.set_xlim(0, 12.4)
ax.set_ylim(0, 3.6)
ax.axis("off")

stages = [
    ("mul", "解码 + 带符号乘积", "#DCE9F5", "#3B6EA5"),
    ("add", "块内对阶 + 块和", "#E2F0E2", "#4C8C4A"),
    ("exp", "E8M0 指数合并", "#FBEBD7", "#C07A2C"),
    ("acc", "块间累加", "#EDE3F5", "#7B5AA6"),
    ("cvt", "最终 RNE32", "#F7DEE6", "#B04A6E"),
]
xs = [1.35, 3.55, 5.75, 7.95, 10.15]
bw, bh = 1.55, 1.05
y0 = 1.45

for i, ((name, desc, fc, ec), x) in enumerate(zip(stages, xs)):
    if name == "mul":
        box = FancyBboxPatch((x, y0), bw, bh,
                             boxstyle="round,pad=0.02,rounding_size=0.08",
                             linewidth=1.1, edgecolor="#9DBBD8", facecolor="#F7FAFD",
                             linestyle=(0, (3, 2)), zorder=3)
        ax.add_patch(box)
        n_mul = 16
        rw, rh = 0.74, 0.32
        dx, dy = 0.011, 0.013
        stack_w = rw + (n_mul - 1) * dx
        stack_h = rh + (n_mul - 1) * dy
        cx = x + bw / 2
        top = 2.29
        left = cx - stack_w / 2 - 0.05
        y_front = top - rh
        for k in range(n_mul - 1, -1, -1):
            ax.add_patch(Rectangle(
                (left + k * dx, y_front - k * dy), rw, rh,
                linewidth=0.7, edgecolor="#3B6EA5", facecolor="#DCE9F5",
                zorder=3.02 + (n_mul - k) * 0.001))
        ax.text(left + rw / 2, y_front + rh / 2, "mul", ha="center", va="center",
                fontsize=12.5, fontweight="bold", color="#2E5C8A", zorder=4)
        ax.text(left + stack_w + 0.065, top - stack_h / 2, "×16", ha="left",
                va="center", fontsize=9.0, fontweight="bold", color="#3B6EA5",
                zorder=4)
        ax.text(x + bw / 2, y0 + 0.17, desc, ha="center", va="center",
                fontsize=8.2, color="#222222", zorder=4)
        continue
    box = FancyBboxPatch((x, y0), bw, bh,
                         boxstyle="round,pad=0.02,rounding_size=0.08",
                         linewidth=1.3, edgecolor=ec, facecolor=fc, zorder=3)
    ax.add_patch(box)
    ax.text(x + bw / 2, y0 + bh - 0.26, name, ha="center", va="center",
            fontsize=14, fontweight="bold", color=ec, zorder=4)
    ax.text(x + bw / 2, y0 + 0.30, desc, ha="center", va="center",
            fontsize=8.6, color="#222222", zorder=4)

# arrows between stages
for i in range(len(xs) - 1):
    x1 = xs[i] + bw
    x2 = xs[i + 1]
    ax.add_patch(FancyArrowPatch((x1 + 0.03, y0 + bh / 2),
                                 (x2 - 0.03, y0 + bh / 2),
                                 arrowstyle="-|>", mutation_scale=12,
                                 linewidth=1.2, color="#444444", zorder=2))

# arrow labels
arrow_labels = [
    (3.225, r"$P_i,\ C_i$"),
    (5.425, r"$A_b,\ c_{\mathrm{ref}}$"),
    (7.625, r"$A_b,\ e_b$"),
    (9.825, r"$S$ 或 $R$"),
]
for x, lab in arrow_labels:
    ax.text(x, y0 + bh + 0.12, lab, ha="center", va="bottom",
            fontsize=8.4, color="#333333")

# input
for y_in, lab, dy_lab in ((2.12, r"$X$：FP8 码", 0.12),
                          (1.92, r"$W$：FP8 码", -0.12)):
    ax.add_patch(FancyArrowPatch((0.30, y_in), (xs[0] - 0.03, y_in),
                                 arrowstyle="-|>", mutation_scale=12,
                                 linewidth=1.2, color="#444444", zorder=2))
    ax.text(0.12, y_in + dy_lab, lab, ha="left", va="center", fontsize=8)

# output
ax.add_patch(FancyArrowPatch((xs[-1] + bw + 0.03, y0 + bh / 2),
                             (12.25, y0 + bh / 2),
                             arrowstyle="-|>", mutation_scale=12,
                             linewidth=1.2, color="#444444", zorder=2))
ax.text(12.28, y0 + bh / 2, r"$O$：FP32", ha="left", va="center", fontsize=8.5)

# E8M0 input into exp
x_exp = xs[2] + bw / 2
ax.add_patch(FancyArrowPatch((x_exp, 3.02), (x_exp, y0 + bh + 0.02),
                             arrowstyle="-|>", mutation_scale=12,
                             linewidth=1.2, color="#C07A2C", zorder=2))
ax.text(x_exp, 3.10, r"E8M0 $\alpha,\ \beta$", ha="center", va="bottom",
        fontsize=8.4, color="#8A5A1E")

# brackets / annotations under add and acc
def bracket(x0, x1, y, text):
    ax.plot([x0, x0, x1, x1], [y + 0.10, y, y, y + 0.10],
            color="#777777", lw=1.0)
    ax.text((x0 + x1) / 2, y - 0.08, text, ha="center", va="top",
            fontsize=8, color="#555555")

bracket(xs[1], xs[1] + bw, 0.82, "dot16：16 个 lane 并行")
bracket(xs[3], xs[3] + bw, 0.82, "K/16 个块，按块号递增")

# top annotation
ax.text(0.12, 3.38, "FP8 码输入", fontsize=9, color="#555555", ha="left")
ax.text(12.28, 3.38, "FP32 输出", fontsize=9, color="#555555", ha="right")

fig.tight_layout()
fig.savefig(FIG / "fig3_mac_stages.png", dpi=220, bbox_inches="tight")
plt.close(fig)
print("saved fig3_mac_stages.png")
