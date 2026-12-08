"""
Templates for lessons that had too few questions: Maths completing the square, raising powers,
functions, plotting straight lines, grouped frequency tables and tree diagrams, and four Physics
lessons (energy waste, fossil and nuclear fuels, fission, fusion).

Maths answers are worked out by calculation from the numbers drawn. The Physics ones are
fixed multiple-choice questions chosen at random (the wording is ours, written for 285IQ).
"""
from fractions import Fraction

from learning.generators.engine import frac_str, make_question, mcq, template, tdec

MATHS = "mathematics"
ALGEBRA = "Algebra"
GRAPHS = "Graphs"
STATS = "Probability & Statistics"


def _signed(n: int) -> str:
    return f"+ {n}" if n >= 0 else f"- {-n}"


# ---------------------------------------------------------------------------
# Completing the square, a = 1  (2.27)
# ---------------------------------------------------------------------------
def _cs_numbers(rng):
    p = rng.choice([-7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7])
    c = rng.randint(-12, 14)
    return p, c, 2 * p, p * p + c  # (x+p)^2 + c = x^2 + 2p x + (p^2 + c)


@template(code="cs_find_p", subject=MATHS, topic=ALGEBRA, lessons=["2.27"])
def cs_find_p(rng):
    p, q, b, k = _cs_numbers(rng)
    return make_question(
        f"x² {_signed(b)}x {_signed(k)} can be written as (x + p)² + q. Find p.", str(p), difficulty=2,
        explanation=f"p is half of the coefficient of x: {b} ÷ 2 = {p}.")


@template(code="cs_find_q", subject=MATHS, topic=ALGEBRA, lessons=["2.27"])
def cs_find_q(rng):
    p, q, b, k = _cs_numbers(rng)
    return make_question(
        f"x² {_signed(b)}x {_signed(k)} can be written as (x + p)² + q. Find q.", str(q), difficulty=3,
        explanation=f"p = {b} ÷ 2 = {p}. (x {_signed(p)})² gives {p * p} as the constant, so q = {k} - {p * p} = {q}.")


@template(code="cs_min_value", subject=MATHS, topic=ALGEBRA, lessons=["2.27", "2.29"])
def cs_min_value(rng):
    p, q, b, k = _cs_numbers(rng)
    return make_question(
        f"What is the minimum value of y = x² {_signed(b)}x {_signed(k)}?", str(q), difficulty=3,
        explanation=f"Complete the square: y = (x {_signed(p)})² {_signed(q)}. A square is never negative, so the minimum is {q}.")


@template(code="cs_min_x", subject=MATHS, topic=ALGEBRA, lessons=["2.27"])
def cs_min_x(rng):
    p, q, b, k = _cs_numbers(rng)
    return make_question(
        f"The curve y = x² {_signed(b)}x {_signed(k)} has a minimum point. What is its x-coordinate?", str(-p), difficulty=3,
        explanation=f"y = (x {_signed(p)})² {_signed(q)}, which is smallest when x {_signed(p)} = 0, so x = {-p}.")


@template(code="cs_choose_form", subject=MATHS, topic=ALGEBRA, lessons=["2.27"])
def cs_choose_form(rng):
    p, q, b, k = _cs_numbers(rng)
    right = f"(x {_signed(p)})² {_signed(q)}"
    wrong = [f"(x {_signed(b)})² {_signed(q)}", f"(x {_signed(p)})² {_signed(k)}", f"(x {_signed(-p)})² {_signed(q)}", f"(x {_signed(p)})² {_signed(-q)}"]
    return mcq(rng, f"Which is x² {_signed(b)}x {_signed(k)} written by completing the square?", right, wrong, difficulty=3,
               explanation=f"Half of {b} is {p}, and {k} - {p * p} = {q}.")


# ---------------------------------------------------------------------------
# Solving by completing the square, a > 1  (2.28) and writing a(x + p)² + q  (2.29)
# ---------------------------------------------------------------------------
@template(code="cs_solve_square", subject=MATHS, topic=ALGEBRA, lessons=["2.28"])
def cs_solve_square(rng):
    a = rng.choice([2, 3, 4, 5])
    p = rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    root = rng.randint(1, 6)
    k = a * root * root
    return make_question(
        f"Solve {a}(x {_signed(p)})² = {k}. Give the larger solution.", str(-p + root), difficulty=3,
        explanation=f"Divide by {a}: (x {_signed(p)})² = {root * root}, so x {_signed(p)} = ±{root}. The larger solution is x = {-p + root}.")


