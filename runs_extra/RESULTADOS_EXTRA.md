# Resultados de la campaña extra SIMCON (X1–X4)

Campaña ejecutada el 14–15/12/2026 con `sweep_extra.py` sobre `src/mc2D_exp.f90` (N = 256, Metropolis NVT, 10 workers en paralelo). Todas las simulaciones finalizaron sin errores: **144/144 OK** en 245,5 min, con tasas de aceptación entre 0,207 y 0,964 (umbral mínimo de rechazo `MIN_ACCEPTANCE = 0,05`).

Las cuatro figuras generadas por [plots_extra.py](../presentacion/plots_extra.py) se encuentran en `presentacion/assets/` (`x_isotermas.png`, `x_hd_eos.png`, `x_histeresis.png` y `x_gas_boltzmann.png`), y las figuras principales afectadas de [assets.py](../presentacion/assets.py) (`p_UP.png`, `p_phase_diagram.png`, `p_phases_3regimes.png`, `p_fine_T_Cv.png` y `p_literature_hd_wca.png`) se han actualizado con estos datos y con las citas verificadas de [CITAS_VERIFICADAS.md](../guia/dr/CITAS_VERIFICADAS.md).

## Resumen por experimento

| Experimento | Sistema y rango | Corridas | Pasos por corrida | Aceptación | Resultado clave |
|---|---|---:|---:|---|---|
| **X1** (`x_isotermas.png`) | LJ 2D, $T^* \in \{0.40, 0.45, 0.60\}$, 18 densidades $\rho^* \in [0.02, 0.90]$ | 54/54 | $3 \times 10^7$ | 0,207 – 0,778 | $T^* = 0.60$ es monótona (supercrítica), $T^* = 0.45$ forma bucle de van der Waals ($P_{\min}^* = -0.0566$), y $T^* = 0.40$ cae bajo el punto triple ($P_{\min}^* = -0.2086$, cúmulos sólidos con $\psi_6 = 0.607$ ya en $\rho^* = 0.80$) |
| **X2** (`x_hd_eos.png`) | Discos duros, 18 fracciones $\eta \in [0.04, 0.72]$ | 18/18 | $4\text{--}8 \times 10^7$ | 0,461 – 0,846 | `Z_quad` reproduce Kolafa y Rottner (2006) con error 0,04–1,7 % en todo el fluido, forma meseta en $\eta \in [0.70, 0.71]$ y enlaza con la EOS sólida de Liu (2021) en $\eta = 0.72$ (10,153 frente a 10,034) mientras $\psi_6$ salta de 0,089 a 0,791 |
| **X3** (`x_histeresis.png`) | LJ 2D, rampas encadenadas $T^* = 0.25 \leftrightarrow 1.00$ en $\rho^* \in \{0.85, 0.92\}$ | 54/54 | $2 \times 10^6$ | 0,477 – 0,550 | Histéresis térmica clara en $\rho^* = 0.85$: funde al calentar en $T^* \approx 0.83$ y recristaliza al enfriar en $T^* \approx 0.71$ ($\Delta T^* \approx 0.12$). En $\rho^* = 0.92$ el sólido resiste hasta $T^* = 1.00$ ($\psi_6 \ge 0.722$) |
| **X4** (`x_gas_boltzmann.png`) | LJ 2D diluido, $T^* \in \{1, 2, 4\}$, 6 densidades $\rho^* \in [0.01, 0.12]$ | 18/18 | $10^8$ | 0,529 – 0,964 | Las pendientes de $Z - 1$ en $\rho^* \le 0.04$ (-1,028, +0,354, +0,888) reproducen el $B_2(T^*)$ analítico del LJ completo (-1,074, +0,351, +0,871), acotando la temperatura de Boyle entre $T^* = 1$ y $T^* = 2$ |

## Física y contraste con literatura

### X1: Isotermas LJ 2D, $T_c^*$ y punto triple

En `src/mc2D_exp.f90` el potencial LJ está truncado en $r_c = 2.5\sigma$ sin desplazamiento (`eshift = 0`). Aunque `sample()` suma las correcciones de cola globales `etail` y `ptail` a las medias de energía y presión, en una caja NVT única `etail` es constante y se cancela en $\Delta U$ dentro del paso de Metropolis. Por ello, la separación de fases microscópica responde al potencial truncado en $2.5\sigma$, cuya temperatura crítica es $T_c^* \approx 0.46$ (Smit y Frenkel 1991 obtienen $0.459 \pm 0.001$ para truncado y desplazado, Ouyang et al. 2011 dan $0.457$, frente a $0.515 \pm 0.002$ del potencial completo).

Las tres isotermas de X1 confirman directamente esta posición del punto crítico y del punto triple ($T_t^* \approx 0.415$, Li y Pica Ciamarra 2020):

