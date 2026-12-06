"""
Tag wrong multiple-choice options with the misconception they reveal.

Two steps, so a human checks every tag before a student sees one:
  1. Draft:  tag_misconceptions --subject physics --limit 20 --out drafts.json
     Asks the model for a short misconception label and one-sentence correction for each wrong option.
     Nothing is saved to the database. Every draft has "approved": false.
  2. Apply:  tag_misconceptions --apply drafts.json
     Edit the file, set "approved": true on the ones that are right, then apply. Only approved tags are saved.
"""
import json
import re

from django.core.management.base import BaseCommand, CommandError

from learning.models import Misconception, MultipleChoiceOption, Question
from learning.services import llm_service


def _prompt(question, wrong):
    options = "\n".join(f"{o.id}: {o.option_text}" for o in wrong)
    return (
        "You are a GCSE teacher. A multiple-choice question has wrong options. For each wrong option, name the specific "
        "misconception a student would hold to choose it, as a short label (under 10 words, for example "
        "'Thinks mass and weight are the same'), and give a one-sentence correction. Reuse the same label when two "
        "options show the same misconception. If an option is just a random wrong answer with no clear idea behind it, "
        "leave it out.\n\n"
        f"Question: {question.question_text}\nCorrect answer: {question.correct_answer}\nWrong options:\n{options}\n\n"
        'Reply with JSON only: [{"option_id": 123, "label": "...", "correction": "..."}]'
    )


def _parse(text, valid_ids):
    match = re.search(r"\[.*\]", text, re.S)
    if not match:
        return []
    try:
        items = json.loads(match.group(0))
    except ValueError:
        return []
    out = []
    for it in items if isinstance(items, list) else []:
        try:
            oid = int(it["option_id"])
        except (KeyError, TypeError, ValueError):
            continue
        label, fix = str(it.get("label") or "").strip()[:120], str(it.get("correction") or "").strip()
        if oid in valid_ids and label and fix:
            out.append({"option_id": oid, "label": label, "correction": fix})
    return out


class Command(BaseCommand):
    help = "Draft misconception tags for wrong options (to a file), or apply a reviewed file."

    def add_arguments(self, parser):
        parser.add_argument("--subject")
        parser.add_argument("--limit", type=int, default=20, help="Questions to draft per run")
        parser.add_argument("--out", help="Draft file to write")
        parser.add_argument("--apply", help="Reviewed draft file to load")

    def handle(self, *args, **opts):
        if opts["apply"]:
            return self.apply(opts["apply"])
        if not opts["subject"] or not opts["out"]:
            raise CommandError("Draft with --subject and --out, or load with --apply.")
        qs = (Question.objects.filter(question_type="multiple_choice", is_active=True, lesson__topic__subject__name=opts["subject"])
              .exclude(options__misconception__isnull=False).distinct().order_by("id")[: opts["limit"]])
        drafts = []
        for q in qs:
            wrong = list(q.options.filter(is_correct=False))
            if not wrong:
                continue
            try:
                reply = llm_service.generate(_prompt(q, wrong), max_tokens=900)
            except Exception as exc:
                self.stderr.write(f"Q{q.id}: {exc}")
                continue
            for d in _parse(reply, {o.id for o in wrong}):
                d.update(question_id=q.id, question=q.question_text[:120], option=next(o.option_text for o in wrong if o.id == d["option_id"]), approved=False)
                drafts.append(d)
        with open(opts["out"], "w", encoding="utf-8") as fh:
            json.dump(drafts, fh, indent=2, ensure_ascii=False)
        self.stdout.write(f"{len(drafts)} draft tags written to {opts['out']}. Review, set approved to true, then run --apply.")

    def apply(self, path):
        with open(path, encoding="utf-8") as fh:
            drafts = json.load(fh)
        done = skipped = 0
        for d in drafts:
            if d.get("approved") is not True:
                skipped += 1
                continue
            opt = MultipleChoiceOption.objects.select_related("question__lesson__topic__subject").filter(id=d["option_id"], is_correct=False).first()
            if not opt:
                skipped += 1
                continue
            m, _ = Misconception.objects.get_or_create(subject=opt.question.lesson.topic.subject, label=d["label"][:120],
                                                       defaults={"correction": d["correction"]})
            opt.misconception = m
            opt.save(update_fields=["misconception"])
            done += 1
        self.stdout.write(f"applied {done}, skipped {skipped}")
