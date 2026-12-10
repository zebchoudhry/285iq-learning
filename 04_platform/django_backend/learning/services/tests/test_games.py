import json
import math
import random
import re
from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils import timezone
from rest_framework.test import APIClient

from learning.generators.templates_science import REACTIONS, parse_formula
from learning.models import Flashcard, GameSession, Subject, Topic
from learning.services import games
from users.models import UserAchievement, UserProfile

SEEDS = range(300)


def rounds_for(slug, seed=0):
    return games.get_game(slug).make_rounds(random.Random(seed))


# ---------------------------------------------------------------------------
# Round builders
# ---------------------------------------------------------------------------
def test_prime_rounds_are_balanced_and_correct():
    for seed in SEEDS:
        rounds = rounds_for("prime-or-not", seed)
        numbers = [r["public"]["n"] for r in rounds]
        assert len(numbers) == 20 and len(set(numbers)) == 20
        assert sum(r["private"]["prime"] for r in rounds) == 10
        for r in rounds:
            n = r["public"]["n"]
            assert r["private"]["prime"] == (n > 1 and all(n % d for d in range(2, n)))


def test_balance_rounds_are_distinct_and_really_balanced():
    for seed in SEEDS:
        rounds = rounds_for("balance-it", seed)
        assert len(rounds) == 6 and len({tuple(r["public"]["left"] + r["public"]["right"]) for r in rounds}) == 6
        for r in rounds:
            p = r["private"]
            assert games._atom_totals(p["left"], p["coeffs"][:len(p["left"])]) == \
                games._atom_totals(p["right"], p["coeffs"][len(p["left"]):])


def test_compound_rounds_are_distinct_and_neutral():
    for seed in SEEDS:
        rounds = rounds_for("build-the-compound", seed)
        assert len({(r["public"]["cation"]["name"], r["public"]["anion"]["name"]) for r in rounds}) == 8
        for r in rounds:
            p, pub = r["private"], r["public"]
            assert p["n_c"] * pub["cation"]["charge"] == p["n_a"] * pub["anion"]["charge"]
            assert math.gcd(p["n_c"], p["n_a"]) == 1


def test_decay_rounds_reach_their_target():
    for seed in SEEDS:
        for r in rounds_for("decay-chain", seed):
            a, z = r["private"]["start"]["A"], r["private"]["start"]["Z"]
            for kind in r["private"]["example"]:
                a, z = games._decay_step(a, z, kind)
            assert (a, z) == (r["public"]["target"]["A"], r["public"]["target"]["Z"])
            assert any(k != "gamma" for k in r["private"]["example"])
            assert len(r["private"]["example"]) == r["public"]["steps"]


def correct_lines(title):
    """Recompute the correct worked solution for a Spot the Mistake title."""
    if m := re.fullmatch(r"Solve (\d+)x \+ (\d+) = (\d+)", title):
        a, b, c = map(int, m.groups())
        return [f"{a}x + {b} = {c}", f"{a}x = {c} − {b}", f"{a}x = {c - b}", f"x = {c - b} ÷ {a}", f"x = {(c - b) // a}"]
    if m := re.fullmatch(r"Expand and simplify (\d+)\(x \+ (\d+)\) \+ (\d+)x", title):
        p, q, r = map(int, m.groups())
        return [f"{p}(x + {q}) + {r}x", f"= {p}x + {p * q} + {r}x", f"= {p + r}x + {p * q}"]
    m = re.fullmatch(r"Work out (\d+)/(\d+) \+ (\d+)/(\d+)", title)
    a, b, c, d = map(int, m.groups())
    return [f"{a}/{b} + {c}/{d}", f"= {a * d}/{b * d} + {c * b}/{b * d}", f"= {a * d + c * b}/{b * d}"]


def test_spot_the_mistake_lines_are_right_until_the_one_wrong_line():
    seen_families = set()
    for seed in SEEDS:
        rounds = rounds_for("spot-the-mistake", seed)
        assert len({r["public"]["title"] for r in rounds}) == 6
        for r in rounds:
            lines, wrong = r["public"]["lines"], r["private"]["wrong"]
            correct = correct_lines(r["public"]["title"])
            assert 1 <= wrong < len(lines)
            assert lines[:wrong] == correct[:wrong], r
            assert lines[wrong] != correct[wrong], r
            assert r["private"]["why"]
            seen_families.add(r["public"]["title"].split()[0])
    assert seen_families == {"Solve", "Expand", "Work"}


