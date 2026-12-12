import csv
import json
from fractions import Fraction
from types import SimpleNamespace

import pytest
from django.contrib.admin.sites import AdminSite
from django.core.management import call_command
from django.core.management.base import CommandError

from learning.admin import QuestionAdmin
from learning.models import Lesson, MultipleChoiceOption, Question, Subject, Topic
from learning.services import question_verification as qv

pytestmark = pytest.mark.django_db


@pytest.fixture
def lesson():
    subject = Subject.objects.create(name="biology", display_name="Biology")
    return Lesson.objects.create(topic=Topic.objects.create(subject=subject, name="Cells", order=1), title="Cells", content="x", order=1)


def mcq(lesson, text="What is the powerhouse of the cell?", options=(("Mitochondria", True), ("Nucleus", False), ("Ribosome", False)),
        answer=None, explanation="Respiration happens there.", **extra):
    q = Question.objects.create(lesson=lesson, question_text=text, question_type="multiple_choice", explanation=explanation,
                                correct_answer=answer if answer is not None else next(t for t, ok in options if ok), **extra)
    for i, (t, ok) in enumerate(options):
        MultipleChoiceOption.objects.create(question=q, option_text=t, is_correct=ok, order=i)
    return q


def typed(lesson, text="Name the gas plants take in for photosynthesis.", answer="carbon dioxide", explanation="Plants use CO2.", **extra):
    return Question.objects.create(lesson=lesson, question_text=text, correct_answer=answer, question_type="short_answer", explanation=explanation, **extra)


def opts(q):
    return list(q.options.order_by("order").values("option_text", "is_correct"))


# --- safe arithmetic ---------------------------------------------------------------------------------------------------
def test_safe_eval_is_exact_and_refuses_anything_else():
    assert qv.safe_eval("12 + 5 × 2") == 22
    assert qv.safe_eval("(3 + 4) ÷ 2") == Fraction(7, 2)
    assert qv.safe_eval("2^10") == 1024
    assert qv.safe_eval("5 x 3") == 15
    for bad in ("__import__('os').system('x')", "2**999", "1/0", "abs(-2)", "open('f')", "10^50", "2 +"):
        assert qv.safe_eval(bad) is None


# --- automatic checks --------------------------------------------------------------------------------------------------
def test_a_good_question_passes(lesson):
    q = mcq(lesson)
    assert qv.check_question(q, opts(q)) == []
    t = typed(lesson)
    assert qv.check_question(t, []) == []


@pytest.mark.parametrize("options, answer, expect", [
    ((("A1", True), ("B1", True), ("C1", False)), None, "2 correct options"),
    ((("A1", False), ("B1", False), ("C1", False)), "A1", "0 correct options"),
    ((("A1", True), ("a1", False), ("C1", False)), None, "duplicate options"),
    ((("A1", True), ("B1", False)), None, "fewer than 3 options"),
    ((("A1", True), ("B1", False), ("C1", False)), "B1", "stored answer differs"),
])
def test_mcq_problems_are_found(lesson, options, answer, expect):
    q = mcq(lesson, options=options, answer=answer)
    assert any(expect in p for p in qv.check_question(q, opts(q))), qv.check_question(q, opts(q))


def test_true_or_false_questions_may_have_two_options(lesson):
    q = mcq(lesson, text="True or false: energy is used up when transferred.", options=(("True", False), ("False", True)))
    assert qv.check_question(q, opts(q)) == []


def test_missing_answer_explanation_and_short_text(lesson):
    q = typed(lesson, text="Hi", answer="", explanation="")
    problems = " ".join(qv.check_question(q, []))
    assert "too short" in problems and "no answer" in problems and "no explanation" in problems


def test_wrong_arithmetic_is_caught_and_right_arithmetic_passes(lesson):
    assert any("arithmetic" in p for p in qv.check_question(typed(lesson, text="What is 12 + 5?", answer="18"), []))
    assert not any("arithmetic" in p for p in qv.check_question(typed(lesson, text="What is 12 + 5?", answer="17"), []))
    assert not any("arithmetic" in p for p in qv.check_question(typed(lesson, text="Work out 3/4 + 1/4", answer="1"), []))
    assert not any("arithmetic" in p for p in qv.check_question(typed(lesson, text="What is the symbol for sodium?", answer="Na"), []))


# --- AI second opinion -------------------------------------------------------------------------------------------------
def fake(*replies):
    calls = iter(replies)
    return lambda prompt, max_tokens=0: next(calls)


def test_ai_agrees_or_disagrees_on_multiple_choice(lesson):
    q = mcq(lesson)
    assert qv.ai_second_opinion(q, opts(q), "Biology", fake('{"answer": "A"}'))[0] is True
    agrees, note = qv.ai_second_opinion(q, opts(q), "Biology", fake('{"answer": "B"}'))
    assert agrees is False and "AI chose B" in note
    assert qv.ai_second_opinion(q, opts(q), "Biology", fake('{"answer": "UNSURE"}'))[0] is False
    assert qv.ai_second_opinion(q, opts(q), "Biology", fake("no json at all"))[0] is False


def test_ai_on_typed_answers_uses_a_judge_only_on_a_mismatch(lesson):
    t = typed(lesson)
    assert qv.ai_second_opinion(t, [], "Biology", fake('{"answer": "Carbon dioxide"}'))[0] is True  # no judge call needed
    assert qv.ai_second_opinion(t, [], "Biology", fake('{"answer": "CO2 gas"}', '{"same": true}'))[0] is True
    agrees, note = qv.ai_second_opinion(t, [], "Biology", fake('{"answer": "oxygen"}', '{"same": false}'))
    assert agrees is False and "oxygen" in note
    assert qv.ai_second_opinion(t, [], "Biology", fake("{}"))[0] is None


