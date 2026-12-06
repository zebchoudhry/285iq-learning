from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils import timezone

from dashboard.models import ExamBoard, MockExam
from learning.models import Lesson, MistakeBankItem, MultipleChoiceOption, Question, QuizAttempt, Subject, Topic
from learning.services.confidence import BUILDING, SECURE, UNTRIED, WEAK, lesson_confidence, subject_confidence
from learning.services.daily_session import _fresh_questions
from learning.services.exam_paper import build_paper, paper_shape
from learning.services.exam_readiness import build_subject_exam_readiness

pytestmark = pytest.mark.django_db
User = get_user_model()


@pytest.fixture
def world():
    user = User.objects.create_user(username="kid", password="x-test-pass")
    subject = Subject.objects.create(name="biology", display_name="GCSE Biology")
    ExamBoard.objects.create(code="AQA", name="AQA")
    lessons = []
    for t in range(2):
        topic = Topic.objects.create(subject=subject, name=f"Topic {t}", order=t)
        for n in range(5):
            lesson = Lesson.objects.create(topic=topic, title=f"{t}.{n} lesson", content="x", order=n)
            for i in range(6):
                q = Question.objects.create(
                    lesson=lesson, question_text=f"Q {t}.{n}.{i}?", correct_answer="Right",
                    question_type="multiple_choice", explanation="Because.", difficulty_level=1 + i % 4,
                    marks_available=2,
                )
                for k, text in enumerate(["Right", "A"]):
                    MultipleChoiceOption.objects.create(question=q, option_text=text, is_correct=k == 0, order=k)
            lessons.append(lesson)
    return {"user": user, "subject": subject, "lessons": lessons}


def answer(user, lesson, results, days_ago=0):
    qs = list(lesson.questions.all())
    for i, ok in enumerate(results):
        a = QuizAttempt.objects.create(student=user, question=qs[i % len(qs)], is_correct=ok)
        QuizAttempt.objects.filter(pk=a.pk).update(attempted_at=timezone.now() - timedelta(days=days_ago, minutes=i))


def secure(user, lesson):
    answer(user, lesson, [True] * 3, days_ago=1)
    answer(user, lesson, [True] * 3, days_ago=0)


def test_lesson_status_needs_answers_accuracy_and_two_days(world):
    u, (a, b, c, d) = world["user"], world["lessons"][:4]
    answer(u, a, [True] * 6)                  # one sitting only
    secure(u, b)
    answer(u, c, [False, False, True, False])
    conf = lesson_confidence(u, [a.id, b.id, c.id, d.id])
    assert conf[a.id]["status"] == BUILDING
    assert conf[b.id]["status"] == SECURE
    assert conf[c.id]["status"] == WEAK
    assert conf[d.id]["status"] == UNTRIED


def test_daily_session_serves_weak_lesson_before_secure_one(world):
    u = world["user"]
    weak, strong = world["lessons"][0], world["lessons"][1]
    answer(u, weak, [False, False, False])
    secure(u, strong)
    for lesson in world["lessons"][2:5]:
        secure(u, lesson)
    picked = _fresh_questions(u, weak.topic, set(), 4)
    assert all(q.lesson_id == weak.id for q in picked)


def test_new_student_is_locked_and_reading_does_not_count(world):
    r = build_subject_exam_readiness(world["user"], world["subject"])
    assert r["exam_arena_unlocked"] is False
    assert r["metrics"]["lessons_secure"] == 0
    assert any("secure" in s for s in r["unlock_requirements"])


def test_secure_lessons_unlock_exam_mode_without_needing_a_mock_first(world):
    u = world["user"]
    for lesson in world["lessons"][:7]:      # 7 of 10 = 70%
        secure(u, lesson)
    r = build_subject_exam_readiness(u, world["subject"])
    assert r["exam_arena_unlocked"] is True, r["unlock_requirements"]
    assert r["status"] == "exam_ready"


def test_weak_lesson_is_named_in_requirements(world):
    u = world["user"]
    answer(u, world["lessons"][0], [False] * 4)
    r = build_subject_exam_readiness(u, world["subject"])
    assert any("0.0 lesson" in s for s in r["unlock_requirements"])
    assert subject_confidence(u, world["subject"])["weak"] == 1


def test_paper_spreads_topics_runs_easy_to_hard_and_scales_time(world):
    paper = build_paper(world["user"], world["subject"])
    qs = list(Question.objects.filter(id__in=paper["question_ids"]))
    assert paper["total_marks"] == sum(q.marks_available for q in qs) == 90  # capped at MAX_QUESTIONS (45 x 2 marks)
    assert {q.lesson.topic_id for q in qs} == {l.topic_id for l in world["lessons"]}
    order = {qid: i for i, qid in enumerate(paper["question_ids"])}
    levels = [q.difficulty_level for q in sorted(qs, key=lambda q: order[q.id])]
    assert levels == sorted(levels)
    assert paper["minutes"] == round(105 * 90 / 100)


def test_board_paper_structure_overrides_default(world):
    board = ExamBoard(code="X", name="X", paper_structure={"biology_higher": {"papers": [{"marks": 70, "time_minutes": 75}]}})
    assert paper_shape(world["subject"], board) == {"marks": 70, "minutes": 75}
    assert paper_shape(world["subject"]) == {"marks": 100, "minutes": 105}


def test_generated_paper_locked_then_runs_and_feeds_wrong_answers_back(world):
    u = world["user"]
    c = Client()
    c.force_login(u)
    r = c.post("/api/mock-exams/start/", {"mock_exam_id": f"gen-{world['subject'].id}"}, content_type="application/json")
    assert r.status_code == 403

    for lesson in world["lessons"][:7]:
        secure(u, lesson)
    r = c.post("/api/mock-exams/start/", {"mock_exam_id": f"gen-{world['subject'].id}"}, content_type="application/json")
    assert r.status_code == 200, r.content
    data = r.json()
    assert data["time_allowed_seconds"] == round(105 * 90 / 100) * 60
    assert not MockExam.objects.filter(is_active=True).exists()  # one-off papers stay out of the list

    qid = data["question"]["id"] if "question" in data else data["first_question"]["id"]
    wrong = MultipleChoiceOption.objects.get(question_id=qid, is_correct=False)
    before = QuizAttempt.objects.filter(student=u, question_id=qid).count()
    r = c.post(f"/api/mock-exams/attempt/{data['attempt_id']}/submit/",
               {"question_id": qid, "selected_option_id": wrong.id}, content_type="application/json")
    assert r.status_code == 200
    assert QuizAttempt.objects.filter(student=u, question_id=qid).count() == before + 1
    assert MistakeBankItem.objects.filter(student=u, question_id=qid).exists()