@pytest.mark.django_db
def test_memory_rounds_need_enough_flashcards_in_one_topic():
    with pytest.raises(games.GameError):
        rounds_for("memory-match")
    subject = Subject.objects.create(name="biology", display_name="Biology")
    topic = Topic.objects.create(subject=subject, name="Cells", order=1)
    for i in range(5):
        Flashcard.objects.create(topic=topic, front=f"Term {i}", back=f"Definition {i}")
    with pytest.raises(games.GameError):
        rounds_for("memory-match")
    Flashcard.objects.create(topic=topic, front="Term 5", back="Definition 5")
    rounds = rounds_for("memory-match")
    tiles = rounds[0]["public"]["tiles"]
    assert len(rounds) == 6 and len(tiles) == 12
    for slot in range(6):
        pair = [t for t in tiles if t["pair"] == slot]
        assert {t["side"] for t in pair} == {"term", "definition"}
        term = next(t for t in pair if t["side"] == "term")["text"]
        definition = next(t for t in pair if t["side"] == "definition")["text"]
        assert definition == f"Definition {term.split()[1]}"


# ---------------------------------------------------------------------------
# Grading
# ---------------------------------------------------------------------------
def test_prime_grading():
    ok, detail = games._prime_grade({"n": 37, "prime": True}, True)
    assert ok and "prime" in detail
    ok, detail = games._prime_grade({"n": 51, "prime": False}, False)
    assert ok and "3 × 17" in detail
    for bad in (None, "true", 1, 0):
        assert not games._prime_grade({"n": 51, "prime": False}, bad)[0]
    assert not games._prime_grade({"n": 37, "prime": True}, False)[0]


def balance_private(index=0):
    left, right, coeffs = REACTIONS[index]
    return {"left": left, "right": right, "coeffs": coeffs}, coeffs


def test_balance_grading():
    private, coeffs = balance_private(5)  # CH4 + O2 -> CO2 + H2O
    assert games._balance_grade(private, coeffs)[0]
    ok, detail = games._balance_grade(private, [c * 2 for c in coeffs])
    assert not ok and "smallest" in detail
    assert not games._balance_grade(private, [1, 1, 1, 1])[0]
    for bad in (None, "2,1,2", [1], [True, 1, 1, 1], [0, 2, 1, 2], [1, 2, 1, 2.0], [1, 2, 1, 99]):
        assert not games._balance_grade(private, bad)[0]
    # any balanced answer in lowest terms is accepted, not only the stored one
    for left, right, stored in REACTIONS:
        p = {"left": left, "right": right, "coeffs": stored}
        assert games._balance_grade(p, list(stored))[0]


def test_compound_grading():
    private = {"n_c": 1, "n_a": 2, "formula": "Mg(OH)2", "cation": "magnesium", "anion": "hydroxide",
               "c_charge": 2, "a_charge": 1}
    ok, detail = games._compound_grade(private, [1, 2])
    assert ok and "Mg(OH)2" in detail
    for bad in ([2, 1], [2, 4], [1], None, [1, "2"], [True, 2]):
        assert not games._compound_grade(private, bad)[0]


def test_decay_grading_accepts_any_order_that_reaches_the_target():
    private = {"start": {"A": 238, "Z": 92}, "target": {"A": 230, "Z": 89}, "example": ["alpha", "alpha", "beta"]}
    for ok_answer in (["alpha", "alpha", "beta"], ["beta", "alpha", "alpha"], ["alpha", "beta", "alpha"]):
        assert games._decay_grade(private, ok_answer)[0]
    for bad in (["alpha", "beta", "beta"], ["gamma", "alpha", "beta"], ["alpha", "alpha"], None,
                ["alpha", "alpha", "neutron"], "alpha"):
        assert not games._decay_grade(private, bad)[0]


def test_spot_grading():
    private = {"wrong": 2, "why": "Because."}
    assert games._spot_grade(private, 2)[0]
    assert "Line 3" in games._spot_grade(private, 0)[1]
    for bad in (0, 1, 3, None, "2", True, 2.0):
        assert not games._spot_grade(private, bad)[0]


