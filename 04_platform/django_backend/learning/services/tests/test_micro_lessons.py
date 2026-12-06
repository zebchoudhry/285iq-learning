import re

import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from learning import micro_lessons
from learning.models import Lesson, MultipleChoiceOption, Question, Subject, Topic
from learning.services import games

User = get_user_model()
STEP_TYPES = {"text", "explore", "compare", "worked", "diagram", "check"}


# ---- the data file itself (no database needed) ----------------------------------------
def test_every_micro_lesson_is_well_formed():
    for key, spec in micro_lessons.MICRO.items():
        assert spec["title"] and spec["steps"], key
        assert [s["type"] for s in spec["steps"]].count("check") == 1 and spec["steps"][-1]["type"] == "check", key
        for step in spec["steps"]:
            assert step["type"] in STEP_TYPES and step["title"], (key, step)
            if step["type"] == "explore":
                zones = {z[1] for z in games.DIAGRAMS[step["diagram"]]["zones"]}
                assert step["parts"] and set(step["parts"]) <= zones, (key, step["title"])
                assert all(len(job) > 20 for job in step["parts"].values())
            if step["type"] == "compare":
                assert all(len(r) == len(step["head"]) for r in step["rows"])
            if step["type"] == "worked":
                assert len(step["lines"]) >= 3 and step["problem"] and step["answer"], (key, step["title"])
                assert all(l["do"] and l["why"] for l in step["lines"])
            if step["type"] == "diagram":
                assert step["alt"] and len(step["stages"]) >= 2, (key, step["title"])
                assert all(st["say"] and st["draw"] for st in step["stages"])
            if step["type"] == "text":
                assert step["body"] and all(isinstance(p, str) for p in step["body"])
        if spec.get("after"):
            assert spec["after"]["game"] in games.BY_SLUG, key  # the "play next" link goes to a real game


def test_cell_comparison_table_agrees_with_the_diagrams_and_with_biology():
    """The table is checked against facts written separately, and against which parts each diagram has."""
    table = {r[0]: r[1:] for r in next(s for s in micro_lessons.MICRO[("biology", "1.1 - Cell Structure")]["steps"] if s["type"] == "compare")["rows"]}
    yes = lambda cell: cell.startswith("Yes")
    assert [yes(c) for c in table["Nucleus"]] == [True, True, False]
    assert [yes(c) for c in table["Chloroplasts"]] == [False, True, False]
    assert [yes(c) for c in table["Permanent vacuole"]] == [False, True, False]
    assert [yes(c) for c in table["Cell wall"]] == [False, True, True]
    assert [yes(c) for c in table["Mitochondria"]] == [True, True, False]
    assert [yes(c) for c in table["Ribosomes"]] == [True, True, True]
    for diagram, col, part, has in (("animal", 0, "Nucleus", True), ("plant", 1, "Chloroplasts", True), ("bacterium", 2, "Nucleus", False)):
        names = {z[1].lower() for z in games.DIAGRAMS[diagram]["zones"]}
        if part == "Chloroplasts":
            assert "chloroplast" in names and yes(table[part][col]) == has
        else:
            assert ("nucleus" in names) == yes(table[part][col])


def test_the_lesson_title_matches_the_biology_question_bank():
    from pathlib import Path
    from django.conf import settings
    text = (Path(settings.BASE_DIR) / "question_bank" / "biology" / "1_cell_biology.txt").read_text(encoding="utf-8")
    assert "lesson: 1.1 - Cell Structure" in text


# ---- through the site ---------------------------------------------------------------
@pytest.fixture
def world(db):
    subject = Subject.objects.create(name="biology", display_name="GCSE Biology")
    topic = Topic.objects.create(subject=subject, name="Cell Biology", order=1)
    lesson = Lesson.objects.create(topic=topic, title="1.1 - Cell Structure", content="x", order=1)
    other = Lesson.objects.create(topic=topic, title="1.2 - Kingdoms of Life", content="x", order=2)
    for n in range(4):
        q = Question.objects.create(lesson=lesson, question_text=f"Which part makes proteins {n}?", correct_answer="Ribosomes",
                                    question_type="multiple_choice", explanation="Ribosomes make proteins.")
        for i, text in enumerate(["Ribosomes", "Nucleus", "Vacuole", "Wall"]):
            MultipleChoiceOption.objects.create(question=q, option_text=text, is_correct=i == 0, order=i)
    user = User.objects.create_user(username="kid", password="x-test-pass")
    client = Client()
    client.force_login(user)
    return {"lesson": lesson, "other": other, "client": client}


