"""Graficas de la campana extra (runs_extra/). Mismo estilo que assets.py.

Uso: python presentacion/plots_extra.py
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import quad

import assets as a

EXTRA = a.ROOT / "runs_extra"
TC_CUT = 0.46
TT_TR = 0.415
BK_LO, BK_HI = 0.700, 0.716
ISO_C = {0.40: a.TEMP_C[1], 0.45: a.TEMP_C[2], 0.60: a.TEMP_C[4]}

KOLAFA_RHO = np.array([0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.83, 0.84, 0.85, 0.86, 0.87])
KOLAFA_ETA = np.pi / 4.0 * KOLAFA_RHO
KOLAFA_Z = np.array([2.1514393, 2.4276680, 2.7601235, 3.1647878, 3.663691, 4.287926, 5.082362,
                     6.113391, 7.476491, 8.494891, 8.866011, 9.245785, 9.621609, 9.96782])


def load_rows(exp: str) -> list[dict]:
    rows = []
    with (EXTRA / "master_summary.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["exp"] == exp:
                rows.append({k: (float(v) if v not in ("", None) and k not in ("exp", "pot", "direction", "out_dir") else v)
                             for k, v in r.items()})
    return rows


def lj_u(r):
    return 4.0 * (r ** -12 - r ** -6)


def b2_2d(T: float, rc: float | None = 2.5) -> float:
    """B2 = -pi * int (exp(-u/T) - 1) r dr; rc=None integra hasta infinito."""
    f = lambda r: (np.expm1(-lj_u(r) / T)) * r
    upper = np.inf if rc is None else rc
    return -np.pi * quad(f, 1e-3, upper, limit=400)[0]


def fig_isotermas():
    rows = load_rows("X1")
    if not rows:
        print("aviso: sin datos X1, omitiendo x_isotermas")
        return
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.6))
    for T, c in ISO_C.items():
        pts = sorted((r for r in rows if abs(r["T"] - T) < 1e-9), key=lambda r: r["rho"])
        if not pts:
            continue
        rho = [r["rho"] for r in pts]
        if T < TT_TR:
            lab = rf"$T^*={T:.2f}$ ($<T_t^*\approx 0.415$)"
        elif T < TC_CUT:
            lab = rf"$T^*={T:.2f}$ ($<T_c^*$)"
        else:
            lab = rf"$T^*={T:.2f}$ ($>T_c^*$)"
        ax1.plot(rho, [r["P_virial"] for r in pts], "o-", color=c, ms=5.5, label=lab)
        ax2.plot(rho, [r["psi6_global"] for r in pts], "o-", color=c, ms=5.5, label=lab)
    ax1.axhline(0, color="#64748b", lw=1.0)
    ax1.plot([], [], " ", label=rf"$T_c^*\approx{TC_CUT:.2f}$ ($r_c=2.5\sigma$, Smit y Frenkel 1991)")
    ax1.axvline(0.355, color="#94a3b8", ls=":", lw=1.2)
    ax1.text(0.365, ax1.get_ylim()[0], r"$\rho_c^*\approx0.355$", fontsize=11.5, color="#475569", va="bottom")
    ax1.set(xlabel=r"$\rho^*$", ylabel=r"$P^*$", title="Isotermas")
    ax1.legend(loc="upper left", fontsize=10.2)
    axins = ax1.inset_axes([0.09, 0.24, 0.56, 0.34])
    for T, c in ISO_C.items():
        pts = sorted((r for r in rows if abs(r["T"] - T) < 1e-9), key=lambda r: r["rho"])
        if pts:
            axins.plot([r["rho"] for r in pts], [r["P_virial"] for r in pts], "o-", color=c, ms=3.5, lw=1.6)
    axins.axhline(0, color="#64748b", lw=0.8)
    axins.axvline(0.355, color="#94a3b8", ls=":", lw=0.9)
    axins.set(xlim=(0.0, 0.82), ylim=(-0.25, 0.22))
    axins.tick_params(labelsize=9.5)
    axins.set_title("Detalle coexistencia", fontsize=9.5, pad=2)
    ax2.set(xlabel=r"$\rho^*$", ylabel=r"$\psi_6$ (global)", title="Orden orientacional")
    fig.tight_layout()
    a.save(fig, "x_isotermas")


def fig_hd():
    rows = sorted(load_rows("X2"), key=lambda r: r["rho"])
    if not rows:
        print("aviso: sin datos X2, omitiendo x_hd_eos")
        return
    eta = np.array([np.pi / 4 * r["rho"] for r in rows])
    zl = np.array([r["Z_lin"] for r in rows])
    zq = np.array([r["Z_quad"] for r in rows])
    ps = np.array([r["psi6_global"] for r in rows])
    e = np.linspace(0.0, 0.705, 300)
    e_sol = np.linspace(0.716, 0.755, 80)
    eta_cp = np.pi / (2.0 * np.sqrt(3.0))
    alpha = eta_cp / e_sol - 1.0
    z_sol = 2.0 / alpha + 1.9 + alpha - 5.2 * alpha ** 2 + 114.48 * alpha ** 4
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.6))
    ax1.axvspan(BK_LO, BK_HI, color="#fde68a", alpha=0.8, label=r"fluido-hexático (Bernard y Krauth 2011)")
    ax1.plot(e, 1 / (1 - e) ** 2, color=a.WCA_C, ls="--", lw=2.2, label=r"SPT $1/(1-\eta)^2$")
    ax1.plot(e, (1 + e ** 2 / 8) / (1 - e) ** 2, color=a.LJ_C, lw=2.2, label=r"Henderson $(1+\eta^2/8)/(1-\eta)^2$")
    ax1.plot(e_sol, z_sol, color="#7c3aed", ls="-.", lw=2.2, label="Sólido (Liu 2021)")
    ax1.plot(KOLAFA_ETA, KOLAFA_Z, "+", color="#0f172a", ms=7.5, mew=1.8, zorder=6, label="Kolafa y Rottner (2006)")
    ax1.fill_between(eta, np.minimum(zl, zq), np.maximum(zl, zq), color=a.HD_C, alpha=0.25, lw=0)
    ax1.plot(eta, zl, "o", color=a.HD_C, ms=6, label=r"MC, extrapolación lineal")
    ax1.plot(eta, zq, "s", color="#065f46", ms=5, mfc="white", label=r"MC, extrapolación parabólica")
    ax1.set(xlim=(0, 0.76), ylim=(0.8, None), xlabel=r"$\eta=\pi\rho^*/4$", ylabel=r"$Z=P/(\rho k_BT)$", yscale="log")
    ax1.legend(loc="upper left", fontsize=10.2)
    ax2.axvspan(BK_LO, BK_HI, color="#fde68a", alpha=0.8)
    ax2.plot(eta, ps, "o-", color=a.HD_C, ms=6)
    ax2.set(xlim=(0, 0.76), xlabel=r"$\eta$", ylabel=r"$\psi_6$ (global)")
    fig.tight_layout()
    a.save(fig, "x_hd_eos")


def fig_histeresis():
    rows = load_rows("X3")
    if not rows:
        print("aviso: sin datos X3, omitiendo x_histeresis")
        return
    rhos = sorted({r["rho"] for r in rows})
    fig, axes = plt.subplots(len(rhos), 2, figsize=(11.6, 4.2 * len(rhos)), squeeze=False)
    for i, rho in enumerate(rhos):
        for dirn, c in (("heat", a.WCA_C), ("cool", a.LJ_C)):
            pts = sorted((r for r in rows if r["rho"] == rho and r["direction"] == dirn), key=lambda r: r["step"])
            T = np.array([r["T"] for r in pts])
            for j, key in enumerate(("U_per_atom", "psi6_global")):
                y = np.array([r[key] for r in pts])
                ax = axes[i][j]
                ax.plot(T, y, "o-", color=c, ms=5, label="calentamiento" if dirn == "heat" else "enfriamiento")
                for k in range(0, len(T) - 1, 3):
                    ax.annotate("", xy=((T[k] + T[k + 1]) / 2 + (T[k + 1] - T[k]) * 0.1, (y[k] + y[k + 1]) / 2 + (y[k + 1] - y[k]) * 0.1),
                                xytext=((T[k] + T[k + 1]) / 2, (y[k] + y[k + 1]) / 2),
                                arrowprops=dict(arrowstyle="-|>", color=c, lw=2.0, mutation_scale=18))
        axes[i][0].set(xlabel=r"$T^*$", ylabel=r"$\langle U^*\rangle/N$", title=rf"$\rho^*={rho:.2f}$")
        axes[i][1].set(xlabel=r"$T^*$", ylabel=r"$\psi_6$ (global)", title=rf"$\rho^*={rho:.2f}$")
        axes[i][0].legend(loc="upper left")
    fig.tight_layout()
    a.save(fig, "x_histeresis")


def fig_gas():
    rows = load_rows("X4")
    if not rows:
        print("aviso: sin datos X4, omitiendo x_gas_boltzmann")
        return
    r, g = np.loadtxt(a.DEEP / "E4_phases" / "LJ_T1.00" / "rho0.10" / "gdr-mc.dat", unpack=True)
    m = r <= 6
    rr = np.linspace(0.8, 6, 3000)
    boltz = np.where(rr < 2.5, np.exp(-lj_u(rr) / 1.0), 1.0)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.6))
    ax1.plot(rr, boltz, color=a.WCA_C, ls="--", lw=2.2, label=r"$e^{-u(r)/k_BT}$ (corte 2.5)")
    ax1.plot(r[m], g[m], color=a.LJ_C, lw=2.4, label=r"MC, $\rho^*=0.10$, $T^*=1$")
    a.gdr_ax(ax1, xmax=6)
    ax1.set_ylim(0, 3.2)
    ax1.legend(loc="upper right")
    rho_l = np.linspace(0, 0.13, 50)
    for T, c in a.TEMP_C.items():
        pts = sorted((q for q in rows if abs(q["T"] - T) < 1e-9), key=lambda q: q["rho"])
        if pts:
            rho = np.array([q["rho"] for q in pts])
            z1 = np.array([q["P_virial"] / (q["rho"] * T) - 1 for q in pts])
            err = np.array([q["P_err"] / (q["rho"] * T) for q in pts])
            ax2.errorbar(rho, z1, yerr=err, fmt="o", color=c, ms=6, capsize=3, label=rf"MC $T^*={T}$")
        b2_full = b2_2d(T, None)
        ax2.plot(rho_l, b2_full * rho_l, color=c, lw=2.2, label=rf"$B_2={b2_full:.2f}$")
        ax2.plot(rho_l, b2_2d(T, 2.5) * rho_l, color=c, lw=1.3, ls=":")
    ax2.axhline(0, color="#64748b", lw=1.0)
    ax2.plot([], [], color="#475569", ls=":", label=r"$B_2$ sin cola ($r_c=2.5\sigma$)")
    ax2.set(xlabel=r"$\rho^*$", ylabel=r"$Z-1$", ylim=(-0.175, 0.135))
    ax2.legend(loc="lower left", fontsize=9.4, ncol=2)
    fig.tight_layout()
    a.save(fig, "x_gas_boltzmann")


if __name__ == "__main__":
    a.style()
    for f in (fig_isotermas, fig_hd, fig_histeresis, fig_gas):
        try:
            f()
            print("ok", f.__name__)
        except Exception as ex:
            print("FALLO", f.__name__, repr(ex))
