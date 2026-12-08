"""Answers of the gap-filling templates recomputed independently from the question text."""
import random
import re
from fractions import Fraction

import pytest

from learning.generators import engine
from learning.generators.engine import frac_str, tdec
from learning.generators.templates_gaps import FISSION, FUELS, FUSION, UNWANTED

engine.load_all_templates()
BY_CODE = {t.code: t for t in engine.REGISTRY}
SEEDS = range(120)


def draw(code):
    for seed in SEEDS:
        q = BY_CODE[code].build(random.Random(seed))
        if q:
            yield q


def signed(sign, digits):
    return int(digits) if sign == "+" else -int(digits)


QUAD = re.compile(r"x² ([+-]) (\d+)x ([+-]) (\d+)")


def quad(text):
    m = QUAD.search(text)
    return signed(m[1], m[2]), signed(m[3], m[4])


def test_the_twelve_thin_lessons_now_have_templates():
    lessons = [("mathematics", "Algebra", "2.29 - Completing the Square (a > 1)"), ("mathematics", "Algebra", "2.28 - Solving by Completing the Square (a > 1)"),
               ("mathematics", "Algebra", "2.27 - Completing the Square (a = 1)"), ("mathematics", "Algebra", "2.5 - Raising Powers"),
               ("mathematics", "Graphs", "3.7 - Plotting Straight Lines Using a Table of Values"), ("mathematics", "Algebra", "2.46 - Introduction to Functions"),
               ("mathematics", "Probability & Statistics", "7.13 - Grouped Frequency Tables"), ("mathematics", "Probability & Statistics", "7.5 - Tree Diagrams"),
               ("physics", "Energy", "1.13 - Fossil Fuels & Nuclear Energy"), ("physics", "Atomic Structure", "4.8 - Nuclear Fission"),
               ("physics", "Atomic Structure", "4.9 - Nuclear Fusion"), ("physics", "Energy", "1.9 - Reducing Unwanted Energy Transfers")]
    for subject, topic, title in lessons:
        assert engine.templates_for(subject, topic, title), title
        made = engine.generate_for_lesson(subject, topic, title, 12, random.Random(1))
        assert len(made) >= 8, title


