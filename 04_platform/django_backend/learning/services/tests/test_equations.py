import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from learning.data.equations import EQUATIONS

pytestmark = pytest.mark.django_db
User = get_user_model()
KEYS = {"id", "name", "words", "symbols", "units", "recall", "example", "tip"}

# Each worked example recomputed here, so a wrong answer in the data fails the test.
EXPECTED = {
    "weight": 60 * 10,
    "work": 50 * 4,
    "spring": 20 * 0.15,
    "moment": 20 * 0.3,
    "pressure": 500 / 0.25,
    "distance": 5 * 20,
    "acceleration": (16 - 4) / 6,
    "newton2": 3000 / 1200,
    "momentum": 2 * 3,
    "ke": 0.5 * 1000 * 20 ** 2,
    "gpe": 2 * 10 * 5,
    "power-energy": 600 / 3,
    "power-work": 1500 / 30,
    "efficiency": 350 / 500,
    "wave-speed": 50 * 6.8,
    "charge": 0.5 * 60,
    "ohm": 3 * 4,
    "power-vi": 230 * 2,
    "power-i2r": 3 ** 2 * 5,
    "energy-pt": 2000 * 120,
    "energy-qv": 20 * 12,
    "density": 270 / 100,
    "suvat": (2 * 3 * 24) ** 0.5,
    "elastic-pe": 0.5 * 40 * 0.01,
    "shc": 0.5 * 4200 * 20,
    "latent": 0.2 * 2300000,
    "pv": 100 * 0.6 / 0.2,
    "transformer-turns": 230 * 50 / 1000,
    "transformer-power": 230 * 0.5 / 11.5,
    "motor-force": 0.2 * 5 * 0.1,
    "fluid-pressure": 2 * 1000 * 10,
}


def test_every_equation_is_complete_and_ids_are_unique():
    ids = [e["id"] for e in EQUATIONS]
    assert len(ids) == len(set(ids))
    for e in EQUATIONS:
        assert set(e) == KEYS, e["id"]
        assert set(e["example"]) == {"question", "working", "answer"}
        assert e["words"] and e["symbols"] and e["units"] and e["tip"]
        assert isinstance(e["recall"], bool)
    assert {True, False} == {e["recall"] for e in EQUATIONS}


def test_every_worked_example_answer_is_right():
    assert set(EXPECTED) == {e["id"] for e in EQUATIONS}
    for e in EQUATIONS:
        answer = e["example"]["answer"].replace(" ", "")
        number = ""
        for ch in answer:
            if ch.isdigit() or ch == ".":
                number += ch
            else:
                break
        assert float(number) == pytest.approx(EXPECTED[e["id"]], rel=1e-6), e["id"]


def test_page_and_api_need_a_login_and_return_the_equations():
    anon = Client()
    assert anon.get("/api/equations/").status_code in (401, 403)
    assert anon.get("/equations/").status_code == 302
    c = Client(); c.force_login(User.objects.create_user(username="kid", password="x-test-pass"))
    assert c.get("/equations/").status_code == 200
    body = c.get("/api/equations/").json()["equations"]
    assert len(body) == len(EQUATIONS)
    assert sum(1 for e in body if e["recall"]) == 22
