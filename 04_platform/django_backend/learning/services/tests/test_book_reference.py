import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from learning import book_reference, micro_lessons
from learning.models import Lesson, LessonBookNote, Subject, Topic

User = get_user_model()


@pytest.fixture
def world(db):
    chem = Subject.objects.create(name="chemistry", display_name="Chemistry")
    topic = Topic.objects.create(subject=chem, name="Chemical Changes", order=3)
    lesson = Lesson.objects.create(topic=topic, title="4.1 - Acids & Bases", content="x", order=1)
    kid, other = User.objects.create_user(username="kid", password="x-test-pass"), User.objects.create_user(username="other", password="x-test-pass")
    c, c2 = Client(), Client()
    c.force_login(kid)
    c2.force_login(other)
    return {"lesson": lesson, "kid": kid, "client": c, "client2": c2, "url": f"/api/lesson/{lesson.id}/book-note/"}


def test_every_topic_in_the_database_has_a_spec_section():
    # the live topic names (checked against production); a rename there must be mirrored here
    live = {"biology": ["Cell Biology", "Organisation", "Infection & Response", "Bioenergetics", "Homeostasis", "Inheritance & Evolution", "Ecology"],
            "chemistry": ["Atomic Structure", "Bonding", "Quantitative Chemistry", "Chemical Changes", "Energy Changes", "Rates & Equilibrium", "Organic Chemistry"],
            "physics": ["Energy", "Electricity", "Particle Model", "Atomic Structure", "Forces", "Waves", "Magnetism & Electromagnetism"],
            "mathematics": ["Numbers", "Algebra", "Graphs", "Ratio, Proportion & Rates of Changes", "Geometry & Measures", "Pythagoras & Trigonometry", "Probability & Statistics"]}
    for subject, topics in live.items():
        for t in topics:
            assert (subject, t) in book_reference.SECTIONS, (subject, t)


def test_the_aqa_section_numbers_run_in_order_for_each_science():
    for subject, expected in {"biology": 7, "chemistry": 7, "physics": 7}.items():
        codes = [c for (s, _), (c, _t) in book_reference.SECTIONS.items() if s == subject]
        assert codes == [f"4.{n}" for n in range(1, expected + 1)], subject


def test_spec_text_names_the_section(world):
    spec = book_reference.spec_for(world["lesson"])
    assert spec["code"] == "4.4" and spec["spec"] == "8462" and "Chemical changes" in spec["text"] and "section 4.4" in spec["text"]


def test_the_lesson_api_and_the_quick_lesson_carry_the_spec_reference(world):
    data = world["client"].get(f"/api/lesson/{world['lesson'].id}/").json()
    assert data["spec_ref"]["code"] == "4.4"
    assert micro_lessons.build_micro(world["lesson"])["spec_ref"]["code"] == "4.4"  # the quick lesson's last screen shows it


def test_saving_reading_and_clearing_a_book_note(world):
    c, url = world["client"], world["url"]
    assert c.get(url).json() == {"book": "", "pages": "", "my_books": []}
    r = c.put(url, {"book": "  CGP   Chemistry ", "pages": "45-47"}, content_type="application/json")
    assert r.status_code == 200 and r.json()["book"] == "CGP Chemistry" and r.json()["pages"] == "45-47" and r.json()["my_books"] == ["CGP Chemistry"]
    assert LessonBookNote.objects.count() == 1
    c.put(url, {"book": "CGP Chemistry", "pages": "48"}, content_type="application/json")
    assert LessonBookNote.objects.get().pages == "48"  # updates, no duplicate
    assert c.put(url, {"book": "", "pages": ""}, content_type="application/json").json()["book"] == ""
    assert LessonBookNote.objects.count() == 0
    c.put(url, {"book": "X", "pages": "1"}, content_type="application/json")
    assert c.delete(url).status_code == 200 and LessonBookNote.objects.count() == 0


def test_notes_are_private_to_the_student(world):
    world["client"].put(world["url"], {"book": "Mine", "pages": "9"}, content_type="application/json")
    assert world["client2"].get(world["url"]).json() == {"book": "", "pages": "", "my_books": []}


def test_bad_input_is_refused_and_needs_a_login(world):
    c, url = world["client"], world["url"]
    assert c.put(url, {"book": "x" * 81, "pages": ""}, content_type="application/json").status_code == 400
    assert c.put(url, {"book": "ok", "pages": "9" * 41}, content_type="application/json").status_code == 400
    assert c.put(url, {"book": ["a"], "pages": ""}, content_type="application/json").status_code == 400
    assert Client().get(url).status_code in (401, 403)


def test_the_page_writes_the_note_as_text_not_html():
    from pathlib import Path
    from django.conf import settings
    html = (Path(settings.BASE_DIR) / "templates" / "lessons.html").read_text(encoding="utf-8")
    body = html[html.index("async function loadBookBox"):html.index("async function openLesson")]
    assert "innerHTML = ''" in body and ".value = d.book" in body and "o.value = b" in body
    assert "innerHTML +=" not in body and "innerHTML = d" not in body and "innerHTML = `" not in body
