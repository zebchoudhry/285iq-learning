"""Weekly progress email for a parent: what moved this week, in plain words. No marks of other students, no tracking."""
from datetime import timedelta

from django.utils import timezone

from learning.models import QuizAttempt, StudentExamDate
from learning.services.confidence import SECURE, lesson_confidence, subject_confidence


def build_digest(student, now=None):
    now = now or timezone.now()
    week_ago = now - timedelta(days=7)
    attempts = QuizAttempt.objects.filter(student=student, attempted_at__gte=week_ago)
    answered = attempts.count()
    days = len({a.date() for a in attempts.values_list("attempted_at", flat=True)})
    correct = attempts.filter(is_correct=True).count()

    lines, secure_now, secure_before = [], 0, 0
    from learning.models import Subject
    for subject in Subject.objects.filter(is_active=True):
        c = subject_confidence(student, subject)
        if c["total"]:
            secure_now += c["secure"]
            lines.append(f"{subject.display_name}: {c['secure']} of {c['total']} lessons secure"
                         + (f"; needs work: {', '.join(w['title'] for w in c['weak_lessons'][:2])}" if c["weak_lessons"] else ""))
    exams = list(StudentExamDate.objects.filter(student=student, exam_date__gte=now.date()).order_by("exam_date")[:3])
    exam_lines = [f"{e.subject.display_name} {e.paper_label}".strip() + f" in {(e.exam_date - now.date()).days} days" for e in exams]

    name = student.first_name or student.username
    body = [f"Here is {name}'s week on 285IQ.", ""]
    if answered:
        body.append(f"They practised on {days} day{'s' if days != 1 else ''} and answered {answered} questions ({round(100 * correct / answered)}% right).")
    else:
        body.append("They did not practise this week.")
    body += ["", "Where they stand:"] + [f"- {l}" for l in lines]
    if exam_lines:
        body += ["", "Coming up:"] + [f"- {l}" for l in exam_lines]
    body += ["", "One thing that helps: ask them to explain their weakest lesson to you in two minutes. Teaching it shows what is still shaky.",
             "", "You get this email because a parent address was added to the account. Reply to stop it."]
    return {"subject": f"{name}'s week on 285IQ: {secure_now} lessons secure", "body": "\n".join(body), "answered": answered}
