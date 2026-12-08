"""
Switch hidden AI drafts on once they have been checked. By default only questions a person verified go live.

    python manage.py publish_questions --subject biology --dry-run
    python manage.py publish_questions --subject biology
    python manage.py publish_questions --subject biology --accept-ai-agreed   # also those that passed the blind AI check
"""
from django.core.management.base import BaseCommand
from django.db.models import Q

from learning.models import Question
from learning.services.question_drafting import SOURCE


class Command(BaseCommand):
    help = "Make checked AI drafts visible to students."

    def add_arguments(self, parser):
        parser.add_argument("--subject", required=True, choices=["biology", "chemistry", "mathematics", "physics"])
        parser.add_argument("--accept-ai-agreed", action="store_true", help="also publish drafts that passed the automatic and blind AI checks without a person")
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **opts):
        ok = Q(verification_status="verified")
        if opts["accept_ai_agreed"]:
            ok |= Q(verification_status="checked", verification_note__contains="AI agreed")
        qs = Question.objects.filter(source=SOURCE, is_active=False, lesson__topic__subject__name=opts["subject"]).filter(ok)
        hidden = Question.objects.filter(source=SOURCE, is_active=False, lesson__topic__subject__name=opts["subject"]).count()
        n = qs.count()
        if not opts["dry_run"]:
            qs.update(is_active=True)
        self.stdout.write(f"{'Would publish' if opts['dry_run'] else 'Published'} {n} of {hidden} hidden drafts for {opts['subject']}.")
