"""API and page for the "Start your 10 minutes" daily session."""
from django.shortcuts import redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.shortcuts import get_object_or_404

from learning.models import Lesson, Subject
from learning.services import revision_timetable as rt
from learning.services.daily_session import SECONDS_PER_ITEM, _question_item, build_daily_session
from learning.services.exam_progress import build_exam_progress
from learning.services.predicted_grade import predict_subject_grade


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def daily_session(request):
    """Today's short session: due mistakes, due flashcards, then the weakest topic."""
    try:
        size = int(request.query_params.get("size", 8))
    except (TypeError, ValueError):
        size = 8
    return Response(build_daily_session(request.user, size=size))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def exam_progress(request):
    """Readiness bar per subject, days to exam, and whether the student is on pace."""
    return Response(build_exam_progress(request.user))


def _as_session(questions, source, summary):
    items = [_question_item(q, source) for q in questions]
    return {"count": len(items), "minutes": max(1, round(len(items) * SECONDS_PER_ITEM["question"] / 60)) if items else 0,
            "summary": summary, "items": items}


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def baseline_session(request, subject_id):
    """One question from every lesson not yet answered, so the timetable starts from real evidence."""
    subject = get_object_or_404(Subject, id=subject_id, is_active=True)
    questions = rt.baseline_questions(request.user, subject)
    data = _as_session(questions, "baseline", f"baseline check, one question from each {subject.display_name} lesson")
    data["baseline"] = {"subject_id": subject.id, **rt.baseline_status(request.user, subject)}
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def lesson_drill(request, lesson_id):
    """One timetable drill: a short set of questions on a single lesson."""
    lesson = get_object_or_404(Lesson, id=lesson_id, is_active=True)
    return Response(_as_session(rt.drill_questions(request.user, lesson), "drill", f"drill on {lesson.title}"))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def timetable(request):
    """Revision timetable built from the baseline: drills per weak lesson, cram days before each exam."""
    return Response(rt.build_timetable(request.user))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def confidence_map(request):
    from learning.services.confidence import confidence_map as build
    return Response({"subjects": build(request.user)})


def map_page(request):
    if not request.user.is_authenticated:
        return redirect("/login/")
    return render(request, "confidence_map.html")


@ensure_csrf_cookie
def today_page(request):
    if not request.user.is_authenticated:
        return redirect("/login/")
    return render(request, "today.html")


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def predicted_grades(request):
    """Predicted grade and range for every subject the student has started."""
    return Response({"subjects": [predict_subject_grade(request.user, s) for s in Subject.objects.filter(is_active=True).order_by("display_name")]})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def misconceptions(request):
    """Wrong ideas the student keeps showing, with the correction for each."""
    from learning.services.misconceptions import recurring
    return Response({"misconceptions": recurring(request.user)})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def practicals(request):
    """The required practical guides, by subject."""
    from learning.data.practicals import PRACTICALS
    return Response({"practicals": PRACTICALS})


def practicals_page(request):
    if not request.user.is_authenticated:
        return redirect("/login/")
    return render(request, "practicals.html")


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def equations(request):
    """Physics equations: which to recall, which are given, and a worked example of each."""
    from learning.data.equations import EQUATIONS
    return Response({"equations": EQUATIONS})


def equations_page(request):
    if not request.user.is_authenticated:
        return redirect("/login/")
    return render(request, "equations.html")
