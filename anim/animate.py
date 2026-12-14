"""Animaciones del proyecto MC 2D. Uso: python animate.py [metropolis melting gdr strip]"""
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import colormaps
from matplotlib.animation import FFMpegWriter
from matplotlib.collections import EllipseCollection
from matplotlib.colors import to_rgba
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

import trajlib as tl

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
BG, PANEL, TXT, SEC = "#111318", "#0b0d11", "#efefef", "#9c9c9c"
SERIES = {"LJ": "#338ced", "WCA": "#e76624", "HD": "#00a888"}
NAMES = {"LJ": "Lennard-Jones", "WCA": "Soft disks", "HD": "Hard disks"}
ACC, REJ = "#0aac23", "#dc3c3d"
L, N = 20.0, 256
plt.rcParams.update({"font.size": 18, "text.color": TXT, "axes.labelcolor": TXT, "xtick.color": SEC,
                     "ytick.color": SEC, "axes.edgecolor": SEC, "axes.linewidth": 0.8, "mathtext.fontset": "dejavusans"})


def blend(c1, c2, w):
    a, b = np.array(to_rgba(c1)), np.array(to_rgba(c2))
    return tuple(w * a + (1 - w) * b)


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def new_fig():
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG)
    return fig


def box_ax(fig, rect, lim=(0, L), dark=True):
    ax = fig.add_axes(rect, facecolor=PANEL if dark else "white")
    ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    return ax


class Discs:
    """N discos de diametro sigma con imagenes periodicas fijas (4N artistas, los sobrantes fuera de cuadro)."""

    def __init__(self, ax, colors, rim=BG):
        self.n = len(colors)
        self.col = EllipseCollection(np.ones(4 * self.n), np.ones(4 * self.n), np.zeros(4 * self.n), units="xy",
                                     offsets=np.full((4 * self.n, 2), -100.0), offset_transform=ax.transData,
                                     facecolors=np.tile(colors, (4, 1)), edgecolors=rim, linewidths=0.7)
        ax.add_collection(self.col, autolim=False)

    def set(self, p, colors=None):
        sx = np.where(p[:, 0] < 0.5, 1, np.where(p[:, 0] > L - 0.5, -1, 0))
        sy = np.where(p[:, 1] < 0.5, 1, np.where(p[:, 1] > L - 0.5, -1, 0))
        out = np.full((4, self.n, 2), -100.0)
        out[0] = p
        m = sx != 0; out[1][m] = p[m] + np.column_stack([sx[m] * L, 0 * sx[m]])
        m = sy != 0; out[2][m] = p[m] + np.column_stack([0 * sy[m], sy[m] * L])
        m = (sx != 0) & (sy != 0); out[3][m] = p[m] + np.column_stack([sx[m] * L, sy[m] * L])
        self.col.set_offsets(out.reshape(-1, 2))
        if colors is not None:
            self.col.set_facecolors(np.tile(colors, (4, 1)))


def column_colors(pos0):
    return colormaps["plasma"](0.1 + 0.85 * pos0[:, 0] / L)


def gif(mp4, width=960, fps=15):
    out = mp4.with_suffix(".gif")
    for w, r in ((width, fps), (720, 12)):
        vf = f"fps={r},scale={w}:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf", vf, str(out)], check=True)
        if out.stat().st_size < 25e6:
            break


def render(name, fig, nframes, update, hold0=30, hold1=45):
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{name}.mp4"
    w = FFMpegWriter(fps=30, codec="libx264", extra_args=["-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart"])
    last = None
    with w.saving(fig, str(path), 100):
        for k in range(hold0 + nframes + hold1):
            f = min(max(k - hold0, 0), nframes - 1)
            if f != last:
                update(f)
                last = f
            w.grab_frame()
    plt.close(fig)
    gif(path)


def fmt_sweeps(s):
    return f"{s:.1f}" if s < 10 else f"{s:.0f}"


# ---------------------------------------------------------------- A. metropolis
WIN = (7.5, 12.5)
LO, HI = 8.2, 11.8
NSHOW = 7


