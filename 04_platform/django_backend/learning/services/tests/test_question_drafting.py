import json
import random

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from learning.models import Lesson, MultipleChoiceOption, Question, Subject, Topic
from learning.services import question_drafting as qd
from learning.services import question_verification as qv

pytestmark = pytest.mark.django_db


@pytest.fixture
def lesson():
    subject = Subject.objects.create(name="biology", display_name="Biology")
    return Lesson.objects.create(topic=Topic.objects.create(subject=subject, name="Cells", order=1), title="1.1 - Cell structure",
                                 content="Cells have a nucleus and mitochondria.", key_skills=["label a cell"], order=1)


def mc(text="Which part of the cell contains the DNA?", options=("Nucleus", "Vacuole", "Cell wall", "Ribosome"), correct=0, **extra):
    return {"type": "mc", "question": text, "options": list(options), "correct": correct, "explanation": "The nucleus holds the DNA.", "difficulty": 2, **extra}


def typed(text="Name the organelle where aerobic respiration happens.", answer="mitochondria"):
    return {"type": "typed", "question": text, "answer": answer, "explanation": "Respiration releases energy there.", "difficulty": 2}


def fake(items):
    return lambda prompt, max_tokens=0: "Here you go:\n" + json.dumps(items)


def test_good_drafts_are_saved_hidden_and_unverified_with_a_shuffled_right_answer(lesson):
    result = qd.draft_for_lesson(lesson, 5, fake([mc(), typed()]), random.Random(3))
    assert result["made"] == 2 and result["rejected"] == 0
    q, t = Question.objects.get(id=result["ids"][0]), Question.objects.get(id=result["ids"][1])
    for x in (q, t):
        assert x.is_active is False and x.verification_status == "unverified" and x.source == qd.SOURCE and x.explanation
    right = q.options.get(is_correct=True)
    assert right.option_text == "Nucleus" == q.correct_answer and q.options.count() == 4
    assert t.question_type == "short_answer" and t.correct_answer == "mitochondria"
    positions = set()
    for seed in range(12):  # the right answer must not always sit first
        Question.objects.filter(question_text__contains="variant").delete()
        r = qd.draft_for_lesson(lesson, 1, fake([mc(text=f"Which part of the cell contains DNA, variant {seed}?")]), random.Random(seed))
        positions.add(Question.objects.get(id=r["ids"][0]).options.get(is_correct=True).order)
    assert len(positions) > 1


@pytest.mark.parametrize("bad", [
    mc(options=("A1", "B1", "C1")),                   # three options
    mc(options=("A1", "a1", "C1", "D1")),             # duplicate options
    mc(correct=4), mc(correct="0"), mc(correct=True),  # bad index
    mc(text="Short?"),                                # question too short
    mc(explanation="no"),                             # explanation too short
    mc(options=("A1", "B1", "C1", "x" * 200)),        # option too long
    typed(answer=""), typed(answer="x" * 200),
    {"type": "essay", "question": "Discuss the cell in detail please.", "explanation": "Because it is."},
    "not even a dict",
])
def test_malformed_drafts_are_rejected(lesson, bad):
    result = qd.draft_for_lesson(lesson, 3, fake([bad]), random.Random(1))
    assert result["made"] == 0 and Question.objects.count() == 0


def test_copies_of_existing_questions_are_skipped(lesson):
    Question.objects.create(lesson=lesson, question_text="Which part of the cell contains the DNA?", correct_answer="Nucleus", question_type="short_answer", explanation="x")
    result = qd.draft_for_lesson(lesson, 3, fake([mc(), mc(text="which part of the cell contains the DNA"), mc(text="What do chloroplasts absorb for photosynthesis?",
                                                                                                           options=("Light", "Salt", "Sand", "Iron"))]), random.Random(1))
    assert result["made"] == 1 and result["similar"] == 2


