"""Lectura de las trayectorias de make_traj.py, reproduccion de configuraciones, g(r) y U*/N."""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "runs"
SIGMA = 3.405
MOVE = np.dtype([("io", "<i4"), ("acc", "<i4"), ("x", "<f8"), ("y", "<f8"), ("eo", "<f8"), ("en", "<f8")])


def load(case):
    """case = 'LJ_T1' -> (moves, pos0, box). Posiciones en unidades de sigma; io es 1-based."""
    d = HERE / "traj" / case
    moves = np.fromfile(d / "moves.bin", dtype=MOVE)
    v = np.array((d / "mc-conf.data").read_text().split(), dtype=float)
    return moves, v[:-1].reshape(-1, 2) / SIGMA, v[-1] / SIGMA


def replay(moves, pos0, box, counts):
    """Configuraciones (len(counts), N, 2) en [0, box) tras counts[i] movimientos (counts ordenado)."""
    pos = pos0.copy()
    out, done = [], 0
    for k in counts:
        blk = moves[done:k]
        blk = blk[blk["acc"] == 1]
        if len(blk):
            idx = blk["io"][::-1] - 1
            _, first = np.unique(idx, return_index=True)
            last = blk[::-1][first]
            pos[last["io"] - 1] = np.column_stack([last["x"], last["y"]])
        done = k
        out.append(pos % box)
    return np.array(out)


def pair_dist(pos, box):
    d = pos[:, None, :] - pos[None, :, :]
    d -= box * np.round(d / box)
    r = np.sqrt((d ** 2).sum(-1))
    return r[np.triu_indices(len(pos), 1)]


def gdr(pos, box, dr=0.05):
    r = pair_dist(pos, box)
    n = len(pos)
    edges = np.arange(0, box / 2 + 1e-9, dr)
    h = np.histogram(r[r < box / 2], bins=edges)[0] * 2.0
    ring = np.pi * (edges[1:] ** 2 - edges[:-1] ** 2)
    return 0.5 * (edges[1:] + edges[:-1]), h / (n * ring * n / box ** 2)


def energy(pos, box, pot):
    """U*/N con la cola del LJ como en mc2D."""
    n = len(pos)
    rc = {"LJ": 2.5, "WCA": 2 ** (1 / 6), "HD": 1.0}[pot]
    if pot == "HD":
        return 0.0
    r = pair_dist(pos, box)
    r = r[r < rc]
    inv6 = r ** -6
    u = (4 * (inv6 ** 2 - inv6)).sum() + (len(r) if pot == "WCA" else 0)
    if pot == "LJ":
        u += np.pi * n / box ** 2 * n * (2 / (5 * rc ** 10) - 1 / rc ** 4)
    return u / n


if __name__ == "__main__":
    for case, pot in (("LJ_T1", "LJ"), ("WCA_T4", "WCA")):
        moves, pos0, box = load(case)
        ref = np.loadtxt(RUNS / pot / case.split("_")[1] / "energy-mc.dat")
        ks = ref[:, 0].astype(int)
        ks = ks[ks <= len(moves)]
        cfg = replay(moves, pos0, box, ks)
        u = np.array([energy(c, box, pot) for c in cfg])
        print(case, "max |U replay - energy-mc.dat| =", np.abs(u - ref[: len(ks), 1]).max(), "over", len(ks), "samples")
