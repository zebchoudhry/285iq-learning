from datetime import date, timedelta

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils import timezone

from learning.models import Lesson, MultipleChoiceOption, Question, QuizAttempt, StudentExamDate, Subject, Topic
from learning.services import revision_timetable as rt

pytestmark = pytest.mark.django_db
User = get_user_model()


@pytest.fixture
def world():
    user = User.objects.create_user(username="kid", password="x-test-pass")
    subject = Subject.objects.create(name="biology", display_name="GCSE Biology")
    topic = Topic.objects.create(subject=subject, name="Cells", order=1)
    lessons = []
    for n in range(4):
        lesson = Lesson.objects.create(topic=topic, title=f"Lesson {n}", content="x", order=n)
        for i in range(10):
            q = Question.objects.create(lesson=lesson, question_text=f"Q{n}.{i}?", correct_answer="Right",
                                        question_type="multiple_choice", explanation="x", difficulty_level=1 + i % 4)
            MultipleChoiceOption.objects.create(question=q, option_text="Right", is_correct=True, order=0)
        lessons.append(lesson)
    return {"user": user, "subject": subject, "lessons": lessons}


def answer(user, lesson, results, days_ago=0):
    qs = list(lesson.questions.all())
    for i, ok in enumerate(results):
        a = QuizAttempt.objects.create(student=user, question=qs[i % len(qs)], is_correct=ok)
        QuizAttempt.objects.filter(pk=a.pk).update(attempted_at=timezone.now() - timedelta(days=days_ago, minutes=i))


def exam_in(world, days, label="Paper 1"):
    StudentExamDate.objects.create(student=world["user"], subject=world["subject"],
                                   exam_date=timezone.localdate() + timedelta(days=days), paper_label=label)


def test_sessions_needed_follows_the_confidence_bar():
    assert rt.sessions_needed({"status": "secure", "accuracy": 1.0}) == 0
    assert rt.sessions_needed({"status": "untried", "accuracy": None}) == 2
    assert rt.sessions_needed({"status": "building", "accuracy": 0.9}) == 1
    assert rt.sessions_needed({"status": "building", "accuracy": 0.7}) == 2
    assert rt.sessions_needed({"status": "weak", "accuracy": 0.2}) == 3


def test_baseline_asks_one_question_per_unanswered_lesson(world):
    u, (a, b, c, d) = world["user"], world["lessons"]
    answer(u, a, [True])
    qs = rt.baseline_questions(u, world["subject"])
    assert sorted(q.lesson_id for q in qs) == sorted([b.id, c.id, d.id])
    assert rt.baseline_status(u, world["subject"])["done"] is False
    for lesson in (b, c, d):
        answer(u, lesson, [False])
    assert rt.baseline_status(u, world["subject"])["done"] is True


def test_no_timetable_before_the_baseline(world):
    exam_in(world, 20)
    t = rt.build_timetable(world["user"])
    assert t["subjects"][0]["baseline_done"] is False
    assert not any(b["kind"] == "drill" for d in t["days"] for b in d["blocks"])


def test_timetable_spaces_drills_puts_weak_first_and_crams_before_the_exam(world):
    u, (weak, ok, good, _) = world["user"], world["lessons"]
    answer(u, weak, [False, False, False])
    answer(u, ok, [True, False, True])
    answer(u, good, [True] * 5)
    answer(u, world["lessons"][3], [True])
    exam_in(world, 12)
    t = rt.build_timetable(u, today=timezone.localdate())
    s = t["subjects"][0]
    assert s["baseline_done"] and s["weak_lessons"][0]["lesson_id"] == weak.id
    assert s["sessions_needed"] == 3 + 2 + 1 + 1

    drills = [(date.fromisoformat(d["date"]), b["lesson_id"]) for d in t["days"] for b in d["blocks"] if b["kind"] == "drill"]
    assert drills[0][1] == weak.id
    weak_days = [d for d, lid in drills if lid == weak.id]
    assert len(weak_days) == 3
    assert all((b - a).days >= rt.SPACING_DAYS for a, b in zip(weak_days, weak_days[1:]))

    exam_day = timezone.localdate() + timedelta(days=12)
    kinds = {date.fromisoformat(d["date"]): [b["kind"] for b in d["blocks"]] for d in t["days"]}
    assert "exam" in kinds[exam_day]
    assert "paper" in kinds[exam_day - timedelta(days=2)]
    assert "cram" in kinds[exam_day - timedelta(days=1)]
    assert t["shortfall"] == 0


def test_cram_days_follow_exam_timetable_order(world):
    u = world["user"]
    for lesson in world["lessons"]:
        answer(u, lesson, [True])
    chem = Subject.objects.create(name="chemistry", display_name="GCSE Chemistry")
    StudentExamDate.objects.create(student=u, subject=chem, exam_date=timezone.localdate() + timedelta(days=5), paper_label="P1")
    exam_in(world, 6)
    t = rt.build_timetable(u)
    day4 = next(d for d in t["days"] if d["date"] == (timezone.localdate() + timedelta(days=4)).isoformat())
    assert [b["subject"] for b in day4["blocks"] if b["kind"] in ("cram", "paper")] == ["GCSE Chemistry", "GCSE Biology"]


def test_too_little_time_is_reported_as_shortfall(world):
    u = world["user"]
    for lesson in world["lessons"]:
        answer(u, lesson, [False])
    exam_in(world, 1)
    assert rt.build_timetable(u)["shortfall"] > 0


def test_endpoints(world):
    c = Client()
    c.force_login(world["user"])
    r = c.get(f"/api/baseline/{world['subject'].id}/")
    assert r.status_code == 200 and r.json()["count"] == 4 and r.json()["items"][0]["source"] == "baseline"
    r = c.get(f"/api/drill/{world['lessons'][0].id}/")
    assert r.status_code == 200 and r.json()["count"] == rt.DRILL_SIZE
    assert c.get("/api/timetable/").status_code == 200
    assert "correct_answer" not in str(c.get(f"/api/drill/{world['lessons'][0].id}/").json()["items"][0]["question"])


def test_baseline_answers_skip_the_free_limit_only_for_a_first_answer_in_a_lesson(world):
    u = world["user"]
    c = Client()
    c.force_login(u)
    for i in range(10):
        QuizAttempt.objects.create(student=u, question=world["lessons"][0].questions.all()[i], is_correct=True)
    fresh = world["lessons"][1].questions.first()
    opt = MultipleChoiceOption.objects.get(question=fresh)
    r = c.post("/api/attempts/", {"question_id": fresh.id, "selected_option_id": opt.id, "baseline": True}, content_type="application/json")
    assert r.status_code in (200, 201), r.content
    again = world["lessons"][1].questions.all()[1]
    r = c.post("/api/attempts/", {"question_id": again.id, "selected_option_id": MultipleChoiceOption.objects.get(question=again).id,
                                  "baseline": True}, content_type="application/json")
    assert r.status_code == 403  # second answer in the same lesson is ordinary practice