| $T^*$ | Régimen | $P_{\min}^*$ (densidad) | $P^*(\rho^* = 0.90)$ | $\psi_6(\rho^* = 0.80)$ | $\psi_6(\rho^* = 0.90)$ |
|---:|---|---:|---:|---:|---:|
| 0.40 | Bajo punto triple (gas–sólido) | -0.2086 ($\rho^* = 0.80$) | 1.764 | 0.607 | 0.875 |
| 0.45 | Subcrítico (justo bajo $T_c^*$) | -0.0566 ($\rho^* = 0.70$) | 2.137 | 0.296 | 0.858 |
| 0.60 | Supercrítico ($> T_c^*$) | +0.0111 ($\rho^* = 0.02$) | 3.201 | 0.012 | 0.826 |

En $T^* = 0.40$, además de cristalizar antes en densidad, el orden orientacional ya alcanza $\psi_6 = 0.15\text{--}0.21$ en la zona intermedia $\rho^* \in [0.15, 0.40]$, compatible con cúmulos cristalinos en coexistencia gas–sólido más que con gotas líquidas.

### X2: Ecuación de estado de discos duros y transición fluido–hexático–sólido

La extrapolación parabólica `Z_quad` corrige la subestimación sistemática de la recta `Z_lin` (que llega al 10 % a alta densidad por la curvatura positiva de $g(r)$ en $r \to \sigma^+$) y sigue de forma cuantitativa la tabla de referencia de Kolafa y Rottner (2006) en el fluido y la EOS sólida de Liu (2021) tras la transición:

| $\eta$ | $\rho^*$ | Aceptación | $Z_{\text{lin}}$ | $Z_{\text{quad}}$ | Henderson (1975) | Kolafa y Rottner (2006) | Liu (2021) | $\psi_6$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.04 | 0.0509 | 0.846 | 1.083 | 1.083 | 1.085 | — | — | 0.026 |
| 0.10 | 0.1273 | 0.639 | 1.236 | 1.240 | 1.236 | — | — | 0.008 |
| 0.16 | 0.2037 | 0.521 | 1.423 | 1.425 | 1.422 | — | — | 0.017 |
| 0.22 | 0.2801 | 0.533 | 1.646 | 1.643 | 1.654 | — | — | 0.018 |
| 0.28 | 0.3565 | 0.509 | 1.940 | 1.939 | 1.948 | — | — | 0.034 |
| 0.34 | 0.4329 | 0.526 | 2.311 | 2.320 | 2.329 | 2.333 | — | 0.019 |
| 0.40 | 0.5093 | 0.509 | 2.808 | 2.834 | 2.833 | 2.835 | — | 0.012 |
| 0.46 | 0.5857 | 0.506 | 3.441 | 3.497 | 3.520 | 3.521 | — | 0.031 |
| 0.52 | 0.6621 | 0.495 | 4.339 | 4.451 | 4.487 | 4.480 | — | 0.100 |
| 0.56 | 0.7130 | 0.492 | 5.116 | 5.302 | 5.368 | 5.351 | — | 0.054 |
| 0.60 | 0.7639 | 0.461 | 6.086 | 6.404 | 6.531 | 6.494 | — | 0.116 |
| 0.63 | 0.8021 | 0.472 | 7.005 | 7.479 | 7.667 | 7.549 | — | 0.050 |
| 0.65 | 0.8276 | 0.490 | 7.695 | 8.322 | 8.594 | 8.414 | — | 0.192 |
| 0.67 | 0.8531 | 0.483 | 8.434 | 9.201 | 9.698 | 9.361 | — | 0.086 |
| 0.69 | 0.8785 | 0.481 | 9.048 | 9.763 | 11.025 | — | — | 0.089 |
| 0.70 | 0.8913 | 0.537 | 9.138 | 9.761 | 11.792 | — | — | 0.466 |
| 0.71 | 0.9040 | 0.522 | 9.472 | 10.076 | 12.640 | — | — | 0.662 |
| 0.72 | 0.9167 | 0.553 | 9.751 | 10.153 | 13.582 | — | 10.034 | 0.791 |

El salto abrupto de $\psi_6$ de 0.089 ($\eta = 0.69$) a 0.466 ($\eta = 0.70$), 0.662 ($\eta = 0.71$) y 0.791 ($\eta = 0.72$), acompañado del aplanamiento de $Z$ en $9.76\text{--}10.15$, coincide con la ventana de coexistencia fluido–hexático $\eta \in [0.700, 0.716]$ de Bernard y Krauth (2011).

### X3: Histéresis de fusión y congelación

En $\rho^* = 0.85$, el calentamiento mantiene el cristal hasta $T^* = 0.769$ ($\psi_6 = 0.738$) y funde de golpe en $T^* = 0.827$ ($\psi_6 = 0.329$, mínimo $0.229$ en $T^* = 1.00$). Al enfriar, el fluido se sobreenfría hasta $T^* = 0.769$ ($\psi_6 = 0.481$) y solo recupera orden alto entre $T^* = 0.712$ ($\psi_6 = 0.531$) y $T^* = 0.654$ ($\psi_6 = 0.657$). En $\rho^* = 0.92$, la temperatura de fusión queda por encima de $T^* = 1.00$ ($\psi_6 \ge 0.722$ en toda la rampa), y el recocido al bajar de nuevo a $T^* = 0.25$ relaja ligeramente la energía inicial en unos $0.02\,\varepsilon$ por átomo respecto a la red inicial estirada en caja cuadrada.

