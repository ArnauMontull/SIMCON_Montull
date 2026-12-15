#!/usr/bin/env python3
"""Campaña autónoma de simulaciones SIMCON (MC 2D Systems) en paralelo.

Ejecuta 4 experimentos en runs_deep/:
  E1: linspace fino de T* (24 temperaturas, LJ y WCA, rho*=0.64, N=256)
  E4: mapa de fases 2D (9 densidades rho* 0.05..0.98, LJ T*=1/0.45, HD, WCA)
  E2: convergencia en numero de pasos MC (1e5 .. 1e8)
  E3: tamano finito (N = 64 .. 2304)

Resumible via DONE.flag. Actualiza runs_deep/master_summary.csv y progreso.py.
Uso:
  python sweep_overnight.py [--workers 8] [--only E1,E4,E2,E3] [--smoke]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
RUNS_DEEP = PROJECT_DIR / "runs_deep"
EXE = RUNS_DEEP / "mc2D_exp.exe"
PROGRESS_SCRIPT = Path(r"C:\LIFE_OS\scripts\progreso.py")
SIGMA, EPSIL = 3.405, 119.8

sys.path.insert(0, str(PROJECT_DIR / "src"))
import make_conf  # noqa: E402

KEYS = {
    "acceptance": r"acceptance\s*=\s*(\S+)",
    "U_per_atom": r"<U\*>/N\s*=\s*(\S+)",
    "sigma_U": r"sigma_U\s*=\s*(\S+)",
    "P_virial": r"<P\*>\s*=\s*(\S+)",
    "sigma_P": r"sigma_P\s*=\s*(\S+)",
    "g_lin": r"g\(sigma\+\)_lin\s*=\s*(\S+)",
    "Z_lin": r"Z_lin\s*=\s*(\S+)",
    "g_quad": r"g\(sigma\+\)_quad\s*=\s*(\S+)",
    "Z_quad": r"Z_quad\s*=\s*(\S+)",
}

CSV_HEADERS = [
    "exp", "pot", "T", "rho", "N", "ncycl", "nequil", "delta_A",
    "acceptance", "U_per_atom", "sigma_U", "P_virial", "sigma_P",
    "g_lin", "Z_lin", "g_quad", "Z_quad", "elapsed_s", "out_dir",
]


def _pfloat(s: str) -> float:
    return float(s.replace("D", "E").replace("d", "e"))


def parse_stdout(out: str) -> dict:
    parsed = {}
    for k, pat in KEYS.items():
        m = re.search(pat, out)
        if m:
            try:
                parsed[k] = _pfloat(m.group(1))
            except ValueError:
                pass
    return parsed


def update_progress(done: int, total: int, desc: str) -> None:
    try:
        subprocess.run(
            [sys.executable, str(PROGRESS_SCRIPT), "set", "simcon-sweep", str(done), str(total), desc],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=4,
        )
    except Exception:
        pass


def finish_progress() -> None:
    try:
        subprocess.run(
            [sys.executable, str(PROGRESS_SCRIPT), "fin", "simcon-sweep"],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=4,
        )
    except Exception:
        pass


MIN_ACCEPTANCE = 0.05


def write_initial_conf(job: dict, conf_path: Path) -> None:
    """Configuracion inicial: copia de job['init_conf'] (cadenas de rampas) o red generada."""
    if job.get("init_conf"):
        shutil.copy2(job["init_conf"], conf_path)
        return
    make_conf.generate_conf(
        natoms=int(job["N"]), rho_star=float(job["rho"]), sigma=SIGMA,
        lattice=job.get("lattice", "square"), filename=str(conf_path), hard=job["pot"] == "HD",
    )


def run_single_sim(job: dict) -> tuple[str, bool, dict | str]:
    out_dir = Path(job["out_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    done_flag = out_dir / "DONE.flag"
    meta_path = out_dir / "meta.json"
    if done_flag.exists() and meta_path.exists():
        try:
            return (job["name"], True, json.loads(meta_path.read_text(encoding="utf-8")))
        except Exception:
            pass

    pot = job["pot"]
    T = float(job["T"])
    rho = float(job["rho"])
    N = int(job["N"])
    ncycl = int(job["ncycl"])
    nequil = int(job["nequil"])
    iseed = int(job["iseed"])
    delg_target = float(job["delg_target"])
    lattice = job.get("lattice", "square")
    ipot = {"LJ": 1, "WCA": 2, "HD": 3}[pot]

    box_A = SIGMA * math.sqrt(N / rho)
    # Copy binary locally because chdir_to_code.inc changes cwd to exe directory
    exe_local = out_dir / "mc2D_exp.exe"
    shutil.copy2(EXE, exe_local)

    conf_path = out_dir / "mc-conf.data"
    lj_path = out_dir / "mc-lj.data"

    try:
        # Initial displacement guess in Angstrom
        deltax = min(1.5 if rho <= 0.7 else 0.5, box_A * 0.4)
        for _ in range(8):
            write_initial_conf(job, conf_path)
            lj_path.write_text(
                f"30000,10000\n{N}\n{T * EPSIL:.6f}d0\n{SIGMA}d0,{EPSIL}d0\n{deltax:.6f}d0\n{ipot}\n0,{iseed},{delg_target:.4f}d0\n",
                encoding="utf-8",
            )
            r_tune = subprocess.run([str(exe_local)], cwd=str(out_dir), capture_output=True, text=True)
            if r_tune.returncode != 0:
                deltax = max(0.05, deltax * 0.5)
                continue
            acc = parse_stdout(r_tune.stdout).get("acceptance", 0.5)
            if abs(acc - 0.50) <= 0.04:
                break
            if acc <= 0.01 and deltax <= 0.06:
                break
            if acc >= 0.90 and deltax >= box_A * 0.44:
                break
            factor = (max(acc, 0.04) / 0.50) ** 1.3
            deltax = max(0.05, min(deltax * factor, box_A * 0.45))

        nsamp = max(ncycl // 2500, 100)
        write_initial_conf(job, conf_path)
        lj_path.write_text(
            f"{ncycl},{nsamp}\n{N}\n{T * EPSIL:.6f}d0\n{SIGMA}d0,{EPSIL}d0\n{deltax:.6f}d0\n{ipot}\n{nequil},{iseed},{delg_target:.4f}d0\n",
            encoding="utf-8",
        )
        t0 = time.time()
        r_prod = subprocess.run([str(exe_local)], cwd=str(out_dir), capture_output=True, text=True)
        elapsed = time.time() - t0
        if r_prod.returncode != 0:
            return (job["name"], False, f"rc={r_prod.returncode}: {r_prod.stderr[-300:]}")

        (out_dir / "stdout.txt").write_text(r_prod.stdout, encoding="utf-8")
        vals = parse_stdout(r_prod.stdout)
        if float(vals.get("acceptance", 0.0)) < MIN_ACCEPTANCE:
            return (job["name"], False, f"aceptacion {vals.get('acceptance')} < {MIN_ACCEPTANCE}, delta={deltax:.4f} A")
        res = {
            "exp": job["exp"],
            "pot": pot,
            "T": T,
            "rho": rho,
            "N": N,
            "ncycl": ncycl,
            "nequil": nequil,
            "delta_A": round(deltax, 6),
            "acceptance": vals.get("acceptance", ""),
            "U_per_atom": vals.get("U_per_atom", ""),
            "sigma_U": vals.get("sigma_U", ""),
            "P_virial": vals.get("P_virial", ""),
            "sigma_P": vals.get("sigma_P", ""),
            "g_lin": vals.get("g_lin", ""),
            "Z_lin": vals.get("Z_lin", ""),
            "g_quad": vals.get("g_quad", ""),
            "Z_quad": vals.get("Z_quad", ""),
            "elapsed_s": round(elapsed, 2),
            "out_dir": str(out_dir.relative_to(PROJECT_DIR)),
        }
        meta_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
        done_flag.write_text("DONE\n", encoding="utf-8")
        return (job["name"], True, res)
    finally:
        if exe_local.exists():
            try:
                exe_local.unlink()
            except OSError:
                pass


def generate_jobs(only: set[str] | None = None, smoke: bool = False) -> list[dict]:
    jobs: list[dict] = []
    idx = 1

    def keep(exp: str) -> bool:
        return only is None or exp in only

    if smoke:
        return [{
            "name": "SMOKE_LJ_T1",
            "exp": "SMOKE",
            "pot": "LJ",
            "T": 1.0,
            "rho": 0.64,
            "N": 256,
            "ncycl": 200_000,
            "nequil": 40_000,
            "iseed": 9999,
            "delg_target": 0.02,
            "lattice": "square",
            "out_dir": str(RUNS_DEEP / "_smoke"),
        }]

    # E1: fine temperature scan
    temps_e1 = [
        0.35, 0.40, 0.44, 0.47, 0.50, 0.53, 0.56, 0.60, 0.65, 0.70, 0.80, 0.90,
        1.00, 1.20, 1.40, 1.60, 1.80, 2.00, 2.30, 2.60, 3.00, 3.50, 4.00, 4.50,
    ]
    if keep("E1"):
        for pot in ("LJ", "WCA"):
            for T in temps_e1:
                ncycl = 5_000_000 if T <= 0.70 else 3_000_000
                nequil = 1_000_000 if T <= 0.70 else 500_000
                jobs.append({
                    "name": f"E1_{pot}_T{T:.2f}",
                    "exp": "E1",
                    "pot": pot,
                    "T": T,
                    "rho": 0.64,
                    "N": 256,
                    "ncycl": ncycl,
                    "nequil": nequil,
                    "iseed": 1000 + idx,
                    "delg_target": 0.02,
                    "lattice": "square",
                    "out_dir": str(RUNS_DEEP / "E1_fine_T" / pot / f"T{T:.2f}"),
                })
                idx += 1

    # E4: 2D phase map (gas -> liquid/fluid -> solid)
    rhos_e4 = [0.05, 0.10, 0.25, 0.45, 0.64, 0.78, 0.85, 0.92, 0.98]
    if keep("E4"):
        for pot, T in (("LJ", 1.0), ("LJ", 0.45), ("HD", 1.0), ("WCA", 1.0)):
            for rho in rhos_e4:
                lattice = "triangular" if rho >= 0.85 else "square"
                delg = 0.01 if pot == "HD" else 0.02
                jobs.append({
                    "name": f"E4_{pot}_T{T:.2f}_rho{rho:.2f}",
                    "exp": "E4",
                    "pot": pot,
                    "T": T,
                    "rho": rho,
                    "N": 256,
                    "ncycl": 4_000_000,
                    "nequil": 1_000_000,
                    "iseed": 1000 + idx,
                    "delg_target": delg,
                    "lattice": lattice,
                    "out_dir": str(RUNS_DEEP / "E4_phases" / f"{pot}_T{T:.2f}" / f"rho{rho:.2f}"),
                })
                idx += 1

    # E2: step-count convergence
    e2_cases = [
        ("LJ", 1.0, [100_000, 300_000, 1_000_000, 3_000_000, 10_000_000, 30_000_000, 100_000_000]),
        ("LJ", 4.0, [100_000, 300_000, 1_000_000, 3_000_000, 10_000_000, 30_000_000]),
        ("WCA", 1.0, [100_000, 300_000, 1_000_000, 3_000_000, 10_000_000, 30_000_000]),
        ("HD", 1.0, [100_000, 300_000, 1_000_000, 3_000_000, 10_000_000, 30_000_000, 100_000_000]),
    ]
    if keep("E2"):
        for pot, T, ncyc_list in e2_cases:
            for ncycl in ncyc_list:
                delg = 0.01 if pot == "HD" else 0.02
                jobs.append({
                    "name": f"E2_{pot}_T{T:.1f}_M{ncycl}",
                    "exp": "E2",
                    "pot": pot,
                    "T": T,
                    "rho": 0.64,
                    "N": 256,
                    "ncycl": ncycl,
                    "nequil": ncycl // 10,
                    "iseed": 1000 + idx,
                    "delg_target": delg,
                    "lattice": "square",
                    "out_dir": str(RUNS_DEEP / "E2_conv" / f"{pot}_T{T:.1f}" / f"M{ncycl}"),
                })
                idx += 1

    # E3: finite-size scaling (N = 64 .. 2304)
    if keep("E3"):
        for pot, T in (("LJ", 1.0), ("LJ", 2.0), ("WCA", 1.0), ("HD", 1.0)):
            for N in (64, 144, 256, 576, 1024, 2304):
                ncycl = 12_000 * N if N <= 1024 else 6_000 * N
                delg = 0.01 if pot == "HD" else 0.02
                jobs.append({
                    "name": f"E3_{pot}_T{T:.1f}_N{N}",
                    "exp": "E3",
                    "pot": pot,
                    "T": T,
                    "rho": 0.64,
                    "N": N,
                    "ncycl": ncycl,
                    "nequil": ncycl // 6,
                    "iseed": 1000 + idx,
                    "delg_target": delg,
                    "lattice": "square",
                    "out_dir": str(RUNS_DEEP / "E3_size" / f"{pot}_T{T:.1f}" / f"N{N}"),
                })
                idx += 1

    return jobs


def flush_csv(path: Path, rows_by_key: dict[tuple, dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        w.writeheader()
        for k in sorted(rows_by_key):
            w.writerow({h: rows_by_key[k].get(h, "") for h in CSV_HEADERS})


def row_key(r: dict) -> tuple:
    return (
        str(r["exp"]), str(r["pot"]), round(float(r["T"]), 4),
        round(float(r["rho"]), 4), int(r["N"]), int(r["ncycl"]),
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--only", type=str, default=None, help="Comma-separated: E1,E4,E2,E3")
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()

    RUNS_DEEP.mkdir(parents=True, exist_ok=True)
    only = {x.strip().upper() for x in args.only.split(",")} if args.only else None
    jobs = generate_jobs(only=only, smoke=args.smoke)
    total = len(jobs)
    log_path = RUNS_DEEP / "overnight.log"
    summary_path = RUNS_DEEP / "master_summary.csv"

    rows_by_key: dict[tuple, dict] = {}
    if summary_path.exists() and not args.smoke:
        with summary_path.open("r", newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                try:
                    rows_by_key[row_key(r)] = r
                except Exception:
                    pass

    def log(msg: str) -> None:
        line = f"[{time.strftime('%H:%M:%S')}] {msg}"
        print(line, flush=True)
        with log_path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")

    log(f"Starting sweep: {total} jobs, workers={args.workers}, only={only or 'ALL'}")
    if not args.smoke:
        update_progress(0, total, f"SIMCON sweep: 0/{total}")

    done_count = 0
    failed = 0
    t_start = time.time()

    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(run_single_sim, j): j for j in jobs}
        for fut in as_completed(futs):
            job = futs[fut]
            done_count += 1
            try:
                name, ok, res = fut.result()
                if ok and isinstance(res, dict):
                    if not args.smoke:
                        rows_by_key[row_key(res)] = res
                        flush_csv(summary_path, rows_by_key)
                    log(f"[{done_count}/{total}] OK {name} | acc={res['acceptance']} U={res['U_per_atom']} P={res['P_virial']} Zq={res['Z_quad']} ({res['elapsed_s']}s)")
                else:
                    failed += 1
                    log(f"[{done_count}/{total}] FAIL {name} -> {res}")
            except Exception as e:
                failed += 1
                log(f"[{done_count}/{total}] EXC {job['name']} -> {e}")
            if not args.smoke:
                update_progress(done_count, total, f"SIMCON sweep: {done_count}/{total} ({job['name']})")

    if not args.smoke:
        finish_progress()
    dt_min = (time.time() - t_start) / 60.0
    log(f"=== SWEEP FINISHED: {done_count - failed}/{total} OK, {failed} failed in {dt_min:.1f} min ===")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
