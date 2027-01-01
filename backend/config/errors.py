"""Errors that services raise. The app has a text for every code."""

# Only exceptions here: models and services import this file, and the views of
# REST framework need them to be loaded first.
from rest_framework.exceptions import APIException


class Refusal(APIException):
    """The request is correct, but the rules say no."""

    status_code = 409
    default_code = "refused"

    def __init__(self, code: str | None = None):
        super().__init__(code=code)


class TryLater(APIException):
    """A service we depend on does not answer."""

    status_code = 503
    default_code = "try_later"
