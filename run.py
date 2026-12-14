"""Lanza todas las simulaciones del proyecto (rho* = 0.64, N = 256) en paralelo.

  LJ  (ipot=1) a T* = 1, 2, 4   -> runs/LJ/T<T*>/
  WCA (ipot=2) a T* = 1, 2, 4   -> runs/WCA/T<T*>/
  HD  (ipot=3) a T* = 1         -> runs/HD/T1/   (en discos duros T* solo escala P*)

Para cada una ajusta deltax hasta ~50 % de aceptacion con tandas cortas y lanza la
produccion. Resume en runs/summary.csv leyendo la salida por pantalla de mc2D.
Uso:  python run.py [--ncycl 1000000]
"""
import argparse
import os
import re
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, RUNS = HERE / "src", HERE / "runs"
GFORTRAN_BIN = r"C:\Program Files (x86)\Simply Fortran 3\mingw-w64\bin"
SIGMA, EPSIL, NATOMS = 3.405, 119.8, 256
JOBS = [("LJ", 1, t) for t in (1, 2, 4)] + [("WCA", 2, t) for t in (1, 2, 4)] + [("HD", 3, 1)]
KEYS = {
    "acc": r"acceptance\s*=\s*(\S+)",
    "U": r"<U\*>/N\s*=\s*(\S+)\s+sigma_U\s*=\s*(\S+)",
    "P": r"<P\*>\s*=\s*(\S+)\s+sigma_P\s*=\s*(\S+)",
    "gcont": r"g\(sigma\+\)\s*=\s*(\S+)",
    "Pcont": r"P\*\(contact\)\s*=\s*(\S+)",
}


def compile_exe() -> Path:
    RUNS.mkdir(exist_ok=True)
    exe = RUNS / "mc2D.exe"
    env = dict(os.environ, PATH=os.environ["PATH"] + os.pathsep + GFORTRAN_BIN)
    subprocess.run(["gfortran", "-static", "-O2", "mc2D.f90", "-o", str(exe)], check=True, cwd=SRC, env=env)
    return exe


def run_mc(exe: Path, d: Path, ncycl: int, nsamp: int, tstar: float, delta: float, ipot: int) -> dict:
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy(exe, d / "mc2D.exe")
    shutil.copy(SRC / "mc-conf.data", d / "mc-conf.data")
    (d / "mc-lj.data").write_text(
        f"{ncycl},{nsamp}\n{NATOMS}\n{tstar * EPSIL}d0\n{SIGMA}d0,{EPSIL}d0\n{delta}d0\n{ipot}\n")
    out = subprocess.run([str(d / "mc2D.exe")], capture_output=True, text=True, cwd=d, check=True).stdout
    (d / "stdout.txt").write_text(out)
    res = {}
    for k, pat in KEYS.items():
        m = re.search(pat, out)
        if m:
            vals = [float(v.replace("D", "E")) for v in m.groups()]
            res[k] = vals if len(vals) > 1 else vals[0]
    return res


def one_job(args) -> list:
    exe, pot, ipot, tstar, ncycl = args
    base = RUNS / pot / f"T{tstar}"
    delta = 1.5
    for _ in range(8):
        acc = run_mc(exe, base / "tune", 30000, 10000, tstar, delta, ipot)["acc"]
        if abs(acc - 0.5) < 0.03:
            break
        delta = min(max(delta * (max(acc, 0.05) / 0.5) ** 1.5, 0.05), 5.0)
    shutil.rmtree(base / "tune")
    res = run_mc(exe, base, ncycl, max(ncycl // 2000, 100), tstar, delta, ipot)
    return [pot, tstar, delta, res["acc"], *res["U"], *res["P"], res.get("gcont", ""), res.get("Pcont", "")]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ncycl", type=int, default=1_000_000)
    a = ap.parse_args()
    exe = compile_exe()
    with ProcessPoolExecutor(len(JOBS)) as ex:
        rows = list(ex.map(one_job, [(exe, *j, a.ncycl) for j in JOBS]))
    with open(RUNS / "summary.csv", "w") as f:
        f.write("pot,T,delta_A,acceptance,U_per_atom,sigma_U,P_virial,sigma_P,g_contact,P_contact\n")
        for r in rows:
            f.write(",".join(str(x) for x in r) + "\n")
    print((RUNS / "summary.csv").read_text())


if __name__ == "__main__":
    main()
