"""
Diagrams for the Physics and Maths micro-lessons, drawn the same way as lesson_diagrams.py (see there).
Needs a teacher's read, like the rest of the lesson content.
"""
import math

from .lesson_diagrams import BLUE, CYAN, GOLD, GREEN, INK, LINE, MUTED, PANEL, RED, circle, line, path, poly, rect, step, text


# ---------------------------------------------------------------- Physics
def energy_transfer():
    def ball(y):
        return [line(100, 40, 100, 290, LINE, 1, dash="4 4"), circle(100, y, 16, fill=GOLD, stroke="none"), line(40, 290, 160, 290, MUTED, 3)]

    def bars(gpe, ke, thermal):
        out = []
        for x, h, colour, name in [(240, gpe, CYAN, "Gravitational\npotential"), (320, ke, GREEN, "Kinetic"), (400, thermal, RED, "Thermal")]:
            out.append(rect(x - 25, 290 - h, 50, max(h, 1), fill=colour, stroke="none", r=3))
            first, *rest = name.split("\n")
            out.append(text(x, 306, first, 11, MUTED))
            if rest:
                out.append(text(x, 318, rest[0], 11, MUTED))
        return out
    head = [text(320, 40, "Energy stores", 14, INK, weight="700")]
    return step("A falling ball", "A ball dropped from a height, with bars showing energy moving from the gravitational potential store to the kinetic store and then to the thermal store", [
        ("At the top the ball has energy in its gravitational potential store. All of it.", ball(60) + head + bars(200, 0, 0)),
        ("As it falls, energy is transferred from the gravitational potential store to the kinetic store. The total stays the same.", ball(170) + head + bars(100, 100, 0)),
        ("It hits the ground. The energy is dissipated to the thermal store of the surroundings, and some as sound. Energy is never lost: the total is still the same.", ball(274) + head + bars(0, 0, 200)),
    ])


def series_circuit():
    wires = [line(60, 100, 200, 100, INK, 3), line(280, 100, 420, 100, INK, 3), line(420, 100, 420, 144, INK, 3), line(420, 176, 420, 280, INK, 3),
             line(420, 280, 60, 280, INK, 3), line(60, 280, 60, 190, INK, 3), line(60, 176, 60, 100, INK, 3)]
    cell = [line(40, 190, 80, 190, INK, 3), line(50, 176, 70, 176, INK, 6), text(100, 188, "cell: 12 V", 14, GOLD, anchor="start", weight="700")]
    resistor = [rect(200, 85, 80, 30, fill=PANEL, stroke=CYAN), text(240, 106, "R = 4 Ω", 14, CYAN, weight="700")]
    ammeter = [circle(420, 160, 16, fill="#0f172a", stroke=GREEN), text(420, 166, "A", 15, GREEN, weight="700"), text(396, 158, "ammeter", 12, GREEN, anchor="end"), text(396, 173, "in series", 12, MUTED, anchor="end")]
    voltmeter = [line(200, 100, 200, 48, BLUE, 2), line(200, 48, 224, 48, BLUE, 2), line(256, 48, 280, 48, BLUE, 2), line(280, 48, 280, 100, BLUE, 2), circle(240, 48, 16, fill="#0f172a", stroke=BLUE),
                 text(240, 54, "V", 15, BLUE, weight="700"), text(240, 22, "voltmeter, in parallel", 12, BLUE)]
    result = [text(240, 312, "V = I × R", 16, GOLD, weight="700")]
    return step("A circuit with meters", "A series circuit: a 12 volt cell, a 4 ohm resistor, an ammeter in series and a voltmeter across the resistor", [
        ("A 12 V cell pushes current round a circuit through a 4 Ω resistor.", wires + cell + resistor),
        ("The ammeter measures the current. It goes in series, in the loop.", wires + cell + resistor + ammeter),
        ("The voltmeter measures the potential difference across the resistor. It goes in parallel, on a branch around it.", wires + cell + resistor + ammeter + voltmeter),
        ("V = I × R. So I = V ÷ R = 12 ÷ 4 = 3 A.", wires + cell + resistor + ammeter + voltmeter + [text(240, 312, "12 = I × 4  so  I = 3 A", 16, GOLD, weight="700")]),
    ])


