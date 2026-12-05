"""The micro-lesson page and its data."""
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .micro_lessons import build_micro
from .models import Lesson


def _lesson(lesson_id):
    return get_object_or_404(
        Lesson.objects.select_related("topic__subject"), id=lesson_id, is_active=True, topic__is_active=True)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def micro_lesson_api(request, lesson_id):
    data = build_micro(_lesson(lesson_id))
    if data is None:
        raise Http404
    return Response(data)


@login_required
@ensure_csrf_cookie
def micro_lesson_page(request, lesson_id):
    if build_micro(_lesson(lesson_id)) is None:
        raise Http404
    return render(request, "micro_lesson.html", {"lesson_id": lesson_id})
