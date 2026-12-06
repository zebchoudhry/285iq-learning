"""
Diagrams for micro-lessons. Each one is drawn in code as SVG, in stages: the lesson page shows one stage at a
time, so the student builds the picture a step at a time. Stage k is a complete picture (it repeats what came
before), which lets a later stage change something, for example move an electron.

STEPS maps (subject, lesson title) to a `diagram` step. micro_lessons.py puts each one after the lesson's opening
text step. Needs a teacher's read, like the rest of the lesson content.
"""
import math
from xml.sax.saxutils import escape

INK, MUTED, LINE = "#e5eefc", "#94a3b8", "#64748b"
CYAN, GOLD, GREEN, RED, BLUE, PANEL = "#22d3ee", "#fbbf24", "#34d399", "#f87171", "#60a5fa", "#1e293b"
_MARKERS = {c: f"m{k}" for k, c in enumerate([MUTED, CYAN, GOLD, GREEN, RED, BLUE, INK])}


def _q(v):
    return escape(str(v), {'"': "&quot;"})


def _attrs(**kw):
    return "".join(' %s="%s"' % (k.replace("_", "-"), _q(v)) for k, v in kw.items() if v is not None)


def rect(x, y, w, h, fill=PANEL, stroke=LINE, r=8, sw=2):
    return f"<rect{_attrs(x=x, y=y, width=w, height=h, rx=r, fill=fill, stroke=stroke, stroke_width=sw)}/>"


def circle(cx, cy, r, fill="none", stroke=LINE, sw=2):
    return f"<circle{_attrs(cx=cx, cy=cy, r=r, fill=fill, stroke=stroke, stroke_width=sw)}/>"


def ellipse(cx, cy, rx, ry, fill="none", stroke=LINE, sw=2):
    return f"<ellipse{_attrs(cx=cx, cy=cy, rx=rx, ry=ry, fill=fill, stroke=stroke, stroke_width=sw)}/>"


def line(x1, y1, x2, y2, stroke=MUTED, sw=2, arrow=False, dash=None):
    mark = f"url(#{_MARKERS[stroke]})" if arrow else None
    return f"<line{_attrs(x1=x1, y1=y1, x2=x2, y2=y2, stroke=stroke, stroke_width=sw, stroke_dasharray=dash, marker_end=mark)}/>"


def path(d, fill="none", stroke=MUTED, sw=3, arrow=False):
    mark = f"url(#{_MARKERS[stroke]})" if arrow else None
    return f"<path{_attrs(d=d, fill=fill, stroke=stroke, stroke_width=sw, marker_end=mark)}/>"


def poly(points, fill="none", stroke=LINE, sw=2):
    return f"<polygon{_attrs(points=' '.join(f'{x},{y}' for x, y in points), fill=fill, stroke=stroke, stroke_width=sw)}/>"


def text(x, y, s, size=14, fill=INK, anchor="middle", weight=None):
    return f"<text{_attrs(x=x, y=y, font_size=size, fill=fill, text_anchor=anchor, font_weight=weight, font_family='system-ui, sans-serif')}>{escape(s)}</text>"


def group(items, tx=0, ty=0):
    return f'<g transform="translate({tx} {ty})">{"".join(items)}</g>'


