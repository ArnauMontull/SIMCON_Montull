"""Figuras de la guía del proyecto MC 2D (esquemas, ningún resultado de la simulación).

Uso: .venv\\Scripts\\python.exe guia\\figs.py   (desde SIMCON_MONTULL)
"""
from pathlib import Path

import fitz
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle, Wedge, FancyArrowPatch

HERE = Path(__file__).resolve().parent
OUT = HERE / "figs"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

BLUE, ORANGE, GREEN, RED, GREY = "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#7f7f7f"


def guardar(fig, nombre):
    fig.savefig(OUT / nombre, dpi=200, bbox_inches="tight")
    plt.close(fig)


def potenciales():
    r = np.linspace(0.85, 3.0, 800)
    lj = 4 * (r**-12 - r**-6)
    rwca = 2 ** (1 / 6)
    sd = np.where(r <= rwca, lj + 1, 0.0)
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.8), sharey=True)
    for ax in axs:
        ax.axhline(0, color=GREY, lw=0.8)
        ax.set_xlabel(r"$r/\sigma$")
        ax.set_xlim(0.8, 3.0)
        ax.set_ylim(-1.4, 3)
    axs[0].plot(r, lj, color=BLUE, lw=2)
    axs[0].axvline(2.5, color=GREEN, ls="--")
    axs[0].text(2.53, 1.5, "corte\n$r_c$ (tú eliges)", color=GREEN, fontsize=9)
    axs[0].annotate(r"pozo $-\varepsilon$", (rwca, -1), (1.5, -1.3), arrowprops=dict(arrowstyle="->"))
    axs[0].set_title("Lennard-Jones")
    axs[0].set_ylabel(r"$U(r)/\varepsilon$")
    axs[1].plot(r, lj, color=GREY, lw=1, ls=":", label="LJ")
    axs[1].plot(r, sd, color=ORANGE, lw=2, label="disco blando")
    axs[1].axvline(rwca, color=ORANGE, ls="--", lw=0.8)
    axs[1].text(rwca + 0.05, 2.4, r"$r=2^{1/6}\sigma$", color=ORANGE, fontsize=9)
    axs[1].legend(frameon=False, loc="lower right")
    axs[1].set_title(r"Disco blando (LJ cortado y $+\varepsilon$)")
    axs[2].plot([0.8, 1, 1, 3], [3, 3, 0, 0], color=RED, lw=2)
    axs[2].fill_between([0.8, 1], -1.4, 3, color=RED, alpha=0.12)
    axs[2].text(0.83, 1.2, r"$U=\infty$" "\nprohibido", color=RED, fontsize=9)
    axs[2].set_title("Disco duro")
    fig.suptitle("Los tres potenciales del proyecto (definidos en el enunciado)", y=1.02)
    guardar(fig, "potenciales.png")


