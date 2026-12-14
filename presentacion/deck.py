"""Construye SIMCON_MC2D_canva.pptx (posters) y SIMCON_MC2D.pptx (videos incrustados) con PowerPoint por COM.
Uso: python deck.py [slides]   (con 'slides' exporta ademas los PNG de la version canva)"""
import sys
from pathlib import Path

import win32com.client
from PIL import Image

HERE = Path(__file__).resolve().parent
A = HERE / "assets"
SLIDES_DIR = Path("C:/Users/arnau/AppData/Local/Temp/claude/s/429128285801/scratchpad/slides")
TITLE_FONT, BODY_FONT = "Garet", "Poppins"
WHITE, NAVY, PANEL = 0xFFFFFF, 10 + 20 * 256 + 60 * 65536, 8 + 14 * 256 + 40 * 65536
ASPECT = {p.name: p.stat().st_size for p in A.glob("*.png")}


def png_size(name):
    return Image.open(A / name).size


class Deck:
    def __init__(self, full):
        self.full = full
        self.app = win32com.client.Dispatch("PowerPoint.Application")
        self.pres = self.app.Presentations.Add(0)
        self.pres.PageSetup.SlideWidth, self.pres.PageSetup.SlideHeight = 960, 540
        self.sl = None

    # ---- bloques basicos
    def new(self, bg, notes, mirror=False, header=True):
        n = self.pres.Slides.Count + 1
        self.sl = self.pres.Slides.AddSlide(n, self.pres.SlideMaster.CustomLayouts(7))
        path = A / f"{bg}.jpg"
        if mirror:
            path = A / f"{bg}_mirror.jpg"
            Image.open(A / f"{bg}.jpg").transpose(Image.FLIP_LEFT_RIGHT).save(path, quality=88)
        s = self.sl.Shapes.AddPicture(str(path), False, True, 0, 0, 960, 540)
        s.Name, s.AlternativeText = "background", "Dark background made from the simulated fluid of discs"
        if header:
            self.text(52, 36, 300, 26, "SIMCON Project\rPresentation", 9, bold=True, name="header_left")
            self.text(608, 36, 300, 26, "Arnau Montull", 9, align=3, name="header_right")
        self.sl.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = notes

    def text(self, x, y, w, h, s, size=18, bold=False, font=BODY_FONT, align=1, color=WHITE, name=None, glow=False, anchor=1):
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

    def title(self, s, x=52, w=856):
        return self.text(x, 74, w, 56, s, 38, True, TITLE_FONT, glow=True, name="title")

    def sup(self, shape, sub):
        """Superindice para la primera aparicion de sub (p. ej. '1/6')."""
        r = shape.TextFrame.TextRange
        r.Characters(r.Text.find(sub) + 1, len(sub)).Font.Superscript = True

    def point(self, n, x, y, w, s, size=18):
        c = self.sl.Shapes.AddShape(9, x, y, 30, 30)
        c.Fill.ForeColor.RGB, c.Line.Visible = WHITE, False
        c.Name = f"num_{n}"
        f = c.TextFrame2
        f.MarginLeft = f.MarginRight = f.MarginTop = f.MarginBottom = 0
        f.VerticalAnchor, f.WordWrap = 3, False
        f.TextRange.Text = str(n)
        f.TextRange.Font.Name, f.TextRange.Font.Size, f.TextRange.Font.Bold = BODY_FONT, 16, True
        f.TextRange.Font.Fill.ForeColor.RGB = NAVY
        f.TextRange.ParagraphFormat.Alignment = 2
        return self.text(x + 44, y + 1, w - 44, 80, s, size, name=f"point_{n}")

    def panel(self, x, y, w, h, transp=0.35, color=PANEL):
        p = self.sl.Shapes.AddShape(5, x, y, w, h)
        p.Adjustments[1] = 0.05
        p.Fill.ForeColor.RGB, p.Fill.Transparency = color, transp
        p.Line.ForeColor.RGB, p.Line.Transparency, p.Line.Weight = WHITE, 0.7, 0.75
        p.Name = "panel"
        return p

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

    def table(self, x, y, w, rows, colw, rowh):
        t = self.sl.Shapes.AddTable(len(rows), len(rows[0]), x, y, w, rowh * len(rows))
        t.Name, t.AlternativeText = "table_units", "Table of reduced units and their values for argon"
        tb = t.Table
        tb.ApplyStyle("{2D5ABB26-0587-4C30-8999-92F81FD0307C}", False)
        for j, cw in enumerate(colw):
            tb.Columns(j + 1).Width = cw
        for i, row in enumerate(rows):
            tb.Rows(i + 1).Height = rowh
            for j, s in enumerate(row):
                c = tb.Cell(i + 1, j + 1)
                c.Shape.Fill.ForeColor.RGB = (30 + 40 * 256 + 100 * 65536) if i == 0 else PANEL
                c.Shape.Fill.Transparency = 0.15 if i == 0 else 0.35
                tf = c.Shape.TextFrame2
                tf.VerticalAnchor = 3
                tf.TextRange.Text = s
                r = tf.TextRange
                r.Font.Name, r.Font.Size, r.Font.Bold = BODY_FONT, 17, (i == 0 or j == 0)
                r.Font.Fill.ForeColor.RGB = WHITE
                r.ParagraphFormat.Alignment = 2
                for b in (1, 2, 3, 4):
                    c.Borders(b).ForeColor.RGB, c.Borders(b).Weight, c.Borders(b).Transparency = WHITE, 0.75, 0.55
        return t

    def save(self, path):
        self.pres.SaveAs(str(path))
        self.name = Path(path).name

    def close(self, quit_if_idle=True):
        try:
            self.pres.Close()
            if quit_if_idle and self.app.Presentations.Count == 0:
                self.app.Quit()
        except Exception as e:
            print("close:", e)


