"""
Student reports of a bad question.

A report switches the question off at once (it stops being served everywhere) and marks it
needs_review. A person then approves it (it comes back on) or rejects it (it stays off).
"""
from datetime import timedelta

from django.utils import timezone

from learning.models import Question, QuestionReport

REASONS = {code for code, _ in QuestionReport.REASONS}
MAX_REPORTS_PER_DAY = 20
NOTE = "Reported by a student: {}"


class ReportError(Exception):
    """A report that cannot be taken; the message is safe to show."""


def report_question(student, question_id, reason):
    if reason not in REASONS:
        raise ReportError("Choose what is wrong with the question.")
    question = Question.objects.filter(id=question_id).first()
    if not question:
        raise ReportError("That question doesn't exist.")
    recent = QuestionReport.objects.filter(student=student, created_at__gte=timezone.now() - timedelta(days=1)).count()
    if recent >= MAX_REPORTS_PER_DAY:
        raise ReportError("You have sent a lot of reports today. Thank you, we will look at them.")
    _, created = QuestionReport.objects.get_or_create(student=student, question=question, defaults={"reason": reason})
    if created:
        label = dict(QuestionReport.REASONS)[reason]
        # a person's earlier approval no longer stands once someone says it is wrong
        Question.objects.filter(id=question.id).update(
            is_active=False, verification_status="needs_review", verification_note=NOTE.format(label))
    return created


def settle(ids, approved: bool):
    """Close the open reports on these questions. An approved question comes back on."""
    open_ids = set(QuestionReport.objects.filter(question_id__in=ids, resolved=False).values_list("question_id", flat=True))
    if not open_ids:
        return 0
    if approved:
        Question.objects.filter(id__in=open_ids).update(is_active=True)
    QuestionReport.objects.filter(question_id__in=open_ids, resolved=False).update(resolved=True)
    return len(open_ids)