def red_cuadrada():
    n = 6  # dibujo reducido: 6x6 en lugar de 16x16
    fig, ax = plt.subplots(figsize=(6.2, 6.2))
    for ix in range(-1, 2):
        for iy in range(-1, 2):
            central = ix == 0 and iy == 0
            ax.add_patch(Rectangle((ix * n, iy * n), n, n, fill=False,
                                   ec="k" if central else GREY, lw=2 if central else 0.6,
                                   ls="-" if central else "--"))
            for i in range(n):
                for j in range(n):
                    ax.add_patch(Circle((ix * n + i + 0.5, iy * n + j + 0.5), 0.3,
                                        color=BLUE if central else "#c6dbef"))
    ax.annotate("", (0.5, -0.35), (1.5, -0.35), arrowprops=dict(arrowstyle="<->"))
    ax.text(1.0, -0.75, "$a$", ha="center")
    ax.annotate("", (0, n + 0.3), (n, n + 0.3), arrowprops=dict(arrowstyle="<->", color=RED))
    ax.text(n / 2, n + 0.5, "$L$", color=RED, ha="center")
    ax.text(n / 2, -1.5, "caja real (azul) + imágenes periódicas (claras)", ha="center", fontsize=9)
    ax.set_xlim(-n - 0.2, 2 * n + 0.2)
    ax.set_ylim(-n - 0.2, 2 * n + 0.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(r"Red cuadrada inicial (esquema $6\times 6$, tú usarás $16\times16$)")
    guardar(fig, "red_cuadrada.png")


def metropolis():
    rng = np.random.default_rng(3)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 5), gridspec_kw={"width_ratios": [1, 1.15]})
    pts = np.array([[i + 0.15 * rng.normal(), j + 0.15 * rng.normal()] for i in range(5) for j in range(5)])
    io = 12
    for k, p in enumerate(pts):
        ax.add_patch(Circle(p, 0.3, color=ORANGE if k == io else "#c6dbef", ec="k", lw=0.5))
    c = pts[io]
    d = 0.9
    ax.add_patch(Rectangle(c - d / 2, d, d, fill=False, ec=GREEN, lw=1.8, ls="--"))
    ax.text(c[0] + d / 2 + 0.05, c[1] + d / 2, r"$\delta\times\delta$", color=GREEN)
    for tgt, col, lab in [(c + [0.3, 0.25], GREEN, "prueba A"), (c + [-0.38, -0.32], RED, "prueba B")]:
        ax.add_patch(Circle(tgt, 0.3, fill=False, ec=col, lw=1.6, ls=":"))
        ax.add_patch(FancyArrowPatch(c, tgt, arrowstyle="->", color=col, mutation_scale=12))
        ax.text(*(tgt + [0.55 if col == GREEN else -0.1, 0.35 if col == GREEN else -0.55]), lab, color=col, ha="center", fontsize=9)
    ax.set_xlim(-0.8, 4.8)
    ax.set_ylim(-0.8, 4.8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Un paso MC: una partícula, un intento")
    du = np.linspace(-3, 8, 400)
    for t, col in [(1, BLUE), (2, ORANGE), (4, RED)]:
        ax2.plot(du, np.minimum(1, np.exp(-du / t)), color=col, lw=2, label=f"$T^*={t}$")
    ax2.set_xlabel(r"$\Delta U^* = U^*_{\rm nueva}-U^*_{\rm vieja}$")
    ax2.set_ylabel("probabilidad de aceptar")
    ax2.legend(frameon=False)
    ax2.set_title(r"Criterio de Metropolis: $\min(1, e^{-\beta\Delta U})$")
    guardar(fig, "metropolis.png")


def imagen_minima():
    fig, ax = plt.subplots(figsize=(6, 6))
    L = 4
    for ix in range(-1, 2):
        for iy in range(-1, 2):
            ax.add_patch(Rectangle((ix * L, iy * L), L, L, fill=False,
                                   ec="k" if (ix, iy) == (0, 0) else GREY,
                                   lw=2 if (ix, iy) == (0, 0) else 0.6, ls="-" if (ix, iy) == (0, 0) else "--"))
    a, b = np.array([0.6, 2.0]), np.array([3.5, 2.6])
    for ix in range(-1, 2):
        for iy in range(-1, 2):
            sh = np.array([ix * L, iy * L])
            ax.add_patch(Circle(a + sh, 0.18, color=BLUE, alpha=1 if (ix, iy) == (0, 0) else 0.25))
            ax.add_patch(Circle(b + sh, 0.18, color=ORANGE, alpha=1 if (ix, iy) == (0, 0) else 0.25))
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="->", color=GREY, ls="--"))
    ax.text(2.0, 2.55, "directa\n(¿la buena?)", color=GREY, fontsize=9, ha="center")
    ax.annotate("", b - [L, 0], a, arrowprops=dict(arrowstyle="->", color=GREEN, lw=2))
    ax.text(-0.9, 1.1, "¿imagen\nmás cercana?", color=GREEN, fontsize=9, ha="center")
    ax.set_xlim(-L - 0.2, 2 * L + 0.2)
    ax.set_ylim(-L - 0.2, 2 * L + 0.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Condiciones periódicas en 2D: ¿qué distancia cuenta?")
    guardar(fig, "imagen_minima.png")


def anillo_gdr():
    rng = np.random.default_rng(7)
    fig, ax = plt.subplots(figsize=(6, 6))
    pts = rng.uniform(-3, 3, (70, 2))
    pts = pts[np.linalg.norm(pts, axis=1) > 0.9]
    r, dr = 1.6, 0.4
    ax.add_patch(Wedge((0, 0), r + dr, 0, 360, width=dr, color=GREEN, alpha=0.25))
    for p in pts:
        dentro = r <= np.linalg.norm(p) < r + dr
        ax.add_patch(Circle(p, 0.12, color=GREEN if dentro else "#c6dbef", ec="k", lw=0.4))
    ax.add_patch(Circle((0, 0), 0.14, color=ORANGE, ec="k"))
    ax.annotate("", (r, 0), (0, 0), arrowprops=dict(arrowstyle="->"))
    ax.text(r / 2, 0.12, "$r$", ha="center")
    ax.annotate("", (r + dr + 0.02, 0.0), (r - 0.02, 0.0), arrowprops=dict(arrowstyle="<->", color=GREEN))
    ax.text(r + dr / 2, -0.3, r"$\Delta r$", color=GREEN, ha="center")
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("g(r): ¿cuántos vecinos caen en el anillo\ncomparado con un gas ideal de la misma densidad?")
    guardar(fig, "anillo_gdr.png")


def discos_duros():
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    for ax, sep, txt, col in [(axs[0], 1.25, "no se tocan:\n$\\Delta U = 0$", GREEN),
                              (axs[1], 0.75, "se solapan:\n$\\Delta U = \\;?$", RED)]:
        ax.add_patch(Circle((0, 0), 0.5, color="#c6dbef", ec="k"))
        ax.add_patch(Circle((sep, 0), 0.5, color=ORANGE, ec="k", alpha=0.8))
        ax.annotate("", (sep, -0.7), (0, -0.7), arrowprops=dict(arrowstyle="<->"))
        ax.text(sep / 2, -0.95, "$r$", ha="center")
        ax.text(sep / 2, 0.75, txt, color=col, ha="center")
        ax.set_xlim(-0.8, 2.1)
        ax.set_ylim(-1.2, 1.3)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.suptitle(r"Discos duros de diámetro $\sigma$: solo importa si se solapan", y=0.98)
    guardar(fig, "discos_duros.png")


def equilibrado():
    rng = np.random.default_rng(1)
    x = np.arange(0, 2000)
    y = -1.6 + 1.6 * np.exp(-x / 180) + 0.04 * rng.normal(size=x.size)
    fig, ax = plt.subplots(figsize=(8, 3.3))
    ax.plot(x, y, color=BLUE, lw=0.8)
    ax.axvspan(0, 600, color=RED, alpha=0.1)
    ax.text(300, -0.45, "equilibrado:\nse descarta", color=RED, ha="center")
    ax.text(1300, -1.15, "producción: aquí se promedia", color=GREEN, ha="center")
    ax.set_xlabel("ciclos MC (unidades arbitrarias)")
    ax.set_ylabel(r"$U^*/N$ (inventado)")
    ax.set_title("Esquema (datos inventados): qué buscar en energy-mc.dat")
    guardar(fig, "equilibrado.png")


def referencia_enunciado():
    pdf = HERE.parent.parent / "enunciados" / "project_MC-2D-systems.pdf"
    pag = fitz.open(pdf)[1]
    pag.get_pixmap(dpi=220, clip=fitz.Rect(150, 62, 440, 272)).save(OUT / "referencia_enunciado.png")


if __name__ == "__main__":
    potenciales()
    red_cuadrada()
    metropolis()
    imagen_minima()
    anillo_gdr()
    discos_duros()
    equilibrado()
    referencia_enunciado()
    print("figuras en", OUT)
