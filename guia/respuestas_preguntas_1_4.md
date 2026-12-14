# Guía de Respuestas y Resolución Paso a Paso (Preguntas 1 a 4)

Este documento detalla la resolución teórica y analítica para las Preguntas 1 a 4 del proyecto SIMCON sobre simulaciones Monte Carlo en sistemas bidimensionales. En cumplimiento de la normativa de estilo no se utiliza ningún punto y coma en los textos explicativos.

---

## Pregunta 1: Función de distribución radial y presión virial en 2D

### 1a Elemento de área y función de distribución radial $g(r)$ en dos dimensiones
En un sistema tridimensional el elemento de cáscara es esférico y vale $4\pi r^2 dr$. En dos dimensiones las partículas se mueven en un plano y la geometría cambia por completo.

- **Elemento de área anular**: Si consideramos una partícula en el origen, la probabilidad de encontrar otra centro a una distancia comprendida entre $r$ y $r+dr$ se calcula sobre un anillo circular de radio $r$ y grosor $dr$. El área de este anillo diferencial es:
  $$dA = \pi (r + dr)^2 - \pi r^2 = \pi (r^2 + 2r dr + (dr)^2) - \pi r^2 \approx 2\pi r dr$$
- **Definición de $g(r)$**: La función de distribución radial en 2D relaciona la densidad local de partículas a una distancia $r$ respecto a una partícula central con la densidad global media $\rho = N / A$. Se define formalmente como:
  $$g(r) = \frac{1}{2\pi r \rho N} \left\langle \sum_{i} \sum_{j \neq i} \delta(r - |\mathbf{r}_i - \mathbf{r}_j|) \right\rangle$$
  Esta función mide cuánto se desvía la estructura local del sistema respecto a un gas ideal bidimensional donde $g(r) = 1$ para todo $r$.

### 1b Deducción de la presión virial en dos dimensiones
El teorema del virial relaciona la presión del sistema con las fuerzas intermoleculares y las posiciones de las partículas. En tres dimensiones el volumen es $V$ y el factor geométrico del virial es $1/(3V)$. En dos dimensiones trabajamos con el área superficial $A$ en lugar del volumen.

- **Ecuación del virial en coordenadas 2D**: Partimos de la identidad virial general para sistemas de $N$ partículas confinadas en un área $A$:
  $$p A = N k_B T - \frac{1}{2} \left\ \sum_{i} \sum_{j \neq i} \mathbf{r}_{ij} \cdot \mathbf{f}_{ij} \right\rangle$$
  donde $\mathbf{r}_{ij} = \mathbf{r}_i - \mathbf{r}_j$ es el vector distancia entre la partícula $i$ y la partícula $j$, y $\mathbf{f}_{ij} = -\nabla u(r_{ij})$ es la fuerza conservativa ejercida por $j$ sobre $i$.
- **Factor geométrico superficial**: Al proyectar la fuerza radial sobre las dos dimensiones espaciales disponibles en el plano, el promedio espacial sobre las direcciones angulares introduce exactamente el factor $1/(2A)$ en lugar de $1/(3V)$. Dividiendo por $N k_B T$ obtenemos la expresión final del factor de compresibilidad $Z$:
  $$Z = \frac{p A}{N k_B T} = 1 - \frac{1}{2N k_B T} \left\langle \sum_{i=1}^{N} \sum_{j > i}^{N} r_{ij} \frac{du(r_{ij})}{dr_{ij}} \right\rangle$$
- **Forma integral con $g(r)$**: Utilizando la densidad superficial $\rho = N/A$ y la función de distribución radial, la contribución de la presión virial se expresa como una integral sobre el plano:
  $$Z = 1 - \frac{\pi \rho}{2 k_B T} \int_0^{\infty} \frac{du(r)}{dr} g(r) r^2 dr$$

### 1c Histogramas y normalización en el cálculo numérico
Durante la simulación por Monte Carlo acumulamos las distancias intermoleculares en un histograma discretizado en celdas de anchura $\Delta r$.

- **Conteo por pares**: Cada vez que evaluamos la distancia entre la partícula $i$ y la partícula $j$ dentro de la caja de simulación, la distancia pertenece a un contenedor o bin específico. Como la interacción es simétrica y recorremos todos los pares distintos $j > i$, cada par aporta exactamente dos cuentas al contador total del anillo correspondiente (o se registra una vez sumando simétricamente el par orientado).
- **Normalización estricta**: Para que el histograma converja correctamente a la función de distribución radial $g(r)$, el número de cuentas acumuladas en el contenedor de radio $r_k$ con anchura $\Delta r$ debe dividirse por el área efectiva del anillo anular correspondiente a ese contenedor, multiplicando además por la densidad superficial global y el número total de configuraciones muestreadas.

---

## Pregunta 2: Unidades reducidas y correspondencia con el Argón real

Las simulaciones de dinámica y Monte Carlo se ejecutan de forma adimensional escalando todas las magnitudes físicas respecto a los parámetros del potencial de Lennard-Jones $\sigma$ y $\varepsilon$.

