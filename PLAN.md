# Plan: MC - 2D Systems (presentación 18/12/2026, Elvira)

Enunciado: `../enunciados/project_MC-2D-systems.pdf`. Base: `P3/mcnvt.f90` (MC NVT 3D con LJ).
Arnau lo programa; Claude guía y revisa.

## Pasos
1. [x] Copiar `P3/mcnvt.f90` aquí y pasarlo a 2D: `r(2,·)`, bucles `l=1,2`, PBC en x e y, `rho = N/L**2`.
2. [x] Red cuadrada inicial: N=256 → 16×16. Con ρ*=0.64, L* = sqrt(256/0.64) = 20 y a* = 20/16 = 1.25.
3. [x] Cambios físicos 2D: g(r) con anillo `π[(r+dr)² − r²]`, virial con `1/(2A)` en vez de `1/(3V)`,
       colas de U y P rehechas con la integral en 2D (`∫ u(r) 2πr dr`).
4. [x] LJ a T* = 4, 2, 1: U*, P*, g(r). Comparar con la figura del enunciado.
5. [x] Discos blandos (WCA): rc = 2^(1/6), U+ε, sin colas.
6. [x] Discos duros: solape → rechazo, si no → aceptar. P desde g(σ⁺).
7. [ ] Preguntas 1-4 del enunciado + informe (skill simcom-lab-report) + presentación.
   Presentación hecha en Canva: ver `presentacion/ESTADO.md`.

## Estructura (4/12/2026)
- `src/`: `mc2D.f90` (ipot 1 = LJ, 2 = discos blandos, 3 = discos duros; línea 6 de `mc-lj.data`),
  `square_conf.f90` (red inicial), `mc-lj.data`, `mc-conf.data`, `chdir_to_code.inc`.
- `run.py`: las 7 simulaciones (LJ y WCA a T* = 1, 2, 4; HD) en `runs/<pot>/T<T*>/` y `runs/summary.csv`.
- `plots.py`: todas las figuras en `figures/`.

