"""A student's own note of where a lesson is in the book they use (title and pages), nothing more."""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .micro_views import _lesson
from .models import LessonBookNote

MAX_BOOK, MAX_PAGES = 80, 40


def _payload(request, note):
    mine = (LessonBookNote.objects.filter(student=request.user).exclude(book="")
            .order_by("-updated_at").values_list("book", flat=True))
    books = list(dict.fromkeys(mine))[:5]  # the student's recent books, for quick picking
    return {"book": note.book if note else "", "pages": note.pages if note else "", "my_books": books}


@api_view(["GET", "PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def book_note(request, lesson_id):
    lesson = _lesson(lesson_id)
    note = LessonBookNote.objects.filter(student=request.user, lesson=lesson).first()
    if request.method == "DELETE":
        if note:
            note.delete()
        return Response(_payload(request, None))
    if request.method == "PUT":
        book, pages = request.data.get("book", ""), request.data.get("pages", "")
        if not isinstance(book, str) or not isinstance(pages, str):
            return Response({"error": "Book and pages must be text."}, status=400)
        book, pages = " ".join(book.split()), " ".join(pages.split())
        if len(book) > MAX_BOOK or len(pages) > MAX_PAGES:
            return Response({"error": f"Keep the book name under {MAX_BOOK} characters and the pages under {MAX_PAGES}."}, status=400)
        if not book and not pages:
            if note:
                note.delete()
            return Response(_payload(request, None))
        note, _ = LessonBookNote.objects.update_or_create(student=request.user, lesson=lesson, defaults={"book": book, "pages": pages})
    return Response(_payload(request, note))
