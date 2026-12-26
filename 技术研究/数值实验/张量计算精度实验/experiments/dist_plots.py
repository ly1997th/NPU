"""Distribution illustrations for Section 5.3 (D1-D5)."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(20261202)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=160)
    plt.close(fig)
    print("saved", name)


def d1():
    x = rng.normal(size=200000)
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    ax.hist(x, bins=120, density=True, alpha=0.65, color="tab:blue", label="samples")
    xs = np.linspace(-4.5, 4.5, 400)
    ax.plot(xs, np.exp(-xs * xs / 2) / np.sqrt(2 * np.pi), "k", lw=1.5, label="N(0,1) pdf")
    ax.set_xlabel("x")
    ax.set_ylabel("density")
    ax.set_yscale("log")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)
    save(fig, "fig5_d1.png")


def d2():
    x = rng.uniform(-1, 1, size=200000)
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    ax.hist(x, bins=120, density=True, alpha=0.65, color="tab:orange")
    ax.axhline(0.5, color="k", lw=1.2, ls="--", label="Uniform[-1,1]")
    ax.set_xlabel("x")
    ax.set_ylabel("density")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)
    save(fig, "fig5_d2.png")


def d3():
    a, xmin = 1.2, 1.0
    n = 200000
    u = rng.random(n)
    x = xmin * u ** (-1.0 / a)
    x *= rng.choice([-1.0, 1.0], size=n)
    ax_x = np.abs(x)
    ax_x = ax_x[ax_x > 0]
    xs = np.sort(ax_x)[::-1]
    ccdf = np.arange(1, len(xs) + 1) / len(xs)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
    ax[0].hist(np.log10(ax_x), bins=120, alpha=0.7, color="tab:green")
    ax[0].set_xlabel("log10 |x|")
    ax[0].set_ylabel("count")
    ax[0].grid(alpha=0.25)
    ax[1].loglog(xs, ccdf, ".", ms=1, alpha=0.5, color="tab:green")
    ref = (xs / xmin) ** (-a)
    ax[1].loglog(xs, ref, "k--", lw=1.2, label=r"$x^{-1.2}$")
    ax[1].set_xlabel("x")
    ax[1].set_ylabel("CCDF")
    ax[1].grid(alpha=0.25, which="both")
    ax[1].legend(fontsize=8)
    save(fig, "fig5_d3.png")


def d4():
    n = 200000
    comp = rng.choice(3, size=n, p=[0.90, 0.09, 0.01])
    sd = np.array([0.05, 1.0, 3.0])
    x = rng.normal(size=n) * sd[comp]
    fig, ax = plt.subplots(figsize=(5.6, 3.3))
    ax.hist(x, bins=240, alpha=0.7, color="tab:red")
    ax.set_xlabel("x")
    ax.set_ylabel("count")
    ax.set_yscale("log")
    ax.set_xlim(-12, 12)
    ax.grid(alpha=0.25)
    ax.set_title("90% N(0,0.05^2) + 9% N(0,1) + 1% N(0,3^2)", fontsize=9)
    save(fig, "fig5_d4.png")


def d5():
    k = 4096
    i = np.arange(k)
    logits = -np.sqrt(i) + rng.normal(scale=0.05, size=k)
    logits -= logits.max()
    p = np.exp(logits / 0.7)
    p /= p.sum()
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
    ax[0].plot(np.sort(p)[::-1], lw=1, color="tab:purple")
    ax[0].set_yscale("log")
    ax[0].set_xlabel("rank")
    ax[0].set_ylabel("probability")
    ax[0].grid(alpha=0.25)
    ax[1].hist(np.log10(p), bins=100, alpha=0.7, color="tab:purple")
    ax[1].set_xlabel("log10 p")
    ax[1].set_ylabel("count")
    ax[1].grid(alpha=0.25)
    save(fig, "fig5_d5.png")


def main():
    d1(); d2(); d3(); d4(); d5()


if __name__ == "__main__":
    main()