def build(full, out):
    d = Deck(full)
    # 1 portada
    d.new("bg_cover", "This project simulates a two-dimensional fluid of 256 atoms with the Monte Carlo method. The picture behind is the real fluid, one frame of the Lennard-Jones simulation. "
          "We will compare three interactions and see how each one shapes the structure of the fluid.", header=False)
    band = d.sl.Shapes.AddShape(1, -40, 95, 1040, 350)
    band.Fill.ForeColor.RGB, band.Fill.Transparency, band.Line.Visible, band.SoftEdge.Radius = PANEL, 0.35, False, 45
    band.Name = "title_band"
    d.panel(300, 468, 360, 36, 0.3)
    d.text(52, 120, 856, 70, "M O N T E   C A R L O", 48, True, TITLE_FONT, 2, glow=True, name="title")
    d.text(52, 175, 856, 250, "2D", 200, True, TITLE_FONT, 2, glow=True, name="title_2D")
    d.text(52, 473, 856, 28, "Structure of a two-dimensional fluid", 16, align=2, name="subtitle")
    # 2 objetivo
    d.new("bg_planet", "We keep the density fixed at 0.64 and change only the interaction between atoms. On the right you can see the three potentials. "
          "Lennard-Jones attracts and repels, soft disks only repel, and hard disks are a wall at the contact distance.")
    d.title("THE GOAL")
    d.point(1, 52, 150, 420, "Simulate a 2D fluid of N = 256 atoms in the (N, V, T) ensemble, at density ρ* = 0.64.")
    d.point(2, 52, 244, 420, "Compare three interactions: Lennard-Jones, soft disks and hard disks.")
    d.point(3, 52, 312, 420, "Measure the energy U, the pressure P and the structure g(r) at T* = 4, 2 and 1.")
    d.panel(500, 126, 372, 276, 0.12)
    d.pic("p_potentials.png", 508, 134, w=356, alt="Plot of the three pair potentials u(r) over epsilon against r over sigma: Lennard-Jones, soft disks and hard disks")
    # 3 Metropolis
    d.new("bg_plain", "Metropolis is the engine of the simulation. We move one atom a little and look at how the energy changes. "
          "If the energy goes down we always accept, and if it goes up we accept with probability e to the minus beta delta U. "
          "The video shows accepted and rejected moves one by one.")
    d.title("METROPOLIS")
    for i, s in enumerate(("Pick one atom at random.", "Try a small random displacement.", "Compute the energy change.", "Accept it with probability:")):
        d.point(i + 1, 52, 150 + 62 * i, 290, s)
    d.pic("eq_metro.png", 52, 408, w=290, alt="Formula: acceptance probability equals the minimum of 1 and e to the minus beta delta U")
    d.video("metropolis.mp4", "poster_metropolis.jpg", 356, 150, 552, 310.5, "Animation of Metropolis moves, accepted and rejected")
    # 4 de 3D a 2D
    d.new("bg_plain", "Two formulas change when we go from three dimensions to two. In the radial distribution the volume of a shell becomes the area of a ring. "
          "In the pressure, the virial term carries one over two A instead of one over three V.")
    d.title("FROM 3D TO 2D")
    d.panel(52, 140, 416, 320); d.panel(492, 140, 416, 320)
    d.text(76, 156, 370, 34, "Radial distribution", 22, True, name="head_gdr")
    d.pic("eq_gdr.png", 82, 214, w=356, alt="Formula: g of r equals average number of atoms between r and r plus dr over rho times 2 pi r dr")
    d.text(76, 362, 370, 80, "A spherical shell becomes a ring: 4πr² dr → 2πr dr", 18, name="note_gdr")
    d.text(516, 156, 370, 34, "Pressure", 22, True, name="head_P")
    d.pic("eq_P.png", 512, 232, w=376, alt="Formula: P equals rho k T minus one over 2A times the average of the sum of r_ij u prime of r_ij")
    d.text(516, 362, 370, 80, "Two dimensions, so the virial carries 1/(2A) instead of 1/(3V)", 18, name="note_P")
    # 5 unidades reducidas
    d.new("bg_plain", "Everything in the simulation is in reduced units, so one run covers any gas that follows Lennard-Jones. "
          "With the argon values, T star equal to 1 is 119.8 kelvin. The pressure in two dimensions is a force per length, so it is in millinewtons per metre.")
    d.title("REDUCED UNITS")
    rows = [["", "Reduced", "Unit", "Argon (LJ)"],
            ["T", "T* = 1, 2, 4", "ε/k = 119.8 K", "119.8, 239.6, 479.2 K"],
            ["ρ", "ρ* = 0.64", "1/σ²", "0.0552 Å⁻²"],
            ["U/N", "U*/N = -1.75, -1.47, -0.97", "ε = 0.996 kJ/mol", "-1.75, -1.46, -0.97 kJ/mol"],
            ["P", "P* = 1.14, 3.35, 7.24", "ε/σ² = 14.3 mN/m", "16.2, 47.7, 103 mN/m"]]
    d.table(52, 150, 856, rows, (80, 262, 220, 294), 56)
    d.text(52, 450, 856, 26, "In 2D, pressure is a force per unit length.", 16, name="note")
    # 6 fusion
    d.new("bg_plain", "This is the Lennard-Jones fluid starting from a square lattice. The colour is the initial column, so you can see how the atoms mix. "
          "Remember that Monte Carlo has no time. It is a sequence of attempted moves, not a real movie of the motion.")
    d.title("THE LATTICE MELTS")
    d.video("melting.mp4", "poster_melting.jpg", 166, 135, 628, 353, "Animation of the square lattice melting, Lennard-Jones")
    d.text(52, 494, 856, 26, "Lennard-Jones, from a square lattice. Colour: initial column.", 16, align=2, name="caption")
    # 7 LJ
    d.new("bg_planet", "These are the Lennard-Jones curves at three temperatures. When we cool the fluid the first peak grows, because neighbours sit closer to the energy minimum. "
          "Far away g goes to one, so there is no long-range order, which is what a liquid looks like.")
    d.title("LENNARD-JONES")
    d.panel(40, 124, 450, 304, 0.12)
    d.pic("p_gdr_LJ.png", 48, 130, w=434, alt="Plot of g(r) for Lennard-Jones at T star 1, 2 and 4")
    for i, s in enumerate(("Cooling sharpens the first peak: 2.01, 2.28, 2.67.", "g(r) tends to 1 at large r: a fluid, with no long-range order.",
                           "Hotter atoms get closer: the curve starts at smaller r.")):
        d.point(i + 1, 556, 140 + 86 * i, 352, s)
    # 8 discos blandos
    d.new("bg_planet", "Soft disks are Lennard-Jones cut at its minimum and shifted up by epsilon. Only the repulsive part is left. "
          "The video shows the configuration changing sweep after sweep, the same way as for Lennard-Jones.")
    d.title("SOFT DISKS")
    d.pic("eq_soft.png", 52, 142, w=400, alt="Formula: soft disk potential equals LJ plus epsilon for r below 2 to the 1/6 sigma, zero otherwise")
    p1 = d.point(1, 52, 258, 440, "Cut at the minimum of the LJ potential, r = 21/6σ: only repulsion is left.")
    d.sup(p1, "1/6")
    d.point(2, 52, 340, 440, "Shifted up by ε, so it reaches zero smoothly.")
    d.video("v_soft.mp4", "poster_soft.jpg", 548, 132, 330, 330, "Animation of 256 soft disks, sweeps 0 to 600")
    # 9 discos duros
    d.new("bg_plain", "For hard disks the energy is either infinite or zero. So a move is rejected if two disks overlap and accepted if they do not. "
          "Temperature drops out of the problem, because beta times zero is zero. Only the density matters.")
    d.title("HARD DISKS")
    d.pic("eq_hd.png", 52, 152, w=340, alt="Formula: hard disk potential is infinity for r below sigma and zero above")
    for i, s in enumerate(("Overlap: infinite energy, always rejected.", "No overlap: zero energy change, always accepted.", "Temperature does not change the structure.")):
        d.point(i + 1, 52, 282 + 72 * i, 440, s)
    d.video("v_hard.mp4", "poster_hard.jpg", 548, 140, 330, 330, "Animation of 256 hard disks, sweeps 0 to 600")
    # 10 presion discos duros
    d.new("bg_plain", "For hard disks the pressure is obtained from the value of g right at contact. We extrapolate the curve to r equal to sigma with a parabola and get about 3.15. "
          "That gives P over rho k T equal to 4.17, which agrees with the Henderson equation of state.")
    d.title("HARD DISKS: PRESSURE")
    d.pic("eq_Phd.png", 52, 146, w=390, alt="Formula: P equals rho k T times 1 plus pi over 2 rho sigma squared g at sigma plus")
    d.text(52, 236, 410, 80, "The virial only acts at contact, so P comes from g(σ⁺).", 18, name="note")
    for x, lab in ((52, "simulation, P/ρkT"), (262, "Henderson equation")):
        d.text(x, 330, 200, 70, "4.17", 54, True, TITLE_FONT, glow=True, name="stat")
        d.text(x, 405, 200, 50, lab, 16, name="stat_label")
    d.pic("p_hd_contact.png", 478, 140, w=430, alt="Zoom of g(r) for hard disks near contact with a parabola extrapolated to r equal sigma, giving 3.15")
    # 11 tres potenciales
    d.new("bg_plain", "Here the three systems are compared at the lowest temperature. On the left a disk and its neighbours, on the right the average g of r. "
          "Again, Monte Carlo has no time. The video is a sequence of configurations, not real dynamics.")
    d.title("THREE POTENTIALS")
    d.video("gdr.mp4", "poster_gdr.jpg", 166, 135, 628, 353, "Animation: neighbours of one disk and the average g(r) for the three potentials")
    d.text(52, 494, 856, 26, "T* = 1. Neighbours of one disk and the average g(r).", 16, align=2, name="caption")
    # 12 energia y presion
    d.new("bg_plain", "Energy and pressure grow with temperature for every system. At the same T star the Lennard-Jones fluid has lower pressure, "
          "because attraction pulls atoms together. At high temperature the two curves of g of r almost overlap, so repulsion decides the structure.")
    d.title("ENERGY AND PRESSURE")
    d.pic("p_UP.png", 98, 120, w=764, alt="Plots of energy per atom and pressure against T star for Lennard-Jones, soft disks, hard disks and ideal gas")
    d.point(1, 52, 420, 420, "Attraction lowers the pressure: at T* = 1, 1.14 (LJ) against 2.77 (soft disks).", 16)
    d.point(2, 492, 420, 416, "At high T* both fluids look alike: repulsion sets the structure.", 16)
    # 13 conclusiones
    d.new("bg_side", "To sum up. The code reproduces the reference g of r for Lennard-Jones. "
          "Repulsion sets the structure and attraction mostly lowers energy and pressure. And hard disks match the Henderson equation of state.")
    d.title("CONCLUSIONS", w=560)
    for i, s in enumerate(("The 2D code reproduces the reference g(r) of Lennard-Jones.", "Repulsion sets the structure of the fluid. Attraction mainly lowers U and P.",
                           "Hard disks agree with the Henderson equation of state.")):
        d.point(i + 1, 52, 150 + 105 * i, 540, s, 20)
    # 14 gracias
    d.new("bg_side", "Thank you for listening. I am happy to answer any question.", mirror=True, header=False)
    d.text(380, 170, 540, 120, "THANK YOU", 72, True, TITLE_FONT, glow=True, name="title")
    d.text(380, 290, 540, 60, "Questions?", 32, name="subtitle")
    d.save(out)
    return d


if __name__ == "__main__":
    d = build(False, HERE / "SIMCON_MC2D_canva.pptx")
    if "slides" in sys.argv:
        SLIDES_DIR.mkdir(parents=True, exist_ok=True)
        for i in range(1, d.pres.Slides.Count + 1):
            d.pres.Slides(i).Export(str(SLIDES_DIR / f"s{i:02d}.png"), "PNG", 1280, 720)
    d.close(False)
    d = build(True, HERE / "SIMCON_MC2D.pptx")
    d.close()
    for f in ("SIMCON_MC2D_canva.pptx", "SIMCON_MC2D.pptx"):
        print(f, (HERE / f).stat().st_size // 1024, "KB")