def test_micro_data_has_tappable_dots_inside_the_picture(world):
    r = world["client"].get(f"/api/lesson/{world['lesson'].id}/micro/")
    assert r.status_code == 200
    data = r.json()
    assert data["back_url"].startswith("/lessons/?subject=") and data["after"]["game"] == "label-the-cell"
    explore = [s for s in data["steps"] if s["type"] == "explore"]
    assert len(explore) == 3
    for step in explore:
        assert "<script" not in step["svg"].lower() and step["svg"].startswith("<svg")
        assert [d["n"] for d in step["dots"]] == list(range(1, len(step["dots"]) + 1))
        assert all(0 <= d["x"] <= 480 and 0 <= d["y"] <= 320 and d["job"] for d in step["dots"])


def test_dots_sit_on_the_parts_they_name(world):
    """The tap target for each part is the same point the quiz game points at."""
    data = world["client"].get(f"/api/lesson/{world['lesson'].id}/micro/").json()
    animal = next(s for s in data["steps"] if s.get("alt") == "An animal cell")
    zones = {z[1]: (z[2], z[3]) for z in games.DIAGRAMS["animal"]["zones"]}
    assert {d["name"]: (d["x"], d["y"]) for d in animal["dots"]} == {n: zones[n] for n in ("nucleus", "cell membrane", "cytoplasm", "mitochondrion", "ribosome")}


def test_other_lessons_have_no_micro_lesson(world):
    c, other = world["client"], world["other"]
    assert c.get(f"/api/lesson/{other.id}/micro/").status_code == 404
    assert c.get(f"/learn/{other.id}/").status_code == 404
    assert c.get(f"/api/lesson/{other.id}/").json()["micro_url"] is None


def test_the_lesson_api_points_at_the_quick_lesson(world):
    lesson = world["lesson"]
    assert world["client"].get(f"/api/lesson/{lesson.id}/").json()["micro_url"] == f"/learn/{lesson.id}/"


def test_the_lesson_page_has_the_quick_lesson_link(world):
    html = world["client"].get("/lessons/").content.decode()
    assert 'id="microLink"' in html and "Quick lesson" in html


def test_page_and_data_need_a_login_and_the_page_is_not_indexed(world):
    lesson = world["lesson"]
    anon = Client()
    assert anon.get(f"/learn/{lesson.id}/")["Location"].startswith("/login/")
    assert anon.get(f"/api/lesson/{lesson.id}/micro/").status_code in (401, 403)
    r = world["client"].get(f"/learn/{lesson.id}/")
    assert r.status_code == 200 and r["X-Robots-Tag"] == "noindex, nofollow"
    assert b'id="card"' in r.content and "csrftoken" in r.cookies


def test_inactive_lessons_are_hidden(world):
    lesson = world["lesson"]
    Lesson.objects.filter(pk=lesson.pk).update(is_active=False)
    assert world["client"].get(f"/api/lesson/{lesson.id}/micro/").status_code == 404


def test_the_check_step_uses_real_questions_and_the_normal_attempt_api(world):
    c, lesson = world["client"], world["lesson"]
    qs = c.get(f"/api/lesson/{lesson.id}/questions/").json()["questions"]
    mcq = [q for q in qs if q["question_type"] == "multiple_choice" and len(q["options"]) > 1]
    assert len(mcq) >= 3
    right = MultipleChoiceOption.objects.get(question_id=mcq[0]["id"], is_correct=True)
    r = c.post("/api/attempts/", {"question_id": mcq[0]["id"], "selected_option_id": right.id, "time_spent_ms": 4000},
               content_type="application/json")
    assert r.status_code == 200 and r.json()["is_correct"] is True


def test_the_page_script_reads_the_question_list_as_the_api_returns_it():
    from pathlib import Path
    from django.conf import settings
    html = (Path(settings.BASE_DIR) / "templates" / "micro_lesson.html").read_text(encoding="utf-8")
    assert "r.data.questions" in html and "/api/attempts/" in html and "/api/lesson/' + LESSON + '/micro/" in html


