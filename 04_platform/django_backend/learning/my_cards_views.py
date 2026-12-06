"""A student's own flashcards: private, tied to a topic, and scheduled by the same spaced-repetition engine."""
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Flashcard, StudentFlashcardProgress, Topic

MAX_FRONT = 300
MAX_BACK = 600
MAX_CARDS = 300


def _row(card):
    return {
        "id": card.id, "front": card.front, "back": card.back,
        "topic_id": card.topic_id, "topic": card.topic.name, "subject": card.topic.subject.display_name,
    }


def _clean(data):
    front = str(data.get("front") or "").strip()
    back = str(data.get("back") or "").strip()
    if not front or not back:
        return None, "Both sides need some text."
    if len(front) > MAX_FRONT or len(back) > MAX_BACK:
        return None, f"Keep the front under {MAX_FRONT} and the back under {MAX_BACK} characters."
    return (front, back), None


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def my_cards(request):
    if request.method == "GET":
        cards = Flashcard.objects.filter(owner=request.user, is_active=True).select_related("topic__subject").order_by("-created_at")
        topics = Topic.objects.filter(is_active=True, subject__is_active=True).select_related("subject").order_by("subject__display_name", "order")
        return Response({
            "cards": [_row(c) for c in cards], "max": MAX_CARDS,
            "topics": [{"id": t.id, "name": t.name, "subject": t.subject.display_name} for t in topics],
        })

    cleaned, error = _clean(request.data)
    if error:
        return Response({"error": error}, status=400)
    try:
        topic = Topic.objects.select_related("subject").get(id=int(request.data.get("topic_id")), is_active=True)
    except (Topic.DoesNotExist, TypeError, ValueError):
        return Response({"error": "Choose a topic for this card."}, status=400)
    with transaction.atomic():
        if Flashcard.objects.filter(owner=request.user, is_active=True).count() >= MAX_CARDS:
            return Response({"error": f"You have {MAX_CARDS} cards, the most you can keep. Delete some you know well."}, status=400)
        card = Flashcard.objects.create(topic=topic, owner=request.user, front=cleaned[0], back=cleaned[1])
        StudentFlashcardProgress.objects.create(student=request.user, flashcard=card, due_date=timezone.now().date())
    return Response(_row(card), status=201)


@api_view(["PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def my_card(request, card_id):
    card = Flashcard.objects.filter(id=card_id, owner=request.user, is_active=True).select_related("topic__subject").first()
    if not card:
        return Response({"error": "Card not found"}, status=404)
    if request.method == "DELETE":
        card.is_active = False
        card.save(update_fields=["is_active"])
        return Response(status=204)
    cleaned, error = _clean({"front": request.data.get("front", card.front), "back": request.data.get("back", card.back)})
    if error:
        return Response({"error": error}, status=400)
    card.front, card.back = cleaned
    card.save(update_fields=["front", "back"])
    return Response(_row(card))


@ensure_csrf_cookie
def my_cards_page(request):
    if not request.user.is_authenticated:
        return redirect("/login/")
    return render(request, "my_cards.html")
