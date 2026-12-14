# Literatura de Referencia y Base Bibliográfica Verificada (SIMCON 2D)

Este documento recopila la base bibliográfica y los datos científicos rigurosos para el proyecto de simulación Monte Carlo en sistemas bidimensionales (SIMCON). En cumplimiento de la normativa de estilo se evita por completo el uso de punto y coma en la prosa.

---

## 1. Diagrama de fases 2D de Lennard-Jones

El estudio pionero de Berend Smit y Daan Frenkel publicado en *Journal of Chemical Physics* (volumen 94, página 5663, año 1991) estableció mediante simulación por método de Gibbs en ensamble gran canónico la existencia de un equilibrio líquido-vapor genuino en sistemas bidimensionales de Lennard-Jones completo.

- **Punto crítico en 2D (Smit y Frenkel 1991)**: La temperatura crítica reducida es $T_c^* \approx 0.515 \pm 0.002$ y la densidad crítica reducida es $\rho_c^* \approx 0.355 \pm 0.003$.
- **Efecto del truncamiento**: En simulaciones donde el potencial de Lennard-Jones se trunca y desplaza a una distancia de corte finita como $r_c = 2.5\sigma$, las propiedades de coexistencia y el punto crítico se desplazan de forma notable debido a la omisión de las correcciones de cola a larga distancia. El sistema completo requiere integración analítica de las colas energéticas y de presión en coordenadas polares bidimensionales con el factor $\int_{r_c}^{\infty} u(r) 2\pi r \, dr$.
- **Estudios previos**: Los trabajos de Barker, Henderson y Abraham (1981) sentaron las bases sobre la termodinámica de fluidos y sólidos en dos dimensiones mediante teoría de perturbaciones y simulaciones Monte Carlo preliminares.

---

## 2. Datos reales experimentales (Argón monocapa sobre grafito)

Para relacionar los resultados adimensionales de nuestra simulación con un sistema físico real realizamos la correspondencia con una capa monomolecular de argón adsorbido sobre una superficie de grafito basoeléctrico exfoliado.

- Parámetros físicos del argón:
  * Diámetro molecular de colisión $\sigma = 3.405 \, \text{\AA} = 3.405 \times 10^{-10} \, \text{m}$.
  * Profundidad del pozo potencial $\varepsilon/k_B = 119.8 \, \text{K}$ (lo que implica que $\varepsilon \approx 1.654 \times 10^{-21} \, \text{J}$).
- Correspondencia de temperaturas reducidas $T^* = k_B T / \varepsilon$:
  * Para $T^* = 1.0$: la temperatura real es $T = 1.0 \times 119.8 \, \text{K} = 119.8 \, \text{K}$.
  * Para $T^* = 2.0$: la temperatura real es $T = 2.0 \times 119.8 \, \text{K} = 239.6 \, \text{K}$.
  * Para $T^* = 4.0$: la temperatura real es $T = 4.0 \times 119.8 \, \text{K} = 479.2 \, \text{K}$.
- Contexto experimental: El argón bidimensional exhibe una transición de fase entre fase gaseosa, líquida y sólida (hexática) a temperaturas bajas y moderadas. A $T^* = 1.0$ el sistema se sitúa en la región líquida densa o supercrítica dependiendo de la presión superficial, mientras que a $T^* = 4.0$ el comportamiento es claramente gaseoso u homogéneo de alta energía cinética.

---

## 3. Ecuaciones de estado de discos duros 2D

El sistema de discos duros bidimensionales constituye el modelo prototípico para estudiar la física de estados condensados sin fuerzas atractivas. La variable termodinámica clave es la fracción de empaquetamiento superficial $\eta = \pi \rho^* / 4 = \pi N \sigma^2 / (4 A)$. Para nuestra densidad de simulación principal $\rho^* = 0.64$, la fracción de empaquetamiento vale $\eta = \pi \times 0.64 / 4 \approx 0.502655$.

