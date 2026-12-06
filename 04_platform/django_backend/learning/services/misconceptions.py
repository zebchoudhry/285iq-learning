"""Wrong ideas a student keeps showing, found from the wrong options they choose."""
from datetime import timedelta
from typing import Dict, List

from django.db.models import Count, Max
from django.utils import timezone

from learning.models import QuizAttempt

WINDOW_DAYS = 30
RECURRING_AT = 2   # chosen this many times in the window = a pattern, not a slip


def seen_count(student, misconception) -> int:
    since = timezone.now() - timedelta(days=WINDOW_DAYS)
    return QuizAttempt.objects.filter(student=student, misconception=misconception, attempted_at__gte=since).count()


def recurring(student, limit: int = 6) -> List[Dict]:
    """Misconceptions chosen at least twice in the last 30 days, most often first."""
    since = timezone.now() - timedelta(days=WINDOW_DAYS)
    rows = (
        QuizAttempt.objects.filter(student=student, misconception__isnull=False, attempted_at__gte=since)
        .values("misconception_id", "misconception__label", "misconception__correction", "misconception__subject__display_name")
        .annotate(times=Count("id"), last=Max("attempted_at"))
        .filter(times__gte=RECURRING_AT)
        .order_by("-times", "-last")[:limit]
    )
    return [{"id": r["misconception_id"], "label": r["misconception__label"], "correction": r["misconception__correction"],
             "subject": r["misconception__subject__display_name"], "times": r["times"]} for r in rows]