@template(code="cs_solve_quadratic", subject=MATHS, topic=ALGEBRA, lessons=["2.28"])
def cs_solve_quadratic(rng):
    a = rng.choice([2, 3])
    r1, r2 = rng.sample(range(-6, 7), 2)
    b, c = -a * (r1 + r2), a * r1 * r2
    terms = f"{a}x² {_signed(b)}x {_signed(c)} = 0"
    return make_question(
        f"Solve {terms}. Give the smaller solution.", str(min(r1, r2)), difficulty=4,
        explanation=f"Divide by {a} to get x² {_signed(b // a)}x {_signed(c // a)} = 0 and complete the square (or factorise): "
                    f"the solutions are x = {r1} and x = {r2}.")


@template(code="cs_a_find_p", subject=MATHS, topic=ALGEBRA, lessons=["2.28", "2.29"])
def cs_a_find_p(rng):
    a = rng.choice([2, 3, 4])
    p = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    q = rng.randint(-9, 9)
    b, c = 2 * a * p, a * p * p + q
    return make_question(
        f"{a}x² {_signed(b)}x {_signed(c)} can be written as {a}(x + p)² + q. Find p.", str(p), difficulty=4,
        explanation=f"Take out {a} from the x terms: {a}(x² {_signed(b // a)}x) {_signed(c)}. Then p = {b // a} ÷ 2 = {p}.")


@template(code="cs_a_find_q", subject=MATHS, topic=ALGEBRA, lessons=["2.29"])
def cs_a_find_q(rng):
    a = rng.choice([2, 3, 4])
    p = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    q = rng.randint(-9, 9)
    b, c = 2 * a * p, a * p * p + q
    return make_question(
        f"{a}x² {_signed(b)}x {_signed(c)} can be written as {a}(x + p)² + q. Find q.", str(q), difficulty=4,
        explanation=f"p = {p}, and {a}(x {_signed(p)})² expands to give a constant of {a * p * p}. So q = {c} - {a * p * p} = {q}.")


# ---------------------------------------------------------------------------
# Raising powers  (2.5)
# ---------------------------------------------------------------------------
@template(code="power_of_power", subject=MATHS, topic=ALGEBRA, lessons=["2.5"])
def power_of_power(rng):
    m, n = rng.randint(2, 6), rng.randint(2, 5)
    return make_question(f"Simplify (x^{m})^{n}. Give the power of x.", str(m * n), difficulty=2,
                         explanation=f"Multiply the powers: {m} × {n} = {m * n}, so (x^{m})^{n} = x^{m * n}.")


@template(code="power_coefficient", subject=MATHS, topic=ALGEBRA, lessons=["2.5"])
def power_coefficient(rng):
    c, m, n = rng.choice([2, 3, 4, 5]), rng.randint(2, 5), rng.randint(2, 3)
    return make_question(f"Simplify ({c}x^{m})^{n}. What is the number in front of x?", str(c ** n), difficulty=3,
                         explanation=f"Raise every part to the power {n}: {c}^{n} = {c ** n} and (x^{m})^{n} = x^{m * n}.")


@template(code="power_evaluate", subject=MATHS, topic=ALGEBRA, lessons=["2.5"])
def power_evaluate(rng):
    a, m, n = rng.choice([2, 3]), rng.randint(1, 3), rng.randint(2, 3)
    return make_question(f"Work out ({a}^{m})^{n}.", str(a ** (m * n)), difficulty=2,
                         explanation=f"({a}^{m})^{n} = {a}^{m * n} = {a ** (m * n)}.")


@template(code="power_mixed", subject=MATHS, topic=ALGEBRA, lessons=["2.5"])
def power_mixed(rng):
    m, n, k = rng.randint(2, 4), rng.randint(2, 4), rng.randint(2, 5)
    return make_question(f"Simplify (x^{m})^{k} × x^{n}. Give the power of x.", str(m * k + n), difficulty=3,
                         explanation=f"(x^{m})^{k} = x^{m * k}. Multiplying by x^{n} adds the powers: {m * k} + {n} = {m * k + n}.")