def pick_moves(case, pot, start_sweep=200):
    moves, pos0, box = tl.load(case)
    pos = tl.replay(moves, pos0, box, [start_sweep * N])[0].copy()
    vis = []
    for i in range(start_sweep * N, len(moves)):
        m = moves[i]
        old, new = pos[m["io"] - 1].copy(), np.array([m["x"], m["y"]])
        if np.all((old > LO) & (old < HI)) and np.all((new > LO) & (new < HI)) and np.hypot(*(new - old)) >= 0.18:
            vis.append(dict(io=m["io"] - 1, old=old, new=new, eo=m["eo"], en=m["en"], acc=bool(m["acc"]), snap=pos.copy()))
            if len(vis) >= 3000:
                break
        if m["acc"]:
            pos[m["io"] - 1] = np.array([m["x"], m["y"]]) % box
    for j in range(len(vis) - NSHOW):
        w = vis[j:j + NSHOW]
        na = sum(v["acc"] for v in w)
        up = any(v["acc"] and v["en"] - v["eo"] > 0 for v in w)
        ok = pot == "HD" and NSHOW - na >= 2 or pot == "LJ" and up
        if na >= 3 and NSHOW - na >= 3 and ok and len({v["io"] for v in w}) == NSHOW:
            return w
    raise RuntimeError("no window")


class MPanel:
    def __init__(self, fig, x0, pot, shown, delta):
        self.pot, self.shown, self.delta = pot, shown, delta
        self.base = to_rgba(SERIES[pot])
        self.ax = box_ax(fig, [x0, 0.17, 0.406, 0.7222], lim=WIN)
        self.discs = Discs(self.ax, np.tile(self.base, (N, 1)))
        title = "Lennard-Jones, $T^*=1$" if pot == "LJ" else "Hard disks"
        cx = x0 + 0.203
        fig.text(cx, 0.9, title, ha="center", va="bottom", fontsize=28)
        self.ring = Circle((0, 0), 0.5, fc="none", ec="white", lw=3.5, zorder=5)
        self.outline = Circle((0, 0), 0.5, fc="none", ec="white", lw=2, zorder=3)
        self.ghost = Circle((0, 0), 0.5, lw=3, ls="--", zorder=4)
        self.sq = Rectangle((0, 0), delta, delta, fc="none", ec="white", lw=1.8, ls="--", zorder=4)
        self.arrow = FancyArrowPatch((0, 0), (1, 1), arrowstyle="-|>", mutation_scale=26, color="white", lw=3.5,
                                     shrinkA=0, shrinkB=0, zorder=7)
        for a in (self.ring, self.outline, self.ghost, self.sq, self.arrow):
            self.ax.add_artist(a)
        self.line = fig.text(cx, 0.125, "", ha="center", va="center", fontsize=26)
        self.verdict = fig.text(cx, 0.068, "", ha="center", va="center", fontsize=32, fontweight="bold")

    def show(self, k, t):
        v = self.shown[k]
        old, new, acc = v["old"], v["new"], v["acc"]
        p = v["snap"].copy()
        cols = np.tile(self.base, (N, 1))
        du = v["en"] - v["eo"]
        over = []
        if self.pot == "HD":
            d = p - new
            d -= L * np.round(d / L)
            over = [i for i in np.where(np.hypot(d[:, 0], d[:, 1]) < 1)[0] if i != v["io"]]
        verdict_on = 1.2 <= t
        resolve = t >= 2.5
        cur = old + (new - old) * smooth((t - 2.5) / 0.5) if (resolve and acc) else old
        p[v["io"]] = cur
        if verdict_on and not acc and t < 2.9:
            for i in over:
                cols[i] = to_rgba(REJ)
        self.discs.set(p, cols)
        self.ring.center = tuple(cur)
        self.outline.center = tuple(old)
        self.outline.set_visible(0.4 <= t < 2.5)
        gpos = old + (new - old) * smooth((t - 0.4) / 0.8)
        self.ghost.set_visible(t >= 0.4 and t < 3.0)
        self.ghost.center = tuple(gpos)
        if verdict_on:
            c = to_rgba(ACC if acc else REJ)
            a = 0.6 if not resolve else 0.6 * (1 - (t - 2.5) / 0.5)
            self.ghost.set_facecolor(c[:3] + (max(a, 0),))
            self.ghost.set_edgecolor(c[:3] + (max(a / 0.6, 0),))
            self.ghost.set_linestyle("-")
        else:
            self.ghost.set_facecolor(self.base[:3] + (0.45,))
            self.ghost.set_edgecolor(to_rgba("white"))
            self.ghost.set_linestyle("--")
        self.sq.set_visible(0.3 <= t < 1.2)
        self.sq.set_xy((old[0] - self.delta / 2, old[1] - self.delta / 2))
        self.arrow.set_visible(0.4 <= t < 2.5)
        self.arrow.set_positions(tuple(old), tuple(gpos if t < 1.2 else new))
        if not verdict_on:
            self.line.set_text("")
            self.verdict.set_text("")
            return
        if self.pot == "LJ":
            if du < 0:
                self.line.set_text(rf"$\Delta U^* = {du:+.2f} < 0$: always accepted")
            else:
                pr = np.exp(-du)
                self.line.set_text(rf"$\Delta U^* = {du:+.2f},\ \ e^{{-\Delta U^*/T^*}} = {pr:.2f}$" if pr >= 0.005
                                   else rf"$\Delta U^* = {du:+.2f},\ \ e^{{-\Delta U^*/T^*}} < 0.01$")
        else:
            self.line.set_text(rf"overlaps = {int(round(v['en']))}")
        self.verdict.set_text("ACCEPTED" if acc else "REJECTED")
        self.verdict.set_color(ACC if acc else REJ)


