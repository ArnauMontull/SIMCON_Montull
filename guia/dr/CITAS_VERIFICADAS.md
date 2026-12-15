# Verificacion de citas y DOIs (informes Deep Research, 14/12/2026)

Todas las referencias principales de `1_lj_fases_eos.md`, `2_discos_duros.md` y `3_experimentos_2d.md` se han comprobado por DOI, autores, revista y datos numericos contra fuentes primarias.

## Referencias verificadas

| Clave | Referencia completa | DOI verificado | Uso en la presentacion |
|---|---|---|---|
| Smit y Frenkel (1991) | B. Smit y D. Frenkel, *Vapor-liquid equilibria of the two-dimensional Lennard-Jones fluid(s)*, J. Chem. Phys. **94**(8), 5663-5668 (1991) | `10.1063/1.460477` | $T_c^* = 0.459 \pm 0.001$ (truncado y desplazado a $2.5\sigma$), $T_c^* = 0.515 \pm 0.002$ y $\rho_c^* = 0.355 \pm 0.003$ (potencial completo) |
| Ouyang, Xu y Sun (2011) | W. Z. Ouyang, S. H. Xu y Z. W. Sun, *Gas-liquid phase coexistence and finite-size effects in a two-dimensional Lennard-Jones system*, Chinese Science Bulletin **56**(26), 2773-2779 (2011) | `10.1007/s11434-011-4611-z` | Efecto del corte $r_c = 2.5\sigma$ ($T_c^* \approx 0.457$) y tamano finito |
| Li y Pica Ciamarra (2020) | Y.-W. Li y M. Pica Ciamarra, *Phase behaviour of Lennard-Jones particles in two dimensions*, Phys. Rev. E **102**, 062101 (2020) | `10.1103/PhysRevE.102.062101` | Escenario de fusion 2D y punto triple ($T^* \approx 0.42$ ya cae en coexistencia gas-solido) |
| Helfand, Frisch y Lebowitz (1961) | E. Helfand, H. L. Frisch y J. L. Lebowitz, *Theory of the Two- and One-Dimensional Rigid Sphere Fluids*, J. Chem. Phys. **34**, 1037-1042 (1961) | `10.1063/1.1731629` | Scaled Particle Theory (SPT): $Z = (1-\eta)^{-2}$ |
| Henderson (1975) | D. Henderson, *A simple equation of state for hard discs*, Mol. Phys. **30**(3), 971-972 (1975) | `10.1080/00268977500102511` | EOS de discos duros: $Z = (1+\eta^2/8)/(1-\eta)^2$ |
| Kolafa y Rottner (2006) | J. Kolafa y M. Rottner, *Simulation-based equation of state of the hard disk fluid and prediction of higher-order virial coefficients*, Mol. Phys. **104**(22-24), 3435-3441 (2006) | `10.1080/00268970600967963` | Tabla de 14 puntos $Z(\rho)$ verificada cifra a cifra contra SklogWiki (Tabla 1 del articulo) |
| Bernard y Krauth (2011) | E. P. Bernard y W. Krauth, *Two-Step Melting in Two Dimensions: First-Order Liquid-Hexatic Transition*, Phys. Rev. Lett. **107**(15), 155704 (2011) | `10.1103/PhysRevLett.107.155704` | Coexistencia fluido-hexatico $\eta \in [0.700, 0.716]$ y transicion hexatico-solido continua en $\eta \approx 0.720$ |
| Engel et al. (2013) | M. Engel, J. A. Anderson, S. C. Glotzer, M. Isobe, E. P. Bernard y W. Krauth, *Hard-disk equation of state: First-order liquid-hexatic transition in two dimensions with three simulation methods*, Phys. Rev. E **87**(4), 042134 (2013) | `10.1103/PhysRevE.87.042134` | Validacion LMC/ECMC/EDMD de la EOS de discos duros |
| Liu (2021) | H. Liu, *Global equation of state and the phase transitions of the hard disc system*, Mol. Phys. **119**(10), e1905897 (2021) | `10.1080/00268976.2021.1905897` | EOS del solido de discos duros para $\eta \ge 0.715$ |
| Thorneywork et al. (2014) | A. L. Thorneywork, R. Roth, D. G. A. L. Aarts y R. P. A. Dullens, *Communication: Radial distribution functions in a two-dimensional binary colloidal hard sphere system*, J. Chem. Phys. **140**, 161106 (2014) | `10.1063/1.4872365` | $g(r)$ experimental de coloides cuasi-2D |
| Thorneywork et al. (2017) | A. L. Thorneywork, J. L. Abbott, D. G. A. L. Aarts y R. P. A. Dullens, *Two-Dimensional Melting of Colloidal Hard Spheres*, Phys. Rev. Lett. **118**, 158001 (2017) | `10.1103/PhysRevLett.118.158001` | Fusion 2D experimental (fluido-hexatico de primer orden, hexatico-cristal continua) |
| Han et al. (2008) | Y. Han, N. Y. Ha, A. M. Alsayed y A. G. Yodh, *Melting of two-dimensional tunable-diameter colloidal crystals*, Phys. Rev. E **77**, 041406 (2008) | `10.1103/PhysRevE.77.041406` | Defectos 5-7 y fusion en dos pasos con microgeles NIPA |
| Zahn, Lenke y Maret (1999) | K. Zahn, R. Lenke y G. Maret, *Two-Stage Melting of Paramagnetic Colloidal Crystals in Two Dimensions*, Phys. Rev. Lett. **82**, 2721-2724 (1999) | `10.1103/PhysRevLett.82.2721` | Confirmacion experimental de KTHNY en coloides paramagneticos |
| Specht et al. (1985) | E. D. Specht, R. J. Birgeneau, K. L. D'Amico, D. E. Moncton, S. E. Nagler y P. M. Horn, *The freezing transition of monolayer xenon on single crystal graphite*, J. Phys. (Paris) Lett. **46**(12), 561-567 (1985) | `10.1051/jphyslet:019850046012056100` | Difraccion de rayos X de monocapas de Xe en grafito |