# ---------------------------------------------------------------------------
# Sessions, XP and limits
# ---------------------------------------------------------------------------
@pytest.fixture
def user(db):
    u = get_user_model().objects.create_user(username="player", password="x-test-pass")
    UserProfile.objects.create(student=u)
    return u


def age(session, seconds):
    GameSession.objects.filter(pk=session.pk).update(started_at=timezone.now() - timedelta(seconds=seconds))
    session.refresh_from_db()


def play_perfect_balance(session):
    for i, r in enumerate(session.rounds):
        assert games.submit_answer(session, i, r["private"]["coeffs"])["correct"]


def test_public_rounds_never_leak_answers(user):
    for slug in ("prime-or-not", "balance-it", "build-the-compound", "decay-chain", "spot-the-mistake"):
        session = games.start_session(user, slug, random.Random(1))
        blob = json.dumps(games.public_rounds(session))
        for secret in ('"private"', '"coeffs"', '"wrong"', '"why"', '"example"', '"prime"', '"formula"', '"n_c"'):
            assert secret not in blob, (slug, secret)


def test_perfect_game_pays_xp_and_levels_the_profile(user):
    session = games.start_session(user, "balance-it", random.Random(1))
    play_perfect_balance(session)
    age(session, 60)
    result = games.finish_session(session)
    assert (result["score"], result["total"], result["xp_earned"]) == (6, 6, 3 * 6 + 10)
    user.profile.refresh_from_db()
    assert user.profile.total_xp == 28
    assert result["rounds"][0]["detail"].startswith("Balanced")


def test_below_80_percent_gets_no_bonus(user):
    session = games.start_session(user, "balance-it", random.Random(1))
    for i, r in enumerate(session.rounds):
        games.submit_answer(session, i, r["private"]["coeffs"] if i < 4 else [1] * 4)
    age(session, 60)
    assert games.finish_session(session)["xp_earned"] == 3 * 4  # 4/6 correct


def test_finishing_faster_than_a_human_pays_nothing(user):
    session = games.start_session(user, "balance-it", random.Random(1))
    play_perfect_balance(session)
    result = games.finish_session(session)  # started a moment ago
    assert result["xp_earned"] == 0 and result["score"] == 6


def test_daily_cap(user):
    done = games.start_session(user, "balance-it", random.Random(2))
    GameSession.objects.filter(pk=done.pk).update(finished_at=timezone.now(), xp_awarded=140)
    session = games.start_session(user, "balance-it", random.Random(1))
    play_perfect_balance(session)
    age(session, 60)
    result = games.finish_session(session)
    assert result["xp_earned"] == 10 and result["xp_possible"] == 28 and result["daily_cap_reached"]
    assert games.game_xp_today(user) == 150


def test_answers_are_graded_once_and_rounds_are_checked(user):
    session = games.start_session(user, "spot-the-mistake", random.Random(1))
    wrong = session.rounds[0]["private"]["wrong"]
    first = games.submit_answer(session, 0, wrong)
    assert first["correct"] and not first["already_answered"]
    again = games.submit_answer(session, 0, wrong + 1)  # changing the answer afterwards changes nothing
    assert again["correct"] and again["already_answered"]
    for bad in (-1, 6, "0", None, True):
        with pytest.raises(games.GameError):
            games.submit_answer(session, bad, 0)


def test_finish_once_and_no_answers_after(user):
    session = games.start_session(user, "balance-it", random.Random(1))
    games.finish_session(session)
    with pytest.raises(games.GameError):
        games.finish_session(session)
    with pytest.raises(games.GameError):
        games.submit_answer(session, 0, [1, 1, 1])


def test_timed_game_rejects_late_answers_and_old_sessions_expire(user):
    session = games.start_session(user, "prime-or-not", random.Random(1))
    assert games.submit_answer(session, 0, True)
    age(session, 60 + games.TIMER_GRACE_S + 2)
    with pytest.raises(games.GameError, match="Time"):
        games.submit_answer(session, 1, True)
    old = games.start_session(user, "balance-it", random.Random(1))
    age(old, 3 * 3600)
    with pytest.raises(games.GameError, match="expired"):
        games.submit_answer(old, 0, [1, 1, 1])