def anim_metropolis():
    fig = new_fig()
    dl = {r.split(",")[0]: float(r.split(",")[2]) for r in (tl.RUNS / "summary.csv").read_text().splitlines()[1:]
          if r.split(",")[1] == "1"}
    panels = [MPanel(fig, 0.045, "LJ", pick_moves("LJ_T1", "LJ"), dl["LJ"] / tl.SIGMA),
              MPanel(fig, 0.549, "HD", pick_moves("HD_T1", "HD"), dl["HD"] / tl.SIGMA)]
    for p in panels:
        print(p.pot, [(int(v["acc"]), round(v["en"] - v["eo"], 2)) for v in p.shown])
    clock = fig.text(0.5, 0.025, "", ha="center", va="center", fontsize=20, color=SEC)
    per = 90

    def update(f):
        k, t = divmod(f, per)
        for p in panels:
            p.show(k, t / 30)
        clock.set_text(f"Shown move {k + 1} of {NSHOW}")

    render("metropolis", fig, NSHOW * per, update)


# ---------------------------------------------------------------- B. melting
def anim_melting():
    F = 600
    counts = (256 * 1000 * (np.arange(F) / (F - 1)) ** 3).astype(int)
    summ = {(r[0], r[1]): float(r[4]) for r in (l.split(",") for l in (tl.RUNS / "summary.csv").read_text().splitlines()[1:])}
    fig = new_fig()
    discs, lines, dots, cfgs, us, xs = [], [], [], [], [], counts / 256
    for i, T in enumerate((1, 2, 4)):
        moves, pos0, box = tl.load(f"LJ_T{T}")
        cfg = tl.replay(moves, pos0, box, counts)
        cfgs.append(cfg)
        us.append(np.array([tl.energy(c, box, "LJ") for c in cfg]))
        if i == 0:
            colors = column_colors(pos0)
    xp = np.maximum(xs, 0.1)
    lo, hi = min(u.min() for u in us), max(u.max() for u in us)
    for i, T in enumerate((1, 2, 4)):
        x0 = 0.06 + 0.31 * i
        ax = box_ax(fig, [x0, 0.40, 0.281, 0.50])
        discs.append(Discs(ax, colors))
        fig.text(x0 + 0.14, 0.905, rf"$T^*={T}$", ha="center", va="bottom", fontsize=26)
        a = fig.add_axes([x0 + 0.005, 0.115, 0.27, 0.205], facecolor=PANEL)
        a.set_xscale("log"); a.set_xlim(0.1, 1000); a.set_ylim(lo - 0.1, hi + 0.1)
        a.grid(color="#ffffff", alpha=0.07, lw=0.6)
        a.tick_params(labelsize=15)
        a.set_xlabel("MC sweeps", fontsize=18)
        if i == 0:
            a.set_ylabel(r"$U^*/N$", fontsize=20)
        else:
            a.set_yticklabels([])
        a.axhline(summ[("LJ", str(T))], color=SEC, ls="--", lw=1.4, label="production mean")
        if i == 0:
            a.legend(loc="upper right", fontsize=15, frameon=False, labelcolor=SEC)
        ln, = a.plot([], [], color="#dcdcdc", lw=2)
        dt, = a.plot([], [], "o", color=SERIES["LJ"], ms=9, mec="white")
        lines.append(ln); dots.append(dt)
    fig.text(0.06, 0.978, "Lennard-Jones, square lattice start", fontsize=24, va="center")
    clock = fig.text(0.94, 0.978, "", fontsize=22, ha="right", va="center")

    def update(f):
        for i in range(3):
            discs[i].set(cfgs[i][f])
            lines[i].set_data(xp[:f + 1], us[i][:f + 1])
            dots[i].set_data([xp[f]], [us[i][f]])
        clock.set_text(f"MC sweeps: {fmt_sweeps(xs[f])}")

    render("melting", fig, F, update)


