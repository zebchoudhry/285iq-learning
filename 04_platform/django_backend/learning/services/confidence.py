"""
One confidence bar for the whole app, tracked per lesson.

A lesson is SECURE only when the student has answered it enough, recently well enough, and on
more than one day, so one lucky sitting never counts. Everything that asks "do they know this?"
(daily session, topic mastery, exam readiness) uses these numbers and this bar.
"""
from typing import Dict, Iterable, Optional

from learning.models import Lesson, QuizAttempt

CONFIDENT_BAR = 0.85   # accuracy over the recent window needed to be secure
WINDOW = 8             # most recent answers in a lesson that count
MIN_ANSWERS = 5        # answers needed before a lesson can be secure
MIN_DAYS = 2           # distinct days with a correct answer needed to be secure
WEAK_BELOW = 0.60      # judged (3+ answers) and under this is weak

SECURE, BUILDING, WEAK, UNTRIED = "secure", "building", "weak", "untried"


def _status(attempts: int, accuracy: Optional[float], days: int) -> str:
    if attempts == 0:
        return UNTRIED
    if attempts >= MIN_ANSWERS and accuracy is not None and accuracy >= CONFIDENT_BAR and days >= MIN_DAYS:
        return SECURE
    if attempts >= 3 and accuracy is not None and accuracy < WEAK_BELOW:
        return WEAK
    return BUILDING


def lesson_confidence(student, lesson_ids: Optional[Iterable[int]] = None) -> Dict[int, Dict]:
    """lesson_id -> {status, accuracy (recent window, 0..1 or None), attempts, days}."""
    ids = list(lesson_ids) if lesson_ids is not None else list(
        Lesson.objects.filter(is_active=True).values_list("id", flat=True)
    )
    rows = (
        QuizAttempt.objects.filter(student=student, question__lesson_id__in=ids)
        .order_by("-attempted_at")
        .values_list("question__lesson_id", "is_correct", "attempted_at")
    )
    recent: Dict[int, list] = {}
    total: Dict[int, int] = {}
    days: Dict[int, set] = {}
    for lesson_id, ok, when in rows.iterator():
        total[lesson_id] = total.get(lesson_id, 0) + 1
        bucket = recent.setdefault(lesson_id, [])
        if len(bucket) < WINDOW:
            bucket.append(bool(ok))
        if ok:
            days.setdefault(lesson_id, set()).add(when.date())

    out: Dict[int, Dict] = {}
    for lesson_id in ids:
        bucket = recent.get(lesson_id, [])
        attempts = total.get(lesson_id, 0)
        accuracy = sum(bucket) / len(bucket) if bucket else None
        n_days = len(days.get(lesson_id, ()))
        out[lesson_id] = {
            "status": _status(attempts, accuracy, n_days),
            "accuracy": accuracy,
            "attempts": attempts,
            "days": n_days,
        }
    return out


def subject_confidence(student, subject) -> Dict:
    """Secure share and weak lessons for a subject, counting only lessons that have questions."""
    lessons = list(
        Lesson.objects.filter(topic__subject=subject, is_active=True, topic__is_active=True, questions__is_active=True)
        .distinct()
        .values("id", "title", "topic__name")
    )
    conf = lesson_confidence(student, [row["id"] for row in lessons])
    counts = {SECURE: 0, BUILDING: 0, WEAK: 0, UNTRIED: 0}
    weak = []
    for row in lessons:
        status = conf[row["id"]]["status"]
        counts[status] += 1
        if status == WEAK:
            weak.append({"lesson_id": row["id"], "title": row["title"], "topic": row["topic__name"]})
    total = len(lessons)
    return {
        "total": total,
        "secure": counts[SECURE],
        "building": counts[BUILDING],
        "weak": counts[WEAK],
        "untried": counts[UNTRIED],
        "secure_share": counts[SECURE] / total if total else 0.0,
        "weak_lessons": weak[:5],
    }