# --- running over many questions ---------------------------------------------------------------------------------------
def test_run_sets_statuses_and_never_touches_a_persons_decision(lesson):
    good, bad = mcq(lesson), mcq(lesson, text="Which organelle makes protein?", options=(("A1", True), ("B1", True), ("C1", False)))
    done = typed(lesson, text="Name the powerhouse of the cell.", answer="mitochondria", verification_status="verified", verified_by="Ms Khan")
    rejected = typed(lesson, text="A question that was thrown out.", answer="x", verification_status="rejected")
    templ = typed(lesson, text="What is 6 × 7?", answer="42", source=qv.SOURCE_PREFIX + "demo")
    counts = qv.run(Question.objects.all())
    for q in (good, bad, done, rejected, templ):
        q.refresh_from_db()
    assert (good.verification_status, bad.verification_status) == ("checked", "needs_review")
    assert "2 correct options" in bad.verification_note
    assert templ.verification_status == "checked" and "template" in templ.verification_note
    assert done.verification_status == "verified" and done.verified_by == "Ms Khan"
    assert rejected.verification_status == "rejected"
    assert counts["checked"] == 2 and counts["needs_review"] == 1
    again = qv.run(Question.objects.all())  # nothing is unverified any more
    assert again["checked"] == 0 and again["needs_review"] == 0


def test_run_with_ai_flags_disagreements_and_stops_when_the_backend_is_down(lesson):
    agree, disagree = mcq(lesson), mcq(lesson, text="Which part of the cell holds the DNA?", options=(("Nucleus", True), ("Vacuole", False), ("Wall", False)))
    answers = {agree.question_text: '{"answer": "A"}', disagree.question_text: '{"answer": "B"}'}
    counts = qv.run(Question.objects.all(), use_ai=True, generate=lambda prompt, max_tokens=0: next(v for k, v in answers.items() if k in prompt))
    agree.refresh_from_db(); disagree.refresh_from_db()
    assert agree.verification_status == "checked" and "AI agreed" in agree.verification_note
    assert disagree.verification_status == "needs_review" and "AI chose B" in disagree.verification_note and counts["needs_review"] == 1

    for i in range(6):
        typed(lesson, text=f"Name the number {i} organelle in a long list.", answer=f"a{i}")

    def down(prompt, max_tokens=0):
        raise RuntimeError("LLM backend is disabled")

    with pytest.raises(RuntimeError, match="stopped after 5"):
        qv.run(Question.objects.all(), use_ai=True, generate=down)
    assert Question.objects.filter(verification_status="verified").count() == 0


# --- commands, review file and the admin -------------------------------------------------------------------------------
def test_review_csv_then_approve_and_reject(lesson, tmp_path, capsys):
    bad = mcq(lesson, text="Which organelle makes protein?", options=(("A1", True), ("B1", True), ("C1", False)))
    junk = typed(lesson, text="A badly worded question here.", answer="")
    good = mcq(lesson)
    path = tmp_path / "review.csv"
    call_command("verify_questions", csv=str(path))
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    assert {int(r["id"]) for r in rows} == {bad.id, junk.id}
    for r in rows:
        r["decision (approve/reject)"] = "approve" if int(r["id"]) == bad.id else "reject"
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    call_command("approve_questions", by="Ms Khan", csv=str(path))
    for q in (bad, junk, good):
        q.refresh_from_db()
    assert (bad.verification_status, bad.verified_by) == ("verified", "Ms Khan") and bad.verified_at
    assert junk.verification_status == "rejected" and junk.is_active is False
    assert good.verification_status == "checked"
    call_command("verify_questions", report=True)
    assert "biology" in capsys.readouterr().out


def test_approve_needs_exactly_one_source_and_a_known_decision(lesson, tmp_path):
    with pytest.raises(CommandError):
        call_command("approve_questions", by="x")
    path = tmp_path / "bad.csv"
    path.write_text("id,decision (approve/reject)\n1,maybe\n", encoding="utf-8")
    with pytest.raises(CommandError, match="maybe"):
        call_command("approve_questions", by="x", csv=str(path))


def test_editing_a_verified_question_in_the_admin_cancels_the_approval(lesson):
    q = typed(lesson, verification_status="verified", verified_by="Ms Khan")
    admin = QuestionAdmin(Question, AdminSite())
    admin.save_model(None, q, SimpleNamespace(changed_data=["difficulty_level"]), True)
    q.refresh_from_db()
    assert q.verification_status == "verified"  # an unrelated edit keeps it
    q.correct_answer = "oxygen"
    admin.save_model(None, q, SimpleNamespace(changed_data=["correct_answer"]), True)
    q.refresh_from_db()
    assert q.verification_status == "unverified" and q.verified_by == "" and "edited" in q.verification_note


def test_new_only_lets_a_limited_ai_run_move_on_to_questions_it_has_not_seen(lesson, monkeypatch):
    qs = [typed(lesson, text=f"Name gas number {n}.", answer="carbon dioxide") for n in range(3)]
    asked = []

    def fake_ai(q, options, subject, generate=None):
        asked.append(q.id)
        return True, "AI agreed"

    monkeypatch.setattr(qv, "ai_second_opinion", fake_ai)
    call_command("verify_questions", ai=True, recheck=True, limit=2)
    assert sorted(asked) == [qs[0].id, qs[1].id]
    asked.clear()
    call_command("verify_questions", ai=True, recheck=True, limit=2, new_only=True)
    assert asked == [qs[2].id]
    asked.clear()
    call_command("verify_questions", ai=True, recheck=True, limit=2, new_only=True)
    assert asked == []
