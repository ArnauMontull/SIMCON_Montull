# Presentación MC 2D: estado (15/12/2026)

**Versión renovada lista para subir a Canva**:
- `presentacion/SIMCON_MC2D_canva.pptx` (`6.1 MB`, 26 slides: **15 principales + 11 backslides `B1–B11`**)
- `presentacion/SIMCON_MC2D.pptx` (`41.2 MB`, copia offline con los 7 vídeos incrustados)
- Previews 1280×720 y hoja de contacto verificada visualmente en `presentacion/preview_slides/contact_sheet.png`
- Se regenera con `analyze_deep.py` + `presentacion/assets.py plots` + `presentacion/plots_extra.py` + `presentacion/deck.py slides`

## Completado el 14/12/2026
- [x] Transcripción dual móvil + PC, re-transcripción en catalán de Leo, comparativa y matriz de mejoras de Elvira en [FEEDBACK_14DIC.md](FEEDBACK_14DIC.md) (incluye nota para Joan sobre LJ Mixtures).
- [x] Motor Fortran extendido `src/mc2D_exp.f90` + `src/make_conf.py` + `verify_physics.py` (sin tocar `src/mc2D.f90` base).
- [x] Campaña profunda `runs_deep/` **134/134 OK (0 fallos)**: `E1` 24 temperaturas $T^* \in [0.35, 4.5]$, `E2` convergencia hasta $10^8$ pasos, `E3` tamaño finito hasta $N=2304$, `E4` mapa de fases gas/líquido/sólido.
- [x] Referencias bibliográficas verificadas en `guia/literatura_referencia.md` y guía Q1–Q4 en `guia/respuestas_preguntas_1_4.md`.
- [x] **12 gráficos en fondo blanco puro** (`300 DPI`) integrados en tarjetas blancas redondeadas, numeración de slides (`2 / 15`..`14 / 15` y `B1`..`B8`), slide `SIMULATION SETUP` (con $\delta^*$ por $T^*$ y aceptación), `FROM 3D TO 2D` ampliada (loops + $g(r)$ + colas 2D), superposición `p_gdr_compare.png`, explicación de fases/picos y **8 backslides** (`SIMCON_MC2D_canva.pptx` 4.76 MB y `SIMCON_MC2D.pptx` 28.68 MB, ambos `zip OK` e inspeccionados visualmente en `preview_slides/contact_sheet.png`).

## Falta (presentación vie 18/12, informe hasta 30/12)
- Importar `SIMCON_MC2D_canva.pptx` en Canva (`canva.com › Subir`), reemplazar los 6 vídeos, copiar brillo Neón (`Ctrl+Alt+C/V`) y ensayar en modo «Presentar» (paso documentado para Claude Code + Haiku en `CPIA-recommender/docs/PLAN_CLAUDE_NOCHE_14DIC.md`, Bloque B).
- Repasar Pregunta 1 en modo «enséñame» con `guia/respuestas_preguntas_1_4.md`.
- Redactar el informe en `report/` después del 18/12 (fecha límite: **30/12**).
- Hacer commit limpio en git (`UPC/SIMCON`) cuando Arnau confirme.
- Canva (14/12/2026): https://www.canva.com/design/DAHduAsexgc/Ppvx10ZDJpvwBdwS9HH10A/edit (23 páginas; vídeos en 1, 4, 7, 9, 10, 12; faltan Neón y notas sin verificar)
- (14/12 20:15) Simulaciones extra en `runs_extra/` (isotermas LJ, Z(eta) de discos duros, histéresis, B2) y bug de discos duros densos con aceptación 0 en `runs_deep/E4_phases/HD_*`. Relevo para Antigravity en `C:\LIFE_OS\RELEVO_AGY_NOCHE_14DIC.md`.