def test_unanswered_rounds_count_as_wrong(user):
    session = games.start_session(user, "prime-or-not", random.Random(1))
    games.submit_answer(session, 0, session.rounds[0]["private"]["prime"])
    age(session, 30)
    result = games.finish_session(session)
    assert (result["score"], result["total"]) == (1, 20) and len(result["rounds"]) == 20


def test_achievements(user):
    session = games.start_session(user, "balance-it", random.Random(1))
    play_perfect_balance(session)
    age(session, 60)
    games.finish_session(session)
    slugs = set(UserAchievement.objects.filter(user_profile=user.profile).values_list("achievement__slug", flat=True))
    assert slugs == {"game_on", "perfect_round"}
    # a poor game does not repeat or add anything
    session2 = games.start_session(user, "balance-it", random.Random(2))
    games.finish_session(session2)
    assert UserAchievement.objects.filter(user_profile=user.profile).count() == 2


def test_hub_summary_reports_plays_and_best(user):
    games.finish_session(games.start_session(user, "balance-it", random.Random(1)))
    session = games.start_session(user, "balance-it", random.Random(2))
    play_perfect_balance(session)
    games.finish_session(session)
    summary = {g["slug"]: g for g in games.hub_summary(user)}
    assert summary["balance-it"]["plays"] == 2 and summary["balance-it"]["best_pct"] == 100
    assert summary["decay-chain"]["plays"] == 0 and len(summary) == len(games.GAMES)


# ---------------------------------------------------------------------------
# API and pages
# ---------------------------------------------------------------------------
@pytest.fixture
def client(user):
    c = APIClient()
    c.force_authenticate(user)
    return c


def test_api_full_game(client, user):
    assert len(client.get("/api/games/").data["games"]) == len(games.GAMES)
    started = client.post("/api/games/balance-it/start/")
    assert started.status_code == 200 and len(started.data["rounds"]) == 6
    session = GameSession.objects.get(id=started.data["session_id"])
    for i, r in enumerate(session.rounds):
        res = client.post(f"/api/games/session/{session.id}/answer/", {"round": i, "answer": r["private"]["coeffs"]}, format="json")
        assert res.status_code == 200 and res.data["correct"]
    age(session, 60)
    done = client.post(f"/api/games/session/{session.id}/finish/")
    assert done.status_code == 200 and done.data["xp_earned"] == 28
    assert client.post(f"/api/games/session/{session.id}/finish/").status_code == 400
    assert client.get("/api/games/").data["xp_today"] == 28


def test_api_errors_and_ownership(client, user):
    assert client.post("/api/games/nope/start/").status_code == 400
    assert client.post("/api/games/memory-match/start/").status_code == 400  # no flashcards yet
    started = client.post("/api/games/decay-chain/start/")
    sid = started.data["session_id"]
    assert client.post(f"/api/games/session/{sid}/answer/", {"round": 99, "answer": []}, format="json").status_code == 400
    stranger = get_user_model().objects.create_user(username="stranger", password="x-test-pass")
    other = APIClient()
    other.force_authenticate(stranger)
    assert other.post(f"/api/games/session/{sid}/answer/", {"round": 0, "answer": []}, format="json").status_code == 404
    assert other.post(f"/api/games/session/{sid}/finish/").status_code == 404
    assert APIClient().get("/api/games/").status_code in (401, 403)


def test_pages(user):
    anon = Client()
    assert anon.get("/games/").status_code == 302 and anon.get("/games/prime-or-not/").status_code == 302
    c = Client()
    c.force_login(user)
    hub = c.get("/games/")
    assert hub.status_code == 200 and "csrftoken" in hub.cookies
    play = c.get("/games/prime-or-not/")
    assert play.status_code == 200 and b"Prime or Not" in play.content
    assert c.get("/games/not-a-game/").status_code == 404


