"""
A person's decision on questions. Only this command and the admin actions set "verified" or "rejected".

    python manage.py approve_questions --by "Ms Khan" --ids 12,15,40
    python manage.py approve_questions --by "Ms Khan" --csv review.csv     # fill the decision column: approve or reject
Rejected questions are also switched off.
"""
import csv

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from learning.models import Question


def decide(ids, decision, by):
    """Apply a decision to the given question ids; returns how many changed."""
    from learning.services.question_reports import settle
    qs = Question.objects.filter(id__in=ids)
    settle(ids, approved=decision == "approve")  # a reported question comes back on only if approved
    if decision == "approve":
        return qs.update(verification_status="verified", verified_by=by[:60], verified_at=timezone.now(), verification_note="")
    return qs.update(verification_status="rejected", verified_by=by[:60], verified_at=timezone.now(), is_active=False)


class Command(BaseCommand):
    help = "Mark questions verified or rejected, by a named person."

    def add_arguments(self, parser):
        parser.add_argument("--by", required=True, help="who checked them")
        parser.add_argument("--ids", help="comma separated question ids to approve")
        parser.add_argument("--csv", help="a file from verify_questions with the decision column filled in")

    def handle(self, *args, **opts):
        if bool(opts["ids"]) == bool(opts["csv"]):
            raise CommandError("Give either --ids or --csv.")
        if opts["ids"]:
            ids = [int(x) for x in opts["ids"].split(",") if x.strip()]
            self.stdout.write(f"Approved {decide(ids, 'approve', opts['by'])}")
            return
        approve, reject = [], []
        with open(opts["csv"], newline="", encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                d = (row.get("decision (approve/reject)") or "").strip().lower()
                if d == "approve":
                    approve.append(int(row["id"]))
                elif d == "reject":
                    reject.append(int(row["id"]))
                elif d:
                    raise CommandError(f"Unknown decision {d!r} for question {row['id']}. Use approve or reject.")
        self.stdout.write(f"Approved {decide(approve, 'approve', opts['by'])}, rejected {decide(reject, 'reject', opts['by'])}")