def test_completing_the_square_answers():
    for q in draw("cs_find_p"):
        b, k = quad(q["question_text"]); assert q["correct_answer"] == str(b // 2) and b % 2 == 0
    for q in draw("cs_find_q"):
        b, k = quad(q["question_text"]); assert q["correct_answer"] == str(k - (b // 2) ** 2)
    for q in draw("cs_min_value"):
        b, k = quad(q["question_text"]); assert q["correct_answer"] == str(k - (b // 2) ** 2)
    for q in draw("cs_min_x"):
        b, k = quad(q["question_text"]); assert q["correct_answer"] == str(-(b // 2))
    for q in draw("cs_choose_form"):
        b, k = quad(q["question_text"]); p = b // 2; qq = k - p * p
        sg = lambda n: f"+ {n}" if n >= 0 else f"- {-n}"
        assert q["correct_answer"] == f"(x {sg(p)})² {sg(qq)}"


def test_completing_the_square_with_a_above_one():
    for code in ("cs_a_find_p", "cs_a_find_q"):
        for q in draw(code):
            m = re.search(r"(\d)x² ([+-]) (\d+)x ([+-]) (\d+)", q["question_text"])
            a, b, c = int(m[1]), signed(m[2], m[3]), signed(m[4], m[5])
            p = Fraction(b, 2 * a); qv = c - a * p * p
            assert p.denominator == 1 and qv.denominator == 1
            assert q["correct_answer"] == str(int(p) if code.endswith("p") else int(qv))
    for q in draw("cs_solve_square"):
        a, p, k = re.search(r"Solve (\d)\(x ([+-] \d+)\)² = (\d+)", q["question_text"]).groups()
        a, p, k = int(a), int(p.replace(" ", "")), int(k)
        root = int((k / a) ** 0.5); assert root * root * a == k
        assert q["correct_answer"] == str(-p + root)
    for q in draw("cs_solve_quadratic"):
        m = re.search(r"Solve (\d)x² ([+-]) (\d+)x ([+-]) (\d+) = 0", q["question_text"])
        a, b, c = int(m[1]), signed(m[2], m[3]), signed(m[4], m[5])
        disc = b * b - 4 * a * c; r = int(disc ** 0.5); assert r * r == disc
        assert q["correct_answer"] == str(min(Fraction(-b - r, 2 * a), Fraction(-b + r, 2 * a)).numerator)


def test_raising_powers_answers():
    for q in draw("power_of_power"):
        m, n = map(int, re.findall(r"\^(\d+)", q["question_text"])); assert q["correct_answer"] == str(m * n)
    for q in draw("power_coefficient"):
        c, m, n = map(int, re.search(r"\((\d)x\^(\d)\)\^(\d)", q["question_text"]).groups()); assert q["correct_answer"] == str(c ** n)
    for q in draw("power_evaluate"):
        a, m, n = map(int, re.search(r"\((\d)\^(\d)\)\^(\d)", q["question_text"]).groups()); assert q["correct_answer"] == str((a ** m) ** n)
    for q in draw("power_mixed"):
        m, k, n = map(int, re.search(r"\(x\^(\d)\)\^(\d) × x\^(\d)", q["question_text"]).groups()); assert q["correct_answer"] == str(m * k + n)


def test_function_answers():
    for q in draw("fn_linear_value"):
        m = re.search(r"f\(x\) = (\d)x ([+-]) (\d+)\. Find f\((-?\d+)\)", q["question_text"])
        assert q["correct_answer"] == str(int(m[1]) * int(m[4]) + signed(m[2], m[3]))
    for q in draw("fn_square_value"):
        m = re.search(r"g\(x\) = x² ([+-]) (\d+)\. Find g\((-?\d+)\)", q["question_text"])
        assert q["correct_answer"] == str(int(m[3]) ** 2 + signed(m[1], m[2]))
    for q in draw("fn_solve"):
        m = re.search(r"f\(x\) = (\d)x ([+-]) (\d+)\. Find x when f\(x\) = (-?\d+)", q["question_text"])
        a, b, v = int(m[1]), signed(m[2], m[3]), int(m[4]); assert a * int(q["correct_answer"]) + b == v
    for q in draw("fn_composite"):
        a, b, k = map(int, re.search(r"x \+ (\d) and g\(x\) = (\d)x\. Find fg\((\d)\)", q["question_text"]).groups())
        assert q["correct_answer"] == str(b * k + a)


def test_straight_line_answers():
    for q in draw("line_table_value"):
        m = re.search(r"y = (-?\d+)x ([+-]) (\d+)\. What is y when x = (-?\d+)", q["question_text"])
        assert q["correct_answer"] == str(int(m[1]) * int(m[4]) + signed(m[2], m[3]))
    for q in draw("line_table_x"):
        m = re.search(r"y = (\d)x ([+-]) (\d+) passes .* y = (-?\d+)", q["question_text"])
        assert int(m[1]) * int(q["correct_answer"]) + signed(m[2], m[3]) == int(m[4])
    for q in draw("line_gradient_intercept"):
        m = re.search(r"the (gradient|y-intercept) of the line y = (\d)x ([+-]) (\d+)", q["question_text"])
        assert q["correct_answer"] == str(int(m[2]) if m[1] == "gradient" else signed(m[3], m[4]))
    for q in draw("line_on_the_line"):
        m = re.search(r"y = (\d)x ([+-]) (\d+)\?", q["question_text"])
        x, y = map(int, re.findall(r"-?\d+", q["correct_answer"])); assert y == int(m[1]) * x + signed(m[2], m[3])


def classes(text):
    return [(int(a), int(b), int(f)) for a, b, f in re.findall(r"(\d+) < x ≤ (\d+): (\d+)", text)]


def test_grouped_frequency_answers():
    for q in draw("grouped_total"):
        assert q["correct_answer"] == str(sum(f for a, b, f in classes(q["question_text"])))
    for q in draw("grouped_modal"):
        rows = classes(q["question_text"]); a, b, f = max(rows, key=lambda r: r[2]); assert q["correct_answer"] == f"{a} < x ≤ {b}"
    for q in draw("grouped_median_class"):
        rows = classes(q["question_text"]); pos = (sum(f for *_, f in rows) + 1) / 2; run = 0
        for a, b, f in rows:
            run += f
            if run >= pos:
                assert q["correct_answer"] == f"{a} < x ≤ {b}"; break
    for q in draw("grouped_mean"):
        rows = classes(q["question_text"])
        mean = sum(Fraction(a + b, 2) * f for a, b, f in rows) / sum(f for *_, f in rows)
        assert q["correct_answer"] == tdec(mean)


def test_tree_diagram_answers():
    for q in draw("tree_replace_both"):
        r, b = map(int, re.search(r"(\d+) red and (\d+) blue", q["question_text"]).groups()); n = r + b
        assert q["correct_answer"] == frac_str(Fraction(r, n) ** 2)
    for q in draw("tree_replace_different"):
        r, b = map(int, re.search(r"(\d+) red and (\d+) blue", q["question_text"]).groups()); n = r + b
        assert q["correct_answer"] == frac_str(Fraction(r, n) * Fraction(b, n) * 2)
    for q in draw("tree_no_replace_both"):
        r, b = map(int, re.search(r"(\d+) red and (\d+) blue", q["question_text"]).groups()); n = r + b
        assert q["correct_answer"] == frac_str(Fraction(r, n) * Fraction(r - 1, n - 1))
    for q in draw("tree_no_replace_one_red"):
        r, b = map(int, re.search(r"(\d+) red and (\d+) blue", q["question_text"]).groups()); n = r + b
        assert q["correct_answer"] == frac_str(1 - Fraction(b, n) * Fraction(b - 1, n - 1))


@pytest.mark.parametrize("pool", [UNWANTED, FUELS, FISSION, FUSION])
def test_physics_pools_are_clean(pool):
    assert len(pool) >= 9
    assert len({text for text, _, _ in pool}) == len(pool)
    for text, correct, wrong in pool:
        assert text.endswith("?") and len(wrong) >= 3 and correct not in wrong and len(set(wrong)) == len(wrong)
