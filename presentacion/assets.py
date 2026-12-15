"""Genera todos los recursos de la presentacion en assets/.
Uso: python assets.py [bg plots eq video copy]   (sin argumentos: todo)"""
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
A = HERE / "assets"
A.mkdir(exist_ok=True)
DEEP = ROOT / "runs_deep"
L, N = 20.0, 256
SIGMA = 3.405
LJ_C, WCA_C, HD_C = "#1d4ed8", "#ea580c", "#059669"
TEMP_C = {1: "#1d4ed8", 2: "#7c3aed", 4: "#dc2626"}
INK, GRID_C = "#0f172a", "#cbd5e1"
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- datos
def traj(name):
    return np.loadtxt(ROOT / "movie" / f"{name}.dat").reshape(-1, N, 2)


def colors_of(r0):
    x, y = r0.T / r0.max()
    return np.column_stack([x, 0.9 * (1 - y), 1 - x])        # igual que movie.py


def gdr(pot, t):
    return np.loadtxt(ROOT / "runs" / pot / f"T{t}" / "gdr-mc.dat", unpack=True)


# ---------------------------------------------------------------- discos brillantes
def draw_discs(img, centers, diam, cols, gain=1.0):
    """Esferas sombreadas (luz arriba a la izquierda, brillo especular) sobre img float (H, W, 3)."""
    H, W, _ = img.shape
    rad = diam / 2
    light = np.array([-0.45, -0.55, 0.70])
    light /= np.linalg.norm(light)
    for (cx, cy), c, g in zip(centers, cols, np.broadcast_to(gain, len(centers))):
        x0, x1 = int(cx - rad) - 2, int(cx + rad) + 3
        y0, y1 = int(cy - rad) - 2, int(cy + rad) + 3
        if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H:
            continue
        xs, ys = np.arange(max(x0, 0), min(x1, W)), np.arange(max(y0, 0), min(y1, H))
        u = (xs[None, :] + 0.5 - cx) / rad
        v = (ys[:, None] + 0.5 - cy) / rad
        r2 = u * u + v * v
        a = np.clip((1 - np.sqrt(r2)) * rad + 0.5, 0, 1)         # borde suavizado
        nz = np.sqrt(np.clip(1 - r2, 0, 1))
        diff = np.clip(u * light[0] + v * light[1] + nz * light[2], 0, 1)
        spec = diff ** 40
        shade = (0.30 + 0.80 * diff + 0.25 * nz)[..., None] * g
        col = np.clip(c, 0, 1)[None, None, :] * shade + 0.45 * spec[..., None] * g
        sl = img[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        sl[:] = sl * (1 - a[..., None]) + col * a[..., None]


def bloom(img, s1=6, w1=0.55, s2=22, w2=0.75):
    out = img.copy()
    for s, w in ((s1, w1), (s2, w2)):
        out += w * np.stack([gaussian_filter(img[..., k], s) for k in range(3)], -1)
    return out


def tile_positions(pos, size, x_off, y_off, W, H, margin):
    """Replica el cuadro periodico (lado L) en pixeles con diametro size/1 (L*size px por caja)."""
    box = L * size
    nx, ny = int(W // box) + 3, int(H // box) + 3
    pts = []
    for i in range(-1, nx):
        for j in range(-1, ny):
            p = pos * size + np.array([x_off + i * box, y_off + j * box])
            pts.append(p)
    return pts


def scene(pos, cols, size, W, H, x_off=0.0, y_off=0.0, ss=2, mask=None, gain_fn=None):
    """Imagen float (H, W, 3) de la configuracion periodica; ss = supersampling."""
    img = np.zeros((H * ss, W * ss, 3))
    box = L * size
    for i in range(-1, int(W // box) + 3):
        for j in range(-1, int(H // box) + 3):
            c = (pos * size + np.array([x_off + i * box, y_off + j * box])) * ss
            g = 1.0
            if mask is not None or gain_fn is not None:
                m = np.ones(len(c), bool) if mask is None else mask(c / ss)
                c, cc = c[m], cols[m]
                g = 1.0 if gain_fn is None else gain_fn(c / ss)
            else:
                cc = cols
            draw_discs(img, c, size * ss, cc, g)
    return img


def to_rgb8(img, ss):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    return im.resize((img.shape[1] // ss, img.shape[0] // ss), Image.LANCZOS) if ss > 1 else im


def stars(W, H, n=900, y_max=None):
    img = np.zeros((H, W, 3))
    ys = rng.uniform(0, y_max or H, n).astype(int).clip(0, H - 1)
    xs = rng.uniform(0, W, n).astype(int).clip(0, W - 1)
    b = rng.power(0.35, n) * 0.55 + 0.05                         # casi todas muy tenues
    tint = rng.uniform(0.85, 1.0, (n, 3)) * np.array([0.9, 0.95, 1.0])
    img[ys, xs] = b[:, None] * tint
    big = rng.choice(n, 22, replace=False)                       # unas pocas con halo
    img[ys[big], xs[big]] = 0.9
    img = np.maximum(img, 0.9 * gaussian_filter(img, (1.0, 1.0, 0)) * 2.5)
    return img + 0.5 * np.stack([gaussian_filter(img[..., k], 3) for k in range(3)], -1)


def sky(W, H, top=(0.004, 0.006, 0.02), bot=(0.02, 0.05, 0.14)):
    t = np.linspace(0, 1, H)[:, None, None] ** 1.3
    return (1 - t) * np.array(top) + t * np.array(bot) + np.zeros((H, W, 3))


def save_bg(name, img):
    im = to_rgb8(img, 1) if isinstance(img, tuple) else Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    for q in (90, 84, 78, 72):
        im.save(A / f"{name}.jpg", quality=q)
        if (A / f"{name}.jpg").stat().st_size < 590_000:
            break
    print(name, (A / f"{name}.jpg").stat().st_size // 1024, "KB")


def planet(W, H, cx, cy, R, size, cols, pos):
    """Esfera de radio R centrada en (cx, cy) rellena de discos, con limbo oscuro y halo azul."""
    ss = 2
    d = np.hypot(*np.meshgrid(np.arange(W * ss) / ss - cx, np.arange(H * ss) / ss - cy))
    inside = d < R
    def mask(p):
        return np.hypot(p[:, 0] - cx, p[:, 1] - cy) < R - size * 0.45
    def gain(p):                                                   # mas brillo cerca del limbo, oscuro hacia dentro
        depth = (R - np.hypot(p[:, 0] - cx, p[:, 1] - cy)) / (0.30 * R)
        return 0.40 + 0.60 * np.exp(-depth * 1.4)
    img = scene(pos, cols, size, W, H, x_off=rng.uniform(0, 400), y_off=rng.uniform(0, 400), ss=ss, mask=mask, gain_fn=gain)
    # cuerpo del planeta: base azul muy oscura bajo los discos y limbo
    body = np.zeros_like(img)
    body[inside] = np.array([0.01, 0.02, 0.06])
    img = np.maximum(img, body)
    return img, d, inside


def planet_bg(name, kind):
    W, H = 1920, 1080
    r0 = traj("lj")[300]
    cols = colors_of(traj("lj")[0])
    base = sky(W, H, (0.0, 0.0, 0.004), (0.0, 0.01, 0.04)) + stars(W, H)
    if kind == "planet":
        R, cx, cy, size = 1600, 960, 756 + 1600, 24
    else:
        R, cx, cy, size = 1600, 1248 + 1600, 540, 26
    img, d, inside = planet(W, H, cx, cy, R, size, cols, r0)
    ss = 2
    img = bloom(img, 4 * ss, 0.5, 18 * ss, 0.7)
    img = np.asarray(to_rgb8(img, 1), float)[:0] if False else img
    small = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS), float) / 255
    dd = np.hypot(*np.meshgrid(np.arange(W) + .5 - cx, np.arange(H) + .5 - cy))
    out = dd - R                                                   # >0 fuera del planeta
    halo = np.exp(-np.clip(out, 0, None) / 38.0) * (out > -2)
    halo2 = np.exp(-np.clip(out, 0, None) / 160.0) * (out > -2)
    rim = np.exp(-(out / 2.2) ** 2)
    atm = (halo[..., None] * np.array([0.10, 0.34, 0.85]) * 0.9 + halo2[..., None] * np.array([0.03, 0.10, 0.30]) * 0.7
           + rim[..., None] * np.array([0.55, 0.8, 1.0]) * 0.9)
    inner = np.exp(-np.clip(-out, 0, None) / 30.0) * (out <= 0)    # resplandor interior azul
    atm += inner[..., None] * np.array([0.05, 0.18, 0.5]) * 0.55
    final = np.where((out > 0)[..., None], base + atm, small * 1.0 + base * 0.2 + atm)
    save_bg("bg_" + kind if kind != "side" else "bg_side", final)


def bg_cover():
    W, H = 1920, 1080
    traj_lj = traj("lj")
    cols = colors_of(traj_lj[0])
    size = 66                                                       # px por sigma
    img = scene(traj_lj[300], cols, size, W, H, x_off=-30, y_off=-60, ss=2)
    img = bloom(img, 8, 0.6, 36, 0.9)
    small = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS), float) / 255
    y = np.linspace(-1, 1, H)[:, None, None]
    x = np.linspace(-1, 1, W)[None, :, None]
    dark = 0.16 + 0.84 * (1 - np.exp(-(y / 0.42) ** 2 * 1.0)) ** 1.2   # banda central oscura para el titulo
    dark = dark * (0.75 + 0.25 * np.clip(np.abs(x), 0, 1))
    navy = np.array([0.02, 0.04, 0.13]) * (0.6 + 0.4 * (y + 1) / 2)
    save_bg("bg_cover", small * dark * 0.95 + navy)


def bg_plain():
    W, H = 1920, 1080
    save_bg("bg_plain", sky(W, H, (0.0, 0.0, 0.006), (0.025, 0.06, 0.16)) + stars(W, H, 700))


def backgrounds():
    bg_cover()
    planet_bg("bg_planet", "planet")
    planet_bg("bg_side", "side")
    bg_plain()


# ---------------------------------------------------------------- datos deep
def load_deep_metrics():
    p = DEEP / "analysis_metrics.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8")).get("runs", [])


def find_run(runs, prefix):
    norm = prefix.replace("/", "\\")
    for r in runs:
        if r["run_path"].replace("/", "\\") == norm:
            return r
    return None


def filter_runs(runs, prefix):
    norm = prefix.replace("/", "\\")
    return [r for r in runs if r["run_path"].replace("/", "\\").startswith(norm)]


def deep_gdr(run_rec):
    return np.loadtxt(DEEP / run_rec["run_path"] / "gdr-mc.dat", unpack=True)


def load_conf_reduced(run_dir):
    lines = (run_dir / "newconf.data").read_text(encoding="utf-8").splitlines()
    box = float(lines[-1].strip()) / SIGMA
    pts = np.loadtxt(lines[:-1]) / SIGMA
    return pts % box, box


def compute_psi6_global(pts, box):
    n = len(pts)
    psi = np.empty(n, dtype=complex)
    for i in range(n):
        dx = pts[:, 0] - pts[i, 0]
        dy = pts[:, 1] - pts[i, 1]
        dx -= box * np.round(dx / box)
        dy -= box * np.round(dy / box)
        d = np.hypot(dx, dy)
        d[i] = 1e9
        nn = np.argsort(d)[:6]
        ang = np.arctan2(dy[nn], dx[nn])
        psi[i] = np.mean(np.exp(1j * 6.0 * ang))
    return float(np.abs(np.mean(psi)))


# ---------------------------------------------------------------- graficas
def style():
    names = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({
        "font.family": "Segoe UI" if "Segoe UI" in names else "DejaVu Sans",
        "font.size": 15,
        "axes.titlesize": 16,
        "axes.labelsize": 16,
        "xtick.labelsize": 14,
        "ytick.labelsize": 14,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.edgecolor": INK,
        "axes.linewidth": 1.1,
        "axes.facecolor": "white",
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "xtick.major.width": 1.0,
        "ytick.major.width": 1.0,
        "mathtext.fontset": "dejavusans",
        "axes.grid": True,
        "grid.color": GRID_C,
        "grid.alpha": 0.55,
        "grid.linewidth": 0.75,
        "lines.linewidth": 2.6,
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#e2e8f0",
        "legend.framealpha": 0.92,
        "legend.fontsize": 13.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def save(fig, name):
    fig.savefig(A / f"{name}.png", dpi=300, facecolor="white", transparent=False, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def gdr_ax(ax, xmax=5):
    ax.axhline(1, color="#64748b", ls=(0, (4, 4)), lw=1.2, alpha=0.8)
    ax.set_xlim(0, xmax)
    ax.set_xlabel(r"$r/\sigma$")
    ax.set_ylabel(r"$g(r)$")


def _get_gdr_for_temp(runs, pot, t):
    rec = find_run(runs, f"E1_fine_T\\{pot}\\T{float(t):.2f}")
    if rec is not None and (DEEP / rec["run_path"] / "gdr-mc.dat").exists():
        return deep_gdr(rec), rec
    return gdr(pot, t), None


def plots():
    style()
    runs = load_deep_metrics()

    # 1. p_potentials
    r = np.linspace(0.85, 2.6, 800)
    lj = 4 * (r ** -12 - r ** -6)
    soft = np.where(r <= 2 ** (1 / 6), lj + 1, 0.0)
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    ax.axhline(0, color="#94a3b8", lw=1.0, zorder=1)
    ax.plot(r, np.where(lj < 3.2, lj, np.nan), color=LJ_C, lw=2.8)
    ax.plot(r, np.where(soft < 3.2, soft, np.nan), color=WCA_C, lw=2.8)
    ax.plot([1, 1, 2.6], [3.0, 0.0, 0.0], color=HD_C, lw=2.8)
    ax.axvline(2 ** (1 / 6), color=WCA_C, ls=":", lw=1.2, alpha=0.7)
    ax.text(1.48, -0.92, "Lennard-Jones", color=LJ_C, fontsize=15, fontweight="bold")
    ax.text(1.16, 1.85, "Soft disks (WCA)", color=WCA_C, fontsize=15, fontweight="bold")
    ax.text(1.48, 0.25, "Hard disks", color=HD_C, fontsize=15, fontweight="bold")
    ax.text(1.14, -1.20, r"$r_c^{\mathrm{WCA}}=2^{1/6}\sigma$", color=WCA_C, fontsize=12)
    ax.set(xlim=(0.85, 2.6), ylim=(-1.35, 3.05), xlabel=r"$r/\sigma$", ylabel=r"$u(r)/\varepsilon$")
    fig.tight_layout()
    save(fig, "p_potentials")

    # 2 & 3. p_gdr_LJ, p_gdr_WCA
    for pot, nm in (("LJ", "p_gdr_LJ"), ("WCA", "p_gdr_WCA")):
        fig, ax = plt.subplots(figsize=(6.4, 4.4))
        ax.axvspan(0, 1.0, color="#f1f5f9", alpha=0.9, zorder=0)
        ax.axvline(1.0, color="#94a3b8", ls=":", lw=1.1)
        ax.text(0.49, 2.38, "Core\nexclusion\n" + r"($r<\sigma,\ g=0$)", ha="center", va="center", fontsize=11.5, color="#475569")
        peaks = {}
        for t, c in TEMP_C.items():
            (x, g), rec = _get_gdr_for_temp(runs, pot, t)
            ax.plot(x, g, color=c, label=rf"$T^*={t}$", lw=2.5)
            peaks[t] = (x[np.argmax(g)], g.max(), rec)
            print(pot, "T*", t, "peak", round(g.max(), 3))
        r1, g1, rec1 = peaks[1]
        n1_txt = f"\n$n_1\\approx {rec1['g_metrics']['n1']:.1f}$" if rec1 and "n1" in rec1["g_metrics"] else ""
        ax.annotate(f"1st shell\n$r_1\\approx {r1:.2f}\\sigma${n1_txt}",
                    xy=(r1, g1), xytext=(1.68, 2.38),
                    arrowprops=dict(arrowstyle="->", color=INK, lw=1.2), fontsize=12.5, color=INK)
        ax.annotate("2nd shell\n" + r"($r_2\approx 2.2\sigma$)",
                    xy=(2.21, 1.29 if pot == "LJ" else 1.20), xytext=(2.55, 1.78),
                    arrowprops=dict(arrowstyle="->", color=INK, lw=1.2), fontsize=12.5, color=INK)
        gdr_ax(ax)
        ax.set_ylim(0, 3.05)
        ax.legend(loc="upper right")
        fig.tight_layout()
        save(fig, nm)

    # 4. p_gdr_compare (2 stacked panels T*=1 and T*=4 for clean readability next to gdr.mp4)
    hd_e2 = sorted(filter_runs(runs, "E2_conv\\HD_T1.0\\"), key=lambda x: x["meta"]["ncycl"])
    if hd_e2:
        xh, gh = deep_gdr(hd_e2[-1])
        hd_rec = hd_e2[-1]
    else:
        xh, gh = gdr("HD", 1)
        hd_rec = None

    fig, axs = plt.subplots(2, 1, figsize=(5.8, 5.1), sharex=True, sharey=True)
    for ax, t in zip(axs, (1, 4)):
        ax.axvspan(0, 1.0, color="#f1f5f9", alpha=0.9, zorder=0)
        for pot, c, lab in (("LJ", LJ_C, "Lennard-Jones"), ("WCA", WCA_C, "Soft disks")):
            (x, g), _ = _get_gdr_for_temp(runs, pot, t)
            ax.plot(x, g, color=c, label=lab, lw=2.3)
        ax.plot(xh, gh, color=HD_C, label="Hard disks ($T^*$-indep.)", lw=2.2, ls="--")
        gdr_ax(ax, xmax=4.5)
        ax.set_ylim(0, 3.35)
        ax.text(0.97, 0.84, rf"$T^*={t}$", transform=ax.transAxes, ha="right", fontsize=15, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#cbd5e1"))
    axs[0].set_xlabel("")
    axs[0].legend(loc="center right", bbox_to_anchor=(0.98, 0.50), fontsize=12)
    fig.tight_layout(h_pad=0.4)
    save(fig, "p_gdr_compare")

    # 5. p_hd_contact (using highest N_mov HD run in E2_conv, fallback runs/HD/T1)
    m = (xh > 1.0) & (xh < 1.2)
    c1 = np.polyfit(xh[m], gh[m], 1)
    c2 = np.polyfit(xh[m], gh[m], 2)
    g_lin = float(np.polyval(c1, 1.0))
    g_quad = float(np.polyval(c2, 1.0))
    rho_hd = 0.64
    z_lin = 1.0 + 0.5 * np.pi * rho_hd * g_lin
    z_quad = 1.0 + 0.5 * np.pi * rho_hd * g_quad
    z_hen = 4.1705
    g_hen = (z_hen - 1.0) / (0.5 * np.pi * rho_hd)
    ncycl_hd = hd_rec["meta"]["ncycl"] if hd_rec else 1_000_000
    print(f"HD ({ncycl_hd:.0e}): g_lin={g_lin:.3f} (Z={z_lin:.3f}), g_quad={g_quad:.3f} (Z={z_quad:.3f}), Henderson Z={z_hen:.4f}")

    fig, ax = plt.subplots(figsize=(6.0, 4.5))
    ax.axvspan(0.95, 1.0, color="#f1f5f9", alpha=0.95, zorder=0)
    ax.axvline(1.0, color="#94a3b8", ls=":", lw=1.2)
    mask_plot = (xh > 1.0) & (xh <= 1.56)
    ax.plot(np.r_[0.95, 1.0, 1.0, xh[mask_plot]], np.r_[0.0, 0.0, gh[mask_plot][0], gh[mask_plot]],
            color=HD_C, lw=2.8, label=rf"MC data ($N_{{\mathrm{{cycl}}}}={ncycl_hd:.0e}$)")
    xs = np.linspace(1.0, 1.2, 60)
    ax.plot(xs, np.polyval(c1, xs), color="#64748b", ls="--", lw=2.0,
            label=rf"Linear fit: $g(\sigma^+)={g_lin:.2f}$, $Z={z_lin:.2f}$")
    ax.plot(xs, np.polyval(c2, xs), color="#dc2626", ls="-.", lw=2.2,
            label=rf"Quadratic fit: $g(\sigma^+)={g_quad:.2f}$, $Z={z_quad:.2f}$")
    ax.plot([1.0], [g_quad], "o", color="#dc2626", ms=9, zorder=5)
    ax.plot([1.0], [g_lin], "s", color="#64748b", ms=7, zorder=5)
    ax.plot([1.0], [g_hen], "*", color=LJ_C, ms=13, zorder=6,
            label=rf"Henderson (1975): $g={g_hen:.2f}$, $Z={z_hen:.3f}$")
    ax.set(xlim=(0.95, 1.56), ylim=(0.8, 3.75), xlabel=r"$r/\sigma$", ylabel=r"$g(r)$")
    ax.legend(loc="upper right", fontsize=11.5)
    fig.tight_layout()
    save(fig, "p_hd_contact")

    # 6. p_UP (continuous 24-pt E1_fine_T curves + T*=1,2,4 markers + Tc* + HD + ideal gas)
    fig, axs = plt.subplots(1, 2, figsize=(11.2, 4.0))
    for pot, c, lab in (("LJ", LJ_C, "Lennard-Jones (24 $T^*$)"), ("WCA", WCA_C, "Soft disks WCA (24 $T^*$)")):
        e1_runs = sorted(filter_runs(runs, f"E1_fine_T\\{pot}\\"), key=lambda x: x["meta"]["T"])
        ts = np.array([x["meta"]["T"] for x in e1_runs])
        us = np.array([x["U_mean"] for x in e1_runs])
        ps = np.array([x["P_mean"] for x in e1_runs])
        axs[0].plot(ts, us, "-", color=c, lw=2.6, label=lab)
        axs[1].plot(ts, ps, "-", color=c, lw=2.6, label=lab)
        hi = np.isin(np.round(ts, 2), [1.0, 2.0, 4.0])
        axs[0].plot(ts[hi], us[hi], "o", color=c, ms=9.5, mec="white", mew=1.5, zorder=5)
        axs[1].plot(ts[hi], ps[hi], "o", color=c, ms=9.5, mec="white", mew=1.5, zorder=5)
    tt = np.linspace(0, 4.6, 50)
    z_hd_use = z_quad if hd_rec else 4.17
    axs[1].plot(tt, 0.64 * z_hd_use * tt, color=HD_C, lw=2.2, ls="-.", label=rf"Hard disks ($P^*={0.64*z_hd_use:.2f}\,T^*$)")
    axs[1].plot(tt, 0.64 * tt, color="#475569", ls=":", lw=2.0, label=r"Ideal gas ($\rho^* T^*$)")
    for ax in axs:
        ax.axvline(0.46, color="#dc2626", ls="--", lw=1.6, alpha=0.85)
        ax.set_xlabel(r"$T^*$")
    axs[0].text(0.62, 0.04, r"$T_c^*\approx 0.46$" + "\n($r_c=2.5\\sigma$, Smit & Frenkel)", color="#dc2626", fontsize=11.0, transform=axs[0].get_xaxis_transform())
    axs[1].text(0.56, 0.42, r"$T_c^*$", color="#dc2626", fontsize=12.5, fontweight="bold", transform=axs[1].get_xaxis_transform())
    axs[0].set(xlim=(0.2, 4.65), ylim=(-2.55, 1.45), ylabel=r"$\langle U^*\rangle/N$")
    axs[1].set(xlim=(0.0, 4.65), ylim=(-0.6, 12.6), ylabel=r"$\langle P^*\rangle$")
    axs[0].legend(loc="center right", bbox_to_anchor=(0.98, 0.58), fontsize=12)
    axs[1].legend(loc="upper left", fontsize=11.5)
    fig.tight_layout()
    save(fig, "p_UP")

    # 7. p_conv_steps (B1): U*/N, P*, Z_quad vs N_mov + block error scaling
    fig, axs = plt.subplots(2, 2, figsize=(10.2, 6.2))
    ax_u, ax_p, ax_z, ax_e = axs[0, 0], axs[0, 1], axs[1, 0], axs[1, 1]
    conv_series = [
        ("LJ_T1.0", LJ_C, "o-", "LJ $T^*=1$"),
        ("LJ_T4.0", "#dc2626", "^-", "LJ $T^*=4$"),
        ("WCA_T1.0", WCA_C, "s-", "WCA $T^*=1$"),
    ]
    # Panel 1: relative drift Delta U*/N (shifted by final run so all sit around 0)
    for sub, c, mk, lab in conv_series:
        rs = sorted(filter_runs(runs, f"E2_conv\\{sub}\\"), key=lambda x: x["meta"]["ncycl"])
        if not rs:
            continue
        nc = np.array([x["meta"]["ncycl"] for x in rs], float)
        u = np.array([x["U_mean"] for x in rs])
        ue = np.array([x["U_err"] for x in rs])
        p = np.array([x["P_mean"] for x in rs])
        pe = np.array([x["P_err"] for x in rs])
        ax_u.errorbar(nc, u - u[-1], yerr=ue, fmt=mk, color=c, capsize=3, ms=6, label=lab)
        ax_p.errorbar(nc, p - p[-1], yerr=pe, fmt=mk, color=c, capsize=3, ms=6, label=lab)
        ax_e.loglog(nc, np.maximum(pe, 1e-5), mk, color=c, ms=6, label=rf"$\sigma_P$ ({lab})")
    ax_u.axhline(0, color="#64748b", ls="--", lw=1.0)
    ax_u.axvline(1e6, color="#0f172a", ls=":", lw=1.3)
    ax_u.set_xscale("log")
    ax_u.set(ylabel=r"$\Delta(\langle U^*\rangle/N)$", xlabel=r"$N_{\mathrm{cycl}}$")
    ax_u.legend(fontsize=11, loc="lower right")
    ax_u.text(1.15e6, 0.85, "Baseline\n$10^6$", transform=ax_u.get_xaxis_transform(), fontsize=11)

    ax_p.axhline(0, color="#64748b", ls="--", lw=1.0)
    ax_p.axvline(1e6, color="#0f172a", ls=":", lw=1.3)
    ax_p.set_xscale("log")
    ax_p.set(ylabel=r"$\Delta \langle P^*\rangle$", xlabel=r"$N_{\mathrm{cycl}}$")

    # Panel 3: HD Z_quad & Z_lin
    if hd_e2:
        nc_hd = np.array([x["meta"]["ncycl"] for x in hd_e2], float)
        zq_arr = np.array([x["meta"].get("Z_quad") or np.nan for x in hd_e2], float)
        zl_arr = np.array([x["g_metrics"].get("Z_lin") or np.nan for x in hd_e2], float)
        ax_z.plot(nc_hd, zq_arr, "o-", color=HD_C, ms=7, label=r"HD $Z_{\mathrm{quad}}$")
        ax_z.plot(nc_hd, zl_arr, "s--", color="#64748b", ms=6, label=r"HD $Z_{\mathrm{lin}}$")
        ax_z.axhline(4.1705, color=LJ_C, ls=":", lw=1.8, label="Henderson (4.1705)")
        ax_z.axvline(1e6, color="#0f172a", ls=":", lw=1.3)
        ax_z.set_xscale("log")
        ax_z.set(xlabel=r"$N_{\mathrm{cycl}}$", ylabel=r"$Z = P^*/(\rho^* T^*)$", ylim=(3.98, 4.22))
        ax_z.legend(fontsize=11, loc="lower right")

    # Panel 4: error scaling N_cycl^-1/2
    nref = np.logspace(5, 8, 30)
    ax_e.loglog(nref, 0.015 * (nref / 1e6) ** -0.5, "k--", lw=1.5, label=r"$\propto N_{\mathrm{cycl}}^{-1/2}$")
    ax_e.set(xlabel=r"$N_{\mathrm{cycl}}$", ylabel=r"Block error $\sigma_P$", ylim=(1.8e-3, 3.2e-1))
    ax_e.legend(fontsize=9.8, loc="upper right")
    fig.tight_layout()
    save(fig, "p_conv_steps")

    # 8. p_finite_size (B2): E3_size (dynamic for whatever N are present)
    e3_lj1 = sorted(filter_runs(runs, "E3_size\\LJ_T1.0\\"), key=lambda x: x["meta"]["N"])
    if e3_lj1:
        fig, axs = plt.subplots(1, 3, figsize=(12.2, 4.0))
        ns = np.array([x["meta"]["N"] for x in e3_lj1])
        us = np.array([x["U_mean"] for x in e3_lj1])
        ues = np.array([x["U_err"] for x in e3_lj1])
        ps = np.array([x["P_mean"] for x in e3_lj1])
        pes = np.array([x["P_err"] for x in e3_lj1])
        axs[0].errorbar(ns, us, yerr=ues, fmt="o-", color=LJ_C, capsize=4, ms=7)
        axs[1].errorbar(ns, ps, yerr=pes, fmt="o-", color=LJ_C, capsize=4, ms=7)
        # Overlay LJ T*=2 if >= 2 sizes
        e3_lj2 = sorted(filter_runs(runs, "E3_size\\LJ_T2.0\\"), key=lambda x: x["meta"]["N"])
        for ax, ylab in ((axs[0], r"$\langle U^*\rangle/N$"), (axs[1], r"$\langle P^*\rangle$")):
            ax.axvline(256, color="#dc2626", ls=":", lw=1.5, label="Prod. $N=256$")
            ax.set_xscale("log")
            ax.minorticks_off()
            ax.set_xticks(ns)
            ax.set_xticklabels([str(int(n)) for n in ns], rotation=20)
            ax.set(xlabel=r"$N$ (atoms)", ylabel=ylab)
        axs[0].set_ylim(us.min() - 0.02, us.max() + 0.02)
        axs[1].set_ylim(ps.min() - 0.06, ps.max() + 0.06)
        axs[0].legend(fontsize=11.5, loc="lower right")
        if len(e3_lj2) >= 2:
            axs[0].text(0.05, 0.88, r"LJ, $T^*=1.0, \rho^*=0.64$", transform=axs[0].transAxes, fontsize=11.5, color=LJ_C, fontweight="bold")
        cmap = plt.cm.viridis(np.linspace(0.15, 0.85, len(e3_lj1)))
        for rec, col in zip(e3_lj1, cmap):
            rx, gx = deep_gdr(rec)
            axs[2].plot(rx, gx, color=col, lw=2.0, label=f"$N={rec['meta']['N']}$")
        gdr_ax(axs[2], xmax=4.5)
        axs[2].set_ylim(0, 3.0)
        axs[2].legend(fontsize=11, loc="upper right")
        fig.tight_layout()
        save(fig, "p_finite_size")

    # 9. p_phase_diagram (B3): 2D LJ schematic phase diagram (Smit & Frenkel 1991)
    fig, ax = plt.subplots(figsize=(6.4, 4.7))
    tc, rhoc, tt_tr = 0.46, 0.355, 0.415
    # Guggenheim-like 2D Ising binodal (beta = 1/8)
    t_bin = np.linspace(tt_tr, tc, 150)
    tau = np.maximum(0.0, 1.0 - t_bin / tc)
    rho_liq = rhoc + 0.68 * tau ** 0.125 + 0.15 * tau
    rho_vap = np.maximum(0.005, rhoc - 0.62 * tau ** 0.125 + 0.05 * tau)
    rho_dome = np.concatenate([rho_vap, rho_liq[::-1]])
    t_dome = np.concatenate([t_bin, t_bin[::-1]])
    ax.fill(rho_dome, t_dome, color="#bfdbfe", alpha=0.55, label="L–V coexistence")
    ax.plot(rho_dome, t_dome, color=LJ_C, lw=2.4)
    ax.axhline(tt_tr, color="#475569", ls="-", lw=1.4)
    ax.text(0.02, 0.23, rf"Triple line $T_t^*={tt_tr}$", fontsize=10.5, color="#475569")
    # Solid / melting region schematic (rho >= 0.85)
    t_sol = np.linspace(0.2, 2.2, 50)
    rho_sol = 0.83 + 0.065 * t_sol
    ax.fill_betweenx(t_sol, rho_sol, 1.08, color="#fde68a", alpha=0.5, label="2D Solid / Hexatic")
    ax.plot(rho_sol, t_sol, color="#d97706", lw=2.2)
    # Critical point & trajectory
    ax.plot([rhoc], [tc], "*", color="#dc2626", ms=15, zorder=7, label=rf"Critical pt ($T_c^*\approx{tc},\,\rho_c^*={rhoc}$)")
    # E1 trajectory
    ax.plot([0.64, 0.64], [0.35, 4.50], color="#0f172a", ls="--", lw=1.8, label=r"E1 scan ($\rho^*=0.64$)")
    for t_pt, lbl in ((1.0, "$T^*=1$"), (2.0, "$T^*=2$"), (4.0, "$T^*=4$")):
        ax.plot([0.64], [t_pt], "o", color=TEMP_C[int(t_pt)], ms=9.5, mec="white", mew=1.5, zorder=6)
        ax.text(0.67, t_pt - 0.06, lbl, color=TEMP_C[int(t_pt)], fontsize=12.5, fontweight="bold")
    ax.annotate("L + V coexistence\n" + r"($r_c=2.5\sigma$)", xy=(0.35, 0.438), xytext=(0.14, 0.92),
                arrowprops=dict(arrowstyle="->", color=LJ_C, lw=1.3), fontsize=11.5, fontweight="bold", color=LJ_C)
    ax.text(0.32, 2.55, "Supercritical\nhomogeneous fluid", ha="center", fontsize=13.5, fontweight="bold", color=INK)
    ax.text(0.95, 1.35, "Solid", ha="center", fontsize=12.5, fontweight="bold", color="#92400e", rotation=82)
    ax.set(xlim=(0.0, 1.06), ylim=(0.20, 4.65), xlabel=r"$\rho^*$", ylabel=r"$T^*$")
    ax.legend(loc="upper left", fontsize=10.2)
    fig.tight_layout()
    save(fig, "p_phase_diagram")

    # 10. p_phases_3regimes (B4): 2x3 Gas (rho=0.10, T=1), Dense fluid (rho=0.64, T=1), 2D Solid (T=0.45)
    x1_sol = ROOT / "runs_extra" / "X1_isotherms" / "T0.45" / "rho0.90"
    if (x1_sol / "DONE.flag").exists():
        sol_dir, sol_lab = x1_sol, r"2D Solid ($\rho^*=0.90, T^*=0.45$)"
    else:
        sol_dir, sol_lab = DEEP / "E4_phases" / "LJ_T0.45" / "rho0.92", r"2D Solid ($\rho^*=0.92, T^*=0.45$)"
    regimes = [
        ("Gas", DEEP / "E4_phases" / "LJ_T1.00" / "rho0.10", r"Gas ($\rho^*=0.10, T^*=1$)", "#475569"),
        ("Dense fluid", DEEP / "E4_phases" / "LJ_T1.00" / "rho0.64", r"Dense fluid ($\rho^*=0.64, T^*=1$)", LJ_C),
        ("2D Solid", sol_dir, sol_lab, "#b45309"),
    ]
    fig, axs = plt.subplots(2, 3, figsize=(11.4, 6.6))
    for j, (name, rdir, label, col) in enumerate(regimes):
        pts, box = load_conf_reduced(rdir)
        psi6g = compute_psi6_global(pts, box)
        ax_top, ax_bot = axs[0, j], axs[1, j]
        # Snapshot: limit aspect & size by box
        msize = 18 if box < 22 else (12 if box < 35 else 6)
        ax_top.scatter(pts[:, 0], pts[:, 1], s=msize, color=col, alpha=0.85, edgecolors="none")
        ax_top.set(xlim=(0, box), ylim=(0, box), aspect="equal", xticks=[], yticks=[])
        for sp in ax_top.spines.values():
            sp.set_visible(True); sp.set_color("#94a3b8")
        ax_top.set_title(label, fontsize=13, fontweight="bold", pad=6)
        ax_top.text(0.5, 0.06, rf"$|\Psi_6^{{\mathrm{{global}}}}|={psi6g:.2f}$",
                    transform=ax_top.transAxes, ha="center", fontsize=12.5, fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#cbd5e1", alpha=0.92))
        rx, gx = np.loadtxt(rdir / "gdr-mc.dat", unpack=True)
        ax_bot.plot(rx, gx, color=col, lw=2.3)
        gdr_ax(ax_bot, xmax=4.5)
        ax_bot.set_ylim(0, max(3.2, gx.max() * 1.12))
        if j > 0:
            ax_bot.set_ylabel("")
        if j == 2:
            m2 = (rx > 1.70) & (rx < 2.20)
            rx_m, gx_m = rx[m2], gx[m2]
            idx_p = np.argmax(gx_m)
            ax_bot.annotate("Split 2nd peak\n" + r"($\sqrt{3}a,\,2a$)", xy=(rx_m[idx_p], gx_m[idx_p]), xytext=(2.45, 4.4),
                            arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.3),
                            fontsize=11.5, color="#dc2626", fontweight="bold")
    fig.tight_layout()
    save(fig, "p_phases_3regimes")

    # 11. p_fine_T_Cv (B5): 3 panels: Cv_ex(T*), g_max(T*), snapshots T*=0.40 vs T*=1.00
    e1_lj = sorted(filter_runs(runs, "E1_fine_T\\LJ\\"), key=lambda x: x["meta"]["T"])
    e1_wca = sorted(filter_runs(runs, "E1_fine_T\\WCA\\"), key=lambda x: x["meta"]["T"])
    fig = plt.figure(figsize=(12.2, 4.1))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.15, 1.15, 0.95], hspace=0.28, wspace=0.30)
    ax_cv = fig.add_subplot(gs[:, 0])
    ax_gm = fig.add_subplot(gs[:, 1])
    ax_s1 = fig.add_subplot(gs[0, 2])
    ax_s2 = fig.add_subplot(gs[1, 2])

    for arr_r, c, lab in ((e1_lj, LJ_C, "Lennard-Jones"), (e1_wca, WCA_C, "Soft disks (WCA)")):
        ts = [x["meta"]["T"] for x in arr_r]
        cvs = [x["Cv_ex"] for x in arr_r]
        gms = [x["g_metrics"].get("g_peak1", np.nan) for x in arr_r]
        ax_cv.plot(ts, cvs, "o-", color=c, ms=4.5, lw=2.3, label=lab)
        ax_gm.plot(ts, gms, "o-", color=c, ms=4.5, lw=2.3, label=lab)
    for ax in (ax_cv, ax_gm):
        ax.axvline(0.46, color="#dc2626", ls="--", lw=1.5)
        ax.set_xlabel(r"$T^*$")
        ax.set_xlim(0.25, 4.6)
    ax_cv.set_ylabel(r"$C_v^{\mathrm{ex}}/(N k_B)$")
    ax_cv.text(0.58, 3.6, r"$T_c^*\approx 0.46$" + "\n($r_c=2.5\\sigma$)", color="#dc2626", fontsize=11.5)
    ax_cv.legend(loc="upper right", fontsize=11.5)
    ax_gm.set_ylabel(r"$g_{\max}$ (1st peak)")

    for ax, tstr, tit, col in ((ax_s1, "T0.40", r"LJ $T^*=0.40$ (solid clusters, $<T_t^*$)", "#dc2626"),
                                (ax_s2, "T1.00", r"LJ $T^*=1.00$ (homogeneous)", LJ_C)):
        pts, box = load_conf_reduced(DEEP / "E1_fine_T" / "LJ" / tstr)
        ax.scatter(pts[:, 0], pts[:, 1], s=10, color=col, alpha=0.85, edgecolors="none")
        ax.set(xlim=(0, box), ylim=(0, box), aspect="equal", xticks=[], yticks=[])
        for sp in ax.spines.values():
            sp.set_visible(True); sp.set_color("#94a3b8")
        ax.set_title(tit, fontsize=12, fontweight="bold", pad=4)
    save(fig, "p_fine_T_Cv")

    # 12. p_literature_hd_wca (B6): HD Z(eta) vs SPT/Henderson + WCA P(T*) vs Barker-Henderson
    fig, axs = plt.subplots(1, 2, figsize=(11.4, 4.2))
    x2_rows = []
    ms_path = ROOT / "runs_extra" / "master_summary.csv"
    if ms_path.exists():
        with ms_path.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("exp") == "X2" and r.get("acceptance") and float(r["acceptance"]) > 0.05 and r.get("Z_quad"):
                    x2_rows.append(r)
    if len(x2_rows) >= 10:
        x2_rows.sort(key=lambda r: float(r["rho"]))
        etas_sim = np.array([np.pi / 4.0 * float(r["rho"]) for r in x2_rows])
        zq_sim = np.array([float(r["Z_quad"]) for r in x2_rows])
    else:
        hd_e4 = sorted(filter_runs(runs, "E4_phases\\HD_T1.00\\"), key=lambda x: x["meta"]["rho"])
        # Filter valid equilibrated fluid runs (avoid overlapping square-box artifacts at rho >= 0.85)
        hd_valid = [x for x in hd_e4 if (x["meta"].get("acceptance") or 0) > 0.05 and x["g_metrics"].get("max_g_below_1", 0.0) == 0.0]
        etas_sim = np.array([x["analytical"]["eta"] for x in hd_valid])
        zq_sim = np.array([x["meta"].get("Z_quad") or x["g_metrics"].get("Z_exp") for x in hd_valid], float)
    et_grid = np.linspace(0.02, 0.705, 200)
    e_sol = np.linspace(0.716, 0.75, 80)
    eta_cp = np.pi / (2.0 * np.sqrt(3.0))
    alpha = eta_cp / e_sol - 1.0
    z_sol = 2.0 / alpha + 1.9 + alpha - 5.2 * alpha ** 2 + 114.48 * alpha ** 4
    k_rho = np.array([0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.83, 0.84, 0.85, 0.86, 0.87])
    k_eta = np.pi / 4.0 * k_rho
    k_z = np.array([2.1514393, 2.4276680, 2.7601235, 3.1647878, 3.663691, 4.287926, 5.082362,
                    6.113391, 7.476491, 8.494891, 8.866011, 9.245785, 9.621609, 9.96782])
    axs[0].axvspan(0.700, 0.716, color="#fde68a", alpha=0.8, label=r"Fluid–hexatic (Bernard & Krauth 2011)")
    axs[0].plot(et_grid, 1.0 / (1.0 - et_grid) ** 2, color="#64748b", ls="--", lw=2.0, label="SPT (Helfand 1961)")
    axs[0].plot(et_grid, (1.0 + et_grid ** 2 / 8.0) / (1.0 - et_grid) ** 2, color=LJ_C, lw=2.4, label="Henderson (1975)")
    axs[0].plot(e_sol, z_sol, color="#7c3aed", ls="-.", lw=2.2, label="Solid (Liu 2021)")
    axs[0].plot(k_eta, k_z, "+", color="#0f172a", ms=7.5, mew=1.8, zorder=6, label="Kolafa & Rottner (2006)")
    axs[0].plot(etas_sim, zq_sim, "o", color=HD_C, ms=8.5, mec="white", mew=1.2, zorder=5, label=r"MC Hard disks ($Z_{\mathrm{quad}}$)")
    axs[0].axvline(np.pi * 0.64 / 4.0, color=HD_C, ls=":", lw=1.3, alpha=0.6)
    axs[0].text(np.pi * 0.64 / 4.0 - 0.02, 7.6, r"Prod. $\eta=0.503$", ha="right", fontsize=11, color=HD_C)
    y_top = max(16.5, float(np.max(zq_sim)) * 1.08) if len(zq_sim) else 16.5
    axs[0].set(xlim=(0.0, 0.76), ylim=(0.8, y_top), xlabel=r"Packing fraction $\eta=\pi\rho^*/4$", ylabel=r"$Z = P^*/(\rho^* T^*)$")
    axs[0].legend(loc="upper left", fontsize=9.8)

    ts_w = np.array([x["meta"]["T"] for x in e1_wca])
    ps_w = np.array([x["P_mean"] for x in e1_wca])
    pbh_w = np.array([x["analytical"]["P_BH"] for x in e1_wca])
    axs[1].plot(ts_w, pbh_w, "-", color=LJ_C, lw=2.5, label="Barker–Henderson theory")
    axs[1].plot(ts_w, ps_w, "o", color=WCA_C, ms=6.5, mec="white", mew=0.9, label="MC Soft disks (WCA)")
    rel_diff = 100.0 * np.mean(np.abs(ps_w - pbh_w) / pbh_w)
    axs[1].text(0.55, 0.14, f"Mean |sim - BH| = {rel_diff:.1f}%", transform=axs[1].transAxes, fontsize=12.5,
                bbox=dict(boxstyle="round,pad=0.25", fc="#fff7ed", ec=WCA_C))
    axs[1].set(xlim=(0.2, 4.65), ylim=(0.5, 10.6), xlabel=r"$T^*$", ylabel=r"$\langle P_{\mathrm{WCA}}^*\rangle$")
    axs[1].legend(loc="upper left", fontsize=11.5)
    fig.tight_layout()
    save(fig, "p_literature_hd_wca")


def equations():
    plt.rcParams.update({"mathtext.fontset": "cm", "text.color": "white"})
    eqs = {
        "eq_metro": (r"$p_{\mathrm{acc}}=\min\!\left(1,\,e^{-\beta\,\Delta U}\right)$", 34, (7, 1.1)),
        "eq_gdr": (r"$g(r)=\dfrac{\langle n(r,\,r+dr)\rangle}{\rho\,2\pi r\,dr}$", 34, (5, 1.5)),
        "eq_P": (r"$P=\rho k T-\dfrac{1}{2A}\left\langle\sum_{i<j} r_{ij}\,u'(r_{ij})\right\rangle$", 30, (6.6, 1.6)),
        "eq_Phd": (r"$P=\rho kT\left[1+\dfrac{\pi}{2}\,\rho\sigma^2\,g(\sigma^+)\right]$", 32, (6, 1.5)),
        "eq_LJ": (r"$u_{\mathrm{LJ}}=4\varepsilon\left[\left(\dfrac{\sigma}{r}\right)^{12}-\left(\dfrac{\sigma}{r}\right)^{6}\right]$", 32, (6, 1.5)),
    }
    cases = {
        "eq_soft": (r"$u_{\mathrm{sd}}=$", [r"$u_{\mathrm{LJ}}+\varepsilon$", r"$0$"], [r"$r\leq 2^{1/6}\sigma$", r"$r>2^{1/6}\sigma$"]),
        "eq_hd": (r"$u_{\mathrm{hd}}=$", [r"$\infty$", r"$0$"], [r"$r\leq\sigma$", r"$r>\sigma$"]),
    }
    for nm, (lhs, vals, conds) in cases.items():
        fig = plt.figure(figsize=(6, 1.6))
        fs = 32
        fig.text(0.0, 0.5, lhs, fontsize=fs, va="center")
        from matplotlib.patches import PathPatch
        from matplotlib.path import Path as P
        x0, x1, y0, y1, ym, w = 0.215, 0.255, 0.04, 0.96, 0.5, 0.012
        verts = [(x1, y1), (x0 + w, y1), (x0 + w, (y1 + ym) / 2 + 0.05), (x0 + w, (y1 + ym) / 2), (x0 + w, ym + 0.05), (x0 + w, ym + 0.02), (x0, ym),
                 (x0 + w, ym - 0.02), (x0 + w, ym - 0.05), (x0 + w, (y0 + ym) / 2), (x0 + w, (y0 + ym) / 2 - 0.05), (x0 + w, y0), (x1, y0)]
        codes = [P.MOVETO, P.CURVE3, P.CURVE3, P.CURVE3, P.CURVE3, P.CURVE3, P.CURVE3, P.CURVE3, P.CURVE3, P.CURVE3, P.CURVE3, P.CURVE3, P.CURVE3]
        fig.add_artist(PathPatch(P(verts, codes), fill=False, ec="white", lw=3, transform=fig.transFigure))
        for y, v, c in zip((0.72, 0.28), vals, conds):
            fig.text(0.31, y, v, fontsize=fs, va="center")
            fig.text(0.66 if "sd" in lhs else 0.60, y, c, fontsize=fs, va="center")
        fig.savefig(A / f"{nm}.png", dpi=400, transparent=True, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)
    for nm, (s, fs, size) in eqs.items():
        fig = plt.figure(figsize=size)
        fig.text(0.5, 0.5, s, fontsize=fs, ha="center", va="center", color="white")
        fig.savefig(A / f"{nm}.png", dpi=400, transparent=True, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)
        print(nm, Image.open(A / f"{nm}.png").size)


# ---------------------------------------------------------------- video
def ffmpeg_pipe(out, W, H, fps, crf=24):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                             "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)],
                            stdin=subprocess.PIPE)


def sim_video(name):
    from matplotlib.collections import EllipseCollection
    r = traj(name)
    cols = colors_of(r[0])
    fig = plt.figure(figsize=(10.8, 10.8), dpi=100, facecolor="#05060f")
    ax = fig.add_axes([0.05, 0.085, 0.9, 0.9], facecolor="#05060f")
    ax.set(xlim=(0, L), ylim=(0, L), aspect="equal", xticks=[], yticks=[])
    for s in ax.spines.values():
        s.set_color("#5a6288"); s.set_linewidth(1.0)
    col = EllipseCollection(np.ones(4 * N), np.ones(4 * N), np.zeros(4 * N), units="xy", offsets=np.full((4 * N, 2), -100.0),
                            offset_transform=ax.transData, facecolors=np.tile(cols, (4, 1)), edgecolors="#05060f", linewidths=0.8)
    ax.add_collection(col)
    txt = fig.text(0.5, 0.035, "", color="#c8cde6", ha="center", va="center", fontsize=20)
    p = ffmpeg_pipe(A / f"v_{name}.mp4", 1080, 1080, 30)
    for k in [0] * 30 + list(range(600)):
        q = r[k]
        out = np.full((4, N, 2), -100.0)
        out[0] = q
        sx = np.where(q[:, 0] < 0.5, 1, np.where(q[:, 0] > L - 0.5, -1, 0))
        sy = np.where(q[:, 1] < 0.5, 1, np.where(q[:, 1] > L - 0.5, -1, 0))
        m = sx != 0; out[1][m] = q[m] + np.column_stack([sx[m] * L, 0 * sx[m]])
        m = sy != 0; out[2][m] = q[m] + np.column_stack([0 * sy[m], sy[m] * L])
        m = (sx != 0) & (sy != 0); out[3][m] = q[m] + np.column_stack([sx[m] * L, sy[m] * L])
        col.set_offsets(out.reshape(-1, 2))
        txt.set_text(f"sweep {k}")
        fig.canvas.draw()
        p.stdin.write(np.asarray(fig.canvas.buffer_rgba())[..., :3].tobytes())
    p.stdin.close(); p.wait()
    plt.close(fig)
    print(name, (A / f"v_{name}.mp4").stat().st_size // 1024, "KB")


def cover_video():
    W, H, size = 1920, 1080, 66
    r = traj("lj")
    cols = colors_of(r[0])
    sub = 4
    nsw = 15 * 30 // sub + 2
    img_dark = None
    y = np.linspace(-1, 1, H)[:, None, None]
    x = np.linspace(-1, 1, W)[None, :, None]
    dark = (0.16 + 0.84 * (1 - np.exp(-(y / 0.42) ** 2)) ** 1.2) * (0.75 + 0.25 * np.clip(np.abs(x), 0, 1))
    navy = np.array([0.02, 0.04, 0.13]) * (0.6 + 0.4 * (y + 1) / 2)
    p = ffmpeg_pipe(A / "v_cover.mp4", W, H, 30)
    f = 0
    for s in range(nsw):
        a, b = r[300 + s], r[301 + s]
        d = b - a
        jump = (np.abs(d) > L / 2).any(1)
        for i in range(sub):
            if f >= 450:
                break
            t = i / sub
            q = np.where(jump[:, None], a if t < 0.5 else b, a + t * d)
            img = bloom(scene(q, cols, size, W, H, x_off=-30, y_off=-60, ss=1), 4, 0.6, 18, 0.9)
            out = np.clip(img * dark * 0.95 + navy, 0, 1)
            p.stdin.write((out * 255).astype(np.uint8).tobytes())
            f += 1
    p.stdin.close(); p.wait()
    print("v_cover", (A / "v_cover.mp4").stat().st_size // 1024, "KB")


def copy_media():
    out = ROOT / "anim" / "out"
    shutil.copy(out / "metropolis.mp4", A / "metropolis.mp4")
    for n, vf in (("gdr", "scale=1280:-2"), ("melting", "scale=1280:-2")):
        for crf in (26, 30, 34):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out / f"{n}.mp4"), "-vf", vf, "-c:v", "libx264", "-crf", str(crf),
                            "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(A / f"{n}.mp4")], check=True)
            if (A / f"{n}.mp4").stat().st_size < 9_000_000:
                break
        print(n, (A / f"{n}.mp4").stat().st_size // 1024, "KB crf", crf)


def posters():
    def frame(video, t, name):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(A / video), "-frames:v", "1", "-q:v", "3", str(A / name)], check=True)
    frame("metropolis.mp4", 3, "poster_metropolis.jpg")
    frame("melting.mp4", 14, "poster_melting.jpg")
    frame("gdr.mp4", 14, "poster_gdr.jpg")
    for n in ("lj", "soft", "hard"):
        frame(f"v_{n}.mp4", 12, f"poster_{n}.jpg")


if __name__ == "__main__":
    what = sys.argv[1:] or ["bg", "plots", "eq", "video", "copy"]
    if "bg" in what: backgrounds()
    if "plots" in what: plots()
    if "eq" in what: equations()
    if "video" in what:
        for n in ("lj", "soft", "hard"): sim_video(n)
        cover_video()
    if "copy" in what: copy_media()
    if "poster" in what or "copy" in what: posters()