# ---- the Biology set --------------------------------------------------------------------
def _bank():
    from pathlib import Path
    from django.conf import settings
    from learning.services import question_bank
    return question_bank.parse_directory(Path(settings.BASE_DIR) / "question_bank" / "biology")


def test_every_biology_topic_has_exactly_one_micro_lesson_and_each_title_is_in_the_question_bank():
    topic_of = {}
    for q in _bank().questions:
        topic_of[q.lesson] = q.topic
    biology = [k[1] for k in micro_lessons.MICRO if k[0] == "biology"]
    assert all(t in topic_of for t in biology), [t for t in biology if t not in topic_of]  # exact titles
    per_topic = {}
    for title in biology:
        per_topic[topic_of[title]] = per_topic.get(topic_of[title], 0) + 1
    assert per_topic == {t: 1 for t in set(topic_of.values())} and len(per_topic) == 7


def test_the_photosynthesis_equation_in_the_lesson_balances():
    from learning.generators.templates_science import parse_formula

    lesson = micro_lessons.MICRO[("biology", "4.1 - Photosynthesis")]
    answer = next(s for s in lesson["steps"] if s["type"] == "worked")["answer"]
    left, right = answer.split("(")[0].split("→")

    def atoms(side):
        total = {}
        for term in side.split("+"):
            m = re.match(r"\s*(\d*)\s*([A-Za-z0-9]+)\s*$", term)
            n = int(m.group(1) or 1)
            for el, c in parse_formula(m.group(2)).items():
                total[el] = total.get(el, 0) + n * c
        return total

    assert atoms(left) == atoms(right) == {"C": 6, "H": 12, "O": 18}


def test_the_punnett_square_answer_matches_the_cross_worked_out_by_computer():
    from itertools import product

    lesson = micro_lessons.MICRO[("biology", "6.9 - Genetic Diagrams & Punnet Squares")]
    worked = next(s for s in lesson["steps"] if s["type"] == "worked")
    offspring = ["".join(sorted(a + b)) for a, b in product("Tt", "Tt")]  # capital T sorts first
    assert sorted(offspring) == ["TT", "Tt", "Tt", "tt"]
    assert offspring.count("tt") / 4 == 0.25 and sum("T" in o for o in offspring) == 3
    assert "25%" in worked["answer"] and "3 : 1" in worked["answer"] and "TT, Tt, Tt, tt" in " ".join(l["do"] for l in worked["lines"])


def test_ecology_lesson_uses_the_spec_examples_of_biotic_and_abiotic_factors():
    rows = next(s for s in micro_lessons.MICRO[("biology", "Ecology - Lesson 1")]["steps"] if s["type"] == "compare" and s["head"][0].startswith("Biotic"))["rows"]
    biotic = {r[0] for r in rows if r[0]}
    abiotic = {r[1] for r in rows if r[1]}
    assert {"Availability of food", "New predators arriving", "New pathogens"} <= biotic
    assert {"Light intensity", "Temperature", "Moisture levels"} <= abiotic and not biotic & abiotic


def test_homeostasis_lesson_states_the_three_parts_in_order_and_37_degrees():
    lesson = micro_lessons.MICRO[("biology", "5.1 - Homeostasis")]
    parts = [r[0] for r in next(s for s in lesson["steps"] if s["type"] == "compare")["rows"]]
    assert parts == ["Receptor", "Coordination centre", "Effector"]
    assert "37" in next(s for s in lesson["steps"] if s["type"] == "worked")["answer"]


def test_the_worked_step_screen_reveals_one_line_at_a_time():
    from pathlib import Path
    from django.conf import settings
    html = (Path(settings.BASE_DIR) / "templates" / "micro_lesson.html").read_text(encoding="utf-8")
    assert "worked: worked" in html and "Show the next step" in html and "Show the answer" in html


# ---- Chemistry: titles and facts checked independently of the lesson text --------------
def _chem(key):
    return micro_lessons.MICRO[("chemistry", key)]


def _worked(lesson):
    return [s for s in lesson["steps"] if s["type"] == "worked"]


