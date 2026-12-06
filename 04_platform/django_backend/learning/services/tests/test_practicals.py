import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from learning.data.practicals import PRACTICALS

pytestmark = pytest.mark.django_db
User = get_user_model()
KEYS = {"id", "title", "aim", "equipment", "method", "variables", "hazards", "exam_points", "mistakes"}


def test_every_practical_is_complete_and_ids_are_unique():
    ids = []
    for subject, rows in PRACTICALS.items():
        assert subject in ("biology", "chemistry", "physics") and rows
        for p in rows:
            assert set(p) == KEYS, p["id"]
            assert len(p["method"]) >= 4 and p["hazards"] and p["exam_points"] and p["mistakes"], p["id"]
            assert set(p["variables"]) == {"independent", "dependent", "control"}
            ids.append(p["id"])
    assert len(ids) == len(set(ids))


def test_page_and_api_need_a_login_and_return_the_guides():
    anon = Client()
    assert anon.get("/api/practicals/").status_code in (401, 403)
    assert anon.get("/practicals/").status_code == 302
    c = Client(); c.force_login(User.objects.create_user(username="kid", password="x-test-pass"))
    assert c.get("/practicals/").status_code == 200
    body = c.get("/api/practicals/").json()["practicals"]
    assert set(body) == {"biology", "chemistry", "physics"} and body["biology"][0]["title"]