def states_of_matter():
    def panel(x, name, colour):
        return [rect(x, 60, 140, 200, fill="#0f172a", stroke=colour), text(x + 70, 285, name, 15, colour, weight="700")]
    solid = panel(15, "Solid", BLUE) + [circle(37 + i * 24, 84 + j * 24, 9, fill=BLUE, stroke="none") for i in range(5) for j in range(7)]
    jitter = lambda i, j: ((i * 37 + j * 17) % 9 - 4, (i * 23 + j * 31) % 9 - 4)
    liquid = panel(170, "Liquid", CYAN) + [circle(192 + i * 24 + jitter(i, j)[0], 140 + j * 24 + jitter(i, j)[1], 9, fill=CYAN, stroke="none") for i in range(5) for j in range(5)]
    spots = [(35, 90, 40), (90, 110, 150), (55, 160, 250), (110, 180, 320), (40, 220, 80), (100, 230, 200), (70, 130, 110), (120, 80, 20)]
    gas = panel(325, "Gas", RED)
    for px, py, a in spots:
        x, y = 325 + px, 60 + py - 30
        gas += [circle(x, y, 9, fill=RED, stroke="none"), line(x, y, x + 22 * math.cos(math.radians(a)), y + 22 * math.sin(math.radians(a)), INK, 2, arrow=True)]
    return step("Three states of matter", "Particles in a solid, a liquid and a gas", [
        ("Solid: particles are in a regular pattern, very close, and only vibrate in place. The strong forces hold the shape.", solid),
        ("Liquid: particles are close but randomly arranged. They can move past each other, so a liquid flows.", solid + liquid),
        ("Gas: particles are far apart and move quickly in all directions. The forces between them are very weak, so a gas fills its container.", solid + liquid + gas),
    ])


def penetration():
    barriers = [rect(170, 50, 3, 230, fill=INK, stroke="none", r=0), rect(256, 50, 10, 230, fill="#94a3b8", stroke="none", r=0), rect(346, 50, 24, 230, fill="#475569", stroke="none", r=0),
                circle(45, 165, 18, fill=GOLD, stroke="none"), text(45, 169, "source", 10, "#1c1400", weight="700"),
                text(171, 305, "paper", 12, MUTED), text(261, 305, "aluminium", 12, MUTED), text(358, 305, "thick lead", 12, MUTED)]
    alpha = [line(70, 100, 165, 100, RED, 3, arrow=True), text(120, 85, "alpha", 14, RED, weight="700"), text(215, 104, "stopped by paper", 12, RED, anchor="start")]
    beta = [line(70, 165, 250, 165, GOLD, 3, arrow=True), text(120, 150, "beta", 14, GOLD, weight="700"), text(280, 169, "stopped by aluminium", 12, GOLD, anchor="start")]
    gamma = [line(70, 230, 340, 230, GREEN, 3, arrow=True), line(374, 230, 450, 230, GREEN, 1.5, dash="5 4", arrow=True), text(120, 215, "gamma", 14, GREEN, weight="700"), text(410, 250, "reduced", 12, GREEN)]
    return step("How far each type of radiation goes", "Alpha stopped by paper, beta stopped by aluminium, gamma reduced by thick lead", [
        ("A radioactive source gives out radiation. Three barriers: paper, aluminium and thick lead.", barriers),
        ("Alpha is the most ionising but the least penetrating. A sheet of paper stops it, and it only travels a few centimetres in air.", barriers + alpha),
        ("Beta is stopped by a few millimetres of aluminium.", barriers + alpha + beta),
        ("Gamma is the least ionising and the most penetrating. Thick lead or concrete reduces it, but never stops it completely.", barriers + alpha + beta + gamma),
    ])


