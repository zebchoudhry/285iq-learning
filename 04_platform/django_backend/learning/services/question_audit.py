"""Cheap automatic checks for broken questions. One bad question undermines trust in 'secure'."""
from collections import Counter, defaultdict
from typing import Dict, List

from learning.models import MultipleChoiceOption, Question


def audit(subject=None, limit_per_check: int = 20) -> Dict[str, List[int]]:
    qs = Question.objects.filter(is_active=True)
    if subject is not None:
        qs = qs.filter(lesson__topic__subject=subject)
    found: Dict[str, List[int]] = defaultdict(list)
    options = defaultdict(list)
    for o in MultipleChoiceOption.objects.filter(question__in=qs).values("question_id", "option_text", "is_correct"):
        options[o["question_id"]].append(o)
    seen_text = Counter()
    for q in qs.only("id", "question_text", "correct_answer", "explanation", "question_type", "lesson_id").iterator():
        text = " ".join((q.question_text or "").lower().split())
        seen_text[(q.lesson_id, text)] += 1
        if len(text) < 8:
            found["question text too short"].append(q.id)
        if not (q.explanation or "").strip():
            found["no explanation"].append(q.id)
        if q.question_type == "multiple_choice":
            opts = options.get(q.id, [])
            if sum(1 for o in opts if o["is_correct"]) != 1:
                found["MCQ without exactly one correct option"].append(q.id)
            texts = [" ".join(o["option_text"].lower().split()) for o in opts]
            if len(set(texts)) != len(texts):
                found["MCQ with duplicate options"].append(q.id)
        elif not (q.correct_answer or "").strip():
            found["typed question with no answer"].append(q.id)
    dupes = [k for k, n in seen_text.items() if n > 1]
    if dupes:
        found["same wording twice in one lesson"] = [lesson for lesson, _ in dupes]
    return {k: v[:limit_per_check] for k, v in found.items()}