# ---------------------------------------------------------------------------
# Functions  (2.46)
# ---------------------------------------------------------------------------
@template(code="fn_linear_value", subject=MATHS, topic=ALGEBRA, lessons=["2.46"])
def fn_linear_value(rng):
    a, b, k = rng.randint(2, 7), rng.randint(-8, 9), rng.randint(-5, 8)
    return make_question(f"f(x) = {a}x {_signed(b)}. Find f({k}).", str(a * k + b), difficulty=1,
                         explanation=f"Replace x with {k}: {a} × {k} {_signed(b)} = {a * k + b}.")


@template(code="fn_square_value", subject=MATHS, topic=ALGEBRA, lessons=["2.46"])
def fn_square_value(rng):
    c, k = rng.randint(-9, 9), rng.randint(-6, 6)
    return make_question(f"g(x) = x² {_signed(c)}. Find g({k}).", str(k * k + c), difficulty=2,
                         explanation=f"Replace x with {k}: ({k})² {_signed(c)} = {k * k + c}.")


@template(code="fn_solve", subject=MATHS, topic=ALGEBRA, lessons=["2.46"])
def fn_solve(rng):
    a, b, x = rng.randint(2, 6), rng.randint(-7, 9), rng.randint(-5, 8)
    return make_question(f"f(x) = {a}x {_signed(b)}. Find x when f(x) = {a * x + b}.", str(x), difficulty=3,
                         explanation=f"Solve {a}x {_signed(b)} = {a * x + b}, so x = {x}.")


@template(code="fn_composite", subject=MATHS, topic=ALGEBRA, lessons=["2.46"])
def fn_composite(rng):
    a, b, k = rng.randint(1, 6), rng.randint(2, 5), rng.randint(1, 5)
    return make_question(f"f(x) = x + {a} and g(x) = {b}x. Find fg({k}).", str(b * k + a), difficulty=3,
                         explanation=f"Do g first: g({k}) = {b * k}. Then f({b * k}) = {b * k} + {a} = {b * k + a}.")


# ---------------------------------------------------------------------------
# Plotting straight lines from a table of values  (3.7)
# ---------------------------------------------------------------------------
@template(code="line_table_value", subject=MATHS, topic=GRAPHS, lessons=["3.7"])
def line_table_value(rng):
    m, c, x = rng.randint(-4, 5), rng.randint(-5, 6), rng.randint(-4, 5)
    if m == 0:
        return None
    return make_question(f"A table of values is made for y = {m}x {_signed(c)}. What is y when x = {x}?", str(m * x + c), difficulty=1,
                         explanation=f"y = {m} × {x} {_signed(c)} = {m * x + c}.")


@template(code="line_table_x", subject=MATHS, topic=GRAPHS, lessons=["3.7"])
def line_table_x(rng):
    m, c, x = rng.randint(2, 5), rng.randint(-5, 6), rng.randint(-3, 5)
    return make_question(f"The line y = {m}x {_signed(c)} passes through a point with y = {m * x + c}. What is x at that point?", str(x), difficulty=3,
                         explanation=f"Solve {m}x {_signed(c)} = {m * x + c}, so x = {x}.")


@template(code="line_gradient_intercept", subject=MATHS, topic=GRAPHS, lessons=["3.7"])
def line_gradient_intercept(rng):
    m, c = rng.randint(2, 6), rng.randint(-6, 7)
    which = rng.choice(["gradient", "y-intercept"])
    ans = m if which == "gradient" else c
    return make_question(f"What is the {which} of the line y = {m}x {_signed(c)}?", str(ans), difficulty=1,
                         explanation=f"In y = mx + c, m is the gradient and c is where the line crosses the y-axis. Here m = {m} and c = {c}.")


@template(code="line_on_the_line", subject=MATHS, topic=GRAPHS, lessons=["3.7"])
def line_on_the_line(rng):
    m, c = rng.randint(2, 4), rng.randint(-4, 5)
    x = rng.randint(-3, 4)
    right = f"({x}, {m * x + c})"
    wrong = [f"({x}, {m * x + c + 1})", f"({x}, {m * x + c - 2})", f"({x}, {m * x - c})", f"({x + 1}, {m * x + c})"]
    return mcq(rng, f"Which point lies on the line y = {m}x {_signed(c)}?", right, wrong, difficulty=2,
               explanation=f"Put x = {x} in: y = {m} × {x} {_signed(c)} = {m * x + c}.")


# ---------------------------------------------------------------------------
# Grouped frequency tables  (7.13)
# ---------------------------------------------------------------------------
def _grouped(rng):
    width = rng.choice([5, 10, 20])
    freqs = [rng.randint(2, 12) for _ in range(rng.choice([4, 5]))]
    classes = [(i * width, (i + 1) * width) for i in range(len(freqs))]
    table = ", ".join(f"{lo} < x ≤ {hi}: {f}" for (lo, hi), f in zip(classes, freqs))
    return width, freqs, classes, table


