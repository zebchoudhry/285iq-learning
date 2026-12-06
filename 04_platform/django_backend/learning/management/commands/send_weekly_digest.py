from django.core.mail import send_mail
from django.core.management.base import BaseCommand

from learning.services.weekly_digest import build_digest
from users.models import Student


class Command(BaseCommand):
    help = "Weekly parent progress email. Prints by default; pass --send to email students with a parent_email."

    def add_arguments(self, parser):
        parser.add_argument("--send", action="store_true")

    def handle(self, *args, send=False, **opts):
        sent = 0
        for student in Student.objects.exclude(parent_email__isnull=True).exclude(parent_email="").iterator():
            d = build_digest(student)
            if not d["answered"]:
                continue  # nothing to report; do not nag
            if send:
                send_mail(d["subject"], d["body"], None, [student.parent_email], fail_silently=False)
                sent += 1
            else:
                self.stdout.write(f"--- to {student.parent_email}\n{d['subject']}\n{d['body']}\n")
        self.stdout.write(f"{'sent' if send else 'would send'}: {sent if send else 'see above'}")