# ---------------------------------------------------------------------------
# Label the Cell
# ---------------------------------------------------------------------------
def test_every_diagram_is_valid_svg_with_all_targets_on_the_canvas():
    import xml.etree.ElementTree as ET

    for key, spec in games.DIAGRAMS.items():
        root = ET.fromstring(games._diagram_svg(spec))
        assert root.tag.endswith("svg") and root.get("viewBox") == f"0 0 {games.CANVAS_W} 320"
        assert not [e for e in root.iter() if e.tag.endswith("script")], key
        ids = [z[0] for z in spec["zones"]]
        names = [z[1] for z in spec["zones"]]
        assert ids == [str(n) for n in range(1, len(ids) + 1)] and len(set(names)) == len(names), key
        for _id, _name, x, y, side, box_y in spec["zones"]:
            assert 0 <= x + games.CELL_SHIFT <= games.CANVAS_W and 0 <= y <= 320 and 0 <= box_y <= 320, (key, _name)
            assert side in ("l", "r")
        assert spec["extra_label"] not in names  # the odd one out really is not a part of that cell


def test_boxes_on_the_same_side_do_not_overlap():
    for key, spec in games.DIAGRAMS.items():
        for side in ("l", "r"):
            ys = sorted(z[5] for z in spec["zones"] if z[4] == side)
            assert all(b - a >= 34 for a, b in zip(ys, ys[1:])), (key, side, ys)


def test_label_the_cell_rounds_hide_the_answers_and_cover_all_three_cells():
    rounds = rounds_for("label-the-cell", 3)
    assert len(rounds) == 3 and {r["public"]["title"] for r in rounds} == {"An animal cell", "A plant cell", "A bacterial cell"}
    for r in rounds:
        pub, priv = r["public"], r["private"]
        assert set(pub) == {"title", "svg", "labels", "zones"} and len(pub["labels"]) == len(pub["zones"]) + 1
        assert set(priv["answer"].values()) <= set(pub["labels"])
        assert "nucleus" not in pub["svg"].lower() and "mitochondrion" not in pub["svg"].lower()  # names are not printed on the picture


@pytest.mark.parametrize("seed", range(5))
def test_labels_are_shuffled_but_the_answer_key_is_stable(seed):
    a, b = rounds_for("label-the-cell", seed), rounds_for("label-the-cell", seed + 100)
    keyed = lambda rs: {r["public"]["title"]: r["private"]["answer"] for r in rs}
    assert keyed(a) == keyed(b)


def test_label_grading_is_all_or_nothing_and_always_shows_the_key():
    private = {"answer": {"1": "nucleus", "2": "cell membrane"}, "note": "A note."}
    ok, detail, extra = games._label_grade(private, {"1": "nucleus", "2": "cell membrane"})
    assert ok and "All 2" in detail and extra == {"answer": private["answer"]}
    ok, detail, extra = games._label_grade(private, {"1": "nucleus", "2": "cell wall"})
    assert not ok and "1 of 2" in detail and extra["answer"]["2"] == "cell membrane"
    for junk in (None, [], "nucleus", {"1": 5}, {}):
        ok, detail, _ = games._label_grade(private, junk)
        assert not ok and "0 of 2" in detail


@pytest.mark.django_db
def test_label_the_cell_through_the_api_returns_the_key_with_each_answer():
    user = get_user_model().objects.create_user(username="bio", password="x-test-pass")
    client = APIClient()
    client.force_authenticate(user)
    started = client.post("/api/games/label-the-cell/start/")
    assert started.status_code == 200 and len(started.data["rounds"]) == 3
    sid = started.data["session_id"]
    session = GameSession.objects.get(pk=sid)
    for i, r in enumerate(session.rounds):
        wrong = client.post(f"/api/games/session/{sid}/answer/", {"round": i, "answer": {}}, format="json")
        assert wrong.data["correct"] is False and wrong.data["extra"]["answer"] == r["private"]["answer"]
        again = client.post(f"/api/games/session/{sid}/answer/", {"round": i, "answer": r["private"]["answer"]}, format="json")
        assert again.data["already_answered"] and again.data["extra"]["answer"] == r["private"]["answer"]  # first answer stands


@pytest.mark.django_db
def test_a_perfect_run_earns_xp():
    user = get_user_model().objects.create_user(username="bio2", password="x-test-pass")
    client = APIClient()
    client.force_authenticate(user)
    sid = client.post("/api/games/label-the-cell/start/").data["session_id"]
    session = GameSession.objects.get(pk=sid)
    for i, r in enumerate(session.rounds):
        assert client.post(f"/api/games/session/{sid}/answer/", {"round": i, "answer": r["private"]["answer"]}, format="json").data["correct"]
    GameSession.objects.filter(pk=sid).update(started_at=timezone.now() - timedelta(minutes=2))
    done = client.post(f"/api/games/session/{sid}/finish/")
    assert done.data["score"] == 3 and done.data["xp_earned"] == 19  # 3 x 3 + 10 for 80% or better


