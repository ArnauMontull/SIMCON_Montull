# Spec: slide deck "Monte Carlo, 2D systems" (PowerPoint file that will be imported into Canva)

Project: `C:/LIFE_OS/UPC/SIMCON/Projecte/SIMCON_MONTULL` (git repo; do NOT commit). Work only in a new folder `presentacion/` there
(`assets.py`, `deck.py`, `assets/`, outputs). Do not modify anything else. Read `src/mc2D.f90`, `plots.py`, `movie/movie.py`, `anim/animate.py`.
Python: `C:/LIFE_OS/.venv/Scripts/python.exe` (numpy, scipy, matplotlib, PIL, pywin32). DO NOT install or download anything (no pip, no npm, no fonts).
Build the .pptx with PowerPoint itself through COM (`win32com.client.Dispatch("PowerPoint.Application")`). PowerPoint may already be open with
the user's files: only close the presentation you created, and call Quit() only if no other presentation is open. Open windowless if possible (`Presentations.Add(WithWindow=False)`).
Commands over 2 min: raise the timeout.

## Look (copy of the user's previous Canva deck)
16:9, 960x540 pt. Near-black/navy space backgrounds. UPPERCASE extra-bold white titles with a soft white glow (TextFrame2 Font.Glow radius ~10, white, transparency .5). Body white, medium, generous size (>=16 pt; small header 9 pt).
Numbered points use a white filled circle with a navy bold digit, text to the right. Header on every slide: top left "SIMCON Project\nPresentation" bold 9 pt, top right "Arnau Montull" 9 pt, at x=52..908 pt, y=36.
Fonts (they exist in Canva, may be missing here): titles "League Spartan" bold, body "Poppins". PowerPoint will substitute when you export; leave 15% slack in every text box.
Background images in `assets/` (1920x1080 JPG q90, < 600 KB each), made from the real simulation data (movie/lj.dat, 2D gradient colours as in movie.py):
  - bg_cover: the fluid seen as glowing discs (radial shaded spheres with bloom = gaussian-blurred additive copy) filling the whole frame, darkened with a navy gradient, darker in the centre band so that the title reads.
  - bg_planet: black starfield (tiny faint white dots), and at the bottom a huge "planet" horizon: a circle of radius ~1600 px whose visible cap (bottom 30%) is filled with the glowing simulation discs, thin atmospheric blue glow on its rim. This is the motif that replaces the Earth of the original deck.
  - bg_side: same planet at the right side, sphere cut by the right edge, visible approx the right 35% of the frame (for conclusions / thank you).
  - bg_plain: starfield, black to navy, no planet (for slides with plots and videos).
They must look great: use supersampling, per-disc radial highlight, bloom. This matters most.

## Media (assets/, dark, all < 9.5 MB)
- v_lj.mp4, v_soft.mp4, v_hard.mp4: dark versions of movie/movie.py from movie/{lj,soft,hard}.dat: 1080x1080, 30 fps, no axes, background #05060f, thin border, discs of diameter exactly sigma with the same 2D gradient colours, periodic images at the edges, small text "sweep n" under/inside the bottom margin. 1 s hold + first 600 sweeps (21 s). 
- v_cover.mp4: 1920x1080, 15 s, same look as bg_cover moving (LJ, sweeps 300..., one sweep per frame blurs too much: interpolate 4 frames between sweeps, skipping interpolation for discs that cross the boundary), so it can replace bg_cover as background. No text. 
- copies of anim/out/metropolis.mp4, gdr.mp4, melting.mp4 (recompress melting, gdr to < 9.5 MB).
- poster jpg for each video (a representative frame, for metropolis one in the verdict phase).
- Plots as PNG, dark/transparent background, white text >= 18 pt at final size, thin white axes, very faint grid, line width ~3:
  colors: LJ #338ced, Soft disks #e76624, Hard disks #00a888; temperatures T*=1 #338ced, T*=2 #9887ef, T*=4 #eb6263. English labels. No titles in the images.
  - p_potentials: u(r)/eps vs r/sigma, 0.85..2.6, y -1.3..3: LJ, soft disks, hard disks (vertical wall at 1), direct labels on curves.
  - p_gdr_LJ: g(r) at T*=1,2,4 (runs/LJ/T*/gdr-mc.dat). p_gdr_WCA: same for soft disks.
  - p_gdr_compare: LJ, soft, hard at T*=1; and second panel LJ, soft at T*=4 + hard.
  - p_hd_contact: zoom g(r) hard disks r 0.95..1.6, with parabola fit through 1<r<1.2 extrapolated to r=1 (a point labelled g(sigma+) = 3.15).
  - p_UP: two panels <U*>/N and <P*> vs T* for LJ and soft disks (+ hard disks line P* = 2.67 T* and ideal gas dotted in P panel). Error bars are smaller than markers: say so nowhere, just markers.
