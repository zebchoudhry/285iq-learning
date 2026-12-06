from django.core.management.base import BaseCommand

from learning.models import Subject
from learning.services.question_audit import audit


class Command(BaseCommand):
    help = "Report broken questions (read-only). Optionally one subject: --subject mathematics"

    def add_arguments(self, parser):
        parser.add_argument("--subject")

    def handle(self, *args, subject=None, **opts):
        subj = Subject.objects.filter(name__iexact=subject).first() if subject else None
        report = audit(subj)
        if not report:
            self.stdout.write("No problems found.")
        for check, ids in report.items():
            self.stdout.write(f"{check}: first ids {ids}")
