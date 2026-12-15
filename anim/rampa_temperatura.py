#!/usr/bin/env python3
"""Rampa de T en mitad de la simulacion MC (LJ 2D, rho*=0.85) y video fusion/congelacion.
Uso: python rampa_temperatura.py [datos|video|todo]. Reanudable: salta los tramos ya hechos."""
import json, math, os, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import uniform_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "src", "mc2D_exp.f90")
DATA = os.path.join(HERE, "rampa_T")
EXE = os.path.join(DATA, "mc2D_exp.exe")
OUT = os.path.join(HERE, "out", "fusion_congelacion.mp4")
OUT_HQ = os.path.join(HERE, "out", "fusion_congelacion_hq.mp4")
GFORTRAN = r"C:\Program Files (x86)\Simply Fortran 3\mingw-w64\bin\gfortran.exe"

SIGMA, EPS, RHO = 3.405, 119.8, 0.85
NX, NY = 14, 16               # red triangular compatible con caja cuadrada (N = 224)
N = NX * NY
UNIT = 100                    # barridos MC por unidad (1 unidad = 1 fotograma real)
PER = 5                       # unidades por tramo de T
NDOWN, TMAX, TMIN = 150, 1.00, 0.25
TMELT, NMELT, EQ_BLOCKS, EQ_MAX, PSI_EQ = 2.0, 60, 20, 400, 0.15
L = SIGMA * math.sqrt(N / RHO)  # Angstrom


def t_grid():
    """T* de TMAX a TMIN, pasos mas finos cerca de 0.45-0.40."""
    T = np.linspace(TMIN, TMAX, 20001)
    w = 1 + 3 * np.exp(-0.5 * ((T - 0.43) / 0.07) ** 2)
    c = np.cumsum(1 / w); c = (c - c[0]) / (c[-1] - c[0])
    return np.interp(np.linspace(0, 1, NDOWN), c, T)[::-1].copy()


def video_plan():
    down = t_grid()
    up = down[::-1][1:]
    return [("down", t) for t in down for _ in range(PER)] + [("up", t) for t in up for _ in range(PER)]


def compile_exe():
    if os.path.exists(EXE) and os.path.getmtime(EXE) > os.path.getmtime(SRC):
        return
    env = dict(os.environ, PATH=os.path.dirname(GFORTRAN) + os.pathsep + os.environ["PATH"])
    subprocess.run([GFORTRAN, "-O2", "-static", SRC, "-o", EXE], check=True, env=env)


def write_conf(path, pos):
    with open(path, "w") as f:
        for x, y in pos:
            f.write(f"{x:.10f}  {y:.10f}\n")
        f.write(f"{L:.10f}\n")


def read_conf(path):
    rows = [l.split() for l in open(path) if l.strip()]
    return np.array([[float(x), float(y)] for x, y in rows[:-1]])


def initial_conf():
    dx, dy = L / NX, L / NY
    return [(((i + 0.5 * (j % 2)) * dx) % L, j * dy) for j in range(NY) for i in range(NX)]


def run_segment(k, kind, T, prev_dir, delta):
    d = os.path.join(DATA, f"s{k:04d}")
    meta_p = os.path.join(d, "meta.json")
    if os.path.exists(meta_p):
        m = json.load(open(meta_p))
        if m["kind"] == kind and abs(m["T"] - T) < 1e-9:
            return d, m
    os.makedirs(d, exist_ok=True)
    if prev_dir is None:
        write_conf(os.path.join(d, "mc-conf.data"), initial_conf())
    else:
        write_conf(os.path.join(d, "mc-conf.data"), read_conf(os.path.join(prev_dir, "newconf.data")))
    for intento in range(6):
        with open(os.path.join(d, "mc-lj.data"), "w") as f:
            f.write(f"{UNIT*N} {N}\n{N}\n{T*EPS:.6f}\n{SIGMA} {EPS}\n{delta:.6f}\n1\n0 {1000+k} 0.02\n")
        r = subprocess.run([EXE], cwd=d, capture_output=True, text=True)
        acc = float([l for l in r.stdout.splitlines() if "acceptance" in l][0].split("=")[1])
        if acc > 0.05 or intento == 5:
            break
        delta *= 0.5
    nd = delta * min(1.5, max(0.6, acc / 0.4))
    psi = float(abs(psi6(read_conf(os.path.join(d, "newconf.data"))).mean()))
    meta = dict(k=k, kind=kind, T=T, acc=acc, delta=delta, delta_next=nd, psi=psi)
    json.dump(meta, open(meta_p, "w"))
    return d, meta


