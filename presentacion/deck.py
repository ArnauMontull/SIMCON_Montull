"""Construye SIMCON_MC2D_canva.pptx (posters) y SIMCON_MC2D.pptx (videos incrustados) con PowerPoint por COM.
Uso: python deck.py [slides]   (con 'slides' exporta ademas PNGs 1280x720 y contact_sheet.png a preview_slides/)"""
import sys
import time
import zipfile
from pathlib import Path

import win32com.client
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
A = HERE / "assets"
SLIDES_DIR = HERE / "preview_slides"
TITLE_FONT, BODY_FONT, MONO_FONT = "Garet", "Poppins", "Consolas"
WHITE, SOFT_WHITE = 0xFFFFFF, 0xE2E8F0
NAVY = 10 + 20 * 256 + 60 * 65536
PANEL = 8 + 14 * 256 + 40 * 65536
PANEL_HEAD = 30 + 40 * 256 + 100 * 65536
BORDER_LIGHT = 0xE2E8F0
ACCENT_CYAN = 0xFFDB93  # BGR for #93DBFF


def png_size(name):
    return Image.open(A / name).size


class Deck:
    def __init__(self, full, app=None):
        self.full = full
        self.app = app or win32com.client.Dispatch("PowerPoint.Application")
        self.pres = self.app.Presentations.Add(0)
        self.pres.PageSetup.SlideWidth, self.pres.PageSetup.SlideHeight = 960, 540
        self.sl = None
        self.n_slides = 0
        self.all_texts = []

    def _chk(self, s):
        if ";" in s or "\u2014" in s:
            raise ValueError(f"Forbidden punctuation (; or em-dash) in text: {s!r}")
        self.all_texts.append(s)

    # ---- bloques basicos
    def new(self, bg, notes, mirror=False, header=True, page_label=None, backup=False):
        self._chk(notes)
        n = self.pres.Slides.Count + 1
        self.sl = self.pres.Slides.AddSlide(n, self.pres.SlideMaster.CustomLayouts(7))
        path = A / f"{bg}.jpg"
        if mirror:
            path = A / f"{bg}_mirror.jpg"
            if not path.exists():
                Image.open(A / f"{bg}.jpg").transpose(Image.FLIP_LEFT_RIGHT).save(path, quality=88)
        s = self.sl.Shapes.AddPicture(str(path), False, True, 0, 0, 960, 540)
        s.Name, s.AlternativeText = "background", "Dark background made from the simulated fluid of discs"
        if header:
            self.text(52, 36, 300, 26, "SIMCON Project\rPresentation", 9, bold=True, name="header_left")
            if backup:
                badge = self.sl.Shapes.AddShape(5, 742, 34, 66, 18)
                badge.Adjustments[1] = 0.25
                badge.Fill.ForeColor.RGB, badge.Fill.Transparency = PANEL_HEAD, 0.15
                badge.Line.ForeColor.RGB, badge.Line.Transparency, badge.Line.Weight = ACCENT_CYAN, 0.35, 0.75
                badge.Name = "backup_badge"
                bf = badge.TextFrame2
                bf.MarginLeft = bf.MarginRight = bf.MarginTop = bf.MarginBottom = 0
                bf.VerticalAnchor, bf.WordWrap = 3, False
                bf.TextRange.Text = "BACKUP"
                bf.TextRange.Font.Name, bf.TextRange.Font.Size, bf.TextRange.Font.Bold = BODY_FONT, 8.5, True
                bf.TextRange.Font.Fill.ForeColor.RGB = ACCENT_CYAN
                bf.TextRange.ParagraphFormat.Alignment = 2
            self.text(608, 36, 300, 26, "Arnau Montull", 9, align=3, name="header_right")
        if page_label:
            self.text(848, 506, 60, 20, page_label, 10, align=3, color=SOFT_WHITE, name="page_label")
        self.sl.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = notes

    def text(self, x, y, w, h, s, size=18, bold=False, font=BODY_FONT, align=1, color=WHITE, name=None, glow=False, anchor=1):
        self._chk(s)
        t = self.sl.Shapes.AddTextbox(1, x, y, w, h)
        f = t.TextFrame2
        f.WordWrap, f.AutoSize = True, 0
        f.MarginLeft = f.MarginRight = f.MarginTop = f.MarginBottom = 0
        f.VerticalAnchor = anchor
        f.TextRange.Text = s
        r = f.TextRange
        r.Font.Name, r.Font.Size, r.Font.Bold, r.Font.Fill.ForeColor.RGB = font, size, bold, color
        r.ParagraphFormat.Alignment = align
        if glow:
            r.Font.Glow.Radius, r.Font.Glow.Color.RGB, r.Font.Glow.Transparency = 10, WHITE, 0.5
        t.Height = h
        if name:
            t.Name = name
        return t

    def title(self, s, x=52, w=856, size=36):
        return self.text(x, 72, w, 52, s, size, True, TITLE_FONT, glow=True, name="title")

    def sup(self, shape, sub):
        r = shape.TextFrame.TextRange
        idx = r.Text.find(sub)
        if idx >= 0:
            r.Characters(idx + 1, len(sub)).Font.Superscript = True

    def point(self, n, x, y, w, s, size=17, h=78):
        c = self.sl.Shapes.AddShape(9, x, y, 28, 28)
        c.Fill.ForeColor.RGB, c.Line.Visible = WHITE, False
        c.Name = f"num_{n}"
        f = c.TextFrame2
        f.MarginLeft = f.MarginRight = f.MarginTop = f.MarginBottom = 0
        f.VerticalAnchor, f.WordWrap = 3, False
        f.TextRange.Text = str(n)
        f.TextRange.Font.Name, f.TextRange.Font.Size, f.TextRange.Font.Bold = BODY_FONT, 15, True
        f.TextRange.Font.Fill.ForeColor.RGB = NAVY
        f.TextRange.ParagraphFormat.Alignment = 2
        return self.text(x + 40, y, w - 40, h, s, size, name=f"point_{n}")

    def panel(self, x, y, w, h, transp=0.35, color=PANEL):
        p = self.sl.Shapes.AddShape(5, x, y, w, h)
        p.Adjustments[1] = 0.04
        p.Fill.ForeColor.RGB, p.Fill.Transparency = color, transp
        p.Line.ForeColor.RGB, p.Line.Transparency, p.Line.Weight = WHITE, 0.7, 0.75
        p.Name = "panel"
        return p

    def plot_card(self, img, x, y, w, h=None, pad=8, alt=""):
        pw, ph = png_size(img)
        if h is None:
            img_w = w - 2 * pad
            img_h = img_w * ph / pw
            card_w, card_h = w, img_h + 2 * pad
            ix, iy = x + pad, y + pad
        else:
            avail_w, avail_h = w - 2 * pad, h - 2 * pad
            scale = min(avail_w / pw, avail_h / ph)
            img_w, img_h = pw * scale, ph * scale
            card_w, card_h = w, h
            ix = x + (w - img_w) / 2
            iy = y + (h - img_h) / 2
        card = self.sl.Shapes.AddShape(5, x, y, card_w, card_h)
        card.Adjustments[1] = 0.025
        card.Fill.ForeColor.RGB, card.Fill.Transparency = WHITE, 0.0
        card.Line.ForeColor.RGB, card.Line.Transparency, card.Line.Weight = BORDER_LIGHT, 0.25, 0.75
        card.Name = f"card_{img}"
        pic = self.sl.Shapes.AddPicture(str(A / img), False, True, ix, iy, img_w, img_h)
        pic.Name, pic.AlternativeText = img, alt
        return pic

    def pic(self, name, x, y, w=None, h=None, alt=""):
        pw, ph = png_size(name) if name.endswith(".png") else Image.open(A / name).size
        if w is None:
            w = h * pw / ph
        h = w * ph / pw
        s = self.sl.Shapes.AddPicture(str(A / name), False, True, x, y, w, h)
        s.Name, s.AlternativeText = name, alt
        return s

    def video(self, mp4, poster, x, y, w, h, alt):
        if self.full:
            s = self.sl.Shapes.AddMediaObject2(str(A / mp4), False, True, x, y, w, h)
            try:
                s.Fill.UserPicture(str(A / poster))
            except Exception as e:
                print("poster:", e)
            ps = s.AnimationSettings.PlaySettings
            ps.PlayOnEntry, ps.LoopUntilStopped, ps.HideWhileNotPlaying = True, True, False
        else:
            s = self.sl.Shapes.AddPicture(str(A / poster), False, True, x, y, w, h)
        s.Name, s.AlternativeText = mp4, alt
        return s

    def table(self, x, y, w, rows, colw, rowh, size=16, name="table", alt="Data table"):
        for row in rows:
            for cell in row:
                self._chk(cell)
        t = self.sl.Shapes.AddTable(len(rows), len(rows[0]), x, y, w, rowh * len(rows))
        t.Name, t.AlternativeText = name, alt
        tb = t.Table
        tb.ApplyStyle("{2D5ABB26-0587-4C30-8999-92F81FD0307C}", False)
        for j, cw in enumerate(colw):
            tb.Columns(j + 1).Width = cw
        for i, row in enumerate(rows):
            tb.Rows(i + 1).Height = rowh
            for j, s in enumerate(row):
                c = tb.Cell(i + 1, j + 1)
                c.Shape.Fill.ForeColor.RGB = PANEL_HEAD if i == 0 else PANEL
                c.Shape.Fill.Transparency = 0.15 if i == 0 else 0.35
                tf = c.Shape.TextFrame2
                tf.VerticalAnchor = 3
                tf.MarginLeft = tf.MarginRight = 6
                tf.MarginTop = tf.MarginBottom = 2
                tf.TextRange.Text = s
                r = tf.TextRange
                r.Font.Name, r.Font.Size, r.Font.Bold = BODY_FONT, size, (i == 0 or j == 0)
                r.Font.Fill.ForeColor.RGB = WHITE
                r.ParagraphFormat.Alignment = 2
                for b in (1, 2, 3, 4):
                    c.Borders(b).ForeColor.RGB, c.Borders(b).Weight, c.Borders(b).Transparency = WHITE, 0.75, 0.55
        return t

    def save(self, path):
        self.n_slides = self.pres.Slides.Count
        self.pres.SaveAs(str(path))
        self.name = Path(path).name
        time.sleep(0.4)

    def close(self, quit_if_idle=True):
        try:
            self.pres.Close()
            if quit_if_idle and self.app.Presentations.Count == 0:
                self.app.Quit()
        except Exception as e:
            print("close:", e)


