"""Import the original written (multi-mark) questions. Hidden until reviewed: pass --publish to show them."""
from django.core.management.base import BaseCommand, CommandError

from learning.data.written_biology import Q as BIOLOGY
from learning.models import Lesson, Question

SOURCE = "285IQ original (AQA 8461 style)"
SETS = {"biology": ("biology", BIOLOGY)}


class Command(BaseCommand):
    help = "Import written questions. Safe to re-run. Without --publish they stay hidden from students."

    def add_arguments(self, parser):
        parser.add_argument("--subject", default="biology", choices=sorted(SETS))
        parser.add_argument("--publish", action="store_true", help="Show them on /written/ (after teacher review)")
        parser.add_argument("--unpublish", action="store_true", help="Hide them again")

    def handle(self, *args, **opts):
        if opts["publish"] and opts["unpublish"]:
            raise CommandError("Choose --publish or --unpublish, not both.")
        subject, rows = SETS[opts["subject"]]
        created = updated = 0
        for number, difficulty, marks, text, points, notes, model in rows:
            lesson = Lesson.objects.filter(topic__subject__name=subject, title__startswith=f"{number} -").first()
            if not lesson:
                self.stderr.write(f"No lesson {number}; skipped")
                continue
            scheme = "\n".join(points + notes)
            q, was_created = Question.objects.get_or_create(
                lesson=lesson, question_text=text,
                defaults=dict(correct_answer=model, question_type="extended", marks_available=marks, difficulty_level=difficulty,
                              marking_scheme=scheme, explanation=model, source=SOURCE, is_active=False),
            )
            if was_created:
                created += 1
            elif q.source == SOURCE:  # never touch questions a human has edited into another source
                q.correct_answer, q.marks_available, q.marking_scheme, q.explanation = model, marks, scheme, model
                updated += 1
            if q.source == SOURCE and (opts["publish"] or opts["unpublish"]):
                q.written_live = bool(opts["publish"])
            if q.source == SOURCE:
                q.save()
        live = Question.objects.filter(source=SOURCE, written_live=True).count()
        self.stdout.write(f"created {created}, updated {updated}; {live} live on /written/")
