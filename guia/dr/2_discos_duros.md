# Reference Data, Equations of State, and Simulation Guidelines for 2D Hard Disks

Across a packing-fraction sweep from 0.04 to 0.77, two-dimensional hard disks cross three equilibrium regimes: an isotropic fluid for η < 0.700, a weakly first-order liquid–hexatic coexistence region at 0.700 ≤ η ≤ 0.716 followed by a narrow pure hexatic phase at 0.716 < η < 0.720, and a continuous hexatic–solid transition at η ≈ 0.720 into a two-dimensional crystal extending past 0.77 toward close packing at η_cp = π/(2√3) ≈ 0.9069. No single benchmark table or analytic formula covers the entire 0.04–0.77 span; validating your compressibility factor Z(η) and contact radial distribution value g(σ⁺) requires combining fluid equations of state (Scaled Particle Theory, Henderson 1975, Santos–López de Haro–Bravo Yuste 1995) and tabulated fluid benchmarks (Kolafa and Rottner 2006 up to η ≈ 0.6833) with coexistence benchmarks (Bernard and Krauth 2011; Engel et al. 2013) and a solid free-volume equation of state (Liu 2021) for η ≥ 0.720.

Resolving the intermediate hexatic phase in Monte Carlo simulations requires far larger systems and longer runs than standard fluid benchmarks. Because positional correlation lengths reach roughly 100–120 disk radii near η = 0.718, observing true coexistence and a homogeneous hexatic window requires N = 256² to 1024² (65,536 to 1,048,576 disks) and equilibration on the order of 10⁶ displacements per disk even with rejection-free Event-Chain Monte Carlo (ECMC). Standard serial Local Monte Carlo (LMC) struggles to equilibrate systems larger than N ~ 10⁵ near η ~ 0.7 and is prone to finite-size loops, box-geometry frustration, and kinetic trapping in small simulations.

## Unit Conventions and Converting Between Z and Contact g(r)

Comparing your simulation outputs against published tables requires tracking whether the reference normalizes distances by disk **diameter** or disk **radius**. Fluid-equation-of-state papers typically set the length scale σ_d to the disk diameter, defining reduced number density ρ = N σ_d² / V and packing fraction η = (π/4) ρ. By contrast, Bernard and Krauth (2011) and Engel et al. (2013) set σ to the disk radius in a square box of area V = L², defining η = N π σ² / L² with particle contact at r = 2σ.

In both conventions, the compressibility factor Z = βP/ρ (with β = 1/(k_B T) and ρ = N/V) maps directly onto the contact value of the pair-correlation function:

$$Z = \frac{\beta P}{\rho} = 1 + 2\eta\, g(\text{contact}), \qquad g(\text{contact}) = \frac{Z - 1}{2\eta}$$

where g(contact) represents g(σ_d⁺) in diameter units or g(2σ⁺) in radius units. When comparing against Engel et al. (2013), which reports reduced pressure P* = β P (2σ)² using radius σ, convert to Z via Z = π P* / (4η). Liu (2021), by contrast, normalizes P* by the close-packing area scale so that Z = π P* / (2√3 η), matching close-packing density ρ*_cp = 2/√3 ≈ 1.1547.

Measuring g(contact) from the single histogram bin closest to contact introduces high variance and, in single-precision arithmetic, periodic floating-point round-off ripples. To avoid this, Engel et al. (2013) accumulate the pair-distance histogram over r ∈ [2σ, 2.1σ] (equivalent to [σ_d, 1.05 σ_d]) with bin width δr = 10⁻³ σ, fit a fourth-order polynomial, and extrapolate to contact from the right (r → 2σ⁺), keeping the relative systematic error below 10⁻⁵.

## Verifiable Reference Papers and Tabulated Benchmarks

The table below lists the verifiable reference papers for hard-disk Z(η), melting transitions, and solid equations of state, noting explicitly where raw numerical tables were or were not reproduced in the accessible primary records.

