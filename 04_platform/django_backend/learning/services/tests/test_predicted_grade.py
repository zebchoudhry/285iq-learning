from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils import timezone

from dashboard.models import ExamBoard, MockExam, MockExamAttempt
from learning.models import Lesson, MarkedAnswer, MultipleChoiceOption, Question, QuizAttempt, Subject, Topic
from learning.services import predicted_grade as pg

pytestmark = pytest.mark.django_db
User = get_user_model()


@pytest.fixture
def world():
    user = User.objects.create_user(username="kid", password="x-test-pass")
    subject = Subject.objects.create(name="biology", display_name="GCSE Biology")
    topic = Topic.objects.create(subject=subject, name="Cells", order=1)
    lessons = []
    for n in range(8):
        lesson = Lesson.objects.create(topic=topic, title=f"Lesson {n}", content="x", order=n)
        for i in range(10):
            q = Question.objects.create(lesson=lesson, question_text=f"Q{n}.{i}?", correct_answer="R", question_type="multiple_choice", explanation="x")
            MultipleChoiceOption.objects.create(question=q, option_text="R", is_correct=True, order=0)
        lessons.append(lesson)
    return {"user": user, "subject": subject, "lessons": lessons}


def answer(user, lessons, ok_share, n=8):
    for lesson in lessons:
        for i, q in enumerate(list(lesson.questions.all())[:n]):
            QuizAttempt.objects.create(student=user, question=q, is_correct=i < round(n * ok_share))


def test_too_little_data_gives_no_number(world):
    answer(world["user"], world["lessons"][:2], 1.0)
    r = pg.predict_subject_grade(world["user"], world["subject"])
    assert r["enough_data"] is False and "grade" not in r


def test_untried_lessons_pull_the_estimate_down(world):
    answer(world["user"], world["lessons"][:5], 1.0)
    part = pg.predict_subject_grade(world["user"], world["subject"])
    answer(world["user"], world["lessons"][5:], 1.0)
    full = pg.predict_subject_grade(world["user"], world["subject"])
    assert full["estimated_percent"] > part["estimated_percent"] and full["grade"] >= part["grade"]


def test_range_narrows_with_more_evidence_and_brackets_the_grade(world):
    answer(world["user"], world["lessons"], 0.75)
    base = pg.predict_subject_grade(world["user"], world["subject"])
    assert base["grade_low"] <= base["grade"] <= base["grade_high"] and base["confidence"] in ("low", "medium")
    exam = MockExam.objects.create(subject=world["subject"], exam_board=ExamBoard.objects.create(code="AQA", name="AQA"), title="P1")
    now = timezone.now()
    for _ in range(2):
        MockExamAttempt.objects.create(student=world["user"], mock_exam=exam, started_at=now, completed_at=now, status="completed",
                                       total_marks_available=100, marks_achieved=60, percentage_score=60.0, exam_conditions=True)
    more = pg.predict_subject_grade(world["user"], world["subject"])
    assert more["half_width"] < base["half_width"] and "timed paper" in " ".join(more["basis"])


def test_a_paper_outweighs_easy_practice(world):
    answer(world["user"], world["lessons"], 1.0)
    practice = pg.predict_subject_grade(world["user"], world["subject"])["estimated_percent"]
    exam = MockExam.objects.create(subject=world["subject"], exam_board=ExamBoard.objects.create(code="AQA", name="AQA"), title="P1")
    now = timezone.now()
    MockExamAttempt.objects.create(student=world["user"], mock_exam=exam, started_at=now, completed_at=now, status="completed",
                                   total_marks_available=100, marks_achieved=30, percentage_score=30.0, exam_conditions=True)
    assert pg.predict_subject_grade(world["user"], world["subject"])["estimated_percent"] < practice


def test_written_answers_count_and_boundaries_map_to_grades(world):
    answer(world["user"], world["lessons"], 0.5)
    q = world["lessons"][0].questions.first()
    MarkedAnswer.objects.create(student=world["user"], question=q, answer_text="x", marks_awarded=4, marks_available=4)
    assert "written" in " ".join(pg.predict_subject_grade(world["user"], world["subject"])["basis"])
    table = pg.boundaries_for(world["subject"])
    assert pg.grade_for(90, table) == 9 and pg.grade_for(36, table) == 4 and pg.grade_for(1, table) == 1


def test_endpoint_and_readiness_use_the_estimate(world):
    answer(world["user"], world["lessons"], 0.8)
    c = Client(); c.force_login(world["user"])
    body = c.get("/api/predicted-grades/").json()["subjects"][0]
    assert body["enough_data"] and "not a promise" in body["note"]
    from learning.services.exam_readiness import build_subject_exam_readiness
    r = build_subject_exam_readiness(world["user"], world["subject"])
    assert r["predicted_grade"] == body["grade"]
    assert c.get("/revision-planner/").status_code in (200, 302, 404)