# ---------------------------------------------------------------- C. g(r)
def anim_gdr():
    P1, P2, SMAX = 120, 570, 1500
    f2 = np.arange(1, P2 + 1) / P2
    sw = np.concatenate([20 * np.arange(P1) / P1, 20 + (SMAX - 20) * f2 ** 2])
    F = len(sw)
    fig = new_fig()
    sysd = []
    for i, pot in enumerate(("LJ", "WCA", "HD")):
        moves, pos0, box = tl.load(f"{pot}_T1")
        cfg_sw = tl.replay(moves, pos0, box, [256 * s for s in range(SMAX + 1)])
        cnt1 = (256 * sw[:P1]).astype(int)
        cfg1 = tl.replay(moves, pos0, box, cnt1)
        g_all = np.array([tl.gdr(c, box)[1] for c in cfg_sw])
        r = tl.gdr(cfg_sw[0], box)[0]
        cum = np.cumsum(g_all[20:], axis=0)
        prod = np.loadtxt(tl.RUNS / pot / "T1" / "gdr-mc.dat")
        x0 = 0.06 + 0.31 * i
        ax = box_ax(fig, [x0, 0.40, 0.281, 0.50])
        disc = Discs(ax, np.tile(to_rgba(SERIES[pot]), (N, 1)))
        for rad in (1.7, 2.75):
            ax.add_patch(Circle((10, 10), rad, fc="none", ec="#cfcfcf", lw=0.9, alpha=0.7, zorder=3))
        ref = Circle((10, 10), 0.5, fc="white", ec=BG, lw=0.7, zorder=4)
        ax.add_patch(ref)
        fig.text(x0 + 0.14, 0.905, NAMES[pot] + r", $T^*=1$", ha="center", va="bottom", fontsize=26)
        a = fig.add_axes([x0 + 0.005, 0.115, 0.27, 0.215], facecolor=PANEL)
        a.set_xlim(0, 5); a.set_ylim(0, 3.6)
        a.grid(color="#ffffff", alpha=0.07, lw=0.6)
        a.tick_params(labelsize=15)
        a.set_xlabel(r"$r/\sigma$", fontsize=20)
        if i == 0:
            a.set_ylabel(r"$g(r)$", fontsize=20)
        else:
            a.set_yticklabels([])
        a.axhline(1, color=SEC, ls="--", lw=1)
        a.axvspan(0, 1.7, color=SERIES[pot], alpha=0.16, lw=0)
        a.axvspan(1.7, 2.75, color=SERIES[pot], alpha=0.08, lw=0)
        a.plot(prod[:, 0], prod[:, 1], color="#8a8a8a", lw=1.2, label="production")
        ln, = a.plot(r, np.zeros_like(r), color=SERIES[pot], lw=3.2)
        nt = a.text(0.97, 0.93, "", transform=a.transAxes, ha="right", va="top", fontsize=18)
        if i == 0:
            a.legend(loc="upper left", fontsize=14, frameon=False, labelcolor=SEC)
        sysd.append(dict(pot=pot, box=box, cfg_sw=cfg_sw, cfg1=cfg1, g_all=g_all, cum=cum, r=r, disc=disc, ref=ref,
                         ln=ln, nt=nt, colors=(to_rgba(SERIES[pot]), blend(SERIES[pot], BG, 0.55), to_rgba("#2b303b")),
                         shown=None))
    fig.text(0.06, 0.978, "Pair distribution function from Metropolis sampling", fontsize=24, va="center")
    clock = fig.text(0.94, 0.978, "", fontsize=22, ha="right", va="center")

    def update(f):
        s = sw[f]
        m = int(s)
        for d in sysd:
            if f < P1:
                cfg = d["cfg1"][f]
            else:
                if d["shown"] is None or f % 3 == 0:
                    d["shown"] = d["cfg_sw"][m]
                cfg = d["shown"]
            ref = cfg[0]
            p = (cfg - ref + L / 2) % L
            rr = np.hypot(p[:, 0] - 10, p[:, 1] - 10)
            cols = np.where((rr < 1.7)[:, None], d["colors"][0], np.where((rr < 2.75)[:, None], d["colors"][1], d["colors"][2]))
            cols[0] = to_rgba("white")
            d["disc"].set(p, cols)
            if m >= 20:
                n = m - 19
                d["ln"].set_ydata(d["cum"][n - 1] / n)
                d["nt"].set_text(f"n = {n}")
            else:
                d["ln"].set_ydata(tl.gdr(cfg, d["box"])[1])
                d["nt"].set_text("current configuration")
        clock.set_text(f"MC sweeps: {m}")

    render("gdr", fig, F, update)