def test_the_play_page_has_the_drag_and_drop_screen_with_a_tap_fallback():
    from pathlib import Path
    from django.conf import settings
    html = (Path(settings.BASE_DIR) / "templates" / "game_play.html").read_text(encoding="utf-8")
    assert "R['label-the-cell']" in html and "pointerdown" in html and "elementFromPoint" in html
    assert "tap a name, then tap a numbered box" in html


# ---------------------------------------------------------------------------
# Periodic Table Match
# ---------------------------------------------------------------------------
# Facts written out independently of the game's own tables, so a typo in either is caught.
KNOWN_SYMBOLS = {
    "Na": "Sodium", "K": "Potassium", "Fe": "Iron", "Cu": "Copper", "Ag": "Silver", "Au": "Gold",
    "Pb": "Lead", "Sn": "Tin", "Hg": "Mercury", "Al": "Aluminium", "S": "Sulfur", "Cl": "Chlorine",
    "Mg": "Magnesium", "Ca": "Calcium", "Zn": "Zinc", "He": "Helium", "Ne": "Neon", "Ar": "Argon",
}
KNOWN_GROUPS = {
    "Lithium": 1, "Sodium": 1, "Potassium": 1, "Beryllium": 2, "Boron": 3, "Magnesium": 2, "Calcium": 2, "Aluminium": 3, "Carbon": 4,
    "Silicon": 4, "Nitrogen": 5, "Phosphorus": 5, "Oxygen": 6, "Sulfur": 6, "Fluorine": 7, "Chlorine": 7,
    "Bromine": 7, "Iodine": 7, "Helium": 0, "Neon": 0, "Argon": 0,
}


def test_the_periodic_tables_are_chemically_correct():
    for sym, name in KNOWN_SYMBOLS.items():
        assert games.ELEMENTS[sym] == name
    for group, symbols in games.GROUPS.items():
        for sym in symbols:
            assert KNOWN_GROUPS[games.ELEMENTS[sym]] == group, sym
    assert len(set(games.ELEMENTS.values())) == len(games.ELEMENTS)  # no two symbols share a name


@pytest.mark.parametrize("seed", range(40))
def test_periodic_rounds_are_well_formed_and_every_pair_is_true(seed):
    rounds = rounds_for("periodic-match", seed)
    tiles = rounds[0]["public"]["tiles"]
    assert len(rounds) == 6 and len(tiles) == 12 and rounds[0]["public"]["prompt"]
    assert len({t["text"] for t in tiles}) == 12  # no two tiles read the same, so no tile has two answers
    by_name = {v: k for k, v in games.ELEMENTS.items()}
    for slot in range(6):
        left, right = sorted((t for t in tiles if t["pair"] == slot), key=lambda t: t["side"] != "term")
        assert left["side"] == "term" and right["side"] == "definition"
        if left["text"] in games.ELEMENTS:  # symbol -> name
            assert games.ELEMENTS[left["text"]] == right["text"]
        else:  # element -> group
            assert KNOWN_GROUPS[left["text"]] == int(right["text"].split()[1])
    assert all(r["private"] == {} for r in rounds)  # nothing to leak: the answers are the tile pairs


def test_both_modes_turn_up():
    prompts = {rounds_for("periodic-match", seed)[0]["public"]["prompt"] for seed in range(20)}
    assert len(prompts) == 2


@pytest.mark.django_db
def test_periodic_match_can_be_played_through_the_api(settings):
    user = get_user_model().objects.create_user(username="chem", password="x-test-pass")
    client = APIClient()
    client.force_authenticate(user)
    started = client.post("/api/games/periodic-match/start/")
    assert started.status_code == 200 and len(started.data["rounds"]) == 6
    sid = started.data["session_id"]
    for i in range(6):
        assert client.post(f"/api/games/session/{sid}/answer/", {"round": i, "answer": True}, format="json").data["correct"]
    GameSession.objects.filter(pk=sid).update(started_at=timezone.now() - timedelta(minutes=2))
    done = client.post(f"/api/games/session/{sid}/finish/")
    assert done.status_code == 200 and done.data["score"] == 6 and done.data["xp_earned"] == 28


