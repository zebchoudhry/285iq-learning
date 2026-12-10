"""
Builds a timed paper shaped like a real GCSE paper from the question bank.

The bank holds original exam-style questions (never copied exam-board questions). A paper is
filled to the board's mark total, spread across every topic in the subject, ordered easy to
hard like a real paper, and timed in proportion to the marks it actually holds.
"""
import random
from typing import Dict, List

from django.utils import timezone

from learning.models import Question, QuizAttempt
from learning.services.serving import servable

# AQA defaults per paper. ExamBoard.paper_structure["<subject>_higher" or "<subject>"]["papers"][0]
# ({"marks": n, "time_minutes": n}) overrides them.
DEFAULT_SHAPE = {"mathematics": {"marks": 80, "minutes": 90}}
SCIENCE_SHAPE = {"marks": 100, "minutes": 105}
# Safety ceiling only. The mark total is what stops a paper, and the bank mostly holds 1-mark questions,
# so a cap of 45 cut papers to 45-77 marks against a real 80 or 100.
MAX_QUESTIONS = 100


def paper_shape(subject, exam_board=None) -> Dict[str, int]:
    name = subject.name.lower()
    shape = DEFAULT_SHAPE.get(name, SCIENCE_SHAPE)
    structure = getattr(exam_board, "paper_structure", None) or {}
    entry = structure.get(f"{name}_higher") or structure.get(name) or {}
    papers = entry.get("papers") if isinstance(entry, dict) else None
    first = papers[0] if papers and isinstance(papers[0], dict) else {}
    if first.get("marks") and first.get("time_minutes"):
        shape = {"marks": int(first["marks"]), "minutes": int(first["time_minutes"])}
    return shape


def build_paper(student, subject, exam_board=None) -> Dict:
    """Return {"question_ids", "total_marks", "minutes"}; question_ids empty if the bank is too thin."""
    shape = paper_shape(subject, exam_board)
    rows = list(
        servable(Question.objects).filter(
            lesson__topic__subject=subject, lesson__topic__is_active=True,
            lesson__is_active=True, is_active=True,
        ).values_list("id", "lesson__topic_id", "marks_available", "difficulty_level")
    )
    seen = set(QuizAttempt.objects.filter(student=student, question_id__in=[r[0] for r in rows])
               .values_list("question_id", flat=True))
    rng = random.Random(f"{student.pk}-{subject.pk}-{timezone.now().isoformat()}")
    by_topic: Dict[int, List] = {}
    for row in rows:
        by_topic.setdefault(row[1], []).append(row)
    for pool in by_topic.values():
        rng.shuffle(pool)
        pool.sort(key=lambda r: r[0] in seen)  # unseen first, so the paper tests rather than recalls

    # round-robin across topics so every topic is examined
    picked, marks = [], 0
    pools = list(by_topic.values())
    rng.shuffle(pools)
    while marks < shape["marks"] and len(picked) < MAX_QUESTIONS and any(pools):
        for pool in pools:
            if pool and marks < shape["marks"] and len(picked) < MAX_QUESTIONS:
                row = pool.pop(0)
                picked.append(row)
                marks += max(1, row[2] or 1)
    picked.sort(key=lambda r: r[3])  # easy to hard, like a real paper
    minutes = max(5, round(shape["minutes"] * marks / shape["marks"])) if marks else 0
    return {"question_ids": [r[0] for r in picked], "total_marks": marks, "minutes": minutes}