def free_body():
    car = [rect(190, 120, 100, 50, fill="#0f3a4a", stroke=CYAN), text(240, 150, "car", 15, CYAN, weight="700")]
    vertical = [line(240, 170, 240, 255, RED, 4, arrow=True), text(240, 275, "weight", 13, RED, weight="700"), line(240, 120, 240, 40, BLUE, 4, arrow=True),
                text(240, 28, "reaction force", 13, BLUE, weight="700"), text(380, 85, "equal and opposite:", 12, MUTED, anchor="end"), text(380, 100, "no vertical acceleration", 12, MUTED, anchor="end")]
    horizontal = [line(290, 145, 400, 145, GREEN, 4, arrow=True), text(345, 128, "driving force 5000 N", 12, GREEN, weight="700"),
                  line(190, 145, 159, 145, GOLD, 4, arrow=True), text(175, 195, "drag 1400 N", 12, GOLD, anchor="middle", weight="700")]
    result = [line(160, 300, 239, 300, INK, 5, arrow=True), text(250, 305, "resultant 3600 N", 13, INK, anchor="start", weight="700")]
    return step("Forces on a car", "A free body diagram of a car with weight and reaction force balanced, and a larger driving force than drag", [
        ("A free body diagram shows every force on one object. Up and down are balanced: the car does not move vertically.", car + vertical),
        ("Along the road, the driving force is bigger than the drag, so the forces are not balanced.", car + vertical + horizontal),
        ("The resultant force is 5000 − 1400 = 3600 N forwards. F = m × a, so for a 1200 kg car, a = 3600 ÷ 1200 = 3 m/s².", car + vertical + horizontal + result),
    ])


def waves():
    cy, amp, wl = 100, 40, 120
    pts = [(40 + k * 8, cy - amp * math.sin(2 * math.pi * (k * 8) / wl)) for k in range(51)]
    wave = path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts), stroke=CYAN, sw=3)
    trans = [line(30, cy, 450, cy, LINE, 1, dash="4 4"), wave, text(240, 20, "Transverse wave", 14, CYAN, weight="700"),
             line(70, 52, 190, 52, GOLD, 2, arrow=True), line(190, 52, 70, 52, GOLD, 2, arrow=True), text(130, 44, "wavelength", 13, GOLD, weight="700"),
             line(310, cy, 310, cy - amp + 2, GREEN, 2, arrow=True), text(325, 84, "amplitude", 13, GREEN, anchor="start", weight="700")]
    lines = [line(40 + 12 * k + 9 * math.sin(2 * math.pi * (12 * k) / wl), 210, 40 + 12 * k + 9 * math.sin(2 * math.pi * (12 * k) / wl), 260, GOLD, 2) for k in range(34)]
    longi = lines + [text(240, 196, "Longitudinal wave", 14, GOLD, weight="700"), text(100, 285, "compression", 12, MUTED), text(220, 285, "compression", 12, MUTED), text(160, 300, "rarefaction", 12, MUTED)]
    equation = [text(240, 319, "wave speed = frequency × wavelength", 14, INK, weight="700")]
    return step("Two kinds of wave", "A transverse wave with wavelength and amplitude marked, and a longitudinal wave with compressions and rarefactions", [
        ("Transverse waves: the oscillations are at right angles to the direction the wave moves. Wavelength is crest to crest. Amplitude is the height from the middle.", trans),
        ("Longitudinal waves: the oscillations are along the direction the wave moves, in squashed (compression) and stretched (rarefaction) regions. Sound is longitudinal.", trans + longi),
        ("Either kind: v = f × λ. Both transfer energy, not matter.", trans + longi + equation),
    ])


