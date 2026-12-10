import random

import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from learning.models import Lesson, MultipleChoiceOption, Question, Subject, Topic
from learning.services import games
from learning.services.confidence import subject_confidence
from learning.services.exam_paper import build_paper
from learning.services.serving import servable, servable_kw

pytestmark = pytest.mark.django_db
User = get_user_model()
STATUSES = ["unverified", "checked", "needs_review", "verified", "rejected"]


@pytest.fixture
def world():
    user = User.objects.create_user(username="kid", password="x-test-pass")
    subject = Subject.objects.create(name="biology", display_name="Biology")
    topic = Topic.objects.create(subject=subject, name="Cells", order=1)
    lesson = Lesson.objects.create(topic=topic, title="Cells", content="x", order=1)
    by_status = {}
    for status in STATUSES:
        q = Question.objects.create(lesson=lesson, question_text=f"{status} question?", correct_answer="Right",
                                    question_type="multiple_choice", explanation="Because.", verification_status=status, marks_available=1)
        for n, (text, ok) in enumerate([("Right", True), ("A", False), ("B", False)]):
            MultipleChoiceOption.objects.create(question=q, option_text=text, is_correct=ok, order=n)
        by_status[status] = q
    return {"user": user, "subject": subject, "lesson": lesson, "q": by_status}


def names(qs):
    return {q.verification_status for q in qs}


def test_gate_off_serves_everything_active(world, settings):
    settings.QUESTION_GATE = "off"
    assert names(servable(Question.objects)) == set(STATUSES)
    assert servable_kw("questions__") == {}


def test_checked_serves_checked_and_verified_only(world, settings):
    settings.QUESTION_GATE = "checked"
    assert names(servable(Question.objects)) == {"checked", "verified"}


def test_verified_serves_only_what_a_person_approved(world, settings):
    settings.QUESTION_GATE = "verified"
    assert names(servable(Question.objects)) == {"verified"}


def test_unknown_gate_value_fails_loudly_instead_of_serving_everything(world, settings):
    settings.QUESTION_GATE = "checkd"
    with pytest.raises(ValueError, match="QUESTION_GATE"):
        servable(Question.objects)


def test_lesson_questions_endpoint_serves_only_trusted_ones(world, settings):
    settings.QUESTION_GATE = "checked"
    c = Client()
    c.force_login(world["user"])
    r = c.get(f"/api/lesson/{world['lesson'].id}/questions/")
    assert r.status_code == 200
    body = r.json()
    items = body if isinstance(body, list) else body.get("questions", [])
    texts = {i.get("question_text") or i.get("question") or i.get("text") for i in items}
    assert texts == {"checked question?", "verified question?"}


def test_timed_paper_leaves_out_untrusted_questions(world, settings):
    settings.QUESTION_GATE = "verified"
    paper = build_paper(world["user"], world["subject"])
    assert paper["question_ids"] == [world["q"]["verified"].id]


def test_a_lesson_with_no_trusted_questions_does_not_count_toward_confidence(world, settings):
    settings.QUESTION_GATE = "off"
    off = subject_confidence(world["user"], world["subject"])
    Question.objects.filter(verification_status__in=["verified", "checked"]).update(verification_status="unverified")
    settings.QUESTION_GATE = "checked"
    on = subject_confidence(world["user"], world["subject"])
    assert sum(off[k] for k in ("secure", "building", "weak", "untried")) == 1
    assert sum(on[k] for k in ("secure", "building", "weak", "untried")) == 0


def test_answer_gates_game_skips_untrusted_questions(world, settings):
    lesson = world["lesson"]
    for i in range(20):
        q = Question.objects.create(lesson=lesson, question_text=f"Trusted {i}?", correct_answer="Right", question_type="multiple_choice",
                                    explanation="x", verification_status="checked")
        for n, (text, ok) in enumerate([("Right", True), ("A", False), ("B", False)]):
            MultipleChoiceOption.objects.create(question=q, option_text=text, is_correct=ok, order=n)
    settings.QUESTION_GATE = "checked"
    session = games.start_session(world["user"], "answer-gates", random.Random(1))
    asked = {r["public"]["question"] for r in session.rounds}
    assert asked and not any(w in q for q in asked for w in ("unverified", "needs_review", "rejected"))
