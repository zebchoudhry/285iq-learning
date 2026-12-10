import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client

from learning.management.commands.approve_questions import decide
from learning.models import Lesson, Question, QuestionReport, Subject, Topic
from learning.services import question_reports as qr

pytestmark = pytest.mark.django_db
User = get_user_model()


@pytest.fixture
def lesson():
    subject = Subject.objects.create(name="biology", display_name="Biology")
    return Lesson.objects.create(topic=Topic.objects.create(subject=subject, name="Cells", order=1), title="Cells", content="x", order=1)


@pytest.fixture
def user():
    return User.objects.create_user(username="kid", password="x-test-pass")


def make_q(lesson, n=1, **extra):
    return Question.objects.create(lesson=lesson, question_text=f"Q{n}?", correct_answer="a", question_type="short_answer", **extra)


def test_report_switches_the_question_off_and_marks_it_for_review(lesson, user):
    q = make_q(lesson, verification_status="verified")
    assert qr.report_question(user, q.id, "wrong_answer") is True
    q.refresh_from_db()
    assert not q.is_active and q.verification_status == "needs_review" and "Reported" in q.verification_note


def test_same_student_reporting_twice_changes_nothing_more(lesson, user):
    q = make_q(lesson)
    qr.report_question(user, q.id, "unclear")
    assert qr.report_question(user, q.id, "wrong_answer") is False
    assert QuestionReport.objects.filter(question=q).count() == 1


def test_bad_reason_unknown_question_and_daily_limit_are_refused(lesson, user):
    q = make_q(lesson)
    for args in ((q.id, "because"), (q.id, None), (999999, "unclear")):
        with pytest.raises(qr.ReportError):
            qr.report_question(user, *args)
    assert Question.objects.get(id=q.id).is_active
    for n in range(qr.MAX_REPORTS_PER_DAY):
        qr.report_question(user, make_q(lesson, n + 10).id, "unclear")
    with pytest.raises(qr.ReportError, match="a lot"):
        qr.report_question(user, q.id, "unclear")


def test_approving_a_reported_question_brings_it_back_and_rejecting_keeps_it_off(lesson, user):
    keep, drop = make_q(lesson, 1), make_q(lesson, 2)
    qr.report_question(user, keep.id, "my_answer_right")
    qr.report_question(user, drop.id, "wrong_answer")
    decide([keep.id], "approve", "teacher")
    decide([drop.id], "reject", "teacher")
    keep.refresh_from_db(); drop.refresh_from_db()
    assert keep.is_active and keep.verification_status == "verified"
    assert not drop.is_active and drop.verification_status == "rejected"
    assert not QuestionReport.objects.filter(resolved=False).exists()


def test_approving_an_unreported_hidden_draft_does_not_switch_it_on(lesson):
    draft = make_q(lesson, is_active=False, verification_status="checked")
    decide([draft.id], "approve", "teacher")
    draft.refresh_from_db()
    assert draft.verification_status == "verified" and not draft.is_active  # publishing stays a separate step


def test_report_endpoint_needs_login_and_validates(lesson, user):
    q = make_q(lesson)
    c = Client()
    assert c.post(f"/api/questions/{q.id}/report/", {"reason": "unclear"}, content_type="application/json").status_code in (401, 403)
    c.force_login(user)
    assert c.post(f"/api/questions/{q.id}/report/", {"reason": "nope"}, content_type="application/json").status_code == 400
    r = c.post(f"/api/questions/{q.id}/report/", {"reason": "unclear"}, content_type="application/json")
    assert r.status_code == 200 and r.json() == {"ok": True}
    assert not Question.objects.get(id=q.id).is_active


def test_every_page_that_asks_questions_carries_the_report_button():
    from pathlib import Path
    from django.template.loader import render_to_string
    assert 'id="rq-open"' in render_to_string("partials/report_question.html")
    for name in ("lessons", "micro_lesson", "practice", "quiz", "today"):
        assert "partials/report_question.html" in (Path("templates") / f"{name}.html").read_text(encoding="utf-8"), name