def bar_magnet():
    magnet = [rect(190, 140, 50, 40, fill="#7f1d1d", stroke=RED, r=2), rect(240, 140, 50, 40, fill="#1e3a8a", stroke=BLUE, r=2), text(215, 167, "N", 20, INK, weight="700"), text(265, 167, "S", 20, INK, weight="700")]
    def arcs(sign):
        out = []
        for h in (45, 85, 125):
            y0 = 140 if sign < 0 else 180
            out.append(path(f"M190,{y0} C150,{y0 + sign * h * 1.3} 330,{y0 + sign * h * 1.3} 290,{y0}", stroke=MUTED, sw=2))
            ym = y0 + sign * h * 0.975
            out.append(line(233, ym, 248, ym, MUTED, 2, arrow=True))
        return out
    field = arcs(-1) + arcs(1)
    strong = [text(8, 160, "lines close together:", 12, GOLD, anchor="start"), text(8, 175, "strong field", 12, GOLD, anchor="start"), text(375, 160, "lines close together:", 12, GOLD, anchor="start"), text(375, 175, "strong field", 12, GOLD, anchor="start"),
              text(240, 315, "Field lines run from north to south", 14, INK, weight="700")]
    return step("The field around a bar magnet", "A bar magnet with field lines curving from the north pole round to the south pole", [
        ("A bar magnet has a north pole and a south pole. The force is strongest at the poles.", magnet + [text(215, 130, "north", 13, RED), text(265, 130, "south", 13, BLUE)]),
        ("The magnetic field is shown by field lines. They leave the north pole, curve round, and enter the south pole.", magnet + field),
        ("The closer the lines, the stronger the field. They are closest at the poles.", magnet + field + strong),
    ])


# ---------------------------------------------------------------- Maths
def fraction_bars():
    x0, w = 30, 420

    def bar(y, parts, shaded):
        cw = w / parts
        return [rect(x0 + k * cw, y, cw, 40, fill=(CYAN if k < shaded else PANEL), stroke="#0b1220", r=0, sw=1.5) for k in range(parts)]
    top = bar(60, 24, 18) + [text(240, 50, "18/24", 16, INK, weight="700")]
    groups = [rect(x0 + g * 6 * w / 24, 56, 6 * w / 24, 48, fill="none", stroke=GOLD, r=3, sw=3) for g in range(4)] + [text(240, 128, "groups of 6: the HCF of 18 and 24 is 6", 14, GOLD, weight="700")]
    bottom = bar(190, 4, 3) + [text(240, 180, "3/4", 16, INK, weight="700"), text(240, 262, "Divide top and bottom by 6", 15, GREEN, weight="700"), text(240, 285, "18 ÷ 6 = 3     24 ÷ 6 = 4", 15, GREEN)]
    return step("Simplifying 18/24", "A bar of 24 parts with 18 shaded, grouped in sixes, matching a bar of 4 parts with 3 shaded", [
        ("18/24 means 18 of 24 equal parts are shaded.", top),
        ("Group the parts in sixes. 6 is the highest common factor of 18 and 24.", top + groups),
        ("Divide the top and bottom by 6. The fraction is 3/4. Same amount, simpler numbers.", top + groups + bottom),
    ])


def double_brackets():
    def cell(c, r, label, hl=False):
        x, y = 150 + c * 100, 90 + r * 70
        return [rect(x, y, 100, 70, fill=("#0f3a4a" if hl else PANEL), stroke=(CYAN if hl else LINE)), text(x + 50, y + 42, label, 22, INK, weight="700")]
    heads = [text(200, 78, "x", 20, GOLD, weight="700"), text(300, 78, "+5", 20, GOLD, weight="700"), text(120, 132, "x", 20, GOLD, weight="700"), text(120, 202, "+3", 20, GOLD, weight="700"), text(240, 30, "(x + 3)(x + 5)", 18, INK, weight="700")]
    empty = [rect(150 + c * 100, 90 + r * 70, 100, 70, fill=PANEL) for r in range(2) for c in range(2)]
    first = cell(0, 0, "x²")
    second = first + cell(1, 0, "5x") + cell(0, 1, "3x")
    third = second + cell(1, 1, "15")
    return step("The grid method", "A two by two grid multiplying x plus 3 by x plus 5", [
        ("Put one bracket along the top and the other down the side.", heads + empty),
        ("Multiply row by column. x × x = x².", heads + empty + first),
        ("x × 5 = 5x, and 3 × x = 3x.", heads + empty + second),
        ("3 × 5 = 15. Add all four boxes: x² + 5x + 3x + 15 = x² + 8x + 15.", heads + empty + third + [text(240, 270, "x² + 8x + 15", 20, GOLD, weight="700")]),
    ])


