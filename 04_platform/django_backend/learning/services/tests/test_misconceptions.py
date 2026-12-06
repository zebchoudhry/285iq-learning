import json

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client

from learning.models import Lesson, Misconception, MultipleChoiceOption, Question, QuizAttempt, Subject, Topic
from learning.services import llm_service
from learning.services.follow_up import similar_question
from learning.services.misconceptions import recurring

pytestmark = pytest.mark.django_db
User = get_user_model()


@pytest.fixture
def world():
    user = User.objects.create_user(username="kid", password="x-test-pass")
    subject = Subject.objects.create(name="physics", display_name="GCSE Physics")
    lesson = Lesson.objects.create(topic=Topic.objects.create(subject=subject, name="Forces", order=1), title="1.1 - Weight", content="x", order=1)
    mis = Misconception.objects.create(subject=subject, label="Thinks mass and weight are the same", correction="Mass is in kg; weight is a force in newtons.")

    def make(text, tagged, difficulty=2):
        q = Question.objects.create(lesson=lesson, question_text=text, correct_answer="Right", question_type="multiple_choice", explanation="x", difficulty_level=difficulty)
        MultipleChoiceOption.objects.create(question=q, option_text="Right", is_correct=True, order=0)
        wrong = MultipleChoiceOption.objects.create(question=q, option_text="Wrong", is_correct=False, order=1, misconception=mis if tagged else None)
        return q, wrong

    return {"user": user, "subject": subject, "lesson": lesson, "mis": mis, "make": make}


def post(c, q, opt):
    return c.post("/api/attempts/", {"question_id": q.id, "selected_option_id": opt.id}, content_type="application/json")


def test_wrong_tagged_option_returns_the_misconception_and_records_it(world):
    q, wrong = world["make"]("Q1?", tagged=True)
    c = Client(); c.force_login(world["user"])
    r = post(c, q, wrong).json()
    assert r["misconception"]["label"] == world["mis"].label and "newtons" in r["misconception"]["correction"] and r["misconception"]["times"] == 1
    assert QuizAttempt.objects.get().misconception_id == world["mis"].id


def test_untagged_wrong_option_and_correct_answers_carry_no_misconception(world):
    q, wrong = world["make"]("Q1?", tagged=False)
    c = Client(); c.force_login(world["user"])
    assert "misconception" not in post(c, q, wrong).json()
    right = q.options.get(is_correct=True)
    assert "misconception" not in post(c, q, right).json() and QuizAttempt.objects.filter(misconception__isnull=False).count() == 0


def test_recurring_needs_two_and_is_private(world):
    q, wrong = world["make"]("Q1?", tagged=True)
    c = Client(); c.force_login(world["user"])
    post(c, q, wrong)
    assert recurring(world["user"]) == []
    r2 = post(c, q, wrong).json()
    assert r2["misconception"]["times"] == 2
    assert recurring(world["user"])[0]["times"] == 2
    other = User.objects.create_user(username="other", password="x-test-pass")
    assert recurring(other) == []
    assert c.get("/api/misconceptions/").json()["misconceptions"][0]["label"] == world["mis"].label


def test_follow_up_prefers_a_question_that_can_expose_the_same_misconception(world):
    first, wrong = world["make"]("Original?", tagged=True)
    plain, _ = world["make"]("Plain nearer difficulty?", tagged=False, difficulty=2)
    tagged, _ = world["make"]("Tagged harder?", tagged=True, difficulty=4)
    assert similar_question(world["user"], first).id == plain.id
    assert similar_question(world["user"], first, world["mis"]).id == tagged.id


def test_tagging_drafts_are_not_saved_until_approved(world, tmp_path, monkeypatch):
    q, wrong = world["make"]("Which is a force?", tagged=False)
    Misconception.objects.all().delete()
    reply = json.dumps([{"option_id": wrong.id, "label": "Mixes up mass and weight", "correction": "Weight is a force."}, {"option_id": 999999, "label": "x", "correction": "y"}])
    monkeypatch.setattr(llm_service, "generate", lambda prompt, **kw: reply)
    out = tmp_path / "drafts.json"
    call_command("tag_misconceptions", subject="physics", out=str(out))
    drafts = json.loads(out.read_text(encoding="utf-8"))
    assert len(drafts) == 1 and drafts[0]["approved"] is False
    call_command("tag_misconceptions", apply=str(out))
    wrong.refresh_from_db()
    assert wrong.misconception is None and not Misconception.objects.exists()
    drafts[0]["approved"] = True
    out.write_text(json.dumps(drafts), encoding="utf-8")
    call_command("tag_misconceptions", apply=str(out))
    wrong.refresh_from_db()
    assert wrong.misconception.label == "Mixes up mass and weight" and wrong.misconception.subject_id == world["subject"].id


def test_map_page_still_renders(world):
    c = Client(); c.force_login(world["user"])
    assert c.get("/map/").status_code == 200
