"""Every error of the API is JSON with a `code`."""

from django.http import JsonResponse
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


def api_error(error: Exception, context: dict) -> Response | None:
    response = exception_handler(error, context)
    if response is None:
        return None
    if isinstance(error, ValidationError):
        response.data = {"code": "invalid", "fields": response.data}
    else:
        response.data = {"code": response.data["detail"].code}
    return response


# These answer when the request did not reach a view, or when the view crashed.


def bad_request(request, exception):
    return JsonResponse({"code": "bad_request"}, status=400)


def not_found(request, exception):
    return JsonResponse({"code": "not_found"}, status=404)


def server_error(request):
    return JsonResponse({"code": "server_error"}, status=500)
