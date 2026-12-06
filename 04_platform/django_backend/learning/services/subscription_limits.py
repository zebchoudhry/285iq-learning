"""
Free-tier limits for quiz attempts (submit_attempt only).
"""
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response

from ..models import QuizAttempt


def get_today_attempt_count(student):
    """Count QuizAttempt rows for student on the current calendar day (UTC)."""
    today = timezone.now().date()
    return QuizAttempt.objects.filter(
        student=student,
        attempted_at__date=today,
    ).count()


def check_free_tier_limits(student):
    """
    If not Pro and already at 10+ attempts today, return 403 Response.
    Otherwise return None (allow).
    """
    if student.is_pro:
        return None
    if get_today_attempt_count(student) >= 10:
        return Response(
            {
                "detail": "Daily limit reached. Upgrade to Pro for unlimited practice.",
            },
            status=status.HTTP_403_FORBIDDEN,
        )
    return None


def is_baseline_answer(student, data):
    """
    A baseline answer is the student's first ever answer in that question's lesson, sent from the
    baseline check. Those are free: the timetable cannot be built without them, and the first-answer
    rule means they cannot be used for unlimited practice.
    """
    if not data.get("baseline"):
        return False
    try:
        question_id = int(data.get("question_id"))
    except (TypeError, ValueError):
        return False
    from ..models import Question
    lesson_id = Question.objects.filter(id=question_id).values_list("lesson_id", flat=True).first()
    return lesson_id is not None and not QuizAttempt.objects.filter(student=student, question__lesson_id=lesson_id).exists()