def straight_line():
    ox, oy, ux, uy = 150, 225, 60, 30
    axes = [line(30, oy, 450, oy, MUTED, 2, arrow=True), line(ox, 290, ox, 20, MUTED, 2, arrow=True), text(445, oy + 18, "x", 14, MUTED), text(ox - 12, 28, "y", 14, MUTED)]
    ticks = [text(ox + k * ux, oy + 16, str(k), 11, MUTED) for k in (1, 2)] + [text(ox - 10, oy - k * uy + 4, str(k), 11, MUTED, anchor="end") for k in (1, 3, 5)]
    ln = [line(ox - 1 * ux, oy + 1 * uy, ox + 2.5 * ux, oy - 6 * uy, CYAN, 3)]
    intercept = [circle(ox, oy - 1 * uy, 6, fill=GOLD, stroke="none"), text(ox - 12, oy - 1 * uy - 14, "crosses the y-axis", 12, GOLD, anchor="end", weight="700"), text(ox - 12, oy - 1 * uy - 1, "at 1: c = 1", 12, GOLD, anchor="end", weight="700")]
    tri = [line(ox, oy - uy, ox + ux, oy - uy, GREEN, 3), line(ox + ux, oy - uy, ox + ux, oy - 3 * uy, GREEN, 3), text(ox + ux / 2, oy - uy + 16, "run 1", 12, GREEN), text(ox + ux + 8, oy - 2 * uy, "rise 2", 12, GREEN, anchor="start"),
           text(330, 120, "gradient = rise ÷ run = 2", 13, GREEN, anchor="start", weight="700")]
    eq = [text(330, 70, "y = 2x + 1", 22, INK, anchor="start", weight="700")]
    return step("Reading y = mx + c off a graph", "A straight line crossing the y-axis at 1 with a gradient triangle showing a rise of 2 for a run of 1", [
        ("A straight line on a graph.", axes + ticks + ln),
        ("Where it crosses the y-axis is the number c. Here c = 1.", axes + ticks + ln + intercept),
        ("The gradient m is how steep: go 1 across (run) and see how far up (rise). Here 2.", axes + ticks + ln + intercept + tri),
        ("Put them together: y = mx + c becomes y = 2x + 1.", axes + ticks + ln + intercept + tri + eq),
    ])


def bar_model():
    x0, w = 40, 400
    def bar(parts, first):
        cw = w / parts
        return [rect(x0 + k * cw, 100, cw, 60, fill=(CYAN if k < first else GOLD), stroke="#0b1220", r=0, sw=2) for k in range(parts)]
    base = bar(5, 2) + [text(x0 + 2 * w / 5 / 2 * 1, 92, "2 parts", 14, CYAN, weight="700"), text(x0 + w * 0.4 + (w * 0.6) / 2, 92, "3 parts", 14, GOLD, weight="700"), text(240, 60, "£60 shared in the ratio 2 : 3", 16, INK, weight="700")]
    one = [text(x0 + w / 10 + k * w / 5, 138, "£12", 15, "#02121a", weight="700") for k in range(5)] + [text(240, 200, "5 parts = £60, so 1 part = 60 ÷ 5 = £12", 15, INK, weight="700")]
    shares = [text(x0 + w * 0.2, 250, "2 × 12 = £24", 18, CYAN, weight="700"), text(x0 + w * 0.7, 250, "3 × 12 = £36", 18, GOLD, weight="700"), text(240, 290, "Check: 24 + 36 = 60", 14, GREEN, weight="700")]
    return step("Proportional division", "A bar of five equal parts split two to three, sharing 60 pounds", [
        ("Draw one bar for the total, split 2 : 3. That is 2 + 3 = 5 equal parts.", base),
        ("Find one part: £60 ÷ 5 = £12.", base + one),
        ("Multiply by each share: £24 and £36. Check they add back to £60.", base + one + shares),
    ])


