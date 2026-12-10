"""
Which questions a student may be served.

QUESTION_GATE (a setting, read on every call) is one of:
  off       every active question is served (how it worked before the gate)
  checked   only questions whose automatic checks passed, or that a person verified
  verified  only questions a person verified

Questions that are unverified, need review or were rejected are never served once the gate is on.
Teacher tools (admin, verify_questions, approve_questions) must not use these helpers.
"""
from django.conf import settings

ALLOWED = {"off": None, "checked": ("checked", "verified"), "verified": ("verified",)}


def _statuses():
    mode = getattr(settings, "QUESTION_GATE", "off")
    if mode not in ALLOWED:
        raise ValueError(f"QUESTION_GATE must be one of {sorted(ALLOWED)}, not {mode!r}")
    return ALLOWED[mode]


def servable(queryset):
    """A queryset (or manager) of questions, narrowed to the ones that may be served."""
    queryset = queryset.all()
    statuses = _statuses()
    return queryset if statuses is None else queryset.filter(verification_status__in=statuses)


def servable_kw(prefix=""):
    """Filter keywords for a related lookup, e.g. Lesson.objects.filter(questions__is_active=True, **servable_kw("questions__")).
    Pass them in the same filter() call so one question has to satisfy both conditions."""
    statuses = _statuses()
    return {} if statuses is None else {f"{prefix}verification_status__in": statuses}