def test_the_play_page_reuses_the_match_screen():
    html = (settings_dir() / "templates" / "game_play.html").read_text(encoding="utf-8")
    assert "R['periodic-match'] = R['memory-match']" in html


def settings_dir():
    from pathlib import Path
    from django.conf import settings
    return Path(settings.BASE_DIR)


# ---------------------------------------------------------------------------
# Hub grouped by subject
# ---------------------------------------------------------------------------
def test_every_game_sits_under_a_known_subject_heading():
    allowed = {"Maths", "Biology", "Chemistry", "Physics", "All subjects"}
    assert {games.subject_of(g) for g in games.GAMES} <= allowed
    assert games.subject_of(games.BY_SLUG["memory-match"]) == "All subjects"
    assert games.subject_of(games.BY_SLUG["prime-or-not"]) == "Maths"
    assert games.subject_of(games.BY_SLUG["balance-it"]) == "Chemistry"
    assert games.subject_of(games.BY_SLUG["decay-chain"]) == "Physics"


@pytest.mark.django_db
def test_hub_api_carries_the_subject_and_the_page_groups_by_it():
    from pathlib import Path
    from django.conf import settings
    user = get_user_model().objects.create_user(username="hub", password="x-test-pass")
    client = APIClient()
    client.force_authenticate(user)
    listed = client.get("/api/games/").data["games"]
    assert all(g["subject"] for g in listed)
    html = (Path(settings.BASE_DIR) / "templates" / "games_hub.html").read_text(encoding="utf-8")
    assert "bySubject" in html and "'All subjects'" in html and '<section class="group"' in html


# ---------------------------------------------------------------------------
# Sort Drop
# ---------------------------------------------------------------------------
def test_sort_sets_are_well_formed():
    from learning.data.sort_sets import SORT_SETS
    assert len({st["id"] for st in SORT_SETS}) == len(SORT_SETS)
    for st in SORT_SETS:
        cols = st["columns"]
        assert 2 <= len(cols) <= 4 and len(st["items"]) >= 16, st["id"]
        texts = [t for t, c, w in st["items"]]
        assert len(texts) == len(set(texts)), st["id"]
        assert {c for t, c, w in st["items"]} == set(range(len(cols))), st["id"]  # every column is used
        assert all(t and w.endswith(".") for t, c, w in st["items"]), st["id"]


def test_sort_drop_rounds_grade_and_never_leak():
    for seed in range(50):
        rounds = rounds_for("sort-drop", seed)
        assert 16 <= len(rounds) <= games.SORT_BLOCKS
        assert len({r["public"]["item"] for r in rounds}) == len(rounds)
        for r in rounds:
            assert set(r["public"]) == {"item", "columns", "set"}
            good, detail = games._sort_grade(r["private"], r["private"]["column"])
            assert good and r["private"]["columns"][r["private"]["column"]] in detail
            wrong = (r["private"]["column"] + 1) % len(r["public"]["columns"])
            assert not games._sort_grade(r["private"], wrong)[0]
            for bad in (None, True, "0", 1.0):
                assert not games._sort_grade(r["private"], bad)[0]


def test_sort_drop_session_scores_unanswered_blocks_as_wrong(user):
    session = games.start_session(user, "sort-drop", random.Random(3))
    for i in range(5):
        assert games.submit_answer(session, i, session.rounds[i]["private"]["column"])["correct"]
    age(session, 60)
    result = games.finish_session(session)
    assert result["score"] == 5 and result["total"] == len(session.rounds)