def build(full, out, app=None):
    d = Deck(full, app=app)

    # ============================================================ 1. PORTADA
    d.new("bg_cover",
          "This project simulates a two-dimensional fluid of 256 atoms with the Monte Carlo method. "
          "All results are presented in reduced units where sigma and epsilon equal one, and we compare three interactions to see how repulsion and attraction shape the fluid.",
          header=False)
    band = d.sl.Shapes.AddShape(1, -40, 95, 1040, 350)
    band.Fill.ForeColor.RGB, band.Fill.Transparency, band.Line.Visible, band.SoftEdge.Radius = PANEL, 0.35, False, 45
    band.Name = "title_band"
    d.panel(300, 468, 360, 36, 0.3)
    d.text(52, 120, 856, 70, "M O N T E   C A R L O", 48, True, TITLE_FONT, 2, glow=True, name="title")
    d.text(52, 175, 856, 250, "2D", 200, True, TITLE_FONT, 2, glow=True, name="title_2D")
    d.text(52, 473, 856, 28, "Structure of a two-dimensional fluid", 16, align=2, name="subtitle")

    # ============================================================ 2. THE GOAL
    d.new("bg_planet",
          "We keep the reduced density fixed at 0.64 and change only the pair interaction between atoms. "
          "All results are shown in reduced units where sigma and epsilon equal one, and the conversion table to real argon is fixed across the whole talk.",
          page_label="2 / 15")
    d.title("THE GOAL")
    d.point(1, 52, 146, 420, "Simulate a 2D fluid of N = 256 atoms in the (N, V, T) ensemble at density ρ* = 0.64.")
    d.point(2, 52, 238, 420, "Compare three interactions: Lennard-Jones, soft disks (WCA) and hard disks.")
    d.point(3, 52, 318, 420, "Measure energy U*, pressure P* and radial structure g(r) at T* = 4, 2 and 1.")
    d.plot_card("p_potentials.png", 494, 134, w=414, pad=8,
                alt="Plot of the three pair potentials u(r)/eps against r/sigma: Lennard-Jones, soft disks and hard disks")

    # ============================================================ 3. SIMULATION SETUP
    d.new("bg_plain",
          "Each Monte Carlo cycle consists of N = 256 random single-atom trial displacements. "
          "We tune the maximum step delta during the 10 percent equilibration stage to keep acceptance near 50 percent, increasing delta with temperature from about 0.44 to 0.62 sigma.",
          page_label="3 / 15")
    d.title("SIMULATION SETUP")
    d.panel(52, 136, 434, 344, 0.35)
    d.text(72, 148, 394, 28, "System & Sampling Protocol", 18, True, color=ACCENT_CYAN, name="setup_h1")
    setup_rows = [
        ["Parameter", "Value"],
        ["Ensemble & N", "(N, V, T), N = 256 (16 x 16 start)"],
        ["Box & Density", "L* = 20, a* = 1.25, ρ* = 0.64"],
        ["Cutoffs (rc*)", "2.5 (LJ + tails), 2^(1/6) (WCA), 1 (HD)"],
        ["MC Cycles", "10⁶ (10% burn-in, nsamp = 500)"],
        ["Boundaries", "2D PBC, minimum image (L*/2 = 10)"],
        ["1 MC Cycle", "N = 256 random single-atom moves"],
    ]
    d.table(70, 184, 398, setup_rows, (138, 260), 40, size=13.5, name="table_setup", alt="Simulation parameters")

    d.text(508, 136, 400, 26, "Step Size δ* Tuning (~50% Accept.)", 17, True, color=ACCENT_CYAN, name="setup_h2")
    delta_rows = [
        ["Potential", "T*", "δ* (σ)", "Accept."],
        ["LJ", "1.0", "0.44", "49.1%"],
        ["LJ", "2.0", "0.53", "49.3%"],
        ["LJ", "4.0", "0.62", "49.9%"],
        ["WCA", "1.0 - 4.0", "0.51 - 0.64", "48.8 - 50.2%"],
        ["HD", "any", "0.485", "49.5%"],
    ]
    d.table(508, 168, 400, delta_rows, (96, 94, 102, 108), 38, size=13.5, name="table_delta", alt="Tuned step size delta and acceptance rate")
    d.panel(508, 408, 400, 72, 0.30)
    d.text(522, 416, 372, 56, "Higher T* raises Boltzmann acceptance, so δ* increases from 0.44 to 0.62 σ to keep ~50% moves accepted.", 13.5, name="setup_note")

    # ============================================================ 4. METROPOLIS
    d.new("bg_plain",
          "Metropolis is the core engine. In every cycle we pick N atoms at random one by one, try a uniform displacement in a square of side delta, and evaluate the energy change. "
          "Downhill moves always accept, while uphill moves accept with probability exp(-beta delta U).",
          page_label="4 / 15")
    d.title("METROPOLIS")
    for i, s in enumerate(("Pick one atom at random.", "Try a small random displacement (±δ*/2).", "Compute single-atom ΔU*.", "Accept with probability:")):
        d.point(i + 1, 52, 146 + 62 * i, 294, s, size=16.5)
    d.pic("eq_metro.png", 52, 404, w=288, alt="Formula: acceptance probability equals min(1, exp(-beta delta U))")
    d.video("metropolis.mp4", "poster_metropolis.jpg", 358, 146, 550, 309.4, "Animation of Metropolis moves, accepted and rejected")

    # ============================================================ 5. FROM 3D TO 2D
    d.new("bg_plain",
          "Going from our 3D Practical 3 code to 2D involves both mechanical loop changes and two physical changes. "
          "Coordinates shrink from three to two components, the shell element becomes a 2D ring 2 pi r dr, the virial carries 1 over 2A, and LJ keeps analytical 2D tail corrections.",
          page_label="5 / 15")
    d.title("FROM 3D TO 2D")
    d.panel(52, 132, 856, 60, 0.30)
    d.text(68, 139, 824, 20, "Code refactor (mcnvt.f90 -> mc2D.f90):", 12.5, True, color=ACCENT_CYAN, name="diff_head")
    d.text(68, 161, 824, 24, "r(3,N) -> r(2,N)   |   loops l = 1, 2   |   rho = N / L^2   |   2D PBC & minimum image", 13.5, True, MONO_FONT, name="diff_code")

    d.panel(52, 206, 416, 282); d.panel(492, 206, 416, 282)
    d.text(74, 220, 372, 30, "Radial distribution", 21, True, name="head_gdr")
    d.pic("eq_gdr.png", 86, 266, w=346, alt="Formula: g(r) = <n(r, r+dr)> / (rho 2 pi r dr)")
    d.text(74, 392, 372, 84, "A spherical shell becomes a 2D ring:\n4πr² dr → 2πr dr", 16.5, name="note_gdr")

    d.text(514, 220, 372, 30, "Pressure & 2D tails", 21, True, name="head_P")
    d.pic("eq_P.png", 514, 268, w=372, alt="Formula: P = rho k T - (1/(2A)) < sum r_ij u'(r_ij) >")
    d.text(514, 376, 372, 102, "Virial factor 1/(3V) → 1/(2A).\n2D LJ tails: ∫ u(r) 2πr dr beyond rc = 2.5σ\n(zero for WCA and hard disks).", 15.5, name="note_P")

    # ============================================================ 6. REDUCED UNITS
    d.new("bg_plain",
          "All results are shown in reduced units where sigma and epsilon equal one, and the conversion table to real argon is fixed across the whole talk. "
          "In two dimensions, pressure has units of force per unit length, measured in millinewtons per metre.",
          page_label="6 / 15")
    d.title("REDUCED UNITS")
    rows = [["", "Reduced", "Unit", "Argon (LJ)"],
            ["T", "T* = 1, 2, 4", "ε/k = 119.8 K", "119.8, 239.6, 479.2 K"],
            ["ρ", "ρ* = 0.64", "1/σ²", "0.0552 Å⁻²"],
            ["U/N", "U*/N = -1.75, -1.47, -0.97", "ε = 0.996 kJ/mol", "-1.75, -1.46, -0.97 kJ/mol"],
            ["P", "P* = 1.14, 3.35, 7.24", "ε/σ² = 14.3 mN/m", "16.2, 47.7, 103 mN/m"]]
    d.table(52, 146, 856, rows, (80, 262, 220, 294), 54, size=16.5, name="table_units", alt="Table of reduced units and argon mapping")
    d.text(52, 434, 856, 54, "All plots and slides use reduced units (σ = 1, ε = 1). This table maps them to 2D argon.\rIn 2D, pressure is a force per unit length (mN/m).", 15, name="note")

    # ============================================================ 7. THE LATTICE MELTS
    d.new("bg_plain",
          "These animations come directly from our real Fortran simulation configurations, not external cartoons. "
          "Still, Monte Carlo has no physical time, so every frame is just a sequence of equilibrium sweeps showing how the initial square lattice melts and mixes.",
          page_label="7 / 15")
    d.title("THE LATTICE MELTS")
    d.video("melting.mp4", "poster_melting.jpg", 166, 132, 628, 353, "Animation of the square lattice melting, Lennard-Jones")
    d.text(52, 489, 856, 22, "Generated from our mc2D.f90 trajectories. Colour: initial column. MC sweeps are not physical time.", 14, align=2, name="caption")

    # ============================================================ 8. LENNARD-JONES & g(r)
    d.new("bg_planet",
          "At density 0.64 and T star between 1 and 4 we are always in the homogeneous fluid phase, well above the truncated 2D LJ critical temperature 0.46 (rc = 2.5 sigma) and well below freezing. "
          "Notice g(r) starts at zero due to core exclusion, peaks near 1.09 sigma with about 5.2 neighbours, and decays to one, ruling out crystalline long-range order.",
          page_label="8 / 15")
    d.title("LENNARD-JONES & g(r)")
    d.plot_card("p_gdr_LJ.png", 48, 134, w=468, pad=8,
                alt="Plot of g(r) for Lennard-Jones at T star 1, 2 and 4 with exclusion zone and shells")
    d.point(1, 536, 136, 372, "Core excluded (r < σ, g = 0). 1st peak at 1.09σ has n₁ ≈ 5.2 neighbours (T* = 1).", size=16, h=76)
    d.point(2, 536, 224, 372, "g(r) → 1 at large r: homogeneous fluid with no long-range crystalline order.", size=16, h=76)
    d.point(3, 536, 312, 372, "Supercritical liquid-like fluid: Tc* ≈ 0.46 (rc = 2.5σ) < T* (Smit & Frenkel 1991).", size=16, h=76)

    # ============================================================ 9. SOFT DISKS (WCA)
    d.new("bg_planet",
          "Soft disks are Lennard-Jones cut at its minimum 2 to the 1/6 sigma and shifted up by epsilon so only pure repulsion remains, with zero long-range tail. "
          "The movie shows real equilibrium sweeps from our simulation.",
          page_label="9 / 15")
    d.title("SOFT DISKS (WCA)")
    d.pic("eq_soft.png", 52, 142, w=400, alt="Formula: soft disk potential equals LJ plus epsilon for r <= 2^(1/6) sigma, zero otherwise")
    p1 = d.point(1, 52, 258, 446, "Cut at the LJ minimum, r = 21/6σ: only repulsion remains.")
    d.sup(p1, "1/6")
    d.point(2, 52, 344, 446, "Shifted up by +ε so potential and force reach zero smoothly (zero tail).")
    d.video("v_soft.mp4", "poster_soft.jpg", 552, 124, 322, 322, "Animation of 256 soft disks, sweeps 0 to 600")
    d.panel(552, 452, 322, 24, 0.15)
    d.text(552, 455, 322, 20, "Real mc2D.f90 sweeps (no physical time).", 12, align=2, color=SOFT_WHITE, name="cap_soft")

    # ============================================================ 10. HARD DISKS
    d.new("bg_plain",
          "For hard disks the potential is infinite inside sigma and zero outside. "
          "Because temperature cancels out of the Boltzmann factor when delta U is zero or infinite, the fluid structure depends solely on the density rho star.",
          page_label="10 / 15")
    d.title("HARD DISKS")
    d.pic("eq_hd.png", 52, 148, w=340, alt="Formula: hard disk potential is infinity for r <= sigma and zero above")
    for i, s in enumerate(("Overlap: infinite energy, always rejected.", "No overlap: ΔU = 0, always accepted.", "Temperature plays no role: structure depends only on ρ*.")):
        d.point(i + 1, 52, 276 + 70 * i, 446, s)
    d.video("v_hard.mp4", "poster_hard.jpg", 548, 132, 330, 330, "Animation of 256 hard disks, sweeps 0 to 600")
    d.text(548, 468, 330, 22, "Real mc2D.f90 sweeps (no physical time).", 12, align=2, color=SOFT_WHITE, name="cap_hard")

    # ============================================================ 11. HARD DISKS: PRESSURE
    d.new("bg_plain",
          "Because the hard-disk potential has infinite slope at contact, the virial reduces to the contact value g at sigma plus. "
          "Extrapolating with a parabola between 1 and 1.2 sigma gives g(sigma+) = 3.12 at 10^7 cycles (3.15 at 10^6), yielding Z = 4.14 to 4.17 in close agreement with Henderson 4.17.",
          page_label="11 / 15")
    d.title("HARD DISKS: PRESSURE")
    d.pic("eq_Phd.png", 52, 138, w=380, alt="Formula: P = rho k T [1 + (pi/2) rho sigma^2 g(sigma+)]")
    d.text(52, 232, 392, 76, "Virial acts only at contact. Parabolic fit in 1 < r* < 1.2 gives g(σ⁺) = 3.12 (10⁷) to 3.15 (10⁶).", 16.5, name="note")
    for x, val, lab in ((52, "4.14", "MC 10⁷ (Z_quad)\r10⁶ gives 4.17"), (252, "4.17", "Henderson (1975)\rSPT = 4.04")):
        d.text(x, 322, 190, 68, val, 52, True, TITLE_FONT, glow=True, name="stat")
        d.text(x, 398, 190, 56, lab, 14.5, name="stat_label")
    d.plot_card("p_hd_contact.png", 460, 134, w=448, pad=8,
                alt="Zoom of hard-disk g(r) near contact with linear and quadratic fits extrapolated to r=sigma")

    # ============================================================ 12. THREE POTENTIALS
    d.new("bg_plain",
          "Here we compare all three potentials directly, both in the animation at T star equal to 1 and in overlaid g(r) curves at T star 1 and 4. "
          "At T star 1, Lennard-Jones and soft disks share similar packing while attraction raises the first peak. At T star 4, LJ and WCA nearly overlap because repulsion dominates.",
          page_label="12 / 15")
    d.title("THREE POTENTIALS")
    d.video("gdr.mp4", "poster_gdr.jpg", 52, 134, 430, 242, "Animation: neighbours of one disk and average g(r) for all three potentials")
    d.text(52, 381, 430, 20, "Real mc2D.f90 sweeps (T* = 1). MC has no physical time.", 12.5, align=2, color=SOFT_WHITE, name="caption")
    d.point(1, 52, 410, 430, "T* = 1: attraction lifts LJ peak (2.66 vs 2.43 WCA).", size=14.5, h=42)
    d.point(2, 52, 454, 430, "T* = 4: LJ & WCA collapse (2.01 vs 1.98), repulsion sets structure.", size=14.5, h=42)
    d.plot_card("p_gdr_compare.png", 502, 132, w=406, pad=8,
                alt="Overlaid g(r) comparing Lennard-Jones, soft disks and hard disks at T*=1 and T*=4")

    # ============================================================ 13. ENERGY, PRESSURE & PHASES
    d.new("bg_plain",
          "Our fine 24-temperature scan reveals the full equation of state from T star 0.35 to 4.5. "
          "At fixed density and T star 1, attraction lowers energy and pressure from 2.77 down to 1.14, and drives liquid-vapour coexistence below Tc star 0.46 (truncated at rc = 2.5 sigma).",
          page_label="13 / 15")
    d.title("ENERGY, PRESSURE & PHASES")
    d.plot_card("p_UP.png", 86, 126, w=788, pad=8,
                alt="Continuous 24-temperature curves of U*/N and P* vs T* for LJ and WCA with Tc*, hard disks and ideal gas")
    d.point(1, 52, 424, 416, "Attraction lowers U* and P* (T* = 1: 1.14 vs 2.77) and drives coexistence below Tc* ≈ 0.46.", size=14.5, h=64)
    d.point(2, 492, 424, 416, "At high T*, thermal energy dominates the well so LJ and WCA converge toward repulsive scaling.", size=14.5, h=64)

    # ============================================================ 14. CONCLUSIONS
    d.new("bg_side",
          "To conclude. Our 2D code is validated against reference LJ curves, step-count convergence and literature. "
          "Short-range repulsion sets the fluid structure while attraction lowers energy and pressure. At rho star 0.64 and T star above 1 we remain in the supercritical fluid, and hard disks match Henderson and Kolafa & Rottner.",
          page_label="14 / 15")
    d.title("CONCLUSIONS", w=560)
    concl = (
        "2D MC code validated against reference LJ g(r), block convergence and size scaling.",
        "Repulsion sets the fluid structure, while attraction mainly lowers U* and P*.",
        "At ρ* = 0.64 and T* ≥ 1 the system is a supercritical fluid above Tc* ≈ 0.46 (rc = 2.5σ).",
        "Hard-disk contact pressure agrees with Kolafa & Rottner (4.16) and Henderson (4.17).",
    )
    for i, s in enumerate(concl):
        d.point(i + 1, 52, 144 + 86 * i, 540, s, size=17.5, h=76)

    # ============================================================ 15. THANK YOU
    d.new("bg_side", "Thank you for listening. I am happy to answer any question.", mirror=True, header=False)
    d.text(380, 170, 540, 120, "THANK YOU", 72, True, TITLE_FONT, glow=True, name="title")
    d.text(380, 290, 540, 60, "Questions?", 32, name="subtitle")

    # ============================================================ BACKSLIDES B1 - B8
    # B1: CONVERGENCE WITH MC STEPS
    d.new("bg_plain",
          "We tested convergence from 10^5 up to 3 times 10^7 MC cycles using 10-block averaging. "
          "Both U*/N and P* converge by 10^6 cycles within statistical uncertainty, and block errors follow the expected N_cycl^-1/2 law.",
          page_label="B1", backup=True)
    d.title("CONVERGENCE WITH MC STEPS", size=34)
    d.plot_card("p_conv_steps.png", 52, 134, w=566, pad=8,
                alt="Convergence of U*/N, P*, Z_quad and block error vs MC cycles N_cycl")
    d.point(1, 636, 146, 272, "Swept N_cycl from 10⁵ to 3×10⁷ cycles (10-block averages).", size=15, h=86)
    d.point(2, 636, 248, 272, "10⁶ baseline already agrees with 3×10⁷ within error bars.", size=15, h=86)
    d.point(3, 636, 350, 272, "Block error σ_P decays cleanly as N_cycl^(-1/2), confirming ergodicity.", size=15, h=92)

    # B2: FINITE-SIZE SCALING
    d.new("bg_plain",
          "Finite-size scaling checks atom numbers from N = 64 upward at fixed density 0.64. "
          "Energy per atom, pressure and radial distribution g(r) are already stable at our production size N = 256, where L*/2 = 10 exceeds the 2.5 sigma cutoff.",
          page_label="B2", backup=True)
    d.title("FINITE-SIZE SCALING", size=34)
    d.plot_card("p_finite_size.png", 60, 132, w=840, pad=8,
                alt="Finite-size scaling of U*/N, P* and g(r) from N=64 upward")
    d.point(1, 52, 424, 416, "U*/N and P* stabilize by N = 256 within statistical block errors.", size=15, h=64)
    d.point(2, 492, 424, 416, "g(r) curves overlap completely: L*/2 = 10 > rc* = 2.5 avoids box truncation artifacts.", size=15, h=64)

    # B3: PHASE DIAGRAM: GAS OR LIQUID?
    d.new("bg_plain",
          "For 2D Lennard-Jones truncated at rc = 2.5 sigma (unshifted), Smit and Frenkel 1991 report Tc* = 0.459 (and Ouyang et al. 2011 give 0.457), whereas the full untruncated LJ critical point sits at 0.515. "
          "Our main runs at rho* = 0.64 and T* = 1, 2 and 4 lie strictly in the supercritical homogeneous fluid, far from both condensation and solidification.",
          page_label="B3", backup=True)
    d.title("PHASE DIAGRAM: GAS OR LIQUID?", size=32)
    d.plot_card("p_phase_diagram.png", 52, 134, w=512, pad=8,
                alt="Schematic 2D LJ phase diagram showing truncated critical point Tc*=0.46, L-V dome, solid and E1 trajectory")
    d.point(1, 584, 146, 324, "Truncated 2D LJ (rc = 2.5σ): Tc* ≈ 0.46 (0.515 full LJ), triple line Tt* ≈ 0.415.", size=15, h=90)
    d.point(2, 584, 250, 324, "Our T* = 1, 2, 4 at ρ* = 0.64 are supercritical fluid: no gas-liquid coexistence.", size=15, h=90)
    d.point(3, 584, 354, 324, "Cooling below Tc* enters L-V coexistence, and below Tt* forms solid clusters.", size=15, h=90)

    # B4: GAS vs FLUID vs 2D SOLID
    d.new("bg_plain",
          "Scanning density confirms how g(r) and the hexatic order parameter Psi6 distinguish gas, dense fluid and 2D triangular solid. "
          "In the equilibrated 30M-step solid at rho* = 0.90 and T* = 0.45, Psi6 reaches 0.86 and the second peak clearly splits into sqrt(3)a and 2a.",
          page_label="B4", backup=True)
    d.title("GAS vs FLUID vs 2D SOLID", size=34)
    d.plot_card("p_phases_3regimes.png", 50, 134, w=618, pad=8,
                alt="2x3 panel of snapshots with |Psi6| and g(r) for Gas, Dense fluid and 2D Solid")
    d.point(1, 684, 146, 224, "Gas (ρ*=0.10): |Ψ₆| = 0.00, fast decay of g(r) → 1.", size=14.5, h=96)
    d.point(2, 684, 258, 224, "Dense fluid (ρ*=0.64): |Ψ₆| = 0.09, damped coordination shells.", size=14.5, h=96)
    d.point(3, 684, 370, 224, "2D Solid (ρ*=0.90): |Ψ₆| = 0.86, split 2nd peak at √3a and 2a.", size=14.5, h=96)

    # B5: FINE T* SCAN & HEAT CAPACITY
    d.new("bg_plain",
          "The excess heat capacity Cv_ex = N Var(u) / T*^2 is a sensitive probe of phase separation. "
          "Below Tc* ≈ 0.46 (rc = 2.5 sigma), LJ develops large fluctuations and Cv_ex spikes, and below Tt* ≈ 0.415 the clusters become crystalline, whereas purely repulsive WCA stays flat around 0.25.",
          page_label="B5", backup=True)
    d.title("FINE T* SCAN & HEAT CAPACITY", size=32)
    d.plot_card("p_fine_T_Cv.png", 150, 128, w=660, pad=8,
                alt="Excess heat capacity Cv_ex, first peak height g_max vs T*, and snapshots at T*=0.40 and 1.00")
    d.point(1, 52, 428, 416, "Below Tc* ≈ 0.46, LJ separates and Cv_ex spikes (at T* = 0.40 < Tt*, solid clusters).", size=14.5, h=64)
    d.point(2, 492, 428, 416, "Purely repulsive WCA shows no critical point: Cv_ex stays flat near ~0.25.", size=14.5, h=64)

    # B6: REAL DATA & LITERATURE
    d.new("bg_plain",
          "Our simulations agree quantitatively with 2D liquid-state benchmarks and experimental monolayer argon on graphite. "
          "Hard disks match Kolafa and Rottner 2006 across the fluid branch, cross the Bernard and Krauth 2011 hexatic window, and track Liu 2021 in the solid, while WCA matches Barker-Henderson within 2.4 percent.",
          page_label="B6", backup=True)
    d.title("REAL DATA & LITERATURE", size=34)
    d.plot_card("p_literature_hd_wca.png", 66, 134, w=828, pad=8,
                alt="Left: HD Z(eta) vs Kolafa & Rottner, Bernard & Krauth and Liu 2021. Right: WCA P(T*) vs Barker-Henderson")
    d.panel(52, 434, 856, 58, 0.30)
    d.text(68, 440, 824, 46,
           "• Argon on graphite: Tc(exp) ≈ 55-60 K vs full 2D LJ Tc* ≈ 0.515 → 61.7 K (truncated rc=2.5σ: 0.46).\r"
           "• HD fluid (Kolafa & Rottner 2006) → hexatic 0.700-0.716 (Bernard & Krauth 2011) → solid (Liu 2021).",
           13.5, name="lit_note")

    # B7: 2D TAIL CORRECTIONS & HD FIT
    d.new("bg_plain",
          "In 2D Lennard-Jones truncated at rc = 2.5 sigma, analytical tail corrections come from integrating u(r) 2 pi r dr from rc to infinity. "
          "For hard disks, comparing linear, quadratic and exponential contact fits confirms Henderson within 0.8 percent.",
          page_label="B7", backup=True)
    d.title("2D TAIL CORRECTIONS & HD FIT", size=32)
    d.panel(52, 136, 418, 348, 0.35)
    d.text(72, 150, 378, 28, "2D LJ Tail Corrections (rc* = 2.5)", 17, True, color=ACCENT_CYAN, name="tail_h")
    d.text(72, 190, 378, 128,
           "Assuming g(r) = 1 for r > rc*:\r\n"
           "U_tail* / N = π ρ* [ 2/(5 rc*¹⁰) - 1/rc*⁴ ]\r\n"
           "P_tail* = π ρ*² [ 12/(5 rc*¹⁰) - 3/rc*⁴ ]",
           14.5, name="tail_eq")
    tail_rows = [
        ["Potential", "U_tail*/N", "P_tail*"],
        ["LJ (rc*=2.5)", "-0.0514", "-0.0985"],
        ["WCA / HD", "0.0000", "0.0000"],
    ]
    d.table(72, 336, 378, tail_rows, (138, 120, 120), 40, size=13.5, name="table_tails", alt="2D tail correction values")

    d.panel(490, 136, 418, 348, 0.35)
    d.text(510, 150, 378, 28, "Hard Disks Contact Fit (1 < r* < 1.2)", 17, True, color=ACCENT_CYAN, name="hd_h")
    hd_rows = [
        ["Method / Ref.", "g(σ⁺)", "Z = P/(ρkT)"],
        ["Linear (10⁷)", "3.046", "4.063"],
        ["Quadratic (10⁷)", "3.119", "4.136"],
        ["Exponential (10⁷)", "3.120", "4.137"],
        ["Quadratic (10⁶)", "3.151", "4.168"],
        ["SPT (Helfand 1961)", "3.016", "4.043"],
        ["Henderson (1975)", "3.154", "4.171"],
    ]
    d.table(508, 190, 382, hd_rows, (166, 98, 118), 38, size=13, name="table_hd", alt="Comparison of HD contact extrapolations and theory")

    # B8: 3D -> 2D CODE DIFF & Q1-Q4
    d.new("bg_plain",
          "This summary maps the exact edits made from the 3D Practical 3 template mcnvt.f90 to mc2D.f90 alongside concise answers to Questions 1 to 4 of the project assignment.",
          page_label="B8", backup=True)
    d.title("3D → 2D CODE DIFF & Q1-Q4", size=32)
    d.panel(52, 136, 386, 348, 0.35)
    d.text(70, 148, 350, 28, "mcnvt.f90 → mc2D.f90 Diff", 16.5, True, color=ACCENT_CYAN, name="code_h")
    diff_lines = (
        "• Arrays: r(3,N) → r(2,N), rij(2), rio(2)\r"
        "• Loops: do l = 1, 3 → do l = 1, 2\r"
        "• Density: ρ = N / L³ → N / L²\r"
        "• Virial: 1/(3V) → 1/(2A) + 2D tails\r"
        "• Shell norm: 4πr²dr → π(j²-(j-1)²)Δr²\r"
        "• Potentials: ipot = 1 (LJ), 2 (WCA), 3 (HD)\r"
        "• HD branch: overlap check, no exp(-βΔU)"
    )
    d.text(70, 184, 350, 286, diff_lines, 13.5, name="code_diff")

    q_rows = [
        ["Q", "Core Principle", "Key Result"],
        ["Q1", "2D ring dA = 2πr dr, virial 1/(2A), pair +2", "g(r) & Z from planar geometry"],
        ["Q2", "Reduced units r*=r/σ, T*=kBT/ε", "T*=1..4 maps to 119.8..479.2 K Ar"],
        ["Q3", "WCA cut at 2^(1/6)σ, shift +ε", "Continuous repulsive force, zero tail"],
        ["Q4", "HD: ΔU ∈ {0, ∞} cancels β = 1/T*", "Structure & Z depend only on η"],
    ]
    d.table(454, 136, 454, q_rows, (46, 204, 204), 68, size=13, name="table_q14", alt="Summary of assignment questions Q1 to Q4")

    # B9: LJ ISOTHERMS & DILUTE VIRIAL LIMIT (X1 + X4)
    d.new("bg_plain",
          "Our extra campaign maps 54 state points along three LJ isotherms plus 18 dilute-gas checks. "
          "At T* = 0.45 (just below Tc* = 0.46) a clear van der Waals loop appears, and in the dilute gas our virial pressure matches the exact full 2D LJ second virial coefficient B2 because analytical tail corrections are included in sampling.",
          page_label="B9", backup=True)
    d.title("LJ ISOTHERMS & DILUTE VIRIAL CHECK", size=32)
    d.plot_card("x_isotermas.png", 44, 132, w=430, pad=8,
                alt="LJ isotherms P*(rho*) at T*=0.45, 0.70 and 1.00 with coexistence zoom")
    d.plot_card("x_gas_boltzmann.png", 488, 132, w=430, pad=8,
                alt="Dilute gas g(r) vs exp(-beta u(r)) and Z(rho*) vs exact second virial coefficient B2")
    d.point(1, 52, 430, 416, "T* = 0.45 < Tc* ≈ 0.46 shows a finite-size van der Waals loop and high-ρ solid branch.", size=14, h=58)
    d.point(2, 492, 430, 416, "Dilute gas confirms g(r) → exp(-βu) and P_virial matches full 2D LJ B2(T*).", size=14, h=58)

    # B10: HARD-DISK FULL EOS (X2)
    d.new("bg_plain",
          "After fixing the dense hard-disk initialization to a triangular lattice, we measured 18 densities from eta = 0.05 to 0.785. "
          "Our MC compressibility factor matches Kolafa and Rottner 2006 in the fluid, crosses the Bernard and Krauth 2011 hexatic coexistence band, and follows Liu 2021 in the triangular solid.",
          page_label="B10", backup=True)
    d.title("HARD DISKS: FLUID TO 2D SOLID EOS", size=32)
    d.plot_card("x_hd_eos.png", 52, 132, w=560, pad=8,
                alt="Hard-disk compressibility factor Z(eta) from fluid through hexatic band to solid vs literature")
    d.point(1, 630, 146, 278, "18 densities from η = 0.05 to 0.785 initialized on a triangular lattice.", size=15, h=86)
    d.point(2, 630, 248, 278, "Fluid matches Kolafa & Rottner (2006): Z = 4.17 vs 4.16 at η = 0.503.", size=15, h=86)
    d.point(3, 630, 350, 278, "Crosses Bernard & Krauth (2011) hexatic window into Liu (2021) solid EOS.", size=15, h=90)

    # B11: MELTING/FREEZING RAMP & HYSTERESIS (X3 + VIDEO)
    d.new("bg_plain",
          "Heating from a triangular crystal and cooling from a liquid at rho* = 0.85 reveals a sharp melting-freezing hysteresis loop in both energy and hexatic order Psi6. "
          "The movie shows our real 303-segment temperature ramp coloured by local hexatic order.",
          page_label="B11", backup=True)
    d.title("MELTING & FREEZING: HYSTERESIS RAMP", size=32)
    d.plot_card("x_histeresis.png", 44, 130, w=430, h=274, pad=8,
                alt="Heating vs cooling hysteresis loop in U*/N and |Psi6| at rho*=0.85")
    d.video("fusion_congelacion.mp4", "poster_fc.jpg", 494, 130, 420, 236, "Temperature ramp animation coloured by local hexatic order |Psi6|")
    d.text(494, 372, 420, 22, "303 MC segments (T*: 1.20 → 0.25 → 1.20), colour = |ψ₆|.", 12.5, align=2, color=SOFT_WHITE, name="cap_fc")
    d.point(1, 52, 426, 416, "First-order-like hysteresis at ρ* = 0.85: crystal superheats, liquid supercools.", size=14, h=58)
    d.point(2, 492, 426, 416, "Below Tt* ≈ 0.415, local hexatic order |ψ₆| jumps and polycrystal domains freeze.", size=14, h=58)

    d.save(out)
    return d