# ---------------------------------------------------------------- D. strip
def anim_strip():
    sweeps = [0, 1, 10, 100, 1000]
    fig = plt.figure(figsize=(15, 8.4), dpi=200, facecolor="white")
    w, h = 2.55 / 15, 2.55 / 8.4
    for i, pot in enumerate(("LJ", "WCA", "HD")):
        moves, pos0, box = tl.load(f"{pot}_T1")
        cfg = tl.replay(moves, pos0, box, [256 * s for s in sweeps])
        colors = column_colors(pos0)
        for j, s in enumerate(sweeps):
            x, y = 1.55 / 15 + j * (w + 0.1 / 15), 0.94 - (i + 1) * h - i * 0.1 / 8.4
            ax = box_ax(fig, [x, y, w, h], dark=False)
            for sp in ax.spines.values():
                sp.set_linewidth(0.8); sp.set_color("#444444")
            Discs(ax, colors, rim="#222222").set(cfg[j])
            if i == 0:
                fig.text(x + w / 2, y + h + 0.01, f"{s} sweeps" if s != 1 else "1 sweep", ha="center", va="bottom", fontsize=17, color="black")
            if j == 0:
                fig.text(x - 0.01, y + h / 2, NAMES[pot], ha="right", va="center", fontsize=17, color="black", rotation=90)
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "strip.png", dpi=200, facecolor="white")
    plt.close(fig)


JOBS = {"metropolis": anim_metropolis, "melting": anim_melting, "gdr": anim_gdr, "strip": anim_strip}


def run(name):
    JOBS[name]()
    return name


if __name__ == "__main__":
    names = sys.argv[1:] or list(JOBS)
    with ProcessPoolExecutor(len(names)) as ex:
        for n in ex.map(run, names):
            print("done", n)