def test_every_chemistry_topic_has_exactly_one_micro_lesson_and_each_title_is_in_the_question_bank():
    from pathlib import Path
    from django.conf import settings
    from learning.services import question_bank

    bank = question_bank.parse_directory(Path(settings.BASE_DIR) / "question_bank" / "chemistry")
    topic_of = {q.lesson: q.topic for q in bank.questions}
    titles = [k[1] for k in micro_lessons.MICRO if k[0] == "chemistry"]
    assert all(t in topic_of for t in titles), [t for t in titles if t not in topic_of]
    per_topic = {}
    for t in titles:
        per_topic[topic_of[t]] = per_topic.get(topic_of[t], 0) + 1
    assert per_topic == {t: 1 for t in set(topic_of.values())} and len(per_topic) == 7


def _shells(n):
    out = []
    for cap in (2, 8, 8):
        take = min(n, cap)
        if take:
            out.append(take)
        n -= take
    return ",".join(map(str, out))


def test_electronic_structures_follow_the_filling_rules_and_the_group_rule():
    lesson = _chem("1.8 - Electronic Structure")
    assert _worked(lesson)[0]["answer"] == _shells(11) == "2,8,1"
    rows = next(s for s in lesson["steps"] if s["type"] == "compare")["rows"]
    for _name, z, structure, group in rows:
        assert structure == _shells(int(z)), _name
        assert structure.split(",")[-1] == group or (group == "0" and structure in {"2", "2,8", "2,8,8"}), _name


def test_ionic_bonding_example_uses_the_right_shells_and_charges():
    steps = " ".join(l["do"] for l in _worked(_chem("2.2 - Ionic Bonding"))[0]["lines"])
    assert _shells(11).endswith(",1") and _shells(17).endswith(",7")  # Na loses 1, Cl gains 1
    assert "Na+" in steps and "Cl−" in steps
    charge = {"1": "1+", "2": "2+", "6": "2−", "7": "1−"}
    rows = next(s for s in _chem("2.2 - Ionic Bonding")["steps"] if s["type"] == "compare")["rows"]
    assert {r[0]: r[2] for r in rows} == charge


def test_mole_answers_match_the_arithmetic():
    AR = {"C": 12, "O": 16, "Ca": 40}
    mr_co2, mr_caco3 = AR["C"] + 2 * AR["O"], AR["Ca"] + AR["C"] + 3 * AR["O"]
    first, second = _worked(_chem("3.2 - Moles & Mass"))
    assert (mr_co2, 88 / mr_co2) == (44, 2) and first["answer"] == "2 moles"
    assert (mr_caco3, 0.25 * mr_caco3) == (100, 25) and second["answer"] == "25 g"


def test_the_acid_equation_balances():
    from learning.generators.templates_science import parse_formula

    answer = _worked(_chem("4.1 - Acids & Bases"))[0]["answer"]
    left, right = answer.split("→")

    def atoms(side):
        total = {}
        for term in side.split("+"):
            m = re.match(r"\s*(\d*)\s*([A-Za-z0-9]+)\s*$", term)
            for el, c in parse_formula(m.group(2)).items():
                total[el] = total.get(el, 0) + int(m.group(1) or 1) * c
        return total

    assert atoms(left) == atoms(right) == {"Mg": 1, "S": 1, "O": 5, "H": 2}


def test_the_alkane_formulae_follow_cnh2n_plus_2():
    rows = next(s for s in _chem("7.1 - Hydrocarbons")["steps"] if s["type"] == "compare")["rows"]
    for _name, c, formula in rows:
        n = int(c)
        assert formula == f"C{n if n > 1 else ''}H{2 * n + 2}", _name
    assert _worked(_chem("7.1 - Hydrocarbons"))[0]["answer"] == f"C5H{2 * 5 + 2}"


def test_energy_and_rate_lessons_state_the_spec_ideas():
    exo = _chem("5.1 - Exothermic & Endothermic Reactions")
    assert _worked(exo)[0]["answer"] == "Exothermic" and 35 - 20 > 0
    rows = next(s for s in _chem("6.2 - Factors Affecting Rates of Reaction & Collision Theory")["steps"] if s["type"] == "compare")["rows"]
    assert [r[0] for r in rows] == ["Higher temperature", "Higher concentration or pressure", "Larger surface area", "Catalyst"]
    assert "lower activation energy" in rows[3][1]


