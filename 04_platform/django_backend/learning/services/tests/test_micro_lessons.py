import re

import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from learning import micro_lessons
from learning.models import Lesson, MultipleChoiceOption, Question, Subject, Topic
from learning.services import games

User = get_user_model()
STEP_TYPES = {"text", "explore", "compare", "check"}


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