@template(code="grouped_total", subject=MATHS, topic=STATS, lessons=["7.13"])
def grouped_total(rng):
    width, freqs, classes, table = _grouped(rng)
    return make_question(f"Heights of plants in a grouped frequency table (class: frequency): {table}. How many plants are there in total?",
                         str(sum(freqs)), difficulty=1, explanation="Add the frequencies.")


@template(code="grouped_modal", subject=MATHS, topic=STATS, lessons=["7.13"])
def grouped_modal(rng):
    width, freqs, classes, table = _grouped(rng)
    if freqs.count(max(freqs)) != 1:
        return None
    lo, hi = classes[freqs.index(max(freqs))]
    right = f"{lo} < x ≤ {hi}"
    wrong = [f"{a} < x ≤ {b}" for (a, b) in classes if (a, b) != (lo, hi)]
    return mcq(rng, f"Times in seconds (class: frequency): {table}. Which is the modal class?", right, wrong, difficulty=1,
               explanation="The modal class is the class with the highest frequency.")


@template(code="grouped_median_class", subject=MATHS, topic=STATS, lessons=["7.13"])
def grouped_median_class(rng):
    width, freqs, classes, table = _grouped(rng)
    total = sum(freqs)
    position = (total + 1) / 2
    run, idx = 0, 0
    for i, f in enumerate(freqs):
        run += f
        if run >= position:
            idx = i
            break
    lo, hi = classes[idx]
    right = f"{lo} < x ≤ {hi}"
    wrong = [f"{a} < x ≤ {b}" for (a, b) in classes if (a, b) != (lo, hi)]
    return mcq(rng, f"Masses in kg (class: frequency): {table}. Which class contains the median?", right, wrong, difficulty=3,
               explanation=f"There are {total} values, so the median is value number {position:g}. Add the frequencies until you reach it: it is in {right}.")


@template(code="grouped_mean", subject=MATHS, topic=STATS, lessons=["7.13"])
def grouped_mean(rng):
    width, freqs, classes, table = _grouped(rng)
    mids = [Fraction(lo + hi, 2) for lo, hi in classes]
    total = sum(freqs)
    mean = sum(f * m for f, m in zip(freqs, mids)) / total
    if (mean * 100).denominator != 1:
        return None
    steps = " + ".join(f"{f} × {tdec(m)}" for f, m in zip(freqs, mids))
    return make_question(f"Ages in years (class: frequency): {table}. Estimate the mean.", tdec(mean), difficulty=4, marks=1,
                         explanation=f"Use the midpoint of each class: ({steps}) ÷ {total} = {tdec(mean)}.")


# ---------------------------------------------------------------------------
# Tree diagrams  (7.5)
# ---------------------------------------------------------------------------
def _bag(rng):
    r, b = rng.randint(2, 6), rng.randint(2, 6)
    return r, b, r + b


@template(code="tree_replace_both", subject=MATHS, topic=STATS, lessons=["7.5"])
def tree_replace_both(rng):
    r, b, n = _bag(rng)
    ans = Fraction(r * r, n * n)
    return make_question(f"A bag holds {r} red and {b} blue counters. One is taken at random, its colour noted and it is put back. A second is then taken. What is the probability both are red? Give a fraction.",
                         frac_str(ans), difficulty=3, explanation=f"P(red) = {r}/{n} each time, so {r}/{n} × {r}/{n} = {frac_str(ans)}.")


@template(code="tree_replace_different", subject=MATHS, topic=STATS, lessons=["7.5"])
def tree_replace_different(rng):
    r, b, n = _bag(rng)
    ans = Fraction(2 * r * b, n * n)
    return make_question(f"A bag holds {r} red and {b} blue counters. One is taken at random and put back, then a second is taken. What is the probability the two counters are different colours? Give a fraction.",
                         frac_str(ans), difficulty=4,
                         explanation=f"Red then blue: {r}/{n} × {b}/{n}. Blue then red is the same. Add them: 2 × {r * b}/{n * n} = {frac_str(ans)}.")


