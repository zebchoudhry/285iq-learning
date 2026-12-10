"""
Baseline test and the revision timetable built from it.

1. Baseline: one question from every lesson in a subject, so we learn where the student stands
   before planning anything.
2. Timetable: from the baseline (and every answer since), each lesson needs a number of short drill
   sessions to reach the confidence bar. Sessions for one lesson are spaced at least two days apart
   (spacing beats massing, and "secure" needs two separate days anyway), weakest lessons and nearest
   exams first. The last three days before each exam are cram days for that paper, in timetable order.
   The plan is rebuilt from live data every time, so it shrinks as lessons become secure.
"""
import random
from collections import defaultdict
from datetime import date, timedelta
from typing import Dict, List, Optional

from django.utils import timezone

from learning.models import Lesson, MistakeBankItem, Question, QuizAttempt, StudentExamDate, StudentExamSettings, Subject
from learning.services.confidence import CONFIDENT_BAR, SECURE, UNTRIED, WEAK_BELOW, lesson_confidence
from learning.services.serving import servable, servable_kw

BASELINE_MAX = 20          # questions per baseline sitting (~20 min); the rest come in the next sitting
BASELINE_DONE_SHARE = 0.9  # baseline counts as done once this share of lessons has been answered
DRILL_SIZE = 8             # questions in one lesson drill (about 10 minutes)
SLOTS_WEEKDAY = 4          # drills per day: ~45 min on school days
SLOTS_WEEKEND = 6          # ~70 min at weekends; the break timer caps the day at ~2 h
SPACING_DAYS = 2           # minimum gap between drills of the same lesson
CRAM_DAYS = 3              # days before each exam given over to that paper
NO_EXAM_HORIZON = 28       # plan this many days when no exam date is set
SHOW_DAYS = 14


def sessions_needed(conf: Dict) -> int:
    """Drill sessions a lesson still needs to reach the confidence bar."""
    if conf["status"] == SECURE:
        return 0
    if conf["status"] == UNTRIED:
        return 2
    acc = conf["accuracy"] or 0.0
    if acc >= CONFIDENT_BAR:
        return 1   # accurate already, needs a second day to prove it
    if acc >= WEAK_BELOW:
        return 2
    return 3


def _lessons_with_questions(subject) -> List[Dict]:
    return list(
        Lesson.objects.filter(topic__subject=subject, is_active=True, topic__is_active=True, questions__is_active=True, **servable_kw("questions__"))
        .distinct()
        .order_by("topic__order", "order", "id")
        .values("id", "title", "topic__name", "topic__order")
    )


def baseline_status(student, subject) -> Dict:
    lessons = _lessons_with_questions(subject)
    conf = lesson_confidence(student, [l["id"] for l in lessons])
    answered = sum(1 for l in lessons if conf[l["id"]]["status"] != UNTRIED)
    total = len(lessons)
    return {"total": total, "answered": answered, "done": bool(total) and answered >= BASELINE_DONE_SHARE * total}


def baseline_questions(student, subject) -> List[Question]:
    """One question per lesson not yet answered, middle difficulty preferred."""
    lessons = _lessons_with_questions(subject)
    conf = lesson_confidence(student, [l["id"] for l in lessons])
    todo = [l["id"] for l in lessons if conf[l["id"]]["status"] == UNTRIED][:BASELINE_MAX]
    rng = random.Random(f"{student.pk}-{subject.pk}-baseline")
    by_lesson = defaultdict(list)
    for q in servable(Question.objects).filter(lesson_id__in=todo, is_active=True).select_related("lesson__topic__subject"):
        by_lesson[q.lesson_id].append(q)
    picked = []
    for lesson_id in todo:
        pool = by_lesson.get(lesson_id)
        if pool:
            rng.shuffle(pool)
            pool.sort(key=lambda q: abs((q.difficulty_level or 2) - 2.5))
            picked.append(pool[0])
    return picked


def drill_questions(student, lesson) -> List[Question]:
    """One lesson drill: questions missed before first, then unseen, then the rest."""
    qs = list(servable(Question.objects).filter(lesson=lesson, is_active=True).select_related("lesson__topic__subject"))
    missed = set(MistakeBankItem.objects.filter(student=student, question__lesson=lesson, status__in=("active", "retrying"))
                 .values_list("question_id", flat=True))
    seen = set(QuizAttempt.objects.filter(student=student, question__lesson=lesson).values_list("question_id", flat=True))
    rng = random.Random(f"{student.pk}-{lesson.pk}-{timezone.now().date().isoformat()}")
    rng.shuffle(qs)
    qs.sort(key=lambda q: (q.id not in missed, q.id in seen))
    return qs[:DRILL_SIZE]


