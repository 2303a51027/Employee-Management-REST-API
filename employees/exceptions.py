"""Consistent JSON error responses."""

from django.http import JsonResponse
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """
    Wrap DRF errors in a consistent shape:
    {"status_code": 400, "errors": {...field errors or detail...}}
    """
    response = exception_handler(exc, context)
    if response is not None:
        response.data = {"status_code": response.status_code, "errors": response.data}
    return response


def json_404(request, exception=None):
    return JsonResponse({"status_code": 404, "errors": {"detail": "Endpoint not found."}}, status=404)


def json_500(request):
    return JsonResponse({"status_code": 500, "errors": {"detail": "Internal server error."}}, status=500)
