"""Written-answer practice: write an answer, get it marked against the mark scheme."""
from django.shortcuts import redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import MarkedAnswer, Question
from .services.serving import servable
from .services import ai_marking


def _markable():
    qs = servable(Question.objects).filter(written_live=True, question_type="extended", marks_available__gte=2, lesson__is_active=True).exclude(marking_scheme="")
    return qs.select_related("lesson__topic__subject")


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def written_list(request):
    done = set(MarkedAnswer.objects.filter(student=request.user).values_list("question_id", flat=True))
    items = [q for q in _markable().order_by("?")[:60] if ai_marking.is_markable(q)]
    items.sort(key=lambda q: q.id in done)  # unanswered first
    return Response({
        "used": ai_marking.used_today(request.user), "limit": ai_marking.daily_limit(request.user),
        "questions": [{
            "id": q.id, "text": q.question_text, "marks": q.marks_available,
            "lesson": q.lesson.title, "subject": q.lesson.topic.subject.display_name,
        } for q in items[:10]],
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def written_mark(request, question_id):
    question = _markable().filter(id=question_id).first()
    if not question or not ai_marking.is_markable(question):
        return Response({"error": "Question not found"}, status=404)
    used, limit = ai_marking.used_today(request.user), ai_marking.daily_limit(request.user)
    if used >= limit:
        return Response({"error": f"You have used your {limit} marked answers for today. Come back tomorrow."}, status=429)
    try:
        m = ai_marking.mark_answer(request.user, question, request.data.get("answer"))
    except ai_marking.MarkingError as exc:
        return Response({"error": str(exc)}, status=503 if "not available" in str(exc) else 400)
    return Response({
        "id": m.id, "marks_awarded": m.marks_awarded, "marks_available": m.marks_available,
        "points": m.points, "feedback": m.feedback, "model_answer": question.correct_answer,
        "left_today": limit - used - 1,
    }, status=201)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def written_dispute(request, marked_id):
    updated = MarkedAnswer.objects.filter(id=marked_id, student=request.user).update(disputed=True)
    return Response({"ok": bool(updated)}, status=200 if updated else 404)


@ensure_csrf_cookie
def written_page(request):
    if not request.user.is_authenticated:
        return redirect("/login/")
    return render(request, "written.html")