def _exams(student) -> Dict[int, List[Dict]]:
    """subject_id -> upcoming papers [{date, label}] in date order; falls back to exam settings."""
    today = timezone.localdate()
    out: Dict[int, List[Dict]] = defaultdict(list)
    for ed in StudentExamDate.objects.filter(student=student, exam_date__gte=today).order_by("exam_date"):
        out[ed.subject_id].append({"date": ed.exam_date, "label": ed.paper_label or ""})
    for s in StudentExamSettings.objects.filter(student=student, exam_date__gte=today):
        if s.subject_id not in out:
            out[s.subject_id].append({"date": s.exam_date, "label": ""})
    return out


def build_timetable(student, today: Optional[date] = None) -> Dict:
    today = today or timezone.localdate()
    exams = _exams(student)
    subject_ids = list(exams) or list(Subject.objects.filter(is_active=True).values_list("id", flat=True))
    subjects = {s.id: s for s in Subject.objects.filter(id__in=subject_ids, is_active=True)}

    summary, tasks, cram = [], [], []
    for sid, subject in subjects.items():
        papers = exams.get(sid, [])
        deadline = papers[-1]["date"] if papers else None   # drilling can continue until the last paper
        first_exam = papers[0]["date"] if papers else None
        base = baseline_status(student, subject)
        entry = {
            "subject_id": sid, "subject": subject.display_name,
            "exam_date": first_exam.isoformat() if first_exam else None,
            "baseline_done": base["done"], "baseline_answered": base["answered"], "lessons": base["total"],
            "sessions_needed": 0, "weak_lessons": [],
        }
        summary.append(entry)
        for p in papers:  # exam and cram days are planned even before the baseline
            cram.append({"subject_id": sid, "subject": subject.display_name, "date": p["date"], "label": p["label"]})
        if not base["done"]:
            continue  # no plan without a baseline: we would be guessing
        lessons = _lessons_with_questions(subject)
        conf = lesson_confidence(student, [l["id"] for l in lessons])
        for l in lessons:
            c = conf[l["id"]]
            n = sessions_needed(c)
            if not n:
                continue
            entry["sessions_needed"] += n
            entry["weak_lessons"].append({"lesson_id": l["id"], "title": l["title"], "topic": l["topic__name"],
                                          "sessions": n, "accuracy": None if c["accuracy"] is None else round(c["accuracy"] * 100)})
            urgency = (first_exam or date.max, -n, c["accuracy"] if c["accuracy"] is not None else 0.5)
            for k in range(n):
                tasks.append({"lesson_id": l["id"], "title": l["title"], "subject_id": sid, "subject": subject.display_name,
                              "deadline": deadline, "k": k, "key": urgency})
        entry["weak_lessons"].sort(key=lambda w: -w["sessions"])

    cram.sort(key=lambda c: c["date"])
    last_day = max([c["date"] for c in cram], default=today + timedelta(days=NO_EXAM_HORIZON))
    tasks.sort(key=lambda t: (t["key"], t["lesson_id"], t["k"]))
    earliest = {}   # (lesson_id, k) -> earliest day allowed
    days, shortfall = [], 0
    day = today
    pending = tasks
    while day <= last_day and (pending or any(c["date"] >= day for c in cram)):
        slots = SLOTS_WEEKEND if day.weekday() >= 5 else SLOTS_WEEKDAY
        blocks = []
        # cram days for each paper, in exam timetable order
        for c in cram:
            gap = (c["date"] - day).days
            if c["date"] == day:
                blocks.append({"kind": "exam", "subject": c["subject"], "title": f"Exam: {c['subject']} {c['label']}".strip(), "url": None})
            elif 1 <= gap <= CRAM_DAYS and len(blocks) < slots:
                kind = "paper" if gap == 2 else "cram"
                blocks.append({
                    "kind": kind, "subject": c["subject"],
                    "title": (f"Timed paper: {c['subject']}" if kind == "paper" else f"Cram: {c['subject']} missed questions and weakest lessons"),
                    "url": "/mock-tests/" if kind == "paper" else "/today/",
                })
        used_lessons, rest = set(), []
        for t in pending:
            if t["deadline"] and day >= t["deadline"]:
                shortfall += 1
                continue
            ok = earliest.get((t["lesson_id"], t["k"]), today if t["k"] == 0 else date.max) <= day and t["lesson_id"] not in used_lessons
            if ok and len([b for b in blocks if b["kind"] != "exam"]) < slots:
                blocks.append({"kind": "drill", "subject": t["subject"], "title": t["title"],
                               "url": f"/today/?lesson={t['lesson_id']}", "lesson_id": t["lesson_id"]})
                used_lessons.add(t["lesson_id"])
                earliest[(t["lesson_id"], t["k"] + 1)] = day + timedelta(days=SPACING_DAYS)
            else:
                rest.append(t)
        pending = rest
        days.append({"date": day.isoformat(), "weekday": day.strftime("%a"), "blocks": blocks})
        day += timedelta(days=1)
    shortfall += len([t for t in pending if t["deadline"]])

    return {
        "subjects": sorted(summary, key=lambda s: s["exam_date"] or "9999"),
        "days": days[:SHOW_DAYS],
        "total_sessions": len(tasks),
        "shortfall": shortfall,
        "minutes_per_drill": 10,
    }
