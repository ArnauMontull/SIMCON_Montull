"""Recompila mc2D con un registro de movimientos (moves.bin) y lanza los 7 casos con 512000 movimientos."""
import csv
import os
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC, RUNS, TRAJ = ROOT / "src", ROOT / "runs", HERE / "traj"
GFORTRAN_BIN = r"C:\Program Files (x86)\Simply Fortran 3\mingw-w64\bin"
SIGMA, EPSIL, NATOMS = 3.405, 119.8, 256
NCYCL, NSAMP = 512000, 500
IPOT = {"LJ": 1, "WCA": 2, "HD": 3}
CASES = [("LJ", 1), ("LJ", 2), ("LJ", 4), ("WCA", 1), ("WCA", 2), ("WCA", 4), ("HD", 1)]

A1 = "  open(4, file='pressure-mc.dat', status='unknown')\n"
B1 = "  open(20, file='moves.bin', access='stream', form='unformatted', status='replace')\n"
A2 = "  if (accept) then\n     do l = 1, 2\n        r(l,io) = rnew(l)"
B2 = "  write(20) io, merge(1,0,accept), rnew(1), rnew(2), enold, ennew\n"


def patch() -> Path:
    text = (SRC / "mc2D.f90").read_text()
    for a in (A1, A2):
        assert text.count(a) == 1, a
    text = text.replace(A1, A1 + B1).replace(A2, B2 + A2)
    TRAJ.mkdir(exist_ok=True)
    (TRAJ / "mc2D_log.f90").write_text(text)
    shutil.copy(SRC / "chdir_to_code.inc", TRAJ / "chdir_to_code.inc")
    exe = TRAJ / "mc2D_log.exe"
    env = dict(os.environ, PATH=os.environ["PATH"] + os.pathsep + GFORTRAN_BIN)
    subprocess.run(["gfortran", "-static", "-O2", "mc2D_log.f90", "-o", exe.name], check=True, cwd=TRAJ, env=env)
    return exe


def deltas() -> dict:
    with open(RUNS / "summary.csv") as f:
        return {(r["pot"], int(r["T"])): r["delta_A"] for r in csv.DictReader(f)}


def run_case(args):
    exe, pot, t, delta = args
    d = TRAJ / f"{pot}_T{t}"
    d.mkdir(exist_ok=True)
    shutil.copy(exe, d / "mc2D.exe")
    shutil.copy(SRC / "mc-conf.data", d / "mc-conf.data")
    (d / "mc-lj.data").write_text(f"{NCYCL},{NSAMP}\n{NATOMS}\n{t * EPSIL}d0\n{SIGMA}d0,{EPSIL}d0\n{delta}d0\n{IPOT[pot]}\n")
    subprocess.run([str(d / "mc2D.exe")], capture_output=True, cwd=d, check=True)
    return pot, t


def check(pot, t):
    for name in ("energy-mc.dat", "pressure-mc.dat"):
        new = np.loadtxt(TRAJ / f"{pot}_T{t}" / name)
        old = np.loadtxt(RUNS / pot / f"T{t}" / name)[: len(new)]
        diff = np.abs(new - old).max()
        print(f"{pot} T{t} {name}: rows {len(new)}, max abs diff {diff:.2e}", "OK" if diff < 1e-9 else "MISMATCH")


if __name__ == "__main__":
    exe = patch()
    dl = deltas()
    with ProcessPoolExecutor(len(CASES)) as ex:
        done = list(ex.map(run_case, [(exe, p, t, dl[(p, t)]) for p, t in CASES]))
    for p, t in done:
        check(p, t)