def make_contact_sheet(pngs, out_path):
    cols = 5
    rows = (len(pngs) + cols - 1) // cols
    tw, th = 384, 216
    pad = 12
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * (th + 22) + (rows + 1) * pad), (15, 23, 42))
    draw = ImageDraw.Draw(sheet)
    for idx, p in enumerate(pngs):
        r, c = divmod(idx, cols)
        x0 = pad + c * (tw + pad)
        y0 = pad + r * (th + 22 + pad)
        im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
        sheet.paste(im, (x0, y0))
        draw.text((x0 + 4, y0 + th + 3), p.stem, fill=(226, 232, 240))
    sheet.save(out_path)
    print("contact_sheet:", out_path, sheet.size)


if __name__ == "__main__":
    app = win32com.client.Dispatch("PowerPoint.Application")
    d = build(False, HERE / "SIMCON_MC2D_canva.pptx", app=app)
    if "slides" in sys.argv:
        SLIDES_DIR.mkdir(parents=True, exist_ok=True)
        for old in SLIDES_DIR.glob("s*.png"):
            old.unlink()
        pngs = []
        for i in range(1, d.n_slides + 1):
            out_png = SLIDES_DIR / f"s{i:02d}.png"
            d.pres.Slides(i).Export(str(out_png), "PNG", 1280, 720)
            pngs.append(out_png)
        make_contact_sheet(pngs, SLIDES_DIR / "contact_sheet.png")
    print(f"Built {d.n_slides} slides (Canva).")
    d.close(False)

    d = build(True, HERE / "SIMCON_MC2D.pptx", app=app)
    print(f"Built {d.n_slides} slides (Full media).")
    d.close()
    for f in ("SIMCON_MC2D_canva.pptx", "SIMCON_MC2D.pptx"):
        fp = HERE / f
        with zipfile.ZipFile(fp, "r") as zf:
            bad = zf.testzip()
            assert bad is None, f"Corrupt zip entry in {f}: {bad}"
        print(f, fp.stat().st_size // 1024, "KB (zip OK)")
