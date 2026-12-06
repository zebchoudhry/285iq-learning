from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils import timezone

from learning.models import Flashcard, StudentFlashcardProgress, Subject, Topic
from learning.services.daily_session import build_daily_session

pytestmark = pytest.mark.django_db
User = get_user_model()


@pytest.fixture
def world():
    subject = Subject.objects.create(name="biology", display_name="GCSE Biology")
    topic = Topic.objects.create(subject=subject, name="Cells", order=1)
    shared = Flashcard.objects.create(topic=topic, front="Shared front", back="Shared back")
    a, b = (User.objects.create_user(username=n, password="x-test-pass") for n in ("a", "b"))
    ca, cb = Client(), Client()
    ca.force_login(a); cb.force_login(b)
    return {"topic": topic, "shared": shared, "a": a, "b": b, "ca": ca, "cb": cb}


def make(c, topic, front="What is a cell?", back="Smallest unit of life"):
    return c.post("/api/flashcards/mine/", {"topic_id": topic.id, "front": front, "back": back}, content_type="application/json")


def test_create_list_edit_delete(world):
    r = make(world["ca"], world["topic"])
    assert r.status_code == 201
    cid = r.json()["id"]
    assert len(world["ca"].get("/api/flashcards/mine/").json()["cards"]) == 1
    r = world["ca"].patch(f"/api/flashcards/mine/{cid}/", {"back": "Basic unit"}, content_type="application/json")
    assert r.json()["back"] == "Basic unit"
    assert world["ca"].delete(f"/api/flashcards/mine/{cid}/").status_code == 204
    assert world["ca"].get("/api/flashcards/mine/").json()["cards"] == []


def test_cards_are_private_to_their_owner(world):
    cid = make(world["ca"], world["topic"], front="Secret front").json()["id"]
    assert world["cb"].get("/api/flashcards/mine/").json()["cards"] == []
    assert world["cb"].delete(f"/api/flashcards/mine/{cid}/").status_code == 404
    topic_id = world["topic"].id
    assert "Secret front" not in world["cb"].get(f"/api/flashcards/topic/{topic_id}/").content.decode()
    assert "Secret front" not in world["cb"].get(f"/api/flashcards/topic/{topic_id}/due/").content.decode()
    assert world["cb"].post("/api/flashcards/review/", {"flashcard_id": cid, "rating": "good"}, content_type="application/json").status_code == 404
    assert "Secret front" in world["ca"].get(f"/api/flashcards/topic/{topic_id}/").content.decode()
    decks = world["cb"].get("/api/flashcards/decks/").json()
    assert decks[0]["card_count"] == 1  # only the shared card
    assert world["ca"].get("/api/flashcards/decks/").json()[0]["card_count"] == 2


def test_own_cards_join_the_daily_session_and_review_schedule(world):
    cid = make(world["ca"], world["topic"]).json()["id"]
    session = build_daily_session(world["a"])
    assert any(i["kind"] == "flashcard" and i["id"] == cid for i in session["items"])
    r = world["ca"].post("/api/flashcards/review/", {"flashcard_id": cid, "rating": "good"}, content_type="application/json")
    assert r.status_code == 200
    assert StudentFlashcardProgress.objects.get(flashcard_id=cid).due_date > timezone.now().date()
    other = build_daily_session(world["b"])
    assert not any(i["kind"] == "flashcard" and i["id"] == cid for i in other["items"])


def test_validation_and_limit(world, monkeypatch):
    assert make(world["ca"], world["topic"], front=" ", back="x").status_code == 400
    assert make(world["ca"], world["topic"], front="x" * 301).status_code == 400
    assert world["ca"].post("/api/flashcards/mine/", {"topic_id": 99999, "front": "a", "back": "b"}, content_type="application/json").status_code == 400
    monkeypatch.setattr("learning.my_cards_views.MAX_CARDS", 1)
    assert make(world["ca"], world["topic"]).status_code == 201
    assert make(world["ca"], world["topic"], front="two").status_code == 400


def test_page_needs_login_and_loads(world):
    assert Client().get("/my-cards/").status_code == 302
    assert world["ca"].get("/my-cards/").status_code == 200