def circle_parts():
    cx, cy, r = 240, 160, 90
    base = [circle(cx, cy, r, fill="rgba(34,211,238,0.07)", stroke=CYAN, sw=3), circle(cx, cy, 4, fill=INK, stroke="none")]
    radius = [line(cx, cy, cx + r, cy, GOLD, 3), text(cx + r / 2, cy - 8, "r = 5 cm", 14, GOLD, weight="700")]
    diameter = [line(cx - r, cy + 22, cx + r, cy + 22, GREEN, 3, arrow=True), line(cx + r, cy + 22, cx - r, cy + 22, GREEN, 3, arrow=True), text(cx, cy + 42, "diameter d = 2 × r = 10 cm", 13, GREEN, weight="700")]
    circ = [circle(cx, cy, r + 10, stroke=RED, sw=2), text(cx, 40, "circumference: C = 2 × π × r = 10π ≈ 31.4 cm", 14, RED, weight="700")]
    area = [circle(cx, cy, r, fill="rgba(34,211,238,0.25)", stroke=CYAN, sw=3), text(cx, 290, "area: A = π × r² = 25π ≈ 78.5 cm²", 14, CYAN, weight="700")]
    return step("Parts of a circle", "A circle with radius 5 cm, its diameter, its circumference and its area", [
        ("The radius goes from the centre to the edge.", base + radius),
        ("The diameter goes right across, through the centre. It is twice the radius.", base + radius + diameter),
        ("The circumference is the distance round the outside: C = 2πr, or C = πd.", base + radius + diameter + circ),
        ("The area is the space inside: A = πr². Area is in square units.", area + radius + circ[:1] + [text(cx, 40, "circumference: C = 2πr = 10π ≈ 31.4 cm", 14, RED, weight="700")]),
    ])


def right_triangle():
    a, b, c = (80, 250), (400, 250), (400, 90)
    tri = [poly([a, b, c], fill="rgba(34,211,238,0.07)", stroke=INK, sw=3), rect(380, 230, 20, 20, fill="none", stroke=INK, r=0, sw=2), path("M130,250 A50,50 0 0 0 124,226", stroke=GOLD, sw=3), text(150, 240, "θ", 20, GOLD, weight="700")]
    hyp = [text(215, 150, "hypotenuse", 14, RED, weight="700", anchor="middle"), line(a[0] + 5, a[1] - 5, c[0] - 5, c[1] + 5, RED, 5)]
    opp = [line(c[0] + 8, c[1], b[0] + 8, b[1], GREEN, 5), text(448, 175, "opposite", 14, GREEN, weight="700", anchor="middle")]
    adj = [line(a[0], a[1] + 12, b[0], b[1] + 12, BLUE, 5), text(240, 290, "adjacent", 14, BLUE, weight="700")]
    rules = [text(30, 40, "SOH: sin θ = Opposite ÷ Hypotenuse", 13, INK, anchor="start", weight="700"), text(30, 60, "CAH: cos θ = Adjacent ÷ Hypotenuse", 13, INK, anchor="start", weight="700"),
             text(30, 80, "TOA: tan θ = Opposite ÷ Adjacent", 13, INK, anchor="start", weight="700")]
    return step("Naming the sides", "A right-angled triangle with the angle theta marked and the hypotenuse, opposite and adjacent sides labelled", [
        ("A right-angled triangle, and the angle θ you are working with.", tri),
        ("The hypotenuse is the longest side, opposite the right angle.", tri + hyp),
        ("The opposite is across from θ. The adjacent is next to θ.", tri + hyp + opp + adj),
        ("Three ratios link the sides to the angle: SOH CAH TOA.", tri + hyp + opp + adj + rules),
    ])


