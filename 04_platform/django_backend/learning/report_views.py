from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .services import question_reports


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def report_question(request, question_id):
    try:
        question_reports.report_question(request.user, question_id, request.data.get("reason"))
    except question_reports.ReportError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response({"ok": True})
