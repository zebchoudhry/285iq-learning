"""Import the original written (multi-mark) questions. Hidden until reviewed: pass --publish to show them."""
from django.core.management.base import BaseCommand, CommandError

from learning.data.written_biology import Q as BIOLOGY
from learning.data.written_chemistry import Q as CHEMISTRY
from learning.data.written_maths import Q as MATHS
from learning.data.written_physics import Q as PHYSICS
from learning.data.written_calculations import SETS as CALC_SETS
from learning.data.written_practicals import SETS as PRACTICAL_SETS
from learning.models import Lesson, Question

SOURCE = "285IQ original (GCSE, AQA style)"
SETS = {
    "biology": BIOLOGY + PRACTICAL_SETS["biology"],
    "chemistry": CHEMISTRY + PRACTICAL_SETS["chemistry"],
    "mathematics": MATHS,
    "physics": PHYSICS + PRACTICAL_SETS["physics"] + CALC_SETS["physics"],
}


class Command(BaseCommand):
    help = "Import written questions. Safe to re-run. Without --publish they stay hidden from students."

    def add_arguments(self, parser):
        parser.add_argument("--subject", default="all", choices=sorted(SETS) + ["all"])
        parser.add_argument("--publish", action="store_true", help="Show them on /written/ (after teacher review)")
        parser.add_argument("--unpublish", action="store_true", help="Hide them again")

    def handle(self, *args, **opts):
        if opts["publish"] and opts["unpublish"]:
            raise CommandError("Choose --publish or --unpublish, not both.")
        names = sorted(SETS) if opts["subject"] == "all" else [opts["subject"]]
        created = updated = 0
        for subject, number, difficulty, marks, text, points, notes, model in [(n, *row) for n in names for row in SETS[n]]:
            lesson = Lesson.objects.filter(topic__subject__name=subject, title__startswith=f"{number} -").first()
            if not lesson:
                self.stderr.write(f"No {subject} lesson {number}; skipped")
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
