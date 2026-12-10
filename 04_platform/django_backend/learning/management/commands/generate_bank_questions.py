"""
Draft new questions lesson by lesson with the language model. Drafts are hidden and unverified.

    python manage.py generate_bank_questions --subject biology --dry-run
    python manage.py generate_bank_questions --subject biology --limit-lessons 3 --per-lesson 10 --check
    python manage.py verify_questions --ai --include-inactive --subject biology --csv review.csv   # if you skipped --check
    python manage.py approve_questions --by "Ms Khan" --csv review.csv
    python manage.py publish_questions --subject biology

One model call per lesson, about 3,500 tokens out. Start with --limit-lessons 3 and read the drafts.
Needs LLM_BACKEND and its key set. Lessons with the fewest questions are done first.
"""
from django.core.management.base import BaseCommand, CommandError

from learning.models import Lesson, Question
from learning.services import question_drafting, question_verification


class Command(BaseCommand):
    help = "Draft hidden, unverified questions for the lessons with the fewest questions."

    def add_arguments(self, parser):
        parser.add_argument("--subject", required=True, choices=["biology", "chemistry", "mathematics", "physics"])
        parser.add_argument("--fill-below", type=int, default=20, help="only lessons with fewer questions than this (active plus drafts)")
        parser.add_argument("--per-lesson", type=int, default=10)
        parser.add_argument("--limit-lessons", type=int, default=5, help="how many lessons to do in this run (cost control)")
        parser.add_argument("--check", action="store_true", help="run the blind AI check on the new drafts straight away")
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **opts):
        per_lesson = max(1, min(15, opts["per_lesson"]))
        lessons = (Lesson.objects.filter(is_active=True, topic__is_active=True, topic__subject__name=opts["subject"])
                   .select_related("topic__subject")
                   .order_by("id"))
        counts = {}
        for lesson in lessons:
            counts[lesson.id] = Question.objects.filter(lesson=lesson).exclude(verification_status="rejected").count()
        todo = sorted([l for l in lessons if counts[l.id] < opts["fill_below"]], key=lambda l: (counts[l.id], l.id))[:opts["limit_lessons"]]
        self.stdout.write(f"{len(todo)} lesson(s) this run, {per_lesson} drafts each = {len(todo)} model call(s).")
        if opts["dry_run"]:
            for l in todo:
                self.stdout.write(f"  {counts[l.id]:3} now  {l.title}")
            return
        total = 0
        for lesson in todo:
            try:
                result = question_drafting.draft_for_lesson(lesson, per_lesson)
            except RuntimeError as exc:
                raise CommandError(f"Stopped at '{lesson.title}': {exc}")
            total += result["made"]
            self.stdout.write(f"  {lesson.title}: {result['made']} drafted, {result['rejected']} malformed, {result['similar']} too similar")
            if opts["check"] and result["ids"]:
                try:
                    question_verification.run(Question.objects.filter(id__in=result["ids"]), use_ai=True)
                except RuntimeError as exc:
                    raise CommandError(str(exc))
        self.stdout.write(f"{total} hidden drafts saved. Next: verify, a person approves, then publish_questions.")