- Equations as transparent PNG, white, matplotlib mathtext with fontset "cm", high dpi:
  eq_metro: p_acc = min(1, e^{-beta dU});  eq_gdr: g(r) = <n(r, r+dr)> / (rho * 2 pi r dr);  eq_P: P = rho k T - (1/(2A)) < sum_{i<j} r_ij u'(r_ij) >;
  eq_soft: u_sd = u_LJ + eps for r<=2^{1/6} sigma, 0 otherwise (cases);  eq_hd: u_hd = infinity r<=sigma, 0 r>sigma;  eq_Phd: P = rho k T [1 + (pi/2) rho sigma^2 g(sigma^+)];  eq_LJ.

## Numbers (use exactly these, they discard the first 10% of each run and use block errors)
rho*=0.64, N=256, 10^6 trial moves, L*=20. eps/k=119.8 K, sigma=3.405 A.
LJ:   T*=1: U*/N=-1.754, P*=1.14 | T*=2: -1.466, 3.35 | T*=4: -0.972, 7.24   (errors P: 0.01, 0.02, 0.02)
Soft: T*=1: 0.247, 2.77 | T*=2: 0.505, 4.98 | T*=4: 0.977, 8.82
Hard: g(sigma+)=3.15, Z=P/(rho k T)=4.17, so P*=2.67 at T*=1; Henderson equation of state: 4.17.
g(r) first peak LJ: 2.67 (T*=1), 2.28 (T*=2), 2.01 (T*=4) (check with the data and print); soft disks and hard disks: measure and print.
Real units (argon): T = 119.8, 239.6, 479.2 K; rho = 0.0552 A^-2; U unit eps = 0.996 kJ/mol; P unit eps/sigma^2 = 14.3 mN/m, so LJ P = 16.2, 47.7, 103 mN/m; LJ U = -1.75, -1.46, -0.97 kJ/mol.

