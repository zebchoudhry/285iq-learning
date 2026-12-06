"""After a wrong answer, a similar question from the same lesson while the explanation is still fresh."""
from typing import Optional

from learning.models import Question, QuizAttempt


def similar_question(student, question) -> Optional[Question]:
    """Same lesson, nearest difficulty, preferring ones the student has not seen; never the same wording."""
    pool = list(
        Question.objects.filter(lesson_id=question.lesson_id, is_active=True, is_shared=True)
        .exclude(id=question.id)
        .exclude(question_text=question.question_text)
        .select_related("lesson__topic__subject")
    )
    if not pool:
        return None
    seen = set(QuizAttempt.objects.filter(student=student, question__in=pool).values_list("question_id", flat=True))
    target = question.difficulty_level or 2
    pool.sort(key=lambda q: (q.id in seen, abs((q.difficulty_level or 2) - target), q.id))
    return pool[0]