# ---- diagrams ---------------------------------------------------------------------------
def test_every_diagram_builds_valid_svg_with_one_group_per_stage_and_nothing_executable():
    import xml.etree.ElementTree as ET
    from learning import lesson_diagrams

    assert len(micro_lessons.DIAGRAMS) >= 27
    for key, step in micro_lessons.DIAGRAMS.items():
        svg = lesson_diagrams.compose(step["stages"], step["alt"])
        root = ET.fromstring(svg)  # well-formed XML
        groups = [g for g in root if g.get("class") == "st"]
        assert len(groups) == len(step["stages"]), key
        assert "<script" not in svg and "onload" not in svg and "javascript:" not in svg, key
        assert micro_lessons.MICRO[key]["steps"][1] is step, key  # sits straight after the opening text step


def test_text_in_a_diagram_is_escaped():
    from learning import lesson_diagrams as d
    assert "&lt;b&gt;" in d.text(0, 0, "<b>&") and "&amp;" in d.text(0, 0, "<b>&")


def test_build_micro_turns_diagram_stages_into_svg_and_captions(world):
    from learning.models import Lesson
    lesson = Lesson.objects.get(pk=world["lesson"].pk)
    micro_lessons.MICRO[("biology", lesson.title)]["steps"].insert(1, __import__("learning.lesson_diagrams", fromlist=["x"]).STEPS[("biology", "4.1 - Photosynthesis")])
    try:
        built = micro_lessons.build_micro(lesson)
    finally:
        del micro_lessons.MICRO[("biology", lesson.title)]["steps"][1]
    d = next(s for s in built["steps"] if s["type"] == "diagram")
    assert d["svg"].startswith("<svg") and len(d["says"]) == 5 and "stages" not in d


def test_the_page_script_handles_diagram_steps():
    from pathlib import Path
    from django.conf import settings
    html = (Path(settings.BASE_DIR) / "templates" / "micro_lesson.html").read_text(encoding="utf-8")
    assert "diagram: diagram" in html and "function diagram(s)" in html


# ---- Physics and Maths: answers checked by computer ---------------------------------------
def _pm(subject, title):
    return micro_lessons.MICRO[(subject, title)]


def _answers(subject, title):
    return [s["answer"] for s in _pm(subject, title)["steps"] if s["type"] == "worked"]


def test_every_physics_and_maths_topic_has_exactly_one_micro_lesson_with_the_live_title():
    # titles and topics as they are in the live database (checked against production)
    physics = {"1.1 - Energy Stores & Systems": "Energy", "2.2 - V = IR Equation & I-V Graphs": "Electricity", "3.1 - Particle Model & States of Matter": "Particle Model",
               "4.3 - Alpha, Beta & Gamma Radiation": "Atomic Structure", "5.17 - Newton's 1st & 2nd Laws": "Forces", "6.1 - Longitudinal & Transverse Waves": "Waves", "7.1 - Magnets": "Magnetism & Electromagnetism"}
    maths = {"1.7 - Fractions - Introduction & how to Simplify": "Numbers", "2.10 - Expanding Double Brackets": "Algebra", "3.1 - What is 'y = mx + c'": "Graphs",
             "4.6 - Proportional Division": "Ratio, Proportion & Rates of Changes", "5.14 - Circles - Area & Circumference": "Geometry & Measures",
             "6.3 - SOH CAH TOA - Sin, Cos & Tan": "Pythagoras & Trigonometry", "7.5 - Tree Diagrams": "Probability & Statistics"}
    for subject, expected in (("physics", physics), ("mathematics", maths)):
        assert {k[1] for k in micro_lessons.MICRO if k[0] == subject} == set(expected)
        assert len(set(expected.values())) == 7
    from learning import book_reference
    assert all((s, t) in book_reference.SECTIONS for s, d in (("physics", physics), ("mathematics", maths)) for t in d.values())


def test_physics_worked_answers_are_correct():
    assert _answers("physics", "2.2 - V = IR Equation & I-V Graphs") == [f"{12 / 4:g} A"]
    assert _answers("physics", "5.17 - Newton's 1st & 2nd Laws") == [f"{(5000 - 1400) / 1200:g} m/s²"]
    assert _answers("physics", "6.1 - Longitudinal & Transverse Waves") == [f"{2 * 1.5:g} m/s"]


