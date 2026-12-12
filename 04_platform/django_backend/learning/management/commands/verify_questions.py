"""
Check the stored questions and answers. Never marks anything "verified": only a person does that.

    python manage.py verify_questions --subject biology                 # automatic checks only, free
    python manage.py verify_questions --ai --subject biology --limit 200 --csv review.csv
    python manage.py verify_questions --report                          # counts only, changes nothing

--ai asks the language model to answer each question blind and flags disagreements. It costs money:
use --limit first. Questions flagged "needs_review" go to --csv for a teacher, then approve_questions.
"""
import csv
from collections import Counter

from django.core.management.base import BaseCommand, CommandError

from learning.models import MultipleChoiceOption, Question
from learning.services import question_verification as qv


class Command(BaseCommand):
    help = "Check questions and answers; flag the ones a person should review."

    def add_arguments(self, parser):
        parser.add_argument("--subject", help="e.g. biology")
        parser.add_argument("--include-inactive", action="store_true")
        parser.add_argument("--ai", action="store_true", help="add an AI second opinion (costs money)")
        parser.add_argument("--recheck", action="store_true", help="re-run questions already checked")
        parser.add_argument("--limit", type=int, default=0, help="at most this many questions")
        parser.add_argument("--new-only", action="store_true", help="skip questions the AI has already agreed with, so a repeated --limit run moves on")
        parser.add_argument("--csv", help="write the needs_review questions to this file")
        parser.add_argument("--report", action="store_true", help="only print counts")

    def handle(self, *args, **opts):
        qs = Question.objects.all()
        if not opts["include_inactive"]:
            qs = qs.filter(is_active=True)
        if opts["subject"]:
            qs = qs.filter(lesson__topic__subject__name__iexact=opts["subject"])
        if not opts["report"]:
            run_qs = qs.order_by("id")
            if opts["new_only"]:
                run_qs = run_qs.exclude(verification_note__contains="AI agreed")
            if opts["limit"]:
                run_qs = Question.objects.filter(id__in=list(run_qs.exclude(verification_status__in=qv.PROTECTED).values_list("id", flat=True)[:opts["limit"]]))
            try:
                counts = qv.run(run_qs, use_ai=opts["ai"], recheck=opts["recheck"])
            except RuntimeError as exc:
                raise CommandError(str(exc))
            self.stdout.write("This run: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
        table = Counter(qs.values_list("lesson__topic__subject__name", "verification_status"))
        statuses = [s for s, _ in Question.VERIFICATION_CHOICES]
        self.stdout.write("\n{:14}".format("subject") + "".join(f"{s:>14}" for s in statuses))
        for subject in sorted({k[0] for k in table}):
            self.stdout.write("{:14}".format(subject) + "".join(f"{table.get((subject, s), 0):>14}" for s in statuses))
        if opts["csv"]:
            self.write_csv(qs.filter(verification_status="needs_review"), opts["csv"])

    def write_csv(self, qs, path):
        rows = list(qs.select_related("lesson__topic__subject").order_by("lesson__topic__subject__name", "lesson_id", "id"))
        opts = {}
        for o in MultipleChoiceOption.objects.filter(question__in=rows).order_by("order").values("question_id", "option_text", "is_correct"):
            opts.setdefault(o["question_id"], []).append(("*" if o["is_correct"] else "") + o["option_text"])
        with open(path, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["id", "subject", "lesson", "question", "options (* = stored correct)", "stored answer", "explanation", "why flagged", "decision (approve/reject)"])
            for q in rows:
                w.writerow([q.id, q.lesson.topic.subject.name, q.lesson.title, q.question_text, " | ".join(opts.get(q.id, [])),
                            q.correct_answer, q.explanation, q.verification_note, ""])
        self.stdout.write(f"Wrote {len(rows)} questions to {path}")