def compose(stages, alt):
    """One SVG holding every stage as its own group; the page shows one group at a time."""
    defs = "".join(
        f'<marker id="{m}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for c, m in _MARKERS.items())
    hidden = ' style="display:none"'
    groups = "".join('<g class="st" data-k="%d"%s>%s</g>' % (k, "" if k == 0 else hidden, "".join(s["draw"])) for k, s in enumerate(stages))
    return ('<svg viewBox="0 0 480 320" role="img" aria-label="%s" xmlns="http://www.w3.org/2000/svg"><defs>%s</defs>%s</svg>'
            % (_q(alt), defs, groups))


def step(title, alt, stages):
    return {"type": "diagram", "title": title, "alt": alt, "stages": [{"say": say, "draw": draw} for say, draw in stages]}


# ---------------------------------------------------------------- shared pieces
def labelled_box(cx, cy, w, h, label, stroke=CYAN, fill=PANEL, size=14):
    return [rect(cx - w / 2, cy - h / 2, w, h, fill=fill, stroke=stroke), text(cx, cy + size / 3, label, size)]


def ring(n, slots=None, start=-90, skip=0):
    """Angles (degrees) for n electrons spread over `slots` places on a shell."""
    slots = slots or n
    return [start + 360 / slots * (skip + k) for k in range(n)]


def atom(cx, cy, rings, nucleus, radii=(30, 52, 74), special=None):
    """Nucleus plus shells. rings: one angle list per shell. special: {(shell, index): colour} to recolour an electron."""
    out = [circle(cx, cy, radii[k], stroke=LINE, sw=1.5) for k in range(len(rings))]
    out.append(circle(cx, cy, 16, fill=GOLD, stroke="none"))
    out.append(text(cx, cy + 4, nucleus, 11, "#1c1400", weight="700"))
    for k, angles in enumerate(rings):
        for j, a in enumerate(angles):
            colour = (special or {}).get((k, j), CYAN)
            out.append(circle(cx + radii[k] * math.cos(math.radians(a)), cy + radii[k] * math.sin(math.radians(a)), 5, fill=colour, stroke="none"))
    return out


# ---------------------------------------------------------------- Biology
def _enzyme_body(stroke):
    return [poly([(50, 120), (110, 120), (110, 150), (150, 150), (150, 120), (210, 120), (210, 220), (50, 220)], fill="#0f3a4a", stroke=stroke)]


def enzymes():
    body = _enzyme_body(CYAN)
    sub_above = [rect(110, 80, 40, 30, fill=GOLD, stroke="none", r=3)]
    name = [text(130, 245, "Enzyme", 15, CYAN, weight="700"), text(130, 70, "Substrate", 15, GOLD, weight="700"),
            text(135, 187, "active site", 12, MUTED), line(150, 168, 128, 148, MUTED, 1.5, arrow=True)]
    complex_ = [rect(110, 120, 40, 30, fill=GOLD, stroke="none", r=3)]
    products = [rect(262, 100, 18, 30, fill=GREEN, stroke="none", r=3), rect(290, 120, 18, 30, fill=GREEN, stroke="none", r=3),
                line(155, 125, 255, 115, MUTED, 2, arrow=True), text(285, 165, "Products", 15, GREEN, weight="700")]
    denatured = [poly([(280, 130), (340, 130), (310, 175), (370, 130), (430, 130), (430, 230), (280, 230)], fill="#3b1d1d", stroke=RED),
                 rect(325, 85, 40, 30, fill=GOLD, stroke="none", r=3), text(345, 76, "Substrate", 13, GOLD),
                 text(355, 255, "Denatured enzyme", 14, RED, weight="700"), text(372, 106, "✗ does not fit", 14, RED, weight="700", anchor="start")]
    return step("Lock and key", "An enzyme with an active site that a substrate fits into, then the products leaving, then a denatured enzyme the substrate no longer fits", [
        ("The substrate has a shape that matches the enzyme's active site, like a key and a lock.", body + sub_above + name),
        ("The substrate fits into the active site. This is the enzyme-substrate complex.", body + complex_ + [text(130, 245, "Enzyme", 15, CYAN, weight="700"), text(130, 105, "Complex", 14, GOLD)]),
        ("The substrate is changed into products, which leave. The enzyme is unchanged, so it can work again.", body + products + [text(130, 245, "Enzyme: unchanged", 14, CYAN, weight="700")]),
        ("Too hot, or the wrong pH, and the active site changes shape. The substrate no longer fits: the enzyme is denatured.",
         body + [text(130, 245, "Normal enzyme", 14, CYAN)] + denatured),
    ])


def pathogens():
    bacterium = [rect(40, 55, 90, 44, fill="#0f3a4a", stroke=CYAN, r=22), path("M130,77 q20,-20 35,0", stroke=CYAN, sw=2), text(85, 125, "Bacterium", 15, CYAN, weight="700"), text(85, 143, "Salmonella", 12, MUTED)]
    virus = [circle(360, 77, 24, fill="#3b1d4a", stroke="#c084fc")] + [line(360 + 24 * math.cos(math.radians(a)), 77 + 24 * math.sin(math.radians(a)), 360 + 34 * math.cos(math.radians(a)), 77 + 34 * math.sin(math.radians(a)), "#c084fc", 3) for a in range(0, 360, 45)] + [text(360, 125, "Virus", 15, "#c084fc", weight="700"), text(360, 143, "Measles, HIV", 12, MUTED)]
    fungus = [path("M40,250 q30,-40 60,-10 q30,30 60,-10", stroke=GREEN, sw=4), circle(60, 224, 6, fill=GREEN, stroke="none"), circle(120, 232, 6, fill=GREEN, stroke="none"), circle(150, 238, 6, fill=GREEN, stroke="none"),
              text(95, 285, "Fungus", 15, GREEN, weight="700"), text(95, 303, "Rose black spot", 12, MUTED)]
    protist = [path("M330,235 q10,-35 45,-25 q40,0 35,35 q-10,35 -45,25 q-30,5 -35,-35 z", fill="#3a2a0a", stroke=GOLD, sw=3), circle(372, 238, 10, fill=GOLD, stroke="none"),
               text(375, 285, "Protist", 15, GOLD, weight="700"), text(375, 303, "Malaria", 12, MUTED)]
    return step("Four kinds of pathogen", "Four pathogens: a bacterium, a virus, a fungus and a protist, each with an example disease", [
        ("Bacteria are tiny single cells. They can make toxins that harm the body.", bacterium),
        ("Viruses are even smaller. They live and reproduce inside your cells.", bacterium + virus),
        ("Fungi can be threads that grow on plants and animals.", bacterium + virus + fungus),
        ("Protists are single-celled organisms. Malaria is a protist disease, spread by mosquitoes (vectors).", bacterium + virus + fungus + protist),
    ])


def photosynthesis():
    leaf = [ellipse(240, 170, 150, 55, fill="#14532d", stroke=GREEN), line(100, 170, 380, 170, "#166534", 2)]
    dots = [circle(x, y, 7, fill=GREEN, stroke="none") for x, y in [(170, 150), (215, 195), (260, 148), (300, 192), (340, 156), (140, 178)]]
    light = [circle(45, 40, 18, fill=GOLD, stroke="none"), line(70, 55, 150, 125, GOLD, 3, arrow=True), text(120, 80, "Light", 15, GOLD, weight="700")]
    co2 = [line(400, 292, 336, 222, CYAN, 3, arrow=True), text(472, 312, "Carbon dioxide", 14, CYAN, weight="700", anchor="end")]
    water = [line(240, 305, 240, 232, BLUE, 3, arrow=True), text(228, 300, "Water from the roots", 14, BLUE, weight="700", anchor="end")]
    out = [line(330, 130, 420, 70, GREEN, 3, arrow=True), text(430, 62, "Oxygen", 14, GREEN, weight="700"), text(240, 175, "glucose made here", 13, INK)]
    return step("Inside a leaf", "A leaf with light, carbon dioxide and water going in, and oxygen and glucose coming out", [
        ("Photosynthesis happens in chloroplasts, the green dots, which contain chlorophyll.", leaf + dots + [text(240, 262, "Chloroplasts (green dots)", 14, GREEN, weight="700")]),
        ("Chlorophyll absorbs light energy.", leaf + dots + light),
        ("Carbon dioxide comes in from the air through tiny holes called stomata.", leaf + dots + light + co2),
        ("Water is taken up by the roots and carried up to the leaf.", leaf + dots + light + co2 + water),
        ("Glucose is made. Oxygen is released. carbon dioxide + water → glucose + oxygen", leaf + dots + light + co2 + water + out + [text(240, 20, "carbon dioxide + water → glucose + oxygen", 13, INK)]),
    ])


def homeostasis():
    a = labelled_box(85, 85, 130, 50, "Receptor") + [text(85, 50, "detects the change", 12, MUTED)]
    b = labelled_box(240, 85, 130, 50, "Coordination centre", size=13) + [text(240, 50, "brain or pancreas", 12, MUTED)]
    c = labelled_box(395, 85, 130, 50, "Effector") + [text(395, 50, "muscle or gland", 12, MUTED)]
    stim = labelled_box(85, 215, 130, 50, "Stimulus", stroke=GOLD) + [text(85, 255, "e.g. too hot", 12, MUTED)]
    resp = labelled_box(395, 215, 130, 50, "Response", stroke=GREEN) + [text(395, 255, "e.g. sweating", 12, MUTED)]
    up = [line(85, 190, 85, 112, GOLD, 3, arrow=True)]
    ab = [line(152, 85, 172, 85, MUTED, 3, arrow=True)]
    bc = [line(307, 85, 327, 85, MUTED, 3, arrow=True)]
    down = [line(395, 112, 395, 190, GREEN, 3, arrow=True)]
    back = [line(328, 215, 152, 215, RED, 3, arrow=True), text(240, 200, "reverses the change", 13, RED, weight="700"), text(240, 240, "negative feedback", 13, RED)]
    return step("A control system", "A loop: stimulus, receptor, coordination centre, effector, response, and back to the stimulus", [
        ("A change in conditions, the stimulus, is detected by receptors.", stim + a + up),
        ("The coordination centre receives the information and decides what to do.", stim + a + up + ab + b),
        ("Effectors, muscles or glands, carry out the response.", stim + a + up + ab + b + bc + c + down + resp),
        ("The response reverses the change. This is negative feedback, and it keeps conditions steady.", stim + a + up + ab + b + bc + c + down + resp + back),
    ])


def punnett():
    def cell(col, row, label, hl=None):
        x, y = 150 + col * 100, 90 + row * 80
        return [rect(x, y, 100, 80, fill=("#3b1d1d" if hl else PANEL), stroke=(RED if hl else LINE)), text(x + 50, y + 50, label, 26, RED if hl else INK, weight="700")]
    frame = [text(240, 30, "Tt × Tt", 18, GOLD, weight="700"), text(200, 75, "T", 22, CYAN, weight="700"), text(300, 75, "t", 22, CYAN, weight="700"),
             text(125, 140, "T", 22, CYAN, weight="700"), text(125, 220, "t", 22, CYAN, weight="700"), text(240, 262, "gametes along the top and down the side", 12, MUTED)]
    empty = [rect(150 + c * 100, 90 + r * 80, 100, 80, fill=PANEL) for r in range(2) for c in range(2)]
    one = cell(0, 0, "TT")
    two = one + cell(1, 0, "Tt") + cell(0, 1, "Tt")
    three = two + cell(1, 1, "tt", hl=True)
    return step("A Punnett square", "A two by two Punnett square for Tt crossed with Tt, filled in a box at a time", [
        ("Each parent's gametes, T or t, go along the top and down the side.", frame + empty),
        ("Fill each box with the alleles from its row and column. First box: T and T.", frame + empty + one),
        ("Next, the two Tt boxes.", frame + empty + two),
        ("Only tt is dwarf. 1 box in 4 is 25%, and the ratio is 3 tall : 1 dwarf.", frame + empty + three + [text(240, 290, "1 in 4 is dwarf. 3 tall : 1 dwarf", 14, RED, weight="700")]),
    ])


def pond():
    algae = labelled_box(190, 278, 110, 34, "Algae", GREEN, size=14)
    snail, tadpole = labelled_box(90, 205, 110, 34, "Snail", CYAN), labelled_box(290, 205, 110, 34, "Tadpole", CYAN)
    fish = labelled_box(190, 130, 110, 34, "Small fish", GOLD)
    heron = labelled_box(190, 55, 110, 34, "Heron", RED)
    a1 = [line(160, 262, 110, 224, MUTED, 2.5, arrow=True), line(220, 262, 270, 224, MUTED, 2.5, arrow=True)]
    a2 = [line(110, 188, 165, 146, MUTED, 2.5, arrow=True), line(270, 188, 215, 146, MUTED, 2.5, arrow=True)]
    a3 = [line(190, 113, 190, 72, MUTED, 2.5, arrow=True)]
    side = lambda y, s: [text(465, y + 5, s, 12, MUTED, anchor="end")]
    return step("A pond food web", "A food web: algae eaten by snails and tadpoles, which are eaten by small fish, which are eaten by a heron", [
        ("Algae are producers. They make food by photosynthesis. Every food chain starts with a producer.", algae + side(278, "producer")),
        ("Snails and tadpoles eat the algae. They are primary consumers. Arrows show the direction food, and energy, moves.", algae + snail + tadpole + a1 + side(278, "producer") + side(205, "primary consumers")),
        ("Small fish eat them: secondary consumers.", algae + snail + tadpole + a1 + fish + a2 + side(278, "producer") + side(205, "primary consumers") + side(130, "secondary consumer")),
        ("The heron is the top predator. If one species is removed, the others are affected.", algae + snail + tadpole + a1 + fish + a2 + heron + a3 + side(278, "producer") + side(205, "primary consumers") + side(130, "secondary consumer") + side(55, "tertiary consumer")),
    ])


# ---------------------------------------------------------------- Chemistry
def electronic_structure():
    cx, cy = 240, 165
    s1 = atom(cx, cy, [ring(2)], "11p")
    s2 = atom(cx, cy, [ring(2), ring(8)], "11p")
    s3 = atom(cx, cy, [ring(2), ring(8), ring(1, start=0)], "11p")
    return step("A sodium atom", "A sodium atom with 2 electrons in the first shell, 8 in the second and 1 in the third", [
        ("Sodium has 11 protons, so 11 electrons. The first shell fills first and holds 2.", s1 + [text(240, 20, "Shell 1: 2 electrons", 15, CYAN, weight="700")]),
        ("The second shell holds up to 8.", s2 + [text(240, 20, "Shell 2: 8 electrons", 15, CYAN, weight="700")]),
        ("The last electron goes in the third shell. Electronic structure: 2,8,1. One outer electron: Group 1.", s3 + [text(240, 20, "Electronic structure 2,8,1", 16, GOLD, weight="700")]),
    ])


def ionic_bonding():
    na = atom(110, 160, [ring(2), ring(8), ring(1, start=0)], "Na")
    cl = atom(370, 160, [ring(2), ring(8), ring(7, slots=8, start=180, skip=1)], "Cl")
    labels = [text(110, 262, "Sodium 2,8,1", 14, INK, weight="700"), text(370, 262, "Chlorine 2,8,7", 14, INK, weight="700")]
    move = [line(190, 160, 292, 160, GOLD, 3, arrow=True), text(240, 140, "1 electron", 13, GOLD, weight="700")]
    na_ion = atom(110, 160, [ring(2), ring(8)], "Na")
    cl_ion = atom(370, 160, [ring(2), ring(8), ring(8, start=180)], "Cl", special={(2, 0): GOLD})
    ions = [text(110, 262, "Na⁺  (2,8)", 16, CYAN, weight="700"), text(370, 262, "Cl⁻  (2,8,8)", 16, GOLD, weight="700"),
            line(176, 160, 222, 160, MUTED, 2.5, arrow=True), line(298, 160, 252, 160, MUTED, 2.5, arrow=True), text(240, 190, "opposite charges", 13, MUTED), text(240, 207, "attract", 13, MUTED)]
    return step("Sodium chloride", "A sodium atom giving an electron to a chlorine atom, making a sodium ion and a chloride ion that attract each other", [
        ("A sodium atom, with 1 outer electron, and a chlorine atom, with 7.", na + cl + labels),
        ("Sodium transfers its outer electron to chlorine.", na + cl + labels + move),
        ("Sodium is now Na⁺ and chlorine is Cl⁻, both with full outer shells. The attraction between them is the ionic bond.", na_ion + cl_ion + ions),
    ])


def moles_triangle():
    def tri(hl=None):
        c = lambda k: GOLD if hl == k else INK
        return [poly([(240, 30), (130, 230), (350, 230)], fill=PANEL, stroke=LINE), line(185, 130, 295, 130, LINE, 2), line(240, 130, 240, 230, LINE, 2),
                text(240, 98, "mass (g)", 18, c("mass"), weight="700"), text(188, 195, "moles", 18, c("moles"), weight="700"), text(294, 195, "Mr", 18, c("Mr"), weight="700")]
    return step("The moles triangle", "A triangle with mass on top, and moles and relative formula mass Mr along the bottom", [
        ("Mass is on top. Moles and Mr are along the bottom. Cover the one you want.", tri()),
        ("Cover moles: moles = mass ÷ Mr.", tri("moles") + [text(240, 275, "moles = mass ÷ Mr", 20, GOLD, weight="700")]),
        ("Cover mass: mass = moles × Mr.", tri("mass") + [text(240, 275, "mass = moles × Mr", 20, GOLD, weight="700")]),
        ("1 mole of CO₂ has a mass of 44 g, its Mr in grams. So 88 g is 88 ÷ 44 = 2 moles.", tri() + [text(240, 262, "CO₂: Mr = 12 + 16 + 16 = 44", 15, INK), text(240, 288, "88 g ÷ 44 = 2 moles", 18, GOLD, weight="700")]),
    ])


def ph_scale():
    colours = ["#e11d1d", "#ef3b1f", "#f26a21", "#f59b25", "#f4c628", "#d9d92a", "#9bcf2e", "#4cbf4e", "#27b58a", "#1fa8b3", "#2a86c8", "#3a5fc4", "#4a45b8", "#5b2fa0", "#6a1f8f"]
    bar = [rect(15 + 30 * n, 100, 30, 50, fill=c, stroke="#0b1220", r=0, sw=1) for n, c in enumerate(colours)] + [text(30 + 30 * n, 131, str(n), 14, "#0b1220" if 3 <= n <= 8 else "#ffffff", weight="700") for n in range(15)]
    labels = [text(105, 88, "Acidic (below 7)", 14, RED, weight="700"), text(240, 88, "Neutral", 14, GREEN, weight="700"), text(375, 88, "Alkaline (above 7)", 14, BLUE, weight="700")]
    x = lambda n: 30 + 30 * n
    examples = [line(x(2), 152, x(2), 190, MUTED, 1.5), text(x(2), 207, "lemon juice", 13), line(x(7), 152, x(7), 190, MUTED, 1.5), text(x(7), 207, "pure water", 13),
                line(x(12), 152, x(12), 190, MUTED, 1.5), text(x(12), 207, "bleach", 13)]
    ions = [text(100, 262, "Acids make H⁺ ions", 14, RED, weight="700"), text(380, 262, "Alkalis make OH⁻ ions", 14, BLUE, weight="700"), text(240, 298, "H⁺ + OH⁻ → H₂O  (neutralisation)", 15, GREEN, weight="700")]
    return step("The pH scale", "The pH scale from 0 to 14, coloured from red for acid to purple for alkali", [
        ("The pH scale runs from 0 to 14. Universal indicator changes colour along it.", bar + [text(240, 50, "pH scale", 18, INK, weight="700")]),
        ("Below 7 is acidic, 7 is neutral, above 7 is alkaline.", bar + labels),
        ("Some everyday examples.", bar + labels + examples),
        ("Acids produce H⁺ ions in water. Alkalis produce OH⁻ ions. Together they make water.", bar + labels + examples + ions),
    ])


def reaction_profiles():
    axes = lambda: [line(30, 20, 30, 230, MUTED, 2, arrow=True), line(30, 230, 220, 230, MUTED, 2, arrow=True), text(34, 14, "Energy", 12, MUTED, anchor="start")]
    exo = [text(120, 275, "Exothermic", 16, RED, weight="700"), *axes(), path("M32,110 H70 C90,110 95,50 120,50 C145,50 150,190 170,190 H215", stroke=INK),
           text(36, 128, "reactants", 12, MUTED, anchor="start"), text(214, 208, "products", 12, MUTED, anchor="end"),
           line(60, 108, 60, 52, GOLD, 2, arrow=True), text(120, 38, "activation energy", 11, GOLD),
           line(195, 112, 195, 188, RED, 2, arrow=True), text(201, 154, "given out", 11, RED, anchor="start")]
    endo = [text(120, 275, "Endothermic", 16, BLUE, weight="700"), *axes(), path("M32,190 H70 C90,190 95,50 120,50 C145,50 150,110 170,110 H215", stroke=INK),
            text(36, 208, "reactants", 12, MUTED, anchor="start"), text(214, 102, "products", 12, MUTED, anchor="end"),
            line(60, 188, 60, 52, GOLD, 2, arrow=True), text(120, 38, "activation energy", 11, GOLD),
            line(195, 188, 195, 112, BLUE, 2, arrow=True), text(201, 154, "taken in", 11, BLUE, anchor="start")]
    return step("Reaction profiles", "Two energy graphs: in an exothermic reaction the products are lower than the reactants, in an endothermic reaction they are higher", [
        ("Exothermic: the products have less energy than the reactants. The difference is given out to the surroundings.", exo),
        ("Endothermic: the products have more energy than the reactants. Energy is taken in from the surroundings.", exo + [group(endo, 250, 0)]),
        ("Either way, the reaction must first get over the activation energy hump.", exo + [group(endo, 250, 0)] + [text(240, 308, "The hump is the activation energy in both.", 13, GOLD, weight="700")]),
    ])


def collisions():
    def panel(x, label, length, colour):
        pts = [(40, 80, 0), (110, 100, 150), (70, 150, 60), (150, 170, 210), (100, 210, 300), (160, 90, 90)]
        out = [rect(x, 50, 200, 200, fill="#0f172a", stroke=colour), text(x + 100, 275, label, 15, colour, weight="700")]
        for px, py, a in pts:
            out.append(circle(x + px, 50 + py - 40, 8, fill=colour, stroke="none"))
            out.append(line(x + px, 50 + py - 40, x + px + length * math.cos(math.radians(a)), 50 + py - 40 + length * math.sin(math.radians(a)), INK, 2, arrow=True))
        return out
    low, high = panel(20, "Low temperature", 14, BLUE), panel(260, "High temperature", 34, RED)
    return step("Why temperature speeds up a reaction", "Two boxes of particles: slow ones at a low temperature and fast ones at a high temperature", [
        ("At a low temperature the particles move slowly. Few collide, and few have enough energy to react.", low),
        ("At a high temperature they move faster. They collide more often, and with more energy.", low + high),
        ("More successful collisions each second means a faster reaction. More concentration, or more surface area, also means more frequent collisions.", low + high + [text(240, 25, "more frequent + more energetic collisions", 14, GOLD, weight="700")]),
    ])


def alkanes():
    names = [("Methane", "CH₄", 1), ("Ethane", "C₂H₆", 2), ("Propane", "C₃H₈", 3), ("Butane", "C₄H₁₀", 4)]

    def row(n, cy, name, formula):
        x0, out = 62, []
        for i in range(n):
            cx = x0 + i * 56
            out += [text(cx, cy + 6, "C", 20, GOLD, weight="700"), line(cx, cy - 12, cx, cy - 22, LINE), text(cx, cy - 25, "H", 15), line(cx, cy + 12, cx, cy + 22, LINE), text(cx, cy + 36, "H", 15)]
            if i < n - 1:
                out.append(line(cx + 12, cy, cx + 44, cy, LINE))
        last = x0 + (n - 1) * 56
        out += [line(x0 - 12, cy, x0 - 24, cy, LINE), text(x0 - 32, cy + 5, "H", 15), line(last + 12, cy, last + 24, cy, LINE), text(last + 32, cy + 5, "H", 15)]
        out += [text(310, cy - 2, name, 16, INK, anchor="start", weight="700"), text(310, cy + 18, formula, 15, CYAN, anchor="start")]
        return out
    rows = [row(n, 44 + 78 * k, name, f) for k, (name, f, n) in enumerate(names)]
    return step("The first four alkanes", "Structural formulae of methane, ethane, propane and butane", [
        ("Methane: 1 carbon atom, 4 hydrogen atoms. Every line is a single covalent bond.", rows[0]),
        ("Ethane: 2 carbon atoms, 6 hydrogen atoms.", rows[0] + rows[1]),
        ("Propane: 3 carbon atoms, 8 hydrogen atoms.", rows[0] + rows[1] + rows[2]),
        ("Butane: 4 carbon atoms, 10 hydrogen atoms. For n carbons there are 2n + 2 hydrogens: CₙH₂ₙ₊₂.", rows[0] + rows[1] + rows[2] + rows[3]),
    ])


STEPS = {
    ("biology", "2.2 - What are Enzymes"): enzymes(),
    ("biology", "3.1 - Communicable Disease 1 - Introduction"): pathogens(),
    ("biology", "4.1 - Photosynthesis"): photosynthesis(),
    ("biology", "5.1 - Homeostasis"): homeostasis(),
    ("biology", "6.9 - Genetic Diagrams & Punnet Squares"): punnett(),
    ("biology", "Ecology - Lesson 1"): pond(),
    ("chemistry", "1.8 - Electronic Structure"): electronic_structure(),
    ("chemistry", "2.2 - Ionic Bonding"): ionic_bonding(),
    ("chemistry", "3.2 - Moles & Mass"): moles_triangle(),
    ("chemistry", "4.1 - Acids & Bases"): ph_scale(),
    ("chemistry", "5.1 - Exothermic & Endothermic Reactions"): reaction_profiles(),
    ("chemistry", "6.2 - Factors Affecting Rates of Reaction & Collision Theory"): collisions(),
    ("chemistry", "7.1 - Hydrocarbons"): alkanes(),
}
