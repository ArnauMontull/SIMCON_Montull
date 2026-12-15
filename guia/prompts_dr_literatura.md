# Prompts de Deep Research para literatura de comparación (14/12/2026)

Objetivo: encontrar artículos con datos numéricos que se puedan superponer a nuestras gráficas (como hizo Leo con su
artículo de referencia en 3D). Verificar cada DOI antes de citarlo: los informes de DR a veces inventan referencias.

## 1. Diagrama de fases y fusión del Lennard-Jones 2D

I am preparing a university presentation on Monte Carlo NVT simulations of a two-dimensional Lennard-Jones fluid
(N = 256 to 2304 particles, cutoff 2.5 sigma, reduced densities 0.05 to 0.98, reduced temperatures 0.35 to 4.5).
Find peer-reviewed papers that give NUMERICAL data I can overlay on my plots: the 2D LJ liquid-gas coexistence curve and
critical point (for example Smit and Frenkel 1991), the melting line and the hexatic phase (KTHNY theory tests), and
equation-of-state tables P(rho, T) or U(rho, T). For each paper give the full citation, the DOI, which table or figure
holds the data, the cutoff and system size used, and whether the values are directly comparable with a truncated
potential at 2.5 sigma. Prefer papers from 1990 to today. Only cite papers you can verify exist, and flag any you are
unsure about.

## 2. Discos duros: ecuación de estado de precisión y fusión en dos etapas

I simulate 2D hard disks with Monte Carlo at packing fractions from 0.04 to 0.77 and measure the compressibility
factor Z from the contact value of g(r), plus the bond-orientational order parameter psi6. Find the reference papers
with high-precision tabulated data for Z(eta) and g(sigma+) (for example Kolafa and Rottner 2006, Mak 2006, Engel et
al. 2013, Bernard and Krauth 2011) and the analytic equations of state (scaled particle theory, Henderson 1975,
Santos-Lopez de Haro-Yuste). For each one give citation, DOI, the exact values or formula to reproduce, and the
packing fractions of the fluid-hexatic and hexatic-solid transitions. Also explain how large N and how many sweeps are
needed to see the hexatic phase, and which pitfalls (getting stuck in the initial lattice, too large displacement)
appear in small simulations. Only cite verifiable papers.

## 3. Sistemas 2D reales para comparar: monocapas adsorbidas y coloides

I want to compare my 2D Lennard-Jones and soft-disk Monte Carlo results (g(r), psi6, phase behaviour) with real
experiments. Find experimental papers with measured radial distribution functions or orientational order in
two-dimensional systems: noble-gas monolayers (argon, krypton, xenon) adsorbed on graphite, and colloidal monolayers
studied by video microscopy (for example Zahn, Lenke and Maret 1999, Murray and Van Winkle 1987, Thorneywork et al.
2017 on hard-disk-like colloids). For each paper give citation, DOI, the system, the reduced density or packing
fraction, which figure shows g(r) or psi6, and how to map their units to reduced LJ units (epsilon, sigma for argon).
Highlight figures that would make a striking side-by-side with a simulation snapshot. Only cite verifiable papers.
