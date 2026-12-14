"""Genera todos los recursos de la presentacion en assets/.
Uso: python assets.py [bg plots eq video copy]   (sin argumentos: todo)"""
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
L, N = 20.0, 256
LJ_C, WCA_C, HD_C = "#338ced", "#e76624", "#00a888"
TEMP_C = {1: "#338ced", 2: "#9887ef", 4: "#eb6263"}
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


# ---------------------------------------------------------------- graficas
def style():
    names = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({
        "font.family": "Segoe UI" if "Segoe UI" in names else "DejaVu Sans", "font.size": 18,
        "text.color": "white", "axes.labelcolor": "white", "xtick.color": "white", "ytick.color": "white",
        "axes.edgecolor": "white", "axes.linewidth": 1.0, "axes.facecolor": "none", "figure.facecolor": "none",
        "savefig.facecolor": "none", "xtick.major.width": 1.0, "ytick.major.width": 1.0, "mathtext.fontset": "dejavusans",
        "axes.grid": True, "grid.color": "white", "grid.alpha": 0.10, "grid.linewidth": 0.7, "lines.linewidth": 3,
        "legend.frameon": False, "legend.fontsize": 18, "axes.spines.top": False, "axes.spines.right": False,
    })


def save(fig, name):
    fig.savefig(A / f"{name}.png", dpi=300, transparent=True)
    plt.close(fig)


def gdr_ax(ax, xmax=5):
    ax.axhline(1, color="white", ls=(0, (4, 4)), lw=1.2, alpha=0.5)
    ax.set_xlim(0, xmax)
    ax.set_xlabel(r"$r/\sigma$")
    ax.set_ylabel(r"$g(r)$")


def plots():
    style()
    r = np.linspace(0.85, 2.6, 800)
    lj = 4 * (r ** -12 - r ** -6)
    soft = np.where(r <= 2 ** (1 / 6), lj + 1, 0.0)
    fig, ax = plt.subplots(figsize=(5.0, 3.8))
    ax.plot(r, np.where(lj < 3.2, lj, np.nan), color=LJ_C)
    ax.plot(r, np.where(soft < 3.2, soft, np.nan), color=WCA_C)
    ax.plot([1, 1, 2.6], [3, 0, 0], color=HD_C)
    ax.axhline(0, color="white", lw=0.8, alpha=0.4)
    ax.set(xlim=(0.85, 2.6), ylim=(-1.3, 3), xlabel=r"$r/\sigma$", ylabel=r"$u(r)/\varepsilon$")
    ax.text(1.5, -0.95, "Lennard-Jones", color=LJ_C, fontsize=18, fontweight="bold")
    ax.text(1.12, 1.7, "Soft disks", color=WCA_C, fontsize=18, fontweight="bold")
    ax.text(1.5, 0.28, "Hard disks", color=HD_C, fontsize=18, fontweight="bold")
    fig.tight_layout()
    save(fig, "p_potentials")

    for pot, nm in (("LJ", "p_gdr_LJ"), ("WCA", "p_gdr_WCA")):
        fig, ax = plt.subplots(figsize=(6.4, 4.4))
        for t, c in TEMP_C.items():
            x, g = gdr(pot, t)
            ax.plot(x, g, color=c, label=rf"$T^*={t}$", lw=2.6)
            print(pot, "T*", t, "peak", round(g.max(), 3))
        gdr_ax(ax)
        ax.set_ylim(0, 3)
        ax.legend(loc="upper right")
        fig.tight_layout()
        save(fig, nm)

    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    xh, gh = gdr("HD", 1)
    for ax, t in zip(axs, (1, 4)):
        for pot, c, lab in (("LJ", LJ_C, "Lennard-Jones"), ("WCA", WCA_C, "Soft disks")):
            x, g = gdr(pot, t)
            ax.plot(x, g, color=c, label=lab, lw=2.6)
        ax.plot(xh, gh, color=HD_C, label="Hard disks ($T^*=1$)" if t == 4 else "Hard disks", lw=2.6)
        gdr_ax(ax)
        ax.set_ylim(0, 3.3)
        ax.text(0.97, 0.05, rf"$T^*={t}$", transform=ax.transAxes, ha="right")
    axs[1].legend(loc="upper right", fontsize=16)
    axs[1].set_ylabel("")
    fig.tight_layout()
    save(fig, "p_gdr_compare")
    xl, gl = gdr("LJ", 4)
    xw, gw = gdr("WCA", 4)
    print("T*=4 max |g_LJ - g_soft| =", round(np.abs(gl - gw).max(), 3), " T*=1:", round(np.abs(gdr("LJ", 1)[1] - gdr("WCA", 1)[1]).max(), 3))

    m = (xh > 1) & (xh < 1.2)
    c = np.polyfit(xh[m], gh[m], 2)
    g0 = np.polyval(c, 1)
    print("hard disks g(sigma+) =", round(g0, 3))
    fig, ax = plt.subplots(figsize=(6.3, 4.6))
    ax.plot(xh[xh > 1], gh[xh > 1], color=HD_C, lw=3)
    xs = np.linspace(1, 1.2, 40)
    ax.plot(xs, np.polyval(c, xs), color="white", ls=(0, (3, 3)), lw=2)
    ax.plot([1], [g0], "o", color="white", ms=11)
    ax.annotate(r"$g(\sigma^+)=%.2f$" % g0, (1, g0), (1.12, g0 + 0.35), arrowprops=dict(arrowstyle="-", color="white"), color="white")
    gdr_ax(ax)
    ax.set(xlim=(0.95, 1.6), ylim=(1, 3.9))
    fig.tight_layout()
    save(fig, "p_hd_contact")

    fig, axs = plt.subplots(1, 2, figsize=(10.6, 3.9))
    import csv
    rows = list(csv.DictReader(open(ROOT / "runs" / "summary.csv")))
    t = np.array([1, 2, 4])
    def col(p, k):
        return [float(r[k]) for r in rows if r["pot"] == p]
    for pot, c, mk, lab in (("LJ", LJ_C, "o", "Lennard-Jones"), ("WCA", WCA_C, "s", "Soft disks")):
        axs[0].plot(t, col(pot, "U_per_atom"), mk + "-", color=c, ms=11, label=lab)
        axs[1].plot(t, col(pot, "P_virial"), mk + "-", color=c, ms=11, label=lab)
    tt = np.linspace(0, 4.2, 20)
    axs[1].plot(tt, 2.67 * tt, color=HD_C, label="Hard disks")
    axs[1].plot(tt, 0.64 * tt, color="white", ls=(0, (1, 2)), lw=2.5, label="Ideal gas")
    axs[1].set(xlim=(0, 4.2), ylim=(0, 12))
    axs[0].set(xlim=(0.5, 4.5), ylabel=r"$\langle U^*\rangle/N$")
    axs[1].set_ylabel(r"$\langle P^*\rangle$")
    for ax in axs:
        ax.set_xlabel(r"$T^*$")
        ax.set_xticks([1, 2, 4] if ax is axs[0] else [0, 1, 2, 3, 4])
    axs[0].legend(loc="center right", fontsize=16)
    axs[1].legend(loc="upper left", fontsize=16)
    fig.tight_layout()
    save(fig, "p_UP")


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