def test_the_physics_diagrams_use_the_same_numbers_as_the_lessons():
    d = micro_lessons.DIAGRAMS
    car = " ".join(st["say"] for st in d[("physics", "5.17 - Newton's 1st & 2nd Laws")]["stages"])
    assert "3600" in car and "3 m/s²" in car
    circuit = " ".join(st["say"] for st in d[("physics", "2.2 - V = IR Equation & I-V Graphs")]["stages"])
    assert "12 ÷ 4 = 3 A" in circuit


def test_maths_worked_answers_are_correct():
    from fractions import Fraction
    from math import gcd, pi, sin, radians
    assert gcd(18, 24) == 6 and Fraction(18, 24) == Fraction(3, 4) and _answers("mathematics", "1.7 - Fractions - Introduction & how to Simplify") == ["3/4"]
    for num, den, divisor, simple in [(4, 10, 2, "2/5"), (12, 18, 6, "2/3"), (18, 24, 6, "3/4"), (7, 21, 7, "1/3")]:
        assert gcd(num, den) == divisor and f"{num // divisor}/{den // divisor}" == simple
    rows = next(s for s in _pm("mathematics", "1.7 - Fractions - Introduction & how to Simplify")["steps"] if s["type"] == "compare")["rows"]
    assert [(r[0], r[1], r[2]) for r in rows] == [("4/10", "2", "2/5"), ("12/18", "6", "2/3"), ("18/24", "6", "3/4"), ("7/21", "7", "1/3")]
    for x in (-3, 0, 1, 2.5, 10):  # (x + 3)(x + 5) = x² + 8x + 15
        assert (x + 3) * (x + 5) == x * x + 8 * x + 15
    assert _answers("mathematics", "2.10 - Expanding Double Brackets") == ["x² + 8x + 15"]
    assert _answers("mathematics", "3.1 - What is 'y = mx + c'") == ["y = 3x − 2"]
    total, parts = 60, (2, 3)
    one = total / sum(parts)
    assert [p * one for p in parts] == [24, 36] and sum(p * one for p in parts) == total
    assert _answers("mathematics", "4.6 - Proportional Division") == ["Asha £24 and Ben £36"]
    assert (f"{2 * pi * 5:.1f}", f"{pi * 25:.1f}") == ("31.4", "78.5")
    assert _answers("mathematics", "5.14 - Circles - Area & Circumference") == ["C = 31.4 cm and A = 78.5 cm²"]
    assert abs(10 * sin(radians(30)) - 5) < 1e-9 and _answers("mathematics", "6.3 - SOH CAH TOA - Sin, Cos & Tan") == ["5 cm"]


def test_the_tree_diagram_probabilities_add_up():
    from fractions import Fraction as F
    red, blue = F(3, 5), F(2, 5)
    outcomes = {"RR": red * red, "RB": red * blue, "BR": blue * red, "BB": blue * blue}
    assert outcomes["RR"] == F(9, 25) and outcomes["RB"] + outcomes["BR"] == F(12, 25) and sum(outcomes.values()) == 1
    assert _answers("mathematics", "7.5 - Tree Diagrams") == ["P(two red) = 9/25 and P(one of each) = 12/25"]


def test_the_check_step_can_ask_typed_answers():
    from pathlib import Path
    from django.conf import settings
    html = (Path(settings.BASE_DIR) / "templates" / "micro_lesson.html").read_text(encoding="utf-8")
    assert "q.question_type !== 'multiple_choice'" in html and "answer: v" in html and "id=\"ans\"" in html


def test_a_typed_answer_is_graded_through_the_normal_attempt_api(world):
    from learning.models import Question
    q = Question.objects.create(lesson=world["lesson"], question_text="12 V across 4 ohm. Current in amps?", correct_answer="3",
                                question_type="short_answer", explanation="I = V ÷ R.")
    r = world["client"].post("/api/attempts/", {"question_id": q.id, "answer": "3", "time_spent_ms": 900}, content_type="application/json")
    assert r.status_code == 200 and r.json()["is_correct"] is True
    r = world["client"].post("/api/attempts/", {"question_id": q.id, "answer": "7", "time_spent_ms": 900}, content_type="application/json")
    assert r.json()["is_correct"] is False and r.json()["correct_answer"] == "3"