# ---------------------------------------------------------------------------
# Answer Gates
# ---------------------------------------------------------------------------
def make_gate_questions(count=20, with_bad=True):
    from learning.models import Lesson, MultipleChoiceOption, Question
    subject = Subject.objects.create(name="chemistry", display_name="Chemistry")
    lesson = Lesson.objects.create(topic=Topic.objects.create(subject=subject, name="Bonds", order=1), title="Bonding", content="x", order=1)
    for i in range(count):
        q = Question.objects.create(lesson=lesson, question_text=f"Question {i}?", correct_answer="Right", question_type="multiple_choice", explanation="Because.")
        for n, (text, ok) in enumerate([("Right", True), ("Wrong A", False), ("Wrong B", False), ("Wrong C", False)]):
            MultipleChoiceOption.objects.create(question=q, option_text=text, is_correct=ok, order=n)
    if with_bad:  # too long, and two right answers: both must be skipped
        long_q = Question.objects.create(lesson=lesson, question_text="Long?", correct_answer="x", question_type="multiple_choice")
        for n, ok in enumerate([True, False, False]):
            MultipleChoiceOption.objects.create(question=long_q, option_text="x" * 60, is_correct=ok, order=n)
        two = Question.objects.create(lesson=lesson, question_text="Two right?", correct_answer="x", question_type="multiple_choice")
        for n, ok in enumerate([True, True, False]):
            MultipleChoiceOption.objects.create(question=two, option_text=f"opt {n}", is_correct=ok, order=n)


def test_answer_gates_rounds_grade_and_never_leak(user):
    make_gate_questions()
    session = games.start_session(user, "answer-gates", random.Random(2))
    assert len(session.rounds) == games.GATES
    blob = json.dumps(games.public_rounds(session))
    for secret in ('"correct"', '"answer"', '"explanation"', '"private"'):
        assert secret not in blob
    for i, r in enumerate(session.rounds):
        assert len(r["public"]["options"]) == 3 and r["public"]["question"] not in ("Long?", "Two right?")
        assert r["public"]["options"][r["private"]["correct"]] == "Right"
    assert games.submit_answer(session, 0, session.rounds[0]["private"]["correct"])["correct"]
    wrong = games.submit_answer(session, 1, -1)  # a crash into a wall sends -1
    assert not wrong["correct"] and "The answer is Right." in wrong["detail"]
    for bad in (None, True, "0"):
        assert not games._gate_grade(session.rounds[2]["private"], bad)[0]


def test_answer_gates_needs_enough_questions(user):
    make_gate_questions(count=5, with_bad=False)
    with pytest.raises(games.GameError, match="enough"):
        games.start_session(user, "answer-gates", random.Random(2))


# ---------------------------------------------------------------------------
# Safe Cracker
# ---------------------------------------------------------------------------
def test_every_safe_clue_has_a_single_digit_answer():
    from learning.data.safe_clues import SAFE_CLUES
    seen = set()
    for subject, clues in SAFE_CLUES.items():
        assert len(clues) >= games.DIALS
        for question, digit, why in clues:
            assert isinstance(digit, int) and 0 <= digit <= 9 and question and why
            assert question not in seen
            seen.add(question)


def test_safe_cracker_rounds_grade_per_dial_and_never_leak(user):
    session = games.start_session(user, "safe-cracker", random.Random(3))
    assert len(session.rounds) == games.SAFES
    blob = json.dumps(games.public_rounds(session))
    for secret in ('"code"', '"whys"', '"private"'):
        assert secret not in blob
    for r in session.rounds:
        assert len(r["public"]["questions"]) == games.DIALS == len(set(r["public"]["questions"]))
    code = session.rounds[0]["private"]["code"]
    assert games.submit_answer(session, 0, code)["correct"]
    res = games.submit_answer(session, 1, [(d + 1) % 10 for d in session.rounds[1]["private"]["code"]])
    assert not res["correct"] and res["extra"] == [False, False, False]
    private = session.rounds[2]["private"]
    ok, _, dials = games._safe_grade(private, [(private["code"][0] + 1) % 10] + private["code"][1:])
    assert not ok and dials == [False, True, True]
    for bad in (None, 5, [1, 2], [1, 2, 3, 4], ["1", 2, 3], [True, 2, 3], [10, 0, 0], [-1, 0, 0]):
        assert not games._safe_grade(private, bad)[0]


def test_safe_cracker_pays_xp_for_opened_safes(user):
    session = games.start_session(user, "safe-cracker", random.Random(3))
    for i, r in enumerate(session.rounds):
        games.submit_answer(session, i, r["private"]["code"])
    age(session, 90)
    result = games.finish_session(session)
    assert result["score"] == games.SAFES and result["xp_earned"] == 3 * games.SAFES + 10