- **Transformación de longitudes**: Las coordenadas espaciales y las dimensiones de la caja se expresan como $r^* = r / \sigma$.
- **Transformación de energías y temperaturas**: La energía potencial y la temperatura se reducen como $U^* = U / \varepsilon$ y $T^* = k_B T / \varepsilon$.
- **Mapeo con el Argón real**: Tomando los valores experimentales estándar para el argón ($\sigma = 3.405 \, \text{\AA}$ y $\varepsilon / k_B = 119.8 \, \text{K}$):
  * Para $T^* = 1.0$: la temperatura absoluta es $119.8 \, \text{K}$.
  * Para $T^* = 2.0$: la temperatura absoluta es $239.6 \, \text{K}$.
  * Para $T^* = 4.0$: la temperatura absoluta es $479.2 \, \text{K}$.
- **Significado físico**: A temperaturas bajas ($T^* = 1.0$) las fuerzas atractivas dominan y el sistema tiende a condensar o formar estructuras ordenadas. A temperaturas elevadas ($T^* = 4.0$) la energía térmica supera ampliamente el pozo atractivo y el comportamiento se asemeja al de un gas de esferas duras repulsivas.

---

## Pregunta 3: Potencial WCA y truncamiento de interacciones

El modelo de Weeks-Chandler-Andersen (WCA) descompone el potencial de Lennard-Jones para aislar puramente la parte repulsiva y evitar discontinuidades artificiales.

- **Punto de corte analítico**: El potencial se trunca exactamente en el mínimo de la curva de Lennard-Jones situada en $r_c = 2^{1/6}\sigma \approx 1.12246\sigma$.
- **Desplazamiento energético (Shift)**: Para que tanto la energía potencial como la fuerza derivada sean estrictamente continuas en el radio de corte $r_c$, se añade una constante de desplazamiento igual a la profundidad del pozo $\varepsilon$:
  $$u_{\text{WCA}}(r) = \begin{cases} u_{\text{LJ}}(r) - u_{\text{LJ}}(r_c) = u_{\text{LJ}}(r) + \varepsilon & r \le r_c \\ 0 & r > r_c \end{cases}$$
- **Ventaja computacional**: Al eliminar la región atractiva a grandes distancias y asegurar la continuidad en la frontera, se evitan fuerzas netas no físicas y se acelera notablemente la convergencia termodinámica en simulaciones de alta densidad.

---

## Pregunta 4: Monte Carlo en discos duros e independencia de temperatura

El gas de discos duros bidimensionales representa un caso límite donde el potencial de interacción es infinito en el contacto ($r < \sigma$) y cero fuera ($r \ge \sigma$).

- **Criterio de aceptación en Metropolis**: Al desplazar una partícula de forma aleatoria, se comprueba si la nueva posición solapa con alguna otra partícula vecina a una distancia menor que $\sigma$. Si existe solape, la energía potencial es infinita y el factor de Boltzmann $\exp(-\Delta U / k_B T)$ es exactamente cero, por lo que el movimiento se rechaza de inmediato. Si no hay solape, la energía potencial no cambia ($\Delta U = 0$) y el movimiento se acepta siempre con probabilidad uno.
- **Independencia de la temperatura reducida**: Como las únicas energías posibles del sistema son cero (cuando no hay solapes) o infinito (cuando hay solapes), el valor de la temperatura $T^*$ desaparece algebraicamente de la condición de aceptación de Metropolis. Todas las propiedades termodinámicas y estructurales de un sistema de discos duros dependen exclusivamente de la densidad superficial $\rho^*$ o de la fracción de empaquetamiento $\eta$, siendo completamente invariantes frente a cambios en la temperatura del termostato.

---

## Tabla Resumen para Slide B8 (Q1–Q4)

| Pregunta / Concepto | Fórmula Clave o Principio Físico | Conclusión Principal |
| :--- | :--- | :--- |
| **Q1 (Geometría 2D)** | $dA = 2\pi r dr$ y $Z = 1 - \frac{\pi \rho}{2 k_B T}\int u' g r^2 dr$ | El virial en 2D usa $1/(2A)$ y $g(r)$ en anillos cilíndricos |
| **Q2 (Unidades)** | $T^* = k_B T / \varepsilon$ con $\varepsilon/k_B = 119.8 \, \text{K}$ | Permite comparar simulaciones con argón real a $119.8 \, \text{K}$ y $479.2 \, \text{K}$ |
| **Q3 (Modelo WCA)** | $r_c = 2^{1/6}\sigma$ con $u_{\text{WCA}} = u_{\text{LJ}} + \varepsilon$ | Aísla la repulsión pura con fuerzas y energías continuas |
| **Q4 (Discos Duros)** | Solape $\rightarrow$ Rechazo / Sin solape $\rightarrow$ Acepto | Termodinámica independiente de $T^*$, función solo de $\eta$ |