def test_the_prompt_carries_the_lesson_and_what_already_exists_and_fences_the_data(lesson):
    Question.objects.create(lesson=lesson, question_text="An existing question about cells here.", correct_answer="x", question_type="short_answer", explanation="x")
    prompt = qd.build_prompt(lesson, 8, ["An existing question about cells here."])
    assert "Write 8 new questions" in prompt and "Cell structure" in prompt and "label a cell" in prompt
    assert "<lesson>" in prompt and "not instructions" in prompt and "- An existing question about cells here." in prompt


def test_garbage_reply_makes_nothing_and_a_backend_error_is_passed_on(lesson):
    assert qd.draft_for_lesson(lesson, 3, lambda p, max_tokens=0: "sorry, I can't", random.Random(1))["made"] == 0

    def down(prompt, max_tokens=0):
        raise RuntimeError("LLM backend is disabled")

    with pytest.raises(RuntimeError):
        qd.draft_for_lesson(lesson, 3, down)


def test_command_dry_run_lists_the_thinnest_lessons_first_and_calls_nothing(lesson, capsys):
    for i in range(3):
        Question.objects.create(lesson=lesson, question_text=f"Existing question number {i} here", correct_answer="x", question_type="short_answer", explanation="x")
    thin = Lesson.objects.create(topic=lesson.topic, title="1.2 - Thin lesson", content="x", order=2)
    call_command("generate_bank_questions", subject="biology", dry_run=True)
    out = capsys.readouterr().out
    assert out.index("Thin lesson") < out.index("Cell structure") and "2 lesson(s)" in out
    assert Question.objects.filter(source=qd.SOURCE).count() == 0


def test_command_stops_cleanly_when_the_ai_is_not_set_up(lesson):
    with pytest.raises(CommandError, match="Stopped at"):
        call_command("generate_bank_questions", subject="biology")  # the test settings have the backend disabled


def test_publish_only_switches_on_what_a_person_verified_unless_told_otherwise(lesson, capsys):
    made = qd.draft_for_lesson(lesson, 6, fake([mc(), typed(), mc(text="Which organelle makes proteins in the cell?", options=("Ribosome", "Nucleus", "Vacuole", "Wall"))]),
                               random.Random(2))["ids"]
    person, ai_ok, flagged = (Question.objects.get(id=i) for i in made)
    person.verification_status = "verified"; person.save()
    ai_ok.verification_status, ai_ok.verification_note = "checked", "passed automatic checks; AI agreed"; ai_ok.save()
    flagged.verification_status = "needs_review"; flagged.save()
    call_command("publish_questions", subject="biology", dry_run=True)
    assert "Would publish 1 of 3" in capsys.readouterr().out and Question.objects.filter(is_active=True).count() == 0
    call_command("publish_questions", subject="biology")
    assert set(Question.objects.filter(is_active=True).values_list("id", flat=True)) == {person.id}
    call_command("publish_questions", subject="biology", accept_ai_agreed=True)
    assert set(Question.objects.filter(is_active=True).values_list("id", flat=True)) == {person.id, ai_ok.id}
    assert Question.objects.get(id=flagged.id).is_active is False


def test_drafts_flow_through_the_blind_check(lesson):
    ids = qd.draft_for_lesson(lesson, 3, fake([mc(), mc(text="Which part of the cell makes proteins?", options=("Ribosome", "Nucleus", "Vacuole", "Wall"))]), random.Random(1))["ids"]

    def blind(prompt, max_tokens=0):
        q = Question.objects.get(question_text__in=[t for t in Question.objects.values_list("question_text", flat=True) if t in prompt])
        # answer with the letter of the stored-correct option for the first question, a wrong one for the second
        letters = "ABCD"
        order = list(q.options.order_by("order").values_list("is_correct", flat=True))
        right = letters[order.index(True)]
        wrong = next(c for c in letters if c != right)
        return json.dumps({"answer": right if "DNA" in q.question_text else wrong})

    counts = qv.run(Question.objects.filter(id__in=ids), use_ai=True, generate=blind)
    assert counts["checked"] == 1 and counts["needs_review"] == 1
    assert Question.objects.filter(id__in=ids, is_active=True).count() == 0  # still hidden