def make_data():
    """Fusion a T*=TMELT, equilibrado a TMAX hasta psi6 global < PSI_EQ durante EQ_BLOCKS tramos seguidos
    (sin mostrar), y luego la rampa. Devuelve el plan completo [(kind, T)] y lo guarda en plan.json."""
    compile_exe()
    st = dict(k=0, prev=None, delta=0.5 * SIGMA)

    def unit(kind, T):
        st["prev"], m = run_segment(st["k"], kind, T, st["prev"], st["delta"])
        st["delta"] = m["delta_next"]; st["k"] += 1
        return m
    plan = []
    for _ in range(NMELT):
        plan.append(("melt", TMELT)); unit(*plan[-1])
    good = 0; hist = []
    for blk in range(EQ_MAX):
        ms = []
        for _ in range(PER):
            plan.append(("eq", TMAX)); ms.append(unit(*plan[-1]))
        mpsi = float(np.mean([m["psi"] for m in ms]))
        hist.append(mpsi)
        good = good + 1 if mpsi < PSI_EQ else 0
        # el psi6 global de N=224 en el liquido a T*=1 fluctua en 0.1-0.4 (media ~0.25), nunca queda < 0.15 20 tramos
        # seguidos. Criterio de equilibrio usado: estacionario (media de los ultimos 20 tramos = la de los 20 anteriores +-0.04)
        stat = blk >= 2 * EQ_BLOCKS - 1 and abs(np.mean(hist[-EQ_BLOCKS:]) - np.mean(hist[-2 * EQ_BLOCKS:-EQ_BLOCKS])) < 0.04
        print(f"eq bloque {blk} psi6={mpsi:.3f} <0.15 seguidos={good} estacionario={stat}", flush=True)
        if good >= EQ_BLOCKS or stat:
            break
    else:
        raise SystemExit("no se equilibra el liquido")
    for kind, T in video_plan():
        plan.append((kind, T)); m = unit(kind, T)
        if st["k"] % 50 == 0:
            print(f"u{st['k']:04d} {kind} T*={T:.3f} acc={m['acc']:.3f}", flush=True)
    json.dump(plan, open(os.path.join(DATA, "plan.json"), "w"))
    return plan


def psi6(pos):
    """psi6 local complejo por particula (vecinos a < 1.5 sigma, caja periodica)."""
    Ls = L / SIGMA
    p = (pos / SIGMA) % Ls
    p[p >= Ls] = 0
    tr = cKDTree(p, boxsize=Ls)
    ps = np.zeros(len(p), complex)
    for i, nb in enumerate(tr.query_ball_point(p, 1.5)):
        nb = [j for j in nb if j != i]
        if nb:
            dv = p[nb] - p[i]; dv -= Ls * np.round(dv / Ls)
            ps[i] = np.mean(np.exp(6j * np.arctan2(dv[:, 1], dv[:, 0])))
    return ps


def load_gdr(d):
    a = np.loadtxt(os.path.join(d, "gdr-mc.dat"))
    return a[:, 0], uniform_filter1d(a[:, 1], 5)