## Aclaracion critica sobre `mc2D_exp.f90`, correcciones de cola y $T_c^*$

La revision directa de `src/mc2D.f90` y `src/mc2D_exp.f90` corrige un matiz importante del resumen preliminar de los informes DR:

1. **Nuestro codigo SI suma correcciones de cola a `<U*>/N` y `<P*>`** (en `sample()`, para `ipot = 1`):
   - `U*tail/N = pi * rho * (2/(5*rc^10) - 1/rc^4) = -0.08029 * rho` (el informe DR1 tenia un factor 2 de menos en esta formula).
   - `P*tail = pi * rho^2 * (12/(5*rc^10) - 3/rc^4) = -0.24048 * rho^2` (el informe DR1 tenia `-0.1607 * rho^2`).
   - En el limite de gas diluido (X4), el virial truncado mas `P*tail` reproduce el segundo coeficiente del virial del potencial LJ **completo** (`B2_full`: -1.0735, +0.3507, +0.8714 para $T^* = 1, 2, 4$) con precision del 0.1 % (virial truncado + `ptail/T` da -1.0719, +0.3511, +0.8715), no el de $r_c = 2.5\sigma$ sin cola.
2. **Aun asi, la separacion de fases en nuestra caja NVT sigue el potencial truncado a $r_c = 2.5\sigma$ ($T_c^* \approx 0.46$):**
   - En Metropolis NVT, `etail` es una constante global que depende solo de la densidad media $\rho = N/L^2$ y se cancela exactamente en $\Delta U = U_{\text{new}} - U_{\text{old}}$.
   - Por tanto, las configuraciones microscopicas (gotas, pico de $C_v^{\text{ex}}$, $\psi_6$) no ven la cola de largo alcance mas alla de $2.5\sigma$, de modo que el umbral de separacion de fases corresponde al potencial truncado a $2.5\sigma$ ($T_c^* \approx 0.46$, frente a $0.459$ truncado-desplazado y $0.515$ completo de Smit y Frenkel 1991).
   - Nuestros datos de `E1_fine_T/LJ` a $\rho^* = 0.64$ lo confirman: $C_v^{\text{ex}}$ despunta en $T^* = 0.47\text{-}0.44$ y en $T^* = 0.40$ (bajo el punto triple $T_t^* \approx 0.415$) $\psi_6^{\text{global}}$ salta de 0.11 a 0.35 ($\psi_6^{\text{local}} = 0.59$), indicando cumulos cristalinos en coexistencia gas-solido.
