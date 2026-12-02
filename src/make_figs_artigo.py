"""Figuras do artigo.

- convergencia_artigo.pdf: convergência do SA em fração do orçamento de tempo;
- rotas_artigo.pdf: rotas da solução do exato (3600 s) e da melhor execução do SA
  na mesma instância.

Uso: python src/make_figs_artigo.py   (lê results/, grava em results/figs/)
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from cvrp_io import read_instance

ROOT = Path(__file__).resolve().parent.parent
SA = ROOT / "results" / "sa"
OUT = ROOT / "results" / "figs"
INST = [("A-n80-k10", "#1f77b4"), ("X-n303-k21", "#d62728"), ("X-n1001-k43", "#2ca02c")]


def curve(run: dict, grid: list[float]) -> list[float]:
    tmax = min(3600, max(60, run["n"]))
    pts = [(t / tmax, c) for t, c in run["trace"]]
    out, k, cur = [], 0, pts[0][1]
    for g in grid:
        while k < len(pts) and pts[k][0] <= g:
            cur = pts[k][1]
            k += 1
        out.append(100 * (cur - run["bks"]) / run["bks"])
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    grid = [i / 200 for i in range(201)]
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(5.2, 2.6))
    for name, color in INST:
        runs = [json.loads(p.read_text()) for p in sorted((SA / name).glob("seed*.json"))]
        curves = [curve(r, grid) for r in runs]
        med = [sorted(c[i] for c in curves)[len(curves) // 2] for i in range(len(grid))]
        lo = [min(c[i] for c in curves) for i in range(len(grid))]
        hi = [max(c[i] for c in curves) for i in range(len(grid))]
        ax.plot(grid, med, color=color, lw=1.4, label=f"{name} (mediana)")
        ax.fill_between(grid, lo, hi, color=color, alpha=0.15, lw=0)
    ax.set_xlabel(r"fração do orçamento de tempo $t/t_{\max}$")
    ax.set_ylabel("desvio da melhor solução viável (%)")
    ax.set_xlim(0, 1)
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(OUT / "convergencia_artigo.pdf")
    fig.savefig(OUT / "convergencia_artigo.png", dpi=200)


def draw(ax, inst, routes, title: str) -> None:
    cmap = plt.get_cmap("tab20")
    xy = inst.coords
    for k, r in enumerate(routes):
        pts = [xy[0]] + [xy[c] for c in r] + [xy[0]]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "-", lw=0.6, color=cmap(k % 20))
        ax.plot([xy[c][0] for c in r], [xy[c][1] for c in r], "o", ms=1.4, color=cmap(k % 20))
    ax.plot(*xy[0], "ks", ms=4)
    ax.set_title(title, fontsize=8)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
    for side in ("top", "right"):
        ax.spines[side].set_visible(True)


def routes_figure(name: str = "X-n303-k21") -> None:
    inst = read_instance(name, with_matrix=False)
    ex = json.loads((ROOT / "results" / "exact" / f"{name}.json").read_text())
    runs = [json.loads(p.read_text()) for p in sorted((SA / name).glob("seed*.json"))]
    best = min(runs, key=lambda r: r["cost"])
    fig, axes = plt.subplots(1, 2, figsize=(6.2, 3.1))
    draw(axes[0], inst, ex["routes"], f"Exato (3600 s): custo {ex['ub']:.0f}, {len(ex['routes'])} rotas")
    draw(axes[1], inst, best["routes"], f"SA (melhor de 10): custo {best['cost']}, {len(best['routes'])} rotas")
    fig.tight_layout()
    fig.savefig(OUT / "rotas_artigo.pdf")
    fig.savefig(OUT / "rotas_artigo.png", dpi=200)


if __name__ == "__main__":
    main()
    routes_figure()