def make_video(sch):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import EllipseCollection
    from matplotlib import cm

    FPS = 30
    kinds_all = [k for k, _ in sch]
    idx = [i for i, k in enumerate(kinds_all) if k in ("down", "up")]
    NF = len(idx)
    dirs = [os.path.join(DATA, f"s{i:04d}") for i in idx]
    confs = [read_conf(os.path.join(d, "newconf.data")) for d in dirs]
    graw = [np.loadtxt(os.path.join(d, "gdr-mc.dat")) for d in dirs]
    eqi = [i for i, k in enumerate(kinds_all) if k == "eq"][-PER * 20:]
    gref = uniform_filter1d(np.mean([np.loadtxt(os.path.join(DATA, f"s{i:04d}", "gdr-mc.dat"))[:, 1] for i in eqi], axis=0), 5)
    gs = []
    for f in range(NF):
        w = range(max(0, f - 2), min(NF, f + 3))
        gs.append((graw[0][:, 0], uniform_filter1d(np.mean([graw[q][:, 1] for q in w], axis=0), 5)))
    Tf = np.array([sch[i][1] for i in idx])
    kinds = [kinds_all[i] for i in idx]
    xf = (np.arange(NF) + 1) * UNIT
    steps = xf
    Ts = Tf
    frames = [(f, confs[f]) for f in range(NF)]
    psis = [psi6(p) for _, p in frames]
    glob = np.array([abs(ps.mean()) for ps in psis])
    sf = np.arange(NF)
    ns = NF
    eqpsi = [json.load(open(os.path.join(DATA, f"s{i:04d}", "meta.json")))["psi"] for i in eqi]
    np.save(os.path.join(DATA, "psi6_global.npy"), np.c_[sf, Tf, glob])
    print(f"psi6 liquido equilibrado (ultimos 100 u) = {np.mean(eqpsi):.3f}; primer fotograma = {glob[:25].mean():.3f}; "
          f"final tras calentar = {glob[-25:].mean():.3f}", flush=True)

    NAVY, FG, GRID = "#070b1f", "white", "#2a3358"
    plt.rcParams.update({"text.color": FG, "axes.labelcolor": FG, "xtick.color": FG, "ytick.color": FG,
                         "axes.edgecolor": "#8f98c0", "font.size": 15, "font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=NAVY)
    axc = fig.add_axes([0.03, 0.195, 0.43, 0.64]); axc.set_facecolor("#02040d")
    axg = fig.add_axes([0.58, 0.60, 0.39, 0.25], facecolor=NAVY)
    axt = fig.add_axes([0.58, 0.345, 0.39, 0.16], facecolor=NAVY)
    axp = fig.add_axes([0.58, 0.17, 0.39, 0.11], facecolor=NAVY, sharex=axt)
    cax = fig.add_axes([0.03, 0.145, 0.43, 0.018])
    Ls = L / SIGMA
    axc.set_xlim(0, Ls); axc.set_ylim(0, Ls); axc.set_aspect("equal"); axc.set_xticks([]); axc.set_yticks([])
    cmap = plt.get_cmap("viridis")
    sh = np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]) * Ls
    ec = EllipseCollection(np.ones(9 * N), np.ones(9 * N), np.zeros(9 * N), units="xy", cmap=cmap,
                           offsets=np.zeros((9 * N, 2)), offset_transform=axc.transData,
                           edgecolors="#05060f", linewidths=0.6)
    ec.set_clim(0, 1); axc.add_collection(ec)
    cb = fig.colorbar(cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, 1)), cax=cax, orientation="horizontal")
    cb.set_label(r"$|\psi_6|$ local (0 = desordenado, 1 = hexagonal perfecto)", fontsize=14)
    cb.outline.set_edgecolor("#8f98c0")
    axc.set_title("Configuración de las partículas", fontsize=19, pad=8)

    r = gs[0][0]
    axg.plot(r, gref, color="#8b93b8", lw=2.5, label="líquido inicial (T* = 1.00)")
    lg, = axg.plot(r, gs[0][1], color="#ffd23f", lw=4.5, label="tramo actual")
    axg.set_xlim(0.85, 5.0); axg.set_ylim(0, 6.5); axg.set_ylabel("g(r)")
    axg.set_xlabel(r"$r/\sigma$"); axg.legend(loc="upper right", frameon=False, fontsize=14)
    axg.set_title("Función de distribución radial g(r)", fontsize=19, pad=8)
    axg.grid(color=GRID, lw=0.6)
    axt.plot(steps, Ts, color="#4f9bff", lw=2.5)
    axt.set_ylabel("T*"); axt.set_ylim(0.2, 1.05); axt.grid(color=GRID, lw=0.6)
    plt.setp(axt.get_xticklabels(), visible=False)
    axt.set_title("Temperatura y orden hexagonal global", fontsize=19, pad=8)
    pt, = axt.plot([], [], "o", ms=14, color="#ffd23f", mec="white")
    axp.plot(xf, glob, color="#3a4575", lw=1.5)
    lp, = axp.plot([], [], color="#5be37d", lw=3); pp, = axp.plot([], [], "o", ms=12, color="#ffd23f", mec="white")
    axp.axhline(0.5, color="#ff8a5c", lw=1.2, ls="--")
    axp.set_ylim(0, 1.05); axp.set_ylabel(r"$\Psi_6$"); axp.set_xlabel("Pasos MC (barridos, no tiempo físico)")
    axp.grid(color=GRID, lw=0.6); axp.set_xlim(0, steps[-1])
    fig.text(0.5, 0.955, "Del líquido al sólido en un sistema Lennard-Jones 2D", ha="center", fontsize=30, fontweight="bold")
    fig.text(0.5, 0.045, "Datos reales de Monte Carlo: el eje es de pasos MC, no tiempo físico", ha="center",
             fontsize=22, fontweight="bold", color="#ffd23f")
    fig.text(0.5, 0.012, f"N = {N}, ρ* = {RHO}, Metropolis NVT. Cada fotograma es una configuración real de MC, guardada cada {UNIT} barridos (sin interpolar).",
             ha="center", fontsize=12, color="#aab2d5")
    txt = fig.text(0.245, 0.892, "", ha="center", fontsize=23, fontweight="bold")

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1920x1080", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", OUT_HQ]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(NF):
        s, pos = frames[f]
        p = pos / SIGMA
        ec.set_offsets((p[None] + sh[:, None]).reshape(-1, 2))
        ec.set_array(np.tile(np.abs(psis[f]), 9))
        lg.set_ydata(gs[f][1])
        pt.set_data([xf[f]], [Tf[f]]); lp.set_data(xf[:f + 1], glob[:f + 1]); pp.set_data([xf[f]], [glob[f]])
        kd = kinds[f]
        txt.set_text(f"T* = {Tf[f]:.2f}   " + ("enfriando" if kd == "down" else "calentando") + f"   Ψ6 = {glob[f]:.2f}")
        txt.set_color("#7fc4ff" if kd == "down" else "#ff9d6e")
        fig.canvas.draw()
        pr.stdin.write(np.asarray(fig.canvas.buffer_rgba()).tobytes())
        if f % 100 == 0:
            print("frame", f, flush=True)
    pr.stdin.close(); pr.wait()
    # temperaturas de aparicion del orden (psi6 global > 0.5)
    dn = np.array([k == "down" for k in kinds])
    gsm = uniform_filter1d(glob, 45); h = int(np.argmin(Tf)); res = {}
    for th in (0.5,):
        i = h
        while i > 0 and gsm[i - 1] > th: i -= 1
        j = h
        while j < NF - 1 and gsm[j + 1] > th: j += 1
        res = dict(enfriar=float(Tf[i]), calentar=float(Tf[j]))
    print("orden (psi6 suavizado > 0.5): aparece al enfriar a T* =", res["enfriar"], " desaparece al calentar a T* =", res["calentar"])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", OUT_HQ, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", "-tune", "animation",
                    "-maxrate", "2250k", "-bufsize", "4500k", "-preset", "slow", OUT], check=True)
    print("MB:", os.path.getsize(OUT) / 1e6, os.path.getsize(OUT_HQ) / 1e6)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "todo"
    os.makedirs(DATA, exist_ok=True); os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sch = make_data() if modo in ("datos", "todo") else [tuple(x) for x in json.load(open(os.path.join(DATA, "plan.json")))]
    if modo in ("video", "todo"):
        make_video(sch)
