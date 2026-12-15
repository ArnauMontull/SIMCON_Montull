#!/usr/bin/env python3
"""Campana extra X1-X4 en runs_extra/ reutilizando sweep_overnight.run_single_sim.

  X1 isotermas LJ (T* = 0.40, 0.45, 0.60)       X3 rampas de histeresis LJ (rho* = 0.85, 0.92)
  X2 discos duros Z(eta)                          X4 gas diluido LJ para B2

Resumible (DONE.flag). Escribe runs_extra/master_summary.csv y analysis.json en cada corrida.
Uso: python sweep_extra.py [--workers 10] [--only X1,X2,X3,X4] [--deadline 00:40]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

import sweep_overnight as so
from analyze_deep import block_average

RUNS_EXTRA = so.PROJECT_DIR / "runs_extra"
HEADERS = so.CSV_HEADERS + ["Cv_ex", "psi6_global", "psi6_local", "U_err", "P_err", "step", "direction"]


def psi6_both(pts: np.ndarray, box: float) -> tuple[float, float]:
    psi = np.empty(len(pts), dtype=complex)
    for i in range(len(pts)):
        d = pts - pts[i]
        d -= box * np.round(d / box)
        r = np.hypot(d[:, 0], d[:, 1])
        r[i] = 1e9
        nn = np.argsort(r)[:6]
        psi[i] = np.mean(np.exp(6j * np.arctan2(d[nn, 1], d[nn, 0])))
    return float(abs(psi.mean())), float(np.abs(psi).mean())


def analyze(out_dir: Path, meta: dict) -> dict:
    nequil, N, T = meta["nequil"], meta["N"], meta["T"]
    e = np.loadtxt(out_dir / "energy-mc.dat").reshape(-1, 2)
    p = np.loadtxt(out_dir / "pressure-mc.dat").reshape(-1, 2)
    u = e[e[:, 0] > nequil, 1]
    pr = p[p[:, 0] > nequil, 1]
    u_mean, u_err = block_average(u, 10)
    p_mean, p_err = block_average(pr, 10)
    lines = (out_dir / "newconf.data").read_text(encoding="utf-8").split("\n")
    lines = [l for l in lines if l.strip()]
    box = float(lines[-1])
    pts = np.loadtxt(lines[:-1]) % box
    g6, l6 = psi6_both(pts, box)
    res = {
        "Cv_ex": float(N * np.var(u, ddof=1) / T ** 2) if len(u) > 1 else 0.0,
        "psi6_global": g6, "psi6_local": l6,
        "U_err": float(u_err), "P_err": float(p_err), "P_block": float(p_mean), "U_block": float(u_mean),
    }
    (out_dir / "analysis.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res


def run_job(job: dict):
    name, ok, res = so.run_single_sim(job)
    if ok and isinstance(res, dict):
        try:
            res = {**res, **analyze(Path(job["out_dir"]), res)}
        except Exception as ex:
            return name, False, f"analisis: {ex}"
        res["step"] = job.get("step", "")
        res["direction"] = job.get("direction", "")
    return name, ok, res


def run_chain(chain: list[dict]):
    """Pasos secuenciales: cada uno parte de la configuracion final del anterior."""
    results = []
    prev = None
    for job in chain:
        if prev is not None:
            job = {**job, "init_conf": str(Path(prev) / "newconf.data")}
        name, ok, res = run_job(job)
        results.append((name, ok, res))
        if not ok:
            break
        prev = job["out_dir"]
    return results


def base_job(name, exp, pot, T, rho, ncycl, nequil, seed, out_dir, lattice="square", N=256, delg=0.02):
    return {"name": name, "exp": exp, "pot": pot, "T": T, "rho": rho, "N": N, "ncycl": ncycl,
            "nequil": nequil, "iseed": seed, "delg_target": delg, "lattice": lattice, "out_dir": str(out_dir)}


def lattice_for(rho: float) -> str:
    return "triangular" if rho >= 0.8 else "square"


def build() -> tuple[list[list[dict]], list[dict]]:
    chains: list[list[dict]] = []
    jobs: list[dict] = []
    seed = 5000

    # X3: rampas de histeresis, cadena secuencial por densidad
    temps = [round(float(t), 4) for t in np.linspace(0.25, 1.00, 14)]
    for rho in (0.85, 0.92):
        steps = [("heat", i, t) for i, t in enumerate(temps)]
        steps += [("cool", len(temps) + i, t) for i, t in enumerate(reversed(temps[:-1]))]
        chain = []
        for dirn, k, T in steps:
            seed += 1
            d = RUNS_EXTRA / "X3_hysteresis" / f"rho{rho:.2f}" / f"{k:02d}_{dirn}_T{T:.4f}"
            j = base_job(f"X3_rho{rho:.2f}_{k:02d}_{dirn}_T{T:.3f}", "X3", "LJ", T, rho, 2_000_000, 600_000, seed, d, "triangular")
            j.update(step=k, direction=dirn)
            chain.append(j)
        chains.append(chain)

    # X2: discos duros, eta = pi rho / 4
    etas = [0.04, 0.10, 0.16, 0.22, 0.28, 0.34, 0.40, 0.46, 0.52, 0.56, 0.60, 0.63, 0.65, 0.67, 0.69, 0.70, 0.71, 0.72]
    for eta in sorted(etas, reverse=True):
        rho = round(4 * eta / math.pi, 6)
        n = 80_000_000 if eta > 0.65 else 40_000_000
        seed += 1
        jobs.append(base_job(f"X2_HD_eta{eta:.2f}", "X2", "HD", 1.0, rho, n, n // 5, seed,
                             RUNS_EXTRA / "X2_hd_eos" / f"eta{eta:.2f}", "triangular" if rho >= 0.7 else "square", delg=0.01))

    # X1: isotermas LJ
    rhos = [0.02, 0.04, 0.06, 0.08, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70, 0.80, 0.90]
    for T in (0.40, 0.45, 0.60):
        for rho in rhos:
            seed += 1
            jobs.append(base_job(f"X1_LJ_T{T:.2f}_rho{rho:.2f}", "X1", "LJ", T, rho, 30_000_000, 8_000_000, seed,
                                 RUNS_EXTRA / "X1_isotherms" / f"T{T:.2f}" / f"rho{rho:.2f}", lattice_for(rho)))

    # X4: gas diluido
    for T in (1.0, 2.0, 4.0):
        for rho in (0.01, 0.02, 0.04, 0.06, 0.08, 0.12):
            seed += 1
            jobs.append(base_job(f"X4_LJ_T{T:.1f}_rho{rho:.2f}", "X4", "LJ", T, rho, 100_000_000, 10_000_000, seed,
                                 RUNS_EXTRA / "X4_lowdensity" / f"T{T:.1f}" / f"rho{rho:.2f}"))
    return chains, jobs


def flush(path: Path, rows: dict) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HEADERS)
        w.writeheader()
        for k in sorted(rows):
            w.writerow({h: rows[k].get(h, "") for h in HEADERS})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--only", default=None)
    ap.add_argument("--deadline", default="00:40", help="HH:MM, no se lanzan corridas nuevas despues")
    args = ap.parse_args()
    workers = min(args.workers, 10)
    only = {x.strip().upper() for x in args.only.split(",")} if args.only else None
    now = datetime.now()
    hh, mm = map(int, args.deadline.split(":"))
    deadline = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if deadline < now:
        deadline += timedelta(days=1)

    chains, jobs = build()
    chains = [c for c in chains if only is None or c[0]["exp"] in only]
    jobs = [j for j in jobs if only is None or j["exp"] in only]
    total = sum(len(c) for c in chains) + len(jobs)
    RUNS_EXTRA.mkdir(exist_ok=True)
    log_path = RUNS_EXTRA / "sweep_extra.log"
    summary = RUNS_EXTRA / "master_summary.csv"
    rows: dict = {}
    if summary.exists():
        for r in csv.DictReader(summary.open(newline="", encoding="utf-8")):
            rows[(r["exp"], r["pot"], r["T"], r["rho"], r["step"])] = r

    def log(msg: str) -> None:
        line = f"[{time.strftime('%H:%M:%S')}] {msg}"
        print(line, flush=True)
        with log_path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")

    log(f"X1-X4: {total} corridas, {workers} workers, limite {deadline:%H:%M}")
    done = failed = 0

    def handle(name, ok, res):
        nonlocal done, failed
        done += 1
        if ok and isinstance(res, dict):
            rows[(res["exp"], res["pot"], str(res["T"]), str(res["rho"]), str(res.get("step", "")))] = res
            flush(summary, rows)
            log(f"[{done}/{total}] OK {name} acc={res['acceptance']} P={res['P_virial']} psi6={res['psi6_global']:.3f} ({res['elapsed_s']}s)")
        else:
            failed += 1
            log(f"[{done}/{total}] FAIL {name} -> {res}")
        so.update_progress(done, total, f"SIMCON extra {done}/{total} ({name})")

    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(run_chain, c) for c in chains]
        pending = list(jobs)
        active: set = set(futs)
        inflight = len(chains)
        while pending and inflight < workers:
            active.add(ex.submit(run_job, pending.pop(0)))
            inflight += 1
        while active:
            fut = next(as_completed(active))
            active.discard(fut)
            inflight -= 1
            out = fut.result()
            for item in (out if isinstance(out, list) else [out]):
                handle(*item)
            while pending and inflight < workers and datetime.now() < deadline:
                active.add(ex.submit(run_job, pending.pop(0)))
                inflight += 1
        if pending:
            log(f"Limite horario: {len(pending)} corridas sin lanzar")
            failed += len(pending)
    so.finish_progress()
    log(f"=== FIN: {done - failed}/{total} OK, {failed} fallidas/omitidas en {(time.time() - t0) / 60:.1f} min ===")
    plots = so.PROJECT_DIR / "presentacion" / "plots_extra.py"
    if plots.exists():
        r = subprocess.run([sys.executable, str(plots)], cwd=str(plots.parent), capture_output=True, text=True)
        log(f"plots_extra: rc={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}")
    try:
        sys.path.insert(0, r"C:\LIFE_OS")
        from agenda import telegram
        telegram.enviar(f"SIMCON extra terminado: {done - failed}/{total} OK, {failed} fallidas. Informe pendiente.")
    except Exception as ex:
        log(f"telegram: {ex}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