| Study | Citation & Verifiable Identifier | η Coverage & System Size N | Data & Content Available in Retrieved Records |
| --- | --- | --- | --- |
| Kolafa & Rottner (2006) | J. Kolafa and M. Rottner, *Mol. Phys.* **104**(22–24), 3435–3441 (2006). DOI: `10.1080/00268970600967963` | ρ = 0.40–0.87 (η ≈ 0.3142–0.6833) | 14-point Table 1 Z(ρ) dataset (reproduced via SklogWiki); fitted EOS polynomial coefficients not in retrieved texts |
| Mak (2006) | C. H. Mak, *Phys. Rev. E* **73**(6), 065104(R) (2006). DOI: `10.1103/PhysRevE.73.065104` (arXiv:cond-mat/0502216, `10.48550/arXiv.cond-mat/0502216`) | η = 0.67–0.72; N > 10⁶ (1024²) | Translational-order scaling analysis of melting; exact numerical Z(η) table not in retrieved texts |
| Bernard & Krauth (2011) | E. P. Bernard and W. Krauth, *Phys. Rev. Lett.* **107**(15), 155704 (2011). DOI: `10.1103/PhysRevLett.107.155704` (arXiv:1102.4094, `10.48550/arXiv.1102.4094`) | η ≈ 0.70–0.720; up to N = 1024² (1,048,576) | Coexistence [0.700, 0.716], solid onset 0.720, ECMC correlation/sweep counts; raw Z(η) table not in retrieved texts |
| Engel et al. (2013) | M. Engel, J. A. Anderson, S. C. Glotzer, M. Isobe, E. P. Bernard, and W. Krauth, *Phys. Rev. E* **87**(4), 042134 (2013). DOI: `10.1103/PhysRevE.87.042134` (arXiv:1211.1645, `10.48550/arXiv.1211.1645`) | η ≈ 0.70–0.72; N = 256², 512², 1024² | Coexistence P* ≈ 9.17–9.20, g(2σ⁺) polynomial fit, LMC/ECMC/EDMD comparisons; Tables I–II unavailable in retrieved text |
| Erpenbeck & Luban (1985) | J. J. Erpenbeck and M. Luban, *Phys. Rev. A* **32**(5), 2920–2922 (1985). DOI: `10.1103/PhysRevA.32.2920` | Stable fluid (η ≤ 0.66) | High-precision fluid benchmark cited alongside Kolafa & Rottner; raw table not in retrieved texts |
| Alder, Hoover, & Young (1968) | B. J. Alder, W. G. Hoover, and D. A. Young, *J. Chem. Phys.* **49**, 3688 (1968). DOI: `10.1063/1.1670653` | Solid branch (η = 0.715–0.9069) | Classic MD solid EOS dataset used in solid fits; raw table not in retrieved texts |
| Clisby & McCoy (2006) | N. Clisby and B. M. McCoy, *J. Stat. Phys.* **122**(1), 15–57 (2006). DOI: `10.1007/s10955-005-8080-0` | Low-to-moderate fluid | Exact hard-disk virial coefficients up to 10th order |
| Liu (2021) | H. Liu, *Mol. Phys.*, e1905897 (2021). DOI: `10.1080/00268976.2021.1905897` | Global (0 to 0.9069) | Exact solid EOS polynomial (η = 0.715–0.9069) and Maxwell coexistence pressure P*_e = 7.9540 |

For the isotropic fluid branch, the 14-point dataset from Table 1 of Kolafa and Rottner (2006)—reproduced below from the community reference repository SklogWiki —provides the highest-precision tabulated compressibility factors available in the retrieved material. Because Kolafa and Rottner tabulate Z against reduced number density ρ, the corresponding packing fraction η = πρ/4 and contact value g(σ_d⁺) = (Z − 1)/(2η) are computed alongside each entry.

| Reduced Density ρ (Kolafa & Rottner via SklogWiki) | Packing Fraction η = πρ/4 (Derived) | Compressibility Factor Z (Kolafa & Rottner via SklogWiki) | Contact Value g(σ_d⁺) = (Z − 1)/(2η) (Derived) |
| --- | --- | --- | --- |
| 0.40 | 0.314159 | 2.1514393 | 1.832573 |
| 0.45 | 0.353429 | 2.4276680 | 2.019737 |
| 0.50 | 0.392699 | 2.7601235 | 2.241059 |
| 0.55 | 0.431969 | 3.1647878 | 2.505721 |
| 0.60 | 0.471239 | 3.663691 | 2.826264 |
| 0.65 | 0.510509 | 4.287926 | 3.220244 |
| 0.70 | 0.549779 | 5.082362 | 3.712732 |
| 0.75 | 0.589049 | 6.113391 | 4.340381 |
| 0.80 | 0.628319 | 7.476491 | 5.153828 |
| 0.83 | 0.651880 | 8.494891 | 5.748670 |
| 0.84 | 0.659734 | 8.866011 | 5.961498 |
| 0.85 | 0.667588 | 9.245785 | 6.175800 |
| 0.86 | 0.675442 | 9.621609 | 6.382194 |
| 0.87 | 0.683296 | 9.96782 | 6.562174 |