def tree_diagram():
    def node(x, y, label, colour):
        return [circle(x, y, 13, fill=PANEL, stroke=colour), text(x, y + 5, label, 14, colour, weight="700")]
    root = [circle(30, 160, 5, fill=INK, stroke="none")]
    first = [line(30, 160, 167, 84, MUTED, 2), line(30, 160, 167, 236, MUTED, 2), text(85, 112, "3/5", 13, INK, weight="700"), text(85, 220, "2/5", 13, INK, weight="700")] + node(180, 80, "R", RED) + node(180, 240, "B", BLUE)
    second = [line(193, 76, 307, 44, MUTED, 2), line(193, 84, 307, 116, MUTED, 2), line(193, 236, 307, 204, MUTED, 2), line(193, 244, 307, 276, MUTED, 2),
              text(245, 52, "3/5", 12, INK), text(245, 111, "2/5", 12, INK), text(245, 204, "3/5", 12, INK), text(245, 270, "2/5", 12, INK)] + node(320, 40, "R", RED) + node(320, 120, "B", BLUE) + node(320, 200, "R", RED) + node(320, 280, "B", BLUE)
    outcomes = [text(350, 45, "RR   3/5 × 3/5 = 9/25", 13, INK, anchor="start"), text(350, 125, "RB   3/5 × 2/5 = 6/25", 13, INK, anchor="start"), text(350, 205, "BR   2/5 × 3/5 = 6/25", 13, INK, anchor="start"), text(350, 285, "BB   2/5 × 2/5 = 4/25", 13, INK, anchor="start")]
    one_each = [rect(342, 106, 136, 28, fill="none", stroke=GOLD, r=6, sw=2.5), rect(342, 186, 136, 28, fill="none", stroke=GOLD, r=6, sw=2.5), text(240, 316, "one of each: 6/25 + 6/25 = 12/25", 14, GOLD, weight="700")]
    return step("A tree diagram", "A tree diagram for two picks from a bag of 3 red and 2 blue counters, with replacement", [
        ("A bag has 3 red and 2 blue counters. Pick one, put it back, pick again. First pick: red 3/5, blue 2/5.", root + first),
        ("The second pick has the same probabilities, because the counter went back.", root + first + second),
        ("Multiply along the branches to get each outcome. The four add to 1: 9 + 6 + 6 + 4 = 25 out of 25.", root + first + second + outcomes),
        ("To get one of each, add the two outcomes that fit: 6/25 + 6/25 = 12/25.", root + first + second + outcomes + one_each),
    ])


STEPS = {
    ("physics", "1.1 - Energy Stores & Systems"): energy_transfer(),
    ("physics", "2.2 - V = IR Equation & I-V Graphs"): series_circuit(),
    ("physics", "3.1 - Particle Model & States of Matter"): states_of_matter(),
    ("physics", "4.3 - Alpha, Beta & Gamma Radiation"): penetration(),
    ("physics", "5.17 - Newton's 1st & 2nd Laws"): free_body(),
    ("physics", "6.1 - Longitudinal & Transverse Waves"): waves(),
    ("physics", "7.1 - Magnets"): bar_magnet(),
    ("mathematics", "1.7 - Fractions - Introduction & how to Simplify"): fraction_bars(),
    ("mathematics", "2.10 - Expanding Double Brackets"): double_brackets(),
    ("mathematics", "3.1 - What is 'y = mx + c'"): straight_line(),
    ("mathematics", "4.6 - Proportional Division"): bar_model(),
    ("mathematics", "5.14 - Circles - Area & Circumference"): circle_parts(),
    ("mathematics", "6.3 - SOH CAH TOA - Sin, Cos & Tan"): right_triangle(),
    ("mathematics", "7.5 - Tree Diagrams"): tree_diagram(),
}