### X4: Límite de gas diluido y segundo coeficiente del virial $B_2(T^*)$

Como `mc2D_exp.f90` suma `ptail = pi * rho^2 * (12/(5*rc^10) - 3/rc^4) = -0.2405 * rho^2` al virial truncado en $r_c = 2.5\sigma$, la integral del virial más `ptail/T` en el límite $\rho^* \to 0$ coincide al 0,1 % con el $B_2(T^*)$ del potencial LJ **completo** (-1.0719 frente a -1.0735 en $T^* = 1$, +0.3511 frente a +0.3507 en $T^* = 2$, +0.8715 frente a +0.8714 en $T^* = 4$). Los datos MC de X4 lo confirman:

| $T^*$ | $B_2$ analítico (LJ completo) | Pendiente MC ($\rho^* \le 0.04$) | $Z - 1$ en $\rho^* = 0.01$ | $Z - 1$ en $\rho^* = 0.04$ | Desviación positiva en $\rho^* = 0.12$ ($B_3 \rho^2$) |
|---:|---:|---:|---:|---:|---:|
| 1.0 | -1.0735 | -1.0283 | -0.01007 ± 0.00069 | -0.04193 ± 0.00177 | -0.0994 (frente a -0.1288 lineal) |
| 2.0 | +0.3507 | +0.3540 | +0.00267 ± 0.00047 | +0.01485 ± 0.00100 | +0.0636 (frente a +0.0421 lineal) |
| 4.0 | +0.8714 | +0.8876 | +0.00859 ± 0.00037 | +0.03574 ± 0.00093 | +0.1216 (frente a +0.1046 lineal) |

El cambio de signo de $B_2$ entre $T^* = 1$ (atracciones dominantes) y $T^* = 2$ (repulsiones dominantes) acota directamente la temperatura de Boyle del LJ 2D.

## Corrección del bug de red inicial y revisión de código

1. **Bug detectado en `runs_deep/E4_phases/`:** la antigua red triangular de `src/make_conf.py` generaba solapes iniciales ($d_{\min} < 1.0\sigma$) a $\rho^* \ge 0.85$. En discos duros (`E4_phases/HD_T1.00/rho0.85..0.98`) bloqueó por completo la aceptación (`acc = 0.0`) y congeló la red inicial en un $\psi_6 = 0.7529$ espurio. En `LJ_T0.45/rho0.98`, la energía inicial arrancó en $+4.47$ y seguía derivando de $-2.49$ a $-2.78$ durante toda la producción (produciendo un $C_v^{\text{ex}} = 5.79$ artificial).
2. **Solución verificada en `make_conf.py` y `sweep_overnight.py`:** la red triangular desplazada medio paso garantiza $d_{\min} = \sigma/\sqrt{\rho^*} > \sigma$ para todo $\rho^* < 1$ en $N = 256$ (y lanza `ValueError` si `hard=True` detecta cualquier $d_{\min} < 1$). Además, `sweep_overnight.py` exige `acceptance >= 0.05` para dar por válida una corrida. En `runs_extra`, las 18 corridas de discos duros hasta $\eta = 0.72$ ($\rho^* = 0.9167$) corrieron con `acc` entre 0.461 y 0.846.
3. **Auditoría de `sweep_extra.py`, `plots_extra.py`, `assets.py` y `anim/rampa_temperatura.py`:**
   - `sweep_extra.py`: fórmula `Cv_ex = N * Var(U*/N) / T*^2` verificada contra la salida por átomo de `energy-mc.dat`. Reanudación y claves CSV consistentes.
   - `plots_extra.py`: corregido `TC_CUT = 0.46` (y `TT_TR = 0.415`), añadida la tabla verificada de Kolafa y Rottner (2006) y la EOS sólida de Liu (2021), añadida ampliación de coexistencia en `x_isotermas.png`, e invertidas las curvas de `x_gas_boltzmann.png` para comparar `P_virial` (con `ptail`) contra el $B_2$ del LJ completo.
   - `assets.py`: sustituidas todas las referencias a `0.515` por `0.46`, retirado `LJ_T0.45/rho0.98` en favor del sólido equilibrado de 30M pasos `X1/T0.45/rho0.90` en `p_phases_3regimes.png`, actualizado `p_literature_hd_wca.png` con los 18 puntos de X2 y verificadas todas las figuras sin solapes.
   - `anim/rampa_temperatura.py`: completados los 303 tramos y renderizado `anim/out/fusion_congelacion.mp4` (más copia ligera 720p de 11,3 MB en `presentacion/assets/fusion_congelacion.mp4`), ajustado el margen inferior para separar la barra de color del rótulo amarillo y limpiado código muerto.
