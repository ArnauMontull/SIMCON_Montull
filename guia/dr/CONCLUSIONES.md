# Qué sacamos de los 3 informes de Deep Research (14/12/2026)

Informes completos en esta carpeta (1, 2 y 3). Todas las citas y DOIs principales han sido verificados el 14/12/2026: ver `CITAS_VERIFICADAS.md` (incluida la tabla de 14 puntos de Kolafa y Rottner 2006, comprobada cifra a cifra contra SklogWiki).

## Cambios obligados en la presentación

1. **Tc mal en las diapositivas.** Nuestro LJ está truncado en 2.5 sigma SIN desplazar (`src/mc2D_exp.f90`, `eshift = 0` para `ipot = 1`). Aunque `sample()` sí añade `etail` y `ptail` a los promedios globales de `<U*>/N` y `<P*>`, en una caja NVT única `etail` es constante y se cancela en $\Delta U$ del paso de Metropolis. Por tanto, la separación de fases microscópica dentro de la caja sigue el potencial truncado a 2.5 sigma, cuya Tc es unos 0.46 (Smit y Frenkel 1991 dan 0.459 para 2.5 sigma truncado y desplazado, Ouyang, Xu y Sun 2011 dan 0.457), no 0.515 (eso es el potencial completo). `presentacion/assets.py` usa 0.515 en las líneas 441, 443, 543 y 628.
2. **Por debajo del punto triple.** T* = 0.35 a 0.42 está por debajo del punto triple (unos 0.415 según la literatura citada, Li y Pica Ciamarra 2020 confirman coexistencia gas-sólido en T* = 0.42), así que lo que vemos ahí es coexistencia gas-sólido, no gas-líquido. Nuestros propios datos E1 en T* = 0.40 ya muestran el salto de `psi6_global` de 0.11 (T* = 0.44) a 0.35 (`psi6_local` = 0.59): cúmulos sólidos.
3. **Corrección de cola (fórmula exacta del código `mc2D.f90`/`mc2D_exp.f90`, corrigiendo el factor erróneo de DR1):**
   `U_tail/N = pi * rho * (2/(5*rc^10) - 1/rc^4) = -0.0803 * rho` y `P_tail = pi * rho^2 * (12/(5*rc^10) - 3/rc^4) = -0.2405 * rho^2` a `rc = 2.5 sigma`. Como `P_virial` en `mc2D_exp.f90` ya incluye `P_tail`, en gas diluido (X4) la pendiente `Z - 1` reproduce `B2` del LJ **completo** (con 0.1 % de precisión).

## Validaciones que salen gratis

- Discos duros a eta = 0.5027 (nuestra rho* = 0.64): interpolando la tabla de Kolafa y Rottner 2006 (informe 2) sale
  Z de unos 4.16. Nuestro 4.17 con la parábola coincide. Usar esa tabla de 14 puntos en `x_hd_eos.png`.
- Para eta >= 0.72, la EOS del sólido de Liu 2021 (fórmula en el informe 2).
- El informe 2 confirma el bug: red inicial a alta densidad y delta grande dejan el sistema atrapado.

## Para la comparación con experimentos (informe 3)

Las mejores figuras para poner al lado de una instantánea nuestra: Thorneywork et al. 2017 (Voronoi a 4 densidades) y
2014 (g(r) de discos duros a phi = 0.346, 0.514 y 0.649), y Han et al. 2008 (par de dislocaciones 5-7).