- **Scaled Particle Theory (Helfand, Frisch y Lebowitz 1961)**: Proporciona la expresión analítica clásica para el factor de compresibilidad $Z = \frac{p}{\rho k_B T} = \frac{1}{(1-\eta)^2}$. Evaluado a $\eta = 0.502655$, el resultado numérico es $Z = \frac{1}{(1 - 0.502655)^2} \approx 4.0428$.
- **Ecuación de Henderson (1975)**: Propuso una mejora inspirada en la aproximación de Carnahan-Starling para ajustar los coeficientes viriales conocidos, expresada como $Z = \frac{1 + \frac{1}{8}\eta^2}{(1-\eta)^2}$. Evaluado a nuestra densidad, resulta en $Z = \frac{1 + 0.125 \times (0.502655)^2}{(1 - 0.502655)^2} \approx 4.1705$.
- **Referencia de alta precisión (Kolafa y Rottner 2006)**: Generaron datos de simulación por dinámica molecular de precisión extrema para el fluido de discos duros, estableciendo los valores de referencia para calibrar cualquier ecuación analítica hasta la transición.
- **Transición de fase fluido-hexático-sólido (Bernard y Krauth 2011)**: Demostraron mediante algoritmos de cadena de eventos que la fusión en discos duros ocurre en dos etapas mediadas por una fase hexática intermedia. Las fracciones de empaquetamiento de coexistencia para la transición fluido-hexático son $\eta_{\text{fluid}} \approx 0.700$ y $\eta_{\text{hex}} \approx 0.716$. Como nuestra densidad de trabajo es $\rho^* = 0.64$ ($\eta \approx 0.503$), nos encontramos firmemente en la fase fluida homogénea y lejos de la solidificación.

---

## 4. Discos blandos (WCA) y teoría de perturbaciones

Para evitar el coste computacional y las discontinuidades de las fuerzas infinitas en discos duros puros, Weeks, Chandler y Andersen (1971) desarrollaron una teoría de perturbaciones donde el potencial total se divide en una parte repulsiva de referencia y una parte atractiva.

- **Potencial WCA**: Se obtiene truncando el potencial de Lennard-Jones exactamente en su mínimo $r_c = 2^{1/6}\sigma \approx 1.12246\sigma$ y desplazándolo verticalmente para que sea continuo en cero:
  $$u_{\text{WCA}}(r) = \begin{cases} u_{\text{LJ}}(r) - u_{\text{LJ}}(r_c) & r \le r_c \\ 0 & r > r_c \end{cases}$$
- **Diámetro efectivo de Barker-Henderson**: Permite mapear sistemas de partículas con repulsión blanda hacia un sistema equivalente de esferas o discos duros con un diámetro efectivo dependiente de la temperatura $d_{\text{BH}}(T^*) = \int_0^{\sigma} \left( 1 - \exp\left(-\frac{u(r)}{k_B T}\right) \right) dr$. A temperaturas más altas, las partículas penetran más en la región repulsiva y el diámetro efectivo disminuye ligeramente.

---

## Tabla Resumen para Slide B6 (Real Data & Literature)

| Modelo / Sistema | Parámetro Clave | Valor Teórico / Simulado | Referencia Bibliográfica |
| :--- | :--- | :--- | :--- |
| **Lennard-Jones 2D** | Temperatura crítica $T_c^*$ | $0.515 \pm 0.002$ | Smit y Frenkel (1991) |
| **Lennard-Jones 2D** | Densidad crítica $\rho_c^*$ | $0.355 \pm 0.003$ | Smit y Frenkel (1991) |
| **Argón Real** | Parámetros $\sigma, \varepsilon/k_B$ | $3.405 \, \text{\AA}, 119.8 \, \text{K}$ | Datos experimentales estándar |
| **Discos Duros** | Compresibilidad SPT ($\rho^*=0.64$) | $Z \approx 4.0428$ | Helfand et al. (1961) |
| **Discos Duros** | Compresibilidad Henderson | $Z \approx 4.1705$ | Henderson (1975) |
| **Discos Duros** | Transición Líquido-Hexático | $\eta_l \approx 0.700, \eta_h \approx 0.716$ | Bernard y Krauth (2011) |
