"""Figuras del proyecto a partir de runs/ (las crea run.py). Las guarda en figures/.

  LJ_temps.png      pasos 3-4: U*/N y P* frente a los movimientos MC, y g(r), T* = 1, 2, 4
  WCA_temps.png     paso 5: lo mismo para discos blandos
  HD_gdr.png        paso 6: g(r) de discos duros con la extrapolacion de g(sigma+)
  compare_gdr.png   g(r) de LJ, discos blandos y discos duros a cada T*
  UP_vs_T.png       <U*>/N y <P*> frente a T* para LJ y discos blandos
  snapshots.png     configuracion final de LJ, discos blandos (T* = 1) y discos duros
Uso:  python plots.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RUNS, FIG = HERE / "runs", HERE / "figures"
FIG.mkdir(exist_ok=True)
NATOMS, SIGMA = 256, 3.405
TEMPS = {1: "r", 2: "g", 4: "b"}
NAMES = {"LJ": "Lennard-Jones", "WCA": "soft disks", "HD": "hard disks"}
SUB = r"$\rho^*=0.64$, $N=256$"

summary = np.genfromtxt(RUNS / "summary.csv", delimiter=",", names=True, dtype=None, encoding=None)


def row(pot, t):
    return next(r for r in summary if r["pot"] == pot and r["T"] == t)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=200)
    plt.close(fig)


def gdr_axes(ax):
    ax.axhline(1, color="k", ls="--", lw=0.8)
    ax.set_xlim(0, 5)
    ax.set_xlabel(r"$r/\sigma$")
    ax.set_ylabel(r"$g(r)$")
    ax.grid(alpha=0.3)


# Pasos 3-5: trazas y g(r) a las tres temperaturas
for pot in ("LJ", "WCA"):
    fig, axs = plt.subplots(1, 3, figsize=(15, 4))
    for t, col in TEMPS.items():
        d = RUNS / pot / f"T{t}"
        for ax, fname in ((axs[0], "energy-mc.dat"), (axs[1], "pressure-mc.dat")):
            c, v = np.loadtxt(d / fname, unpack=True)
            ax.plot(c / NATOMS, v, lw=0.4, color=col, alpha=0.35)
            ax.plot(c / NATOMS, np.cumsum(v) / np.arange(1, len(v) + 1), lw=1.5, color=col, label=rf"$T^*={t}$")
        r, g = np.loadtxt(d / "gdr-mc.dat", unpack=True)
        axs[2].plot(r, g, color=col, label=rf"$T^*={t}$")
    for ax, ylab in ((axs[0], r"$U^*/N$"), (axs[1], r"$P^*$")):
        ax.set_xlabel("MC moves per atom")
        ax.set_ylabel(ylab)
    gdr_axes(axs[2])
    for ax in axs:
        ax.legend(fontsize=8)
    fig.suptitle(f"{NAMES[pot]}, {SUB} (thin: sampled values, thick: running mean)")
    save(fig, f"{pot}_temps.png")

# Paso 6: discos duros
r, g = np.loadtxt(RUNS / "HD" / "T1" / "gdr-mc.dat", unpack=True)
hd = row("HD", 1)
mask = (r > 1) & (r < 1.2)
slope, icpt = np.polyfit(r[mask], g[mask], 1)
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(r, g, color="k", label="hard disks")
xs = np.linspace(1, 1.2, 10)
ax.plot(xs, slope * xs + icpt, "r--", lw=1.2, label=rf"linear fit, $g(\sigma^+)={hd['g_contact']:.2f}$")
ax.plot(1, hd["g_contact"], "ro", ms=4)
gdr_axes(ax)
ax.set_title(rf"hard disks, {SUB}: $P^*/(\rho^* T^*)={hd['P_contact'] / 0.64:.2f}$")
ax.legend(fontsize=8)
save(fig, "HD_gdr.png")

# Comparacion de los tres potenciales a cada T*
rh, gh = np.loadtxt(RUNS / "HD" / "T1" / "gdr-mc.dat", unpack=True)
fig, axs = plt.subplots(1, 3, figsize=(15, 4), sharey=True)
for ax, (t, col) in zip(axs, TEMPS.items(), strict=True):
    for pot, ls in (("LJ", "-"), ("WCA", "--")):
        r, g = np.loadtxt(RUNS / pot / f"T{t}" / "gdr-mc.dat", unpack=True)
        ax.plot(r, g, ls=ls, color=col, label=NAMES[pot])
    ax.plot(rh, gh, color="0.4", lw=0.9, label=NAMES["HD"])
    gdr_axes(ax)
    ax.set_title(rf"$T^*={t}$")
    ax.legend(fontsize=8)
fig.suptitle(SUB)
save(fig, "compare_gdr.png")

# <U*>/N y <P*> frente a T*
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
ts = np.array(list(TEMPS))
for pot, mk in (("LJ", "o-"), ("WCA", "s--")):
    rows = [row(pot, t) for t in ts]
    axs[0].errorbar(ts, [x["U_per_atom"] for x in rows], yerr=[x["sigma_U"] for x in rows], fmt=mk, capsize=3, label=NAMES[pot])
    axs[1].errorbar(ts, [x["P_virial"] for x in rows], yerr=[x["sigma_P"] for x in rows], fmt=mk, capsize=3, label=NAMES[pot])
tt = np.linspace(0, 4.2, 50)
axs[1].plot(tt, hd["P_contact"] * tt, color="0.4", lw=0.9, label=r"hard disks ($P^*\propto T^*$)")
axs[1].plot(tt, 0.64 * tt, "k:", lw=0.9, label=r"ideal gas $\rho^*T^*$")
for ax, ylab in ((axs[0], r"$\langle U^*\rangle/N$"), (axs[1], r"$\langle P^*\rangle$")):
    ax.set_xlabel(r"$T^*$")
    ax.set_ylabel(ylab)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
fig.suptitle(SUB + r" (error bars: standard deviation of the samples)")
save(fig, "UP_vs_T.png")

# Configuraciones finales
fig, axs = plt.subplots(1, 3, figsize=(13, 4.5))
for ax, (pot, t) in zip(axs, (("LJ", 1), ("WCA", 1), ("HD", 1)), strict=True):
    lines = (RUNS / pot / f"T{t}" / "newconf.data").read_text().splitlines()
    x, y = np.loadtxt(lines[:NATOMS], unpack=True) / SIGMA
    box = float(lines[NATOMS]) / SIGMA
    ax.scatter(x % box, y % box, s=4)
    ax.set_xlim(0, box)
    ax.set_ylim(0, box)
    ax.set_aspect("equal")
    ax.set_title(NAMES[pot] + (rf", $T^*={t}$" if pot != "HD" else ""))
    ax.set_xlabel(r"$x/\sigma$")
    ax.set_ylabel(r"$y/\sigma$")
fig.suptitle("Final configurations, " + SUB)
save(fig, "snapshots.png")
print("Figuras en", FIG)