## Slides (13). Short text, English, no em dashes, no semicolons, no slogans.
1 bg_cover. Spaced letters "M O N T E   C A R L O" 48 pt and huge "2D" (200 pt) below, both white glow, centred, like SENSOR / VLEO in the original. Small bottom line: "Structure of a two-dimensional fluid".
2 bg_planet. Title THE GOAL. Left: 3 numbered: "Simulate a 2D fluid of N = 256 atoms in the (N, V, T) ensemble, at density rho* = 0.64." / "Compare three interactions: Lennard-Jones, soft disks and hard disks." / "Measure the energy U, the pressure P and the structure g(r) at T* = 4, 2 and 1." Right: p_potentials.
3 bg_plain. Title METROPOLIS. Left narrow column, numbered: "Pick one atom at random." / "Try a small random displacement." / "Compute the energy change." / "Accept it with probability:" + eq_metro. Right large: metropolis video (16:9, about 560 pt wide).
4 bg_plain. Title FROM 3D TO 2D. Two columns with a round-corner translucent panel each: "Radial distribution" + eq_gdr + "A spherical shell becomes a ring: 4*pi*r^2 dr -> 2*pi*r dr" ; "Pressure" + eq_P + "Two dimensions, so the virial carries 1/(2A) instead of 1/(3V)". (use proper symbols π, ², →)
5 bg_plain. Title REDUCED UNITS. Native table (dark, thin lines): rows T, ρ, U/N, P; columns "Reduced", "Unit", "Argon (LJ)": T* = 1, 2, 4 | ε/k = 119.8 K | 119.8, 239.6, 479.2 K ; ρ* = 0.64 | 1/σ² | 0.0552 Å⁻² ; U*/N = -1.75, -1.47, -0.97 | ε = 0.996 kJ/mol | -1.75, -1.46, -0.97 kJ/mol ; P* = 1.14, 3.35, 7.24 | ε/σ² = 14.3 mN/m | 16.2, 47.7, 103 mN/m. Small note: "In 2D, pressure is a force per unit length."
6 bg_plain. Title THE LATTICE MELTS. melting video large (16:9). Caption: "Lennard-Jones, from a square lattice. Colour: initial column."
7 bg_planet. Title LENNARD-JONES. Left p_gdr_LJ big. Right: 3 numbered: "Cooling sharpens the first peak: 2.01, 2.28, 2.67." / "g(r) tends to 1 at large r: a fluid, with no long-range order." / "Hotter atoms get closer: the curve starts at smaller r."
8 bg_planet. Title SOFT DISKS. Left: eq_soft, then numbered: "Cut at the minimum of the LJ potential, r = 2^(1/6)σ: only repulsion is left." (superscript) / "Shifted up by ε, so it reaches zero smoothly." Right: v_soft video square (about 330 pt). 
9 bg_plain. Title HARD DISKS. Left: eq_hd, numbered: "Overlap: infinite energy, always rejected." / "No overlap: zero energy change, always accepted." / "Temperature plays no role." Right: v_hard video square.
10 bg_plain. Title HARD DISKS: PRESSURE. Left: eq_Phd + text "The virial only acts at contact, so P comes from g(σ⁺)." + two big stat numbers: "4.17" "simulation, P/ρkT" and "4.17" "Henderson equation". Right: p_hd_contact.
11 bg_plain. Title THREE POTENTIALS. gdr video large (16:9). Caption: "T* = 1. Neighbours of one disk and the average g(r)."
12 bg_plain. Title ENERGY AND PRESSURE. p_UP wide. Below two short numbered points side by side: "Attraction lowers the pressure: at T* = 1, 1.14 (LJ) against 2.77 (soft disks)." / "At high T* both fluids look alike: repulsion sets the structure."  (check the second with g(r) data at T*=4; if false, tell me)
13 bg_side. Title CONCLUSIONS. Numbered: "The 2D code reproduces the reference g(r) of Lennard-Jones." / "Repulsion sets the structure of the fluid. Attraction mainly lowers U and P." / "Hard disks agree with the Henderson equation of state." 
14 bg_side (mirrored or cover). "THANK YOU" huge like the original, "Questions?" below.

Speaker notes on every slide: 2-4 plain English sentences Arnau can say out loud (explain, do not repeat the slide). Notes for 6 and 11 must say that MC has no time: it is a sequence of attempted moves, not a real movie.

## Outputs
`deck.py` builds two files from the same code: `SIMCON_MC2D_canva.pptx` (posters as pictures where videos go, each picture's shape name = video file name, < 30 MB) and
`SIMCON_MC2D.pptx` (videos embedded with AddMediaObject2, poster via MediaFormat or the first frame, autoplay on slide and loop). Native editable text, all images with alt text.
Keep both scripts short and readable. Then export slides of the canva version to PNG 1280x720 in the scratchpad `C:/Users/arnau/AppData/Local/Temp/claude/s/429128285801/scratchpad/slides/`, make a contact sheet, LOOK at every slide, and fix overlaps, overflow, unreadable plots, ugly backgrounds. Also check zip integrity by reopening.
Report under 200 words: files and sizes, peaks measured, deviations, anything doubtful in the physics statements.