@template(code="tree_no_replace_both", subject=MATHS, topic=STATS, lessons=["7.5"])
def tree_no_replace_both(rng):
    r, b, n = _bag(rng)
    ans = Fraction(r * (r - 1), n * (n - 1))
    return make_question(f"A bag holds {r} red and {b} blue counters. Two counters are taken at random without replacement. What is the probability both are red? Give a fraction.",
                         frac_str(ans), difficulty=3,
                         explanation=f"The first is red with probability {r}/{n}. Then there are {r - 1} red left out of {n - 1}: {r}/{n} × {r - 1}/{n - 1} = {frac_str(ans)}.")


@template(code="tree_no_replace_one_red", subject=MATHS, topic=STATS, lessons=["7.5"])
def tree_no_replace_one_red(rng):
    r, b, n = _bag(rng)
    none_red = Fraction(b * (b - 1), n * (n - 1))
    ans = 1 - none_red
    return make_question(f"A bag holds {r} red and {b} blue counters. Two counters are taken at random without replacement. What is the probability at least one is red? Give a fraction.",
                         frac_str(ans), difficulty=4,
                         explanation=f"P(no reds) = {b}/{n} × {b - 1}/{n - 1} = {frac_str(none_red)}. So P(at least one red) = 1 - {frac_str(none_red)} = {frac_str(ans)}.")


# ---------------------------------------------------------------------------
# Physics: fixed multiple-choice pools (Energy 1.9 and 1.13, Atomic Structure 4.8 and 4.9)
# ---------------------------------------------------------------------------
PHYSICS = "physics"

UNWANTED = [
    ("How does lubricating the moving parts of a machine reduce wasted energy?", "It reduces friction, so less energy is transferred to thermal stores",
     ["It increases friction between the parts", "It makes the parts heavier", "It makes more energy useful by heating the parts"]),
    ("Which wall design reduces energy transfer by conduction the most?", "A thick wall made of a material with low thermal conductivity",
     ["A thin wall made of a material with high thermal conductivity", "A thin wall made of a material with low thermal conductivity", "A thick wall made of a material with high thermal conductivity"]),
    ("How does cavity wall insulation reduce energy loss from a house?", "It traps air, which is a poor conductor of heat",
     ["It makes the wall thinner", "It reflects all the heat back as light", "It stops the house from using any energy"]),
    ("What happens to the rate of energy transfer through a wall when the wall gets thicker?", "It decreases",
     ["It increases", "It stays exactly the same", "It becomes zero"]),
    ("Which equation gives efficiency?", "useful energy transferred ÷ total energy supplied",
     ["total energy supplied ÷ useful energy transferred", "useful energy transferred × total energy supplied", "wasted energy ÷ useful energy transferred"]),
    ("A device transfers 30 J of useful energy for every 100 J supplied. What is its efficiency?", "0.3",
     ["0.7", "3.3", "30"]),
    ("Where does most of the wasted energy from an electric motor go?", "To the surroundings by heating",
     ["It is destroyed", "Into more electrical energy", "Into the motor's mass"]),
    ("Which change would reduce unwanted energy transfer from a house?", "Adding loft insulation",
     ["Removing the double glazing", "Making the walls thinner", "Painting the roof black"]),
    ("What happens to wasted energy?", "It is transferred to the surroundings, where it spreads out and is hard to use again",
     ["It is destroyed", "It is turned back into useful energy", "It stays inside the device forever"]),
]

FUELS = [
    ("Which of these is a non-renewable energy resource?", "Uranium", ["Wind", "Tides", "Sunlight"]),
    ("Which gas released by burning fossil fuels adds to global warming?", "Carbon dioxide", ["Oxygen", "Nitrogen", "Argon"]),
    ("Which fuel is used in a nuclear power station?", "Uranium", ["Coal", "Natural gas", "Hydrogen"]),
    ("What is an advantage of nuclear power over burning fossil fuels?", "It does not release carbon dioxide when generating electricity",
     ["It produces no waste at all", "It is a renewable energy resource", "It is very quick and cheap to build"]),
    ("What is a problem with nuclear power?", "It produces radioactive waste that must be stored safely for a very long time",
     ["It makes large amounts of carbon dioxide", "It can only work when the wind blows", "It uses up oxygen from the air"]),
    ("Coal was formed from the remains of what?", "Plants that lived millions of years ago", ["Animals that lived last year", "Rocks melted by volcanoes", "Sea water"]),
    ("Which of these is a renewable energy resource?", "Wind", ["Coal", "Oil", "Natural gas"]),
    ("Burning fuels that contain sulfur releases a gas that causes acid rain. Which gas?", "Sulfur dioxide", ["Carbon dioxide", "Oxygen", "Water vapour"]),
    ("In a fossil fuel power station the fuel heats water to make what?", "Steam that turns a turbine", ["Hydrogen that burns", "Ice that cools the generator", "Oil that fuels the generator"]),
]

