import pytest
from django.contrib.auth import get_user_model
from django.test import Client

pytestmark = pytest.mark.django_db


@pytest.fixture
def client_in():
    c = Client()
    c.force_login(get_user_model().objects.create_user(username="kid", password="x-test-pass"))
    return c


@pytest.mark.parametrize("url", ["/today/", "/flashcards/"])
def test_study_pages_carry_the_break_timer(client_in, url):
    body = client_in.get(url).content.decode()
    assert 'id="bt-overlay"' in body
    assert "WORK = 25 * 60" in body


def test_timed_exam_page_has_no_break_timer(client_in):
    assert 'id="bt-overlay"' not in client_in.get("/mock-tests/").content.decode()