Liu (2021) reports that the Kolafa–Rottner and Erpenbeck–Luban datasets agree within 0.032% average absolute deviation up to η ≤ 0.66, while the highest Kolafa–Rottner densities (η = 0.6676–0.6833) approach the fluid–hexatic boundary. Additional monodisperse Monte Carlo reference points reported in a 2011 *Molecular Physics* mixture study (`DOI: 10.1080/00268976.2011.573508`, equal-diameter limit σ₂/σ₁ = 1) give Z_MC = 2.06 at η = 0.30, 2.82 at η = 0.40, 4.10 at η = 0.50, and 8.41 at η = 0.65.

## Analytic Equations of State Across Fluid and Solid Regimes

Because no single closed-form fluid equation of state remains accurate past freezing, you should benchmark your low- and moderate-density runs (0.04 ≤ η ≤ 0.68) against fluid EOS models and your high-density runs (0.72 ≤ η ≤ 0.77) against a solid EOS.

**Scaled Particle Theory (SPT) — Helfand, Frisch, and Lebowitz (1961).** Published in *J. Chem. Phys.* **34**(3), 1037–1042 (1961) (`DOI: 10.1063/1.1731629`), 2D SPT gives:

$$Z_{\text{SPT}}(\eta) = \frac{1}{(1 - \eta)^2}, \qquad g_{\text{SPT}}(\sigma_d^+) = \frac{2 - \eta}{2(1 - \eta)^2}$$

SPT deviates in compressibility by less than 3% across moderate fluid conditions and systematically underpredicts Z relative to simulation as density increases (for example, 2.04 vs. 2.06 at η = 0.30, and 4.00 vs. 4.10 at η = 0.50).

**Henderson (1975).** Published as "A simple equation of state for hard discs," *Mol. Phys.* **30**(3), 971–972 (1975) (`DOI: 10.1080/00268977500102511`), Henderson added an η²/8 correction to the SPT numerator:

$$Z_{\text{H}}(\eta) = \frac{1 + \eta^2 / 8}{(1 - \eta)^2}, \qquad g_{\text{H}}(\sigma_d^+) = \frac{2 - \frac{7}{8}\eta}{2(1 - \eta)^2}$$

Henderson's formula tracks simulation data closely at low-to-moderate densities—overpredicting the 2011 Monte Carlo points by +0.2% at η = 0.30 (2.064 vs. 2.06), +0.5% at η = 0.40 (2.833 vs. 2.82), and +0.6% at η = 0.50 (4.125 vs. 4.10)—before rising +2.2% above simulation at η = 0.65 (8.594 vs. 8.41).

**Santos, López de Haro, and Bravo Yuste (1995).** Published as "An accurate and simple equation of state for hard disks," *J. Chem. Phys.* **103**(11), 4622–4625 (1995) (hosted as a PDF at `https://pubs.aip.org/aip/jcp/article-pdf/103/11/4622/19045021/4622_1_online.pdf`; exact DOI string not present in the retrieved bibliographic records), this equation uses a quadratic pole structure:

$$Z_{\text{SLY}}(\eta) = \left[1 - 2\eta + (2\eta_0 - 1)\left(\frac{\eta}{\eta_0}\right)^2\right]^{-1}$$

Because the numerical value assigned to the high-density pole parameter η₀ was truncated in the retrieved abstract, verify η₀ directly from the 1995 paper before evaluating numerical residuals.

**Improved Fluid EOS (2011).** The 2011 *Molecular Physics* paper (`DOI: 10.1080/00268976.2011.573508`) proposes an improved fluid equation of state (IEOS) for 2D hard disks (γ = 1):

$$Z_{\text{IEOS}}(\eta) = \frac{1}{1 - \eta} + \frac{\eta\left(1 + \frac{\eta}{8} - \frac{\eta^2}{16}\right)}{(1 - \eta)^2}$$

It reproduces the Monte Carlo data within ~0.2–0.4% up to η = 0.50 (2.06 vs. 2.06 at η = 0.30; 2.83 vs. 2.82 at η = 0.40; 4.11 vs. 4.10 at η = 0.50) and overpredicts by +1.1% at η = 0.65 (8.50 vs. 8.41).