FISSION = [
    ("What is nuclear fission?", "A large unstable nucleus splitting into two smaller nuclei",
     ["Two small nuclei joining together", "An atom losing an electron", "A nucleus gaining a proton from the air"]),
    ("Which isotope is commonly used as fuel in a fission reactor?", "Uranium-235", ["Carbon-12", "Helium-4", "Hydrogen-1"]),
    ("What makes a uranium-235 nucleus split?", "It absorbs a neutron", ["It absorbs an electron", "It is heated to 100 °C", "It is cooled to absolute zero"]),
    ("Why does a chain reaction happen in a fission reactor?", "Neutrons released by one fission cause further fissions",
     ["Electrons released by one fission cause further fissions", "The fuel rods are replaced every second", "The control rods add neutrons"]),
    ("What is the job of control rods in a nuclear reactor?", "They absorb neutrons to control the rate of the reaction",
     ["They release extra neutrons", "They carry heat to the turbines", "They slow neutrons to start the reaction"]),
    ("What does the moderator in a nuclear reactor do?", "It slows neutrons down so they are more likely to cause fission",
     ["It absorbs all the neutrons", "It speeds up the neutrons", "It turns the turbines"]),
    ("In a fission reaction, where does the energy released first appear?", "As kinetic energy of the fission products and neutrons",
     ["As sound only", "As extra protons", "As new electrons"]),
    ("What is the difference between a nuclear reactor and a nuclear weapon?", "In a reactor the chain reaction is controlled, in a weapon it is not",
     ["A reactor uses fusion and a weapon uses fission", "A weapon uses no neutrons", "A reactor has no radioactive fuel"]),
    ("Which of these is produced in a fission reaction?", "Two smaller nuclei, some neutrons and energy",
     ["One larger nucleus only", "Only electrons", "A single proton and nothing else"]),
]

FUSION = [
    ("What is nuclear fusion?", "Two light nuclei joining to form a heavier nucleus",
     ["A large nucleus splitting in two", "An electron leaving an atom", "A nucleus emitting an alpha particle"]),
    ("Where does nuclear fusion happen naturally?", "In stars such as the Sun", ["In the Earth's core only", "In rivers", "In the atmosphere of the Earth"]),
    ("Why does fusion need a very high temperature and pressure?", "To overcome the repulsion between positively charged nuclei",
     ["To make the nuclei lose their neutrons", "To melt the electrons", "To make the nuclei negatively charged"]),
    ("Which nuclei mainly fuse in the Sun?", "Hydrogen", ["Uranium", "Iron", "Plutonium"]),
    ("Why is energy released when nuclei fuse?", "A small amount of mass is converted to energy",
     ["Some electrons are created", "The nuclei get colder", "New protons are made from nothing"]),
    ("Why is it hard to build a fusion power station on Earth?", "It needs extremely high temperatures and pressures",
     ["There is no hydrogen on Earth", "Fusion cannot release any energy", "Fusion only works at room temperature"]),
    ("Which statement about fusion and fission is correct?", "Fusion joins nuclei and fission splits nuclei",
     ["Fusion splits nuclei and fission joins nuclei", "Both join nuclei", "Both split nuclei"]),
    ("Compared with fission, fusion releases what for the same mass of fuel?", "More energy",
     ["Less energy", "Exactly the same energy", "No energy"]),
    ("When hydrogen nuclei fuse in the Sun, what is made?", "Helium", ["Uranium", "Oxygen", "Carbon dioxide"]),
]


def _pool_template(code, lessons, topic, pool, difficulty=2):
    @template(code=code, subject=PHYSICS, topic=topic, lessons=lessons)
    def build(rng):
        text, correct, wrong = rng.choice(pool)
        return mcq(rng, text, correct, wrong, difficulty=difficulty)
    return build


_pool_template("pool_unwanted_energy", ["1.9"], "Energy", UNWANTED)
_pool_template("pool_fuels", ["1.13"], "Energy", FUELS)
_pool_template("pool_fission", ["4.8"], "Atomic Structure", FISSION)
_pool_template("pool_fusion", ["4.9"], "Atomic Structure", FUSION)
