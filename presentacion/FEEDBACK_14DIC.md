# Feedback de las presentaciones SIMCON (14/12/2026) y hoja de ruta para el 18/12

Este documento resume la auditoría de las grabaciones del 14/12/2026 (`Simcon_movil.m4a` y `2026-12-14 11-13-05.mkv`), analiza las cuatro presentaciones con foco en los criterios y preguntas reales de Elvira, extrae notas prácticas para Joan (LJ Mixtures) y define la matriz priorizada de mejoras para la presentación de Arnau (MC - 2D Systems).

---

## 1. Resumen de la comparativa móvil vs PC

- **Cobertura y desfase**: El audio del móvil (`87.0 min`, `1359` líneas) grabó la sesión completa con los cuatro turnos. La grabación del PC en OBS (`72.5 min`, `684` líneas) arrancó más tarde con un desfase exacto y constante de $\Delta t = t_{\text{móvil}} - t_{\text{PC}} = +2548\text{ s}$ (**+42 min 28 s**), cubriendo desde el tramo final del Q&A de Emma (Turno 2) hasta el final del Turno 4 (`pc 45:09`), seguido de `27 min` sin clase. El detalle completo por turno está en [comparativa_movil_vs_pc.md](file:///C:/LIFE_OS/UPC/SIMCON/transcripciones/2026-12-14/comparativa_movil_vs_pc.md) y la fusión en [consenso_2026-12-14.txt](file:///C:/LIFE_OS/UPC/SIMCON/transcripciones/2026-12-14/consenso_2026-12-14.txt).
- **Recuperación del Turno 3 (Leo, catalán)**: En los volcados iniciales (`movil.txt` y `pc.txt`), Whisper fijó idioma inglés tras los dos primeros ponentes y tradujo fonéticamente el catalán de Leo a inglés incoherente (*Alpsolid*, *CTR-Z*, *FSSG*, *world of Targo*, *rock* por $\rho$). Al recortar el tramo con `ffmpeg` y re-transcribir con `--modelo small --idioma ca` (`leo_movil_ca.txt` y `leo_pc_ca.txt`), se recuperó el contenido técnico íntegro en catalán.
- **Qué aportó cada micrófono**:
  - **Móvil**: Fuente principal indispensable. Único registro de Turno 1 completo y de la exposición de Turno 2. Mucho más limpio en el catalán de Leo y en la voz de Elvira durante los tres primeros turnos.
  - **PC (OBS)**: Respaldo decisivo en la segunda mitad. Salvó el vacío de dos minutos del móvil al inicio del Q&A de Timour (`pc 33:36`–`38:34` frente a `...` en `movil 76:47`–`78:52`), recogió literalmente la crítica de Elvira sobre el desplazamiento $\delta$ en Emma (`pc 04:10`: *"And the delta, the displacement, you didn't show all of that"*), captó el aviso inicial a Timour (*"Did you change my project?"*) y precisó términos clave en el Q&A de Leo (`pc 22:20`: *zona metaestable*, *sòlid sobreescalfat*).

---

## 2. Análisis detallado de los 4 turnos

### Turno 1: Erasmus (EN) — Termostato y Barostato MD en Argón (Berendsen vs Andersen)
- **Timestamps**: Solo móvil. Exposición `03:57`–`11:54`, Q&A `11:57`–`21:22`.
- **Tema presentado**: Dinámica molecular de Argón (`500` átomos, caso base `86 K` y `1 atm`, mismo sistema que la Práctica 2) comparando termostato/barostato de Berendsen ($\lambda$, $\mu$, $\tau_T$, $\tau_P$, compresibilidad $\beta$) frente al termostato estocástico de Andersen, midiendo fluctuaciones, función de autocorrelación de velocidades (VACF) y coeficiente de difusión $D$, además de un barrido $T$–$P$ hasta `5000 atm` donde el barostato colapsa cuando $F > 2$.
- **Qué elogió o valoró Elvira**:
  - Tener **backslides preparadas** con el mapa $T$–$P$ y la gráfica de colapso a alta presión (`movil 15:46`–`15:51`: *"I think that's a good one... Okay. Great"*).
  - La explicación física del compromiso entre métodos: Andersen reproduce bien la distribución canónica de temperaturas, pero destruye la dinámica real (VACF y difusión $D$), mientras que Berendsen preserva la dinámica.
- **Qué criticó o echó en falta**:
  - **Mezcla de unidades** a lo largo de las slides (`14:01`–`14:28`): exigió usar un sistema de unidades consistente en toda la presentación.
  - **Falta de rigor cuantitativo en algunas gráficas** (`14:30`–`14:44`): pidió mejor espaciado y comparación cuantitativa en las figuras de Andersen, no solo cualitativa.
  - **No demostrar fases con $g(r)$** (`18:08`–`18:44`): al afirmar que el sistema estaba en fase sólida a `5000 atm`, Elvira preguntó si lo verificó con $g(r)$ y el alumno admitió que solo calculó $g(r)$ en el caso base.
  - **Parámetros sin justificar respecto a la P2** (`14:52`–`15:25`): cuestionó por qué cambió el paso temporal a `0.001 ps` frente al paso mayor de la Práctica 2.
- **Preguntas reales de Elvira y del público**:
  1. `[11:59]–[12:34]` ¿Cuál es $\tau_T$, qué valor usaste y por qué $\tau_P$ tuvo que ser mucho más pequeño (`0.005 ps`) que $\tau_T$?
  2. `[14:01]–[14:28]` ¿Por qué mezclas unidades reducidas y unidades reales entre diapositivas?
  3. `[14:52]–[15:25]` En la Práctica 2 usamos un paso temporal más grande, ¿por qué elegiste `0.001 ps` aquí?
  4. `[15:52]–[17:51]` (Al mostrar el backslide de colapso) ¿A qué presión explota el código y por qué ocurre físicamente al reducirse $\beta$?
  5. `[18:08]–[18:44]` ¿Comprobaste la fase sólida a `5000 atm` mediante la función de distribución radial $g(r)$?
  6. `[19:06]–[20:10]` ¿Probaste varios valores de $\tau_P$ en los casos extremos o solo en el caso base?
  7. `[20:30]–[21:09]` En conclusión, ¿qué método eliges finalmente para calcular el coeficiente de difusión frente a las fluctuaciones canónicas?

### Turno 2: Emma (EN) — MC NVT 3D en Argón: Red FCC vs BCC ($T^* = 1$ a $4$)
- **Timestamps**: Móvil exposición `23:18`–`33:05`, móvil Q&A `33:39`–`48:29`. PC solo cola del Q&A `00:00`–`06:17` (alucinado hasta `03:20`, útil en `03:21`–`06:05`).
- **Tema presentado**: Simulación MC NVT 3D con potencial de Lennard-Jones para comparar estabilidad y estructura de redes iniciales BCC (`250` átomos, $5^3 \times 2$) y FCC (`256` átomos, $4^3 \times 4$) a temperaturas reducidas $T^* = 1, 2, 3, 4$, con `50 000` ciclos (`10 000` de equilibración + `40 000` de producción). Cálculo de $g(r)$, número de coordinación (`12` en FCC y `14 = 8 + 6` en BCC integrando las dos primeras capas solapadas) y energía por ciclo mostrando un reordenamiento de BCC en los primeros `3000` ciclos a $T^* = 4$.
- **Qué elogió o valoró Elvira**:
  - Explicación sólida del algoritmo de Metropolis, el balance detallado y la lectura física de $g(r)$ (exclusión estérica en $r$ pequeño, ensanchamiento de picos y pérdida de orden de largo alcance al calentar, desplazamiento del primer pico hacia la izquierda por colisiones más energéticas).
- **Qué criticó o echó en falta**:
  - **Ocultar $\delta$ y su tasa de aceptación** (`movil 46:39`, `pc 04:10`): Elvira señaló directamente que no mostró el desplazamiento máximo $\delta$ ni cómo cambia con $T^*$ ni la aceptación.
  - **Falta de comparación directa FCC vs BCC a la misma $T^*$** (`movil 39:40`–`43:00`): criticó que en la slide 7 solo comparase ambas redes en una temperatura y no pusiera figuras superpuestas comparando ambas a $T^* = 4$.
  - **Diferencia de número de átomos y menos ciclos que en la P3** (`33:39`–`37:33`): preguntó por qué `250` vs `256` átomos y por qué `50 000` ciclos frente a los `100 000` de la Práctica 3.
- **Preguntas reales de Elvira y del público**:
  1. `[33:39]–[35:30]` ¿Por qué usaste `250` átomos en BCC y `256` en FCC, y afecta esa diferencia de `6` átomos a la comparación?
  2. `[36:14]–[37:33]` En la Práctica 3 hicimos `100 000` ciclos y tú hiciste `50 000`. ¿Por qué no hiciste más ciclos?
  3. `[37:36]–[39:00]` ¿Cómo elegiste la frecuencia de muestreo (`nsamp`) para evitar correlaciones entre configuraciones?
  4. `[39:40]–[43:00]` ¿Por qué no mostraste en la misma gráfica las curvas de FCC y BCC comparadas a $T^* = 4$?
  5. `[43:53]–[44:00]` ¿Probaste temperaturas más altas para confirmar la transición?
  6. `[44:10]–[44:54]` En el doble pico de $g(r)$ en fase sólida, ¿a qué capas de vecinos corresponde cada pico?
  7. `[45:46]–[47:35]` (`pc 03:21`–`05:13`) Cuando dices que cada ciclo son $N$ intentos, ¿mueves todos los átomos en orden o aleatoriamente? ¿Cuánto vale $\delta$, lo cambias con $T^*$ y qué ocurre si la aceptación es muy baja?

### Turno 3: Leo (Cat) — MC NVT 3D Argón FCC: $g(r)$, $S(k)$, Fusión e Histéresis
- **Timestamps**: Móvil exposición `48:47`–`57:55` (`leo_movil_ca 00:22`–`09:30`), móvil Q&A `58:18`–`65:13` (`leo_movil_ca 09:53`–`16:48`). PC exposición `06:19`–`15:27`, PC Q&A `15:39`–`23:02` (`leo_pc_ca`).
- **Tema presentado**: Simulación MC NVT 3D de Argón desde red FCC (`500` átomos, $5\times 5\times 5$ celdas), con `10 000` sweeps de equilibración ajustando $\delta$ al `50 %` de aceptación y `10^6` pasos de producción. Análisis de $U/N(T^*)$, $g(r)$ y factor de estructura $S(k)$ (picos de Bragg de planos cristalinos y su desaparición entre $T^* = 2.7$ y $2.8$). Además investigó un paper de coexistencia sólido-líquido y ejecutó ciclos de calentamiento (desde FCC) y enfriamiento (desde líquido) con hasta `10–15` millones de pasos, observando un lazo de histéresis.
- **Qué elogió o valoró Elvira**:
  - Agradeció explícitamente la iniciativa de ir más allá del guion contrastando con un artículo de literatura y realizando rampas de calentamiento/enfriamiento (`leo_movil_ca 10:15` *"està bé, gràcies..."*, `leo_pc_ca 12:23` *"Està bé, com a referència..."*).
  - Valoró que distinguiera correctamente entre dinámica molecular real y una secuencia de estados en Monte Carlo.
- **Qué criticó o echó en falta**:
  - **Definición cuantitativa de la transición y dependencia con $\rho$** (`leo_movil_ca 10:19`–`11:29`): cuestionó no haber precisado mejor el punto de transición ni el efecto sistemático de la densidad sobre la temperatura de fusión.
  - **Animación representativa vs simulación real** (`leo_movil_ca 11:48`–`12:12` y `15:19`–`16:06`): preguntó de inmediato si el vídeo era su simulación real o una animación externa, y recordó que en MC los desplazamientos no representan trayectoria temporal física.
  - **Resolución de $S(k)$ y tamaño finito** (`leo_movil_ca 13:27`–`14:40`): analizó las discrepancias entre calcular $S(k)$ por transformada directa de exponenciales frente a hacerlo desde $g(r)$ truncada en $L/2$, donde el tamaño finito impide resolver planos cercanos como `(100)` y `(200)` con `500` átomos.
  - **Interpretación física de la histéresis como metaestabilidad** (`leo_pc_ca 16:10`–`16:19`): subrayó que quedarse atrapado en líquido sobreenfriado o sólido sobrecalentado corresponde a una zona metaestable, no al equilibrio termodinámico.
- **Preguntas reales de Elvira y del público**:
  1. `[leo_movil_ca 10:19]–[11:29]` ¿Por qué no definiste con más precisión la temperatura crítica/de transición y cómo cambia al variar la densidad $\rho$?
  2. `[leo_movil_ca 11:48]–[12:12]` Ese vídeo que muestras, ¿es una simulación tuya real o una animación ilustrativa?
  3. `[leo_movil_ca 13:27]–[14:40]` ¿Por qué cambia $S(k)$ según se calcule con exponenciales directas o desde $g(r)$, y qué efecto tiene el truncamiento en $L/2$ y el número de átomos?
  4. `[leo_movil_ca 15:19]–[16:06]` En la animación, ¿los movimientos entre pasos corresponden a una dinámica real?
  5. `[leo_pc_ca 16:10]–[16:19]` El lazo de histéresis al enfriar desde líquido, ¿indica una fase amorfa/metaestable o falta de pasos de simulación?

### Turno 4: Timour Youmetov (EN) — Binary LJ Mixtures (proyecto asignado a Joan, presentado por error)
- **Timestamps**: Móvil exposición `66:21`–`76:01`, móvil Q&A `76:47`–`85:18`. PC exposición `23:51`–`33:36`, PC Q&A `33:36`–`45:09`.
- **Tema presentado**: Simulación MC de tres mezclas binarias de gases nobles con potencial Lennard-Jones (Ar-Kr, Ar-Ne, Ar-Xe), reglas de mezcla de Lorentz-Berthelot ($\sigma_{AB}$, $\varepsilon_{AB}$), ajuste de $\delta$, correcciones de cola (*tail corrections*), optimización de cálculo de energía de un solo átomo (pasando de `> 30 min` a `~13 s`), funciones de distribución radial parciales y comparación con una tabla de referencia.
- **Qué elogió o valoró Elvira**:
  - **Optimización algorítmica** (`pc 28:44`–`29:14`): pasar de recalcular la energía total $O(N^2)$ en cada intento a actualizar solo la interacción del átomo movido con sus vecinos $O(N)$.
- **Qué criticó o echó en falta**:
  - **Elección incoherente o no justificada de $T$ y presión/densidad** (`pc 33:36`–`34:54`): Elvira le preguntó por qué comparó las mezclas a esas temperaturas y estados tan distintos, y Timour reconoció haber cometido un error de planteamiento.
  - **Falta de detalle cuantitativo y de lectura rigurosa de $g(r)$** (`pc 39:12`–`41:29`): exigió una presentación con mucho más detalle técnico, señalar exactamente dónde $g(r) = 0$ (radio de exclusión por tamaño atómico), la altura y posición de los picos y la jerarquía entre pares (`Ar-Kr`, `Ar-Ar`, `Ar-Ne`).
  - **Conexión entre $\sigma_{AB}$ y los picos de $g(r)$** (`pc 36:13`–`36:52`, `movil 78:54`–`78:58`): le pidió explicar qué es $\sigma_{AB}$ en la tabla y cómo determina físicamente la posición de los picos.
  - **Olvido inicial en la corrección de colas y comparación vaga con la referencia** (`pc 29:17`–`29:55`, `pc 41:19`): recordó que sin *tail corrections* consistentes las energías y presiones no son comparables con la literatura.
- **Preguntas reales de Elvira y del público**:
  1. `[pc 24:19]–[24:29]` *"Did you change my project?"* (al detectar que presentó LJ Mixtures en lugar de su tema asignado).
  2. `[pc 33:36]–[34:54]` ¿Por qué elegiste estas diferencias de temperatura y densidad/presión entre las distintas mezclas?
  3. `[movil 78:54]` / `[pc 36:13]–[36:52]` ¿Qué es $\sigma_{AB}$ en la parte superior de la tabla y cómo se relaciona con el tamaño de los átomos y las gráficas de $g(r)$?
  4. `[pc 37:56]` *"Did you use it?"* (sobre la regla de mezcla / tabla empleada en el código).
  5. `[pc 39:12]–[41:29]` / `[movil 81:52]–[82:22]` En las curvas de $g(r)$ parciales, ¿dónde está el cero a la izquierda, por qué los picos aparecen en `~1.5` o en ese orden de alturas, y recuerdas los valores exactos de la referencia para validarlo?
  6. `[pc 42:16]–[43:55]` ¿Cuál es la jerarquía física entre las interacciones de las tres mezclas y cómo cambia su comportamiento entre fase densa y gas?

---

## 3. Nota útil para Joan (LJ Mixtures)

A partir del Q&A del Turno 4 con Elvira, estos son los puntos exactos que Joan debe blindar antes de su defensa:

1. **Justificar las condiciones $(T, \rho)$ de cada mezcla desde el minuto 1**: Elvira atacó de inmediato por qué se comparaban mezclas en regímenes distintos (`Ar-Kr` fluido denso a baja $T$ / alta $P$ frente a `Ar-Ne` gas a temperatura ambiente y baja $P$). Joan debe mostrar en una tabla clara $(T, \rho, P)$ y explicar **por qué** esas condiciones son físicamente equivalentes o representativas según el diagrama de fases de cada mezcla o la referencia del enunciado.
2. **Explicar Lorentz-Berthelot ($\sigma_{AB}, \varepsilon_{AB}$) y conectarlo directamente con $g_{\alpha\beta}(r)$**: Elvira preguntó por $\sigma_{AB}$ en la tabla y luego exigió señalar en la gráfica de $g(r)$ el punto donde $g_{\alpha\beta}(r) = 0$ (exclusión estérica para $r < \sigma_{\alpha\beta}$) y el desplazamiento de la posición del primer pico ($r_{\text{max}} \approx 2^{1/6}\sigma_{\alpha\beta}$ o $\sim 1.1\sigma_{\alpha\beta}$) según el tamaño del par (`Ne < Ar < Kr < Xe`).
3. **Leer las curvas de $g(r)$ cuantitativamente**: No basta decir "picos altos = líquido, picos planos = gas". Hay que indicar la altura numérica del primer pico, la posición en Å o $\sigma$, el orden esperado de alturas según la profundidad del pozo $\varepsilon_{\alpha\beta}/k_B$ y la densidad, y señalar por qué a $r$ grande $g(r) \to 1$.
4. **Correcciones de cola (*tail corrections*) en mezclas binarias**: Elvira vigiló explícitamente las *tail corrections* para energía y presión en LJ truncado. Joan debe llevar las fórmulas con la composición $x_A, x_B$ (suma ponderada $x_A^2, 2 x_A x_B, x_B^2$ con $\sigma_{\alpha\beta}, \varepsilon_{\alpha\beta}$) y explicar que sin ellas $U$ y $P$ subestiman la atracción a largo alcance.
5. **Validación numérica contra la tabla de referencia**: Elvira preguntó *"Do you remember the reference?"* y pidió comparar lado a lado los resultados de la simulación con los valores de referencia (con error o desviación porcentual). Joan debe poner esa tabla comparativa directamente en la slide o en un backslide.
6. **Optimización $O(N)$ en Metropolis y parámetros ($\delta$, aceptación, `nsamp`)**: Explicar brevemente que calcular solo $\Delta U_i$ del átomo movido reduce cada intento de $O(N^2)$ a $O(N)$ (pasando de `> 30 min` a segundos), y mostrar siempre $\delta$, la tasa de aceptación (`~50 %`), el número de ciclos de equilibración y producción.

---

## 4. Matriz priorizada de mejoras para Arnau (MC - 2D Systems)

Estado actual verificado en el repositorio: `deck.py` contiene **14 slides principales** (`S1` Portada, `S2` The Goal, `S3` Metropolis, `S4` From 3D to 2D, `S5` Reduced Units, `S6` The Lattice Melts, `S7` Lennard-Jones, `S8` Soft Disks, `S9` Hard Disks, `S10` Hard Disks: Pressure, `S11` Three Potentials, `S12` Energy and Pressure, `S13` Conclusions, `S14` Thank You). En `ESTADO.md` Arnau ya previó ampliar con información de parámetros de simulación, cambios 3D a 2D en loops, numeración de slides, gráficas con fondo blanco en Canva y backslides (`B1–B8`), además de contar con `sweep_overnight.py` (`E1–E4`), `literatura_referencia.md` (`B6`) y `respuestas_preguntas_1_4.md` (`B8`).

La propuesta siguiente mapea las mejoras de mayor impacto (ordenadas por prioridad **P0 / P1 / P2** según la frecuencia y dureza de las preguntas de Elvira el 14/12) sobre el salto de **14 a 15 slides principales** (añadiendo una slide dedicada de **Simulation Setup & Parameters** tras `Metropolis` o `From 3D to 2D`), los **8 backslides (`B1–B8`)** y las **notas de orador**.

### 4.1. Mejoras en las 15 slides principales

| Prioridad | Slide (actual `deck.py` -> propuesta 15 slides) | Qué añadir o reforzar específicamente | Por qué según el 14/12 |
| :---: | :--- | :--- | :--- |
| **P0** | **Nueva `S4` (o ampliar `S3`–`S4`): Simulation Setup & Parameters** | Añadir explícitamente: $N = 256$ ($16\times 16$ red cuadrada inicial, $L^* = 20$, $a^* = 1.25$, $\rho^* = 0.64$), $N_{\text{cycl}} = 10^6$ (`10 %` equilibración = `10^5` ciclos), `nsamp`, $\Delta r^* = 0.02$, $r_c = 2.5\sigma$ (LJ) y **$\delta^*$ adaptado por $T^*$ para ~`49–50 %` de aceptación** (`0.44, 0.53, 0.62` $\sigma$ en LJ y `1.65` Å = `0.485` $\sigma$ en HD si $\sigma_{\text{HD}}=3.405$ Å o $\sigma=1$ en HD). | Elvira reprochó a Emma (`pc 04:10`) no mostrar $\delta$ ni aceptación, preguntó por qué `250` vs `256` átomos, por qué `50k` vs `100k` ciclos y por qué `nsamp`. |
| **P0** | **`S4` -> `S5`: From 3D to 2D (Física y Código)** | Mantener $dA = 2\pi r\,dr$ y $1/(2A)$, y añadir en 2 líneas qué cambia en el **código** (`r(2,N)`, bucles `l=1,2`, $\rho = N/L^2$) más las **colas 2D de LJ** ($\int_{r_c}^{\infty} u(r) 2\pi r\,dr$, ausentes en WCA y HD). | Preguntado a Timour (colas) y pedido por Arnau en `ESTADO.md`. Deja claro que el código fue reescrito rigurosamente de P3 a 2D. |
| **P0** | **`S5` -> `S6`: Reduced Units** | Mantener la tabla única y dejar claro que **todo el deck trabaja en unidades reducidas** ($T^*, \rho^*, U^*/N, P^*$), usando la tabla solo como diccionario fijo hacia Argón real ($\sigma = 3.405$ Å, $\varepsilon/k_B = 119.8$ K). | Elvira criticó duramente en Turno 1 (`14:01`) mezclar unidades entre diapositivas. |
| **P0** | **`S7` -> `S8`: Lennard-Jones ($g(r)$)** | En los puntos a la derecha del gráfico, añadir la **identificación física de fase** (`fluido denso` a $T^*=1$, fluido supercrítico/caliente a $T^*=2, 4$, nunca sólido ni gas diluido) y explicar el primer mínimo y la segunda capa ($r \approx 2\sigma$). Cambiar fondo de gráfica a blanco en Canva si se pasa a Canva claro, o mantener contraste alto. | Elvira preguntó a Turno 1 si demostró la fase con $g(r)$, a Emma por las capas de cada pico y a Timour por el cero a la izquierda y alturas. |
| **P0** | **`S11`–`S12` -> `S12`–`S13`: Three Potentials & Energy/Pressure** | Además del vídeo `gdr.mp4`, asegurar que se vea la **comparación directa de $g(r)$ de los 3 potenciales superpuestos** a $T^* = 1$ y a $T^* = 4$ (`p_gdr_compare.png`, ya generada en `assets/` pero ausente en `deck.py`!). En `Energy and Pressure`, comprobar/precisar si a $T^* = 4$ LJ y WCA realmente coinciden en $g(r)$ y mencionar explícitamente que atracción solo reduce $U^*$ y $P^*$. | Elvira recriminó a Emma (`movil 39:40`) NO mostrar la comparación directa de sistemas en la misma gráfica a alta $T^*$. `p_gdr_compare.png` resuelve esto al instante. |
| **P1** | **`S6` & `S11` -> `S7` & `S12`: Vídeos (`melting.mp4`, `gdr.mp4`)** | Añadir un rótulo visual discreto en la slide (no solo en notas): `"Real MC data — sweeps (no physical time)"`. | Elvira preguntó a Leo (`leo_movil_ca 11:48` y `15:19`) si la animación era simulación real y si representaba dinámica temporal. |
| **P1** | **`S10` -> `S11`: Hard Disks: Pressure** | Aclarar en 1 línea el método de extrapolación en contacto (`parábola en 1 < r/σ < 1.2 -> g(σ⁺) = 3.15 -> Z = 4.17`) frente a la recta (`4.06`) y citar `Henderson (1975)` junto a `SPT (4.04)`. | Elvira exige validación numérica frente a literatura/referencia exacta (`pc 41:19`, `leo_movil_ca 10:15`). |
| **P1** | **Todas (`S1`–`S15`): Numeración visible** | Añadir número de slide visible en la esquina inferior derecha (`1 / 15` .. `15 / 15`). | Pedido en `ESTADO.md` y facilita que Elvira anote qué slide comentar en el Q&A (como hizo citando "slide 7" a Emma). |
| **P2** | **`S13` -> `S14`: Conclusions** | Añadir una cuarta conclusión breve o integrar en el punto 1 que a $\rho^* = 0.64$ y $T^* \ge 1$ el sistema es un **fluido homogéneo sin transición sólido-líquido** (coherente con Smit & Frenkel 1991 y Bernard & Krauth 2011). | Responde de antemano a las preguntas sobre diagrama de fases y qué fase simula Arnau. |

### 4.2. Diseño de los 8 backslides (`B1–B8`)

Siguiendo las referencias ya presentes en `guia/` (`B6` y `B8`) y los experimentos de `sweep_overnight.py` (`E1–E4`), esta distribución cubre el 100 % de las preguntas de Elvira observadas el 14/12:

| Backslide | Título propuesto | Contenido concreto que debe incluir | Pregunta de Elvira que responde |
| :---: | :--- | :--- | :--- |
| **`B1`** | **MC Tuning: $\delta^*$, Acceptance & Sampling** | Tabla/curva de $\delta^*$ ajustado por $T^*$ (`1.50, 1.82, 2.11` Å en LJ), aceptación resultante (`49.1 %, 49.3 %, 49.9 %`), definición de ciclo MC ($N=256$ intentos aleatorios), `nsamp` y serie temporal de $U^*/N$ en equilibración (`10^5` ciclos). | *"You didn't show delta"*, *"Every cycle is N attempts?"*, *"How did you choose nsamp?"* (Turno 2, Emma). |
| **`B2`** | **From 3D to 2D: Code Loops & Tail Corrections** | Fragmentos limpios de `mc2D.f90` mostrando `r(2,N)`, bucles `l=1,2`, imagen mínima en 2D, densidad $\rho = N/L^2$, y las expresiones analíticas de `etail` y `ptail` en 2D para LJ ($r_c=2.5\sigma$) frente a cero en WCA/HD. | Cambios mecánicos vs físicos 3D->2D (`ESTADO.md`) y olvido de *tail corrections* (Turno 4, Timour). |
| **`B3`** | **Direct $g(r)$ Comparison (`p_gdr_compare`) & Peak Shells** | Los dos paneles de `p_gdr_compare.png` (LJ vs WCA vs HD a $T^*=1$ y a $T^*=4$), anotando el radio de exclusión ($g=0$ para $r < r_{\min}$), altura de picos de cada potencial y correspondencia con capas de vecinos ($r \approx \sigma, 2\sigma$). | *"Why no figure comparing both at T*=4?"* (Turno 2) y *"zero value on the left / peak hierarchy"* (Turno 4). |
| **`B4`** | **Fine $T^*$ Scan (`E1`: $T^* = 0.35 \dots 4.50$)** | Curvas finas de $U^*(T^*)/N$ y $P^*(T^*)$ para LJ y WCA desde `sweep_overnight.py` (`E1`), mostrando dónde empieza a aparecer condensación/coexistencia por debajo de $T_c^* \approx 0.515$ y la transición suave hacia régimen térmico alto. | Pregunta de fases y barrido fino en $T^*$ (Turnos 2 y 3). |
| **`B5`** | **Convergence & Finite Size (`E2` & `E3`)** | Resultados de `E2` (`ncycl` de `10^5` a `10^8`, barras de error por bloques) y `E3` ($N = 64 \dots 2304$ a $\rho^* = 0.64$), demostrando que $N=256$ y `10^6` ciclos ya convergen dentro de la incertidumbre estadística. | *"Why 50k instead of 100k cycles?"*, *"Does N=250 vs 256 matter?"* (Turno 2) y error de caja finita $L/2$ (Turno 3). |
| **`B6`** | **Real Data & Literature** *(ya estructurado en `guia/literatura_referencia.md`)* | Tabla comparativa con Smit & Frenkel (1991) ($T_c^* = 0.515$, $\rho_c^* = 0.355$), Argón experimental ($\sigma = 3.405$ Å, $\varepsilon/k_B = 119.8$ K), SPT Helfand et al. (`Z = 4.0428`), Henderson (`Z = 4.1705`) y Bernard & Krauth (`\eta_l = 0.700`). | *"Do you remember the reference?"* (Turno 4) y validación de literatura (Turno 3). |
| **`B7`** | **2D Phase Map (`E4`: $\rho^* = 0.05 \dots 0.98$)** | Curvas $g(r)$ en los tres regímenes (`gas` $\rho^*=0.05\text{–}0.10$, `fluido` $\rho^*=0.64$, `cristal triangular` $\rho^* \ge 0.85$) demostrando visualmente con $g(r)$ cómo cambia de gas a líquido y a sólido hexagonal con picos largos. | *"Did you check solid phase with g(r)?"* (Turno 1) y *"how do you justify gas vs liquid?"* (`ESTADO.md`). |
| **`B8`** | **Assignment Questions Q1–Q4** *(ya estructurado en `guia/respuestas_preguntas_1_4.md`)* | Tabla resumen y deducciones clave de Q1 ($dA=2\pi r\,dr$, virial $1/(2A)$, factor 2 en histograma), Q2 (unidades reducidas), Q3 (corte WCA en $2^{1/6}\sigma$ + $\varepsilon$) y Q4 (Metropolis HD independiente de $T^*$). | Preguntas teóricas directas del enunciado SIMCON durante el tribunal. |

### 4.3. Mejoras en las notas de orador (`speaker notes`)

Para cada bloque del discurso de Arnau, las notas de orador deben incluir estas frases defensivas breves en inglés:
1. **Unidades desde `S2`/`S6`**: *"All results are shown in reduced units where sigma and epsilon equal one, and the conversion table to real argon is fixed across the whole talk."*
2. **Definición exacta de ciclo MC en `S3` y `S4`**: *"Each Monte Carlo cycle consists of N = 256 random single-atom trial displacements. We tune the maximum step delta during equilibration to keep acceptance near 50 percent, increasing delta with temperature from about 0.44 to 0.62 sigma."*
3. **Ausencia de tiempo en vídeos (`S7`, `S12`)**: *"These animations come directly from our real Fortran simulation configurations, not external cartoons. Still, Monte Carlo has no physical time: every frame is just a sequence of equilibrium sweeps."*
4. **Identificación de fase por $g(r)$ (`S8`, `S12`)**: *"At density 0.64 and T star between 1 and 4 we are always in the homogeneous fluid phase, well above the 2D critical temperature 0.515 and well below the freezing packing fraction 0.70. Notice g(r) starts at zero due to core exclusion, peaks near one sigma, and decays to one, ruling out crystalline long-range order."*
5. **Lectura comparativa de los tres potenciales (`S9`–`S13`)**: *"At fixed density and T star equal to 1, Lennard-Jones and soft disks share almost the same first-shell structure because short-range repulsion sets the packing, while the attractive tail mainly lowers energy and pressure from 2.77 down to 1.14."*
6. **Validación de discos duros (`S11`)**: *"Because the hard-disk potential has infinite slope at contact, the virial reduces to the contact value g at sigma plus. Extrapolating with a parabola between 1 and 1.2 sigma gives 3.15, yielding Z = 4.17 in exact agreement with Henderson."*

### 4.4. Top 8 de mejoras críticas (resumen ejecutivo)

1. **Añadir slide/bloque de parámetros de simulación ($\delta^*$, aceptación ~`50 %`, `N=256`, `10^6` ciclos, `nsamp`)** para blindar la crítica más repetida de Elvira en Turno 2.
2. **Incluir la comparación directa de $g(r)$ superpuesta (`p_gdr_compare.png`, $T^*=1$ y $T^*=4$)** en las slides principales o `B3`, evitando el fallo de Emma de no comparar sistemas juntos a alta $T^*$.
3. **Justificar siempre la fase (fluido denso vs gas vs sólido) mediante $g(r)$ y diagrama de fases de literatura (`Smit & Frenkel 1991`, `Bernard & Krauth 2011`)**, cubriendo la crítica de Turno 1 y Turno 3.
4. **Mantener consistencia estricta de unidades reducidas** en todas las gráficas y slides, dejando Argón real en una única tabla diccionario (crítica directa de Elvira en Turno 1).
5. **Explicar explícitamente en código y física el paso 3D -> 2D (`r(2,N)`, `1/(2A)`, `2*pi*r*dr` y colas 2D de LJ vs cero en WCA/HD)**, respondiendo a Turno 4 y a `ESTADO.md`.
6. **Declarar en slide y voz que los vídeos son datos reales de `mc2D.f90` pero MC no tiene tiempo físico** (pregunta directa de Elvira a Leo en Turno 3).
7. **Preparar los 8 backslides (`B1–B8`)** apoyados en `sweep_overnight.py` (`E1–E4`) y `guia/` (`B6` literatura y `B8` Q1–Q4), replicando el acierto del Turno 1 que Elvira elogió (*"that's a good one"*).
8. **Numerar las 15 slides principales y asegurar gráficas con lectura cuantitativa clara** (cero de exclusión a la izquierda, posición/altura de picos, barras o valores de error y fondo legible de alto contraste en Canva).
