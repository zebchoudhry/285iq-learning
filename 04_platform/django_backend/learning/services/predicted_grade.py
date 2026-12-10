"""
Predicted GCSE grade for a subject, with an honest range.

Three kinds of evidence, weighted by how much they look like the real exam:
  timed papers (strongest), marked written answers, everyday practice (weakest: easier, and recall is not application).
The more evidence, the narrower the range. With too little, we say so instead of guessing a number.
Grade boundaries move every year; the table is an approximation (ExamBoard.grade_boundaries overrides it).
"""
from typing import Dict, List, Optional

from dashboard.management.commands.seed_exam_boards import DEFAULT_BOUNDARIES
from dashboard.models import MockExamAttempt
from learning.models import Lesson, MarkedAnswer, StudentExamSettings
from learning.services.confidence import UNTRIED, lesson_confidence
from learning.services.serving import servable_kw

UNSEEN_PRIOR = 0.15      # a lesson never tried is assumed mostly unknown: the exam covers everything
PRACTICE_DISCOUNT = 0.85  # practice questions are easier than exam questions
MIN_LESSONS_TRIED = 5
W_PAPER, W_WRITTEN, W_PRACTICE = 3.0, 2.0, 1.0
FULL_EVIDENCE = 6.0       # weight at which the range stops narrowing
BASE_HALF_WIDTH, EXTRA_HALF_WIDTH = 6.0, 16.0   # percentage points either side of the estimate


def boundaries_for(subject, exam_board=None) -> Dict[str, float]:
    key = f"{subject.name}_higher"
    table = (getattr(exam_board, "grade_boundaries", None) or {}).get(key) or DEFAULT_BOUNDARIES.get(key) \
        or DEFAULT_BOUNDARIES["mathematics_higher"]
    return {g: float(v) for g, v in table.items()}


def grade_for(pct: float, table: Dict[str, float]) -> int:
    for grade, threshold in sorted(table.items(), key=lambda kv: -kv[1]):
        if pct >= threshold:
            return int(grade)
    return 1


def predict_subject_grade(student, subject, exam_board=None) -> Dict:
    table = boundaries_for(subject, exam_board)
    lessons = list(Lesson.objects.filter(topic__subject=subject, is_active=True, topic__is_active=True,
                                         questions__is_active=True, **servable_kw("questions__")).distinct().values("id", "title"))
    conf = lesson_confidence(student, [l["id"] for l in lessons])
    tried = [l for l in lessons if conf[l["id"]]["status"] != UNTRIED]
    result = {"subject_id": subject.id, "subject": subject.display_name, "enough_data": False}
    if len(tried) < MIN_LESSONS_TRIED:
        result["message"] = f"Answer questions in at least {MIN_LESSONS_TRIED} lessons (the baseline check does this) to get a prediction."
        result["lessons_tried"], result["lessons_total"] = len(tried), len(lessons)
        return result

    parts: List[tuple] = []   # (percent, weight, description)
    avg = sum((conf[l["id"]]["accuracy"] or 0.0) if conf[l["id"]]["status"] != UNTRIED else UNSEEN_PRIOR for l in lessons) / len(lessons)
    answers = sum(conf[l["id"]]["attempts"] for l in lessons)
    parts.append((100 * avg * PRACTICE_DISCOUNT, W_PRACTICE * min(1.0, answers / 60), f"{answers} practice answers across {len(tried)} of {len(lessons)} lessons"))

    papers = list(MockExamAttempt.objects.filter(student=student, mock_exam__subject=subject, status="completed",
                                                 exam_conditions=True, percentage_score__isnull=False)
                  .order_by("-completed_at")[:3])
    if papers:
        parts.append((sum(p.percentage_score for p in papers) / len(papers), W_PAPER * min(1.0, len(papers) / 2),
                      f"{len(papers)} timed paper(s)"))

    marked = list(MarkedAnswer.objects.filter(student=student, question__lesson__topic__subject=subject)[:30])
    avail = sum(m.marks_available for m in marked)
    if avail:
        parts.append((100.0 * sum(m.marks_awarded for m in marked) / avail, W_WRITTEN * min(1.0, avail / 20),
                      f"{len(marked)} marked written answer(s)"))

    weight = sum(w for _, w, _ in parts)
    if weight <= 0:
        result["message"] = "Not enough answers yet."
        return result
    pct = sum(p * w for p, w, _ in parts) / weight
    half = BASE_HALF_WIDTH + EXTRA_HALF_WIDTH * max(0.0, 1 - weight / FULL_EVIDENCE)
    grade, low, high = grade_for(pct, table), grade_for(pct - half, table), grade_for(pct + half, table)

    higher = sorted(int(g) for g, t in table.items() if int(g) > grade)
    needed = round(table[str(higher[0])] - pct, 1) if higher else 0.0
    weakest = sorted(lessons, key=lambda l: (conf[l["id"]]["accuracy"] if conf[l["id"]]["accuracy"] is not None else UNSEEN_PRIOR))[:3]
    target = StudentExamSettings.objects.filter(student=student, subject=subject).values_list("target_grade", flat=True).first()
    result.update({
        "enough_data": True, "grade": grade, "grade_low": low, "grade_high": high,
        "estimated_percent": round(pct), "half_width": round(half),
        "confidence": "low" if weight < 2 else "medium" if weight < 4 else "high",
        "basis": [d for _, _, d in parts],
        "to_next_grade": {"grade": higher[0], "percent_points": needed} if higher else None,
        "focus": [{"lesson_id": l["id"], "title": l["title"]} for l in weakest],
        "target_grade": target,
        "note": "An estimate from your practice, not a promise. Grade boundaries change every year.",
    })
    return result