**Liu (2021) Solid EOS (0.715 ≤ η ≤ 0.9069).** To verify your runs above the hexatic–solid transition up to η = 0.77, H. Liu (*Mol. Phys.*, e1905897, 2021; `DOI: 10.1080/00268976.2021.1905897`) fits solid simulation data (including Alder, Hoover, & Young 1968) with:

$$Z_{\text{solid}}(\eta) = \frac{2}{\alpha} + 1.9 + \alpha - 5.2\alpha^2 + 114.48\alpha^4, \qquad \alpha = \frac{\eta_{\text{cp}}}{\eta} - 1 = \frac{\pi}{2\sqrt{3}\,\eta} - 1$$

where η_cp = π/(2√3) ≈ 0.9068997. (Liu also proposes a global fluid–hexatic fit with a pole at η_rcp = 0.75, though several polynomial coefficients of that branch were omitted from the available excerpt.)

The table below provides exact evaluated checkpoints for the low-density tail below Kolafa and Rottner's table (0.04–0.30) and the solid regime (0.72–0.77).

| Packing Fraction η | Regime | Z_SPT | Z_Henderson | Z_IEOS | Z_solid (Liu 2021) | Implied g(σ_d⁺) (Best Analytic) |
| --- | --- | --- | --- | --- | --- | --- |
| 0.04 | Dilute fluid | 1.08507 | 1.08529 | 1.08528 | — | 1.0660 (IEOS) |
| 0.10 | Low-density fluid | 1.23457 | 1.23611 | 1.23603 | — | 1.1802 (IEOS) |
| 0.20 | Fluid | 1.56250 | 1.57031 | 1.56953 | — | 1.4238 (IEOS) |
| 0.30 | Fluid (MC: 2.06) | 2.04082 | 2.06378 | 2.06033 | — | 1.7672 (IEOS) |
| 0.72 | Solid onset (Engel et al.: Z ≈ 10.04 from P* ≈ 9.20) | — | — | — | 10.0337 | 6.2734 (Liu solid) |
| 0.75 | Crystal solid | — | — | — | 11.6611 | 7.1074 (Liu solid) |
| 0.77 | Crystal solid | — | — | — | 13.2769 | 7.9720 (Liu solid) |

## Phase Transition Densities and Bond-Orientational Order

Large-scale simulations by Bernard and Krauth (2011) and Engel et al. (2013) established a two-step melting pathway in 2D hard disks that combines a first-order liquid–hexatic transition with a continuous KTHNY hexatic–solid transition:

1. **First-order liquid–hexatic coexistence (`0.700 ≤ η ≤ 0.716`)**: Within η ∈ [0.700, 0.716], equilibrium configurations phase-separate into coexisting disordered liquid (η ≈ 0.700) and orientationally ordered hexatic (η ≈ 0.716) domains, forming periodic stripes near the center of the interval and minority-phase bubbles near the endpoints. At N = 1024², Engel et al. (2013) observe reduced pressures around β P (2σ)² ≈ 9.17–9.20 across η = 0.70–0.72 (consistent with Liu's Maxwell coexistence pressure P*_e = 7.9540 in close-packing area units, which converts via 2/√3 to 9.1845 in square-diameter units). Because pressure remains nearly flat while η rises across coexistence, Z = π P* / (4η) decreases slightly across an ideal plateau—from roughly 10.29 at η = 0.700 to 10.06 at η = 0.716 for P* = 9.17—before climbing steeply in the pure hexatic and solid branches (though finite boxes exhibit a small Mayer loop). Note that Liu's global EOS fit shifts the effective coexistence bounds slightly to 0.70–0.718, and Liu also cites Kapfer and Krauth's estimate of 0.700–0.717.
2. **Pure hexatic phase (`0.716 < η < 0.720`)**: Above the coexistence boundary at η ≈ 0.716 and below solidification at η ≈ 0.720, the system is homogeneous with long-range or quasi-long-range sixfold bond-orientational order, while positional correlations decay exponentially with a large correlation length (ξ_p ~ 100–120 disk radii at η = 0.718).
3. **Continuous hexatic–solid transition (`η_s ≈ 0.720`)**: At η ≈ 0.720, positional correlations cross over from exponential decay to power-law decay proportional to r⁻¹/³, marking the continuous KTHNY transition into a 2D solid with quasi-long-range positional order. (Liu's review cites Kapfer and Krauth's refined solid onset at η_solid = 0.7218.)

To quantify orientational order consistently with Engel et al. (2013), define the local sixfold bond-orientational order parameter ψ₆(j) for disk j using its six nearest neighbors k:

$$\psi_6(j) = \frac{1}{6} \sum_{k=1}^{6} \exp\!\left(i\, 6\varphi_{j,k}\right), \qquad \Psi_6 = \left| \frac{1}{N} \sum_{j=1}^{N} \psi_6(j) \right|$$

where φ_{j,k} is the angle between the shortest periodic vector x_k − x_j and a fixed reference axis, and Ψ₆ is the global order parameter. Selecting the six closest neighbors via periodic minimum-image distances avoids Voronoi construction overhead. Keep in mind that inside the coexistence window (0.700 ≤ η ≤ 0.716), spatial mixing of isotropic liquid and hexatic domains suppresses global Ψ₆ relative to a pure hexatic phase, making spatial maps of ψ₆(x) or the orientational correlation function g₆(r) far more diagnostic than global Ψ₆ alone.

## System Size, Sweep Requirements, and Small-Simulation Pitfalls

Observing a genuine hexatic phase requires both large particle counts and extreme sampling budgets. Because positional correlations near η = 0.718 extend across ~100–120 disk radii, your box width L must comfortably exceed ~100 radii to prevent periodic boundaries from suppressing long-wavelength fluctuations and to permit stripe-shaped coexistence domains of width ~√N. The decisive studies used N = 256² (65,536), N = 512² (262,144), and N = 1024² (1,048,576) disks. At smaller sizes such as N = 64² (4,096), the equation of state exhibits pronounced finite-size pressure loops whose free-energy barrier Δf scales as N⁻¹/² ~ 1/L, which can obscure the difference between a true first-order transition and finite-size rounding unless you run finite-size scaling up to N ≥ 256².

Sampling speed is equally critical. Using ECMC—which displaces collective chains of ~√N particles per event without rejections and equilibrates faster than both Event-Driven Molecular Dynamics (EDMD) and LMC—Bernard and Krauth (2011) measured an autocorrelation time of ~10⁶ displacements per disk and ran 6 × 10⁷ total displacements per disk in production. Standard serial LMC moves single particles sequentially and hits a practical equilibration ceiling around N ~ 10⁵ near η ~ 0.7. Exact sweep-count comparisons between LMC, GPU-accelerated parallel checkerboard LMC, EDMD, and ECMC from Engel et al. (2013) were not available in the retrieved excerpts; however, given LMC's slower diffusive relaxation relative to ECMC, serial Metropolis LMC near η = 0.70–0.72 requires at least 10⁶–10⁷ sweeps per disk, and parallel checkerboard LMC, EDMD, or ECMC is strongly preferable for N ≥ 256².

In small simulations, four distinct pitfalls distort Z(η), g(σ⁺), and Ψ₆. First, **finite-size truncation and artificial loops** occur when L is smaller than the ~100-radius correlation length near melting, artificially stabilizing sixfold order across the fluid–hexatic boundary and shifting apparent transition densities. Second, **box-shape incommensurability** biases crystalline runs: a defect-free close-packed triangular lattice requires a commensurate rectangular aspect ratio, such as the (16σ) × (8√3 σ) torus illustrated in Bernard and Krauth (2011), whereas a square L × L box imposes mild geometric strain on small crystal lattices. Third, if you use **spatial checkerboard decomposition** to parallelize LMC (with cell width w ≥ 2σ in radius units), detailed balance requires rejecting moves that cross cell boundaries, drawing fixed trial counts per cell independent of cell occupancy, and randomly permuting the four checkerboard sub-sweep orders.

Fourth, regarding **initial-lattice trapping and trial displacement size**, the retrieved hard-disk benchmark papers do not publish quantitative hysteresis curves or optimal Metropolis step-size tables. Mechanistically, because the hard-disk Boltzmann weight vanishes on any overlap, choosing too large a trial displacement δ at high density (η ≥ 0.65) drives the overlap rejection rate toward 100% and freezes particle diffusion, whereas initializing a small box in an ideal triangular lattice above η ≈ 0.68 without sufficient sweeps leaves the system trapped on a metastable solid branch with inflated Ψ₆ and depressed Z. To detect both artifacts in small-N runs, test for hysteresis by comparing independent runs initialized from compressed fluid configurations and expanded crystal configurations, and verify that your measured Z matches Kolafa and Rottner (2006) below η = 0.683 and Liu (2021) above η = 0.720.
