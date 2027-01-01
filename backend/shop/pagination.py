from rest_framework.exceptions import NotFound
from rest_framework.pagination import CursorPagination


class OrderPagination(CursorPagination):
    page_size = 20
    ordering = "-id"

    def decode_cursor(self, request):
        cursor = super().decode_cursor(request)
        # REST framework gives the position to the database as it came.
        if cursor and cursor.position:
            try:
                int(cursor.position)
            except ValueError as error:
                raise NotFound from error
        return cursor

    def encode_cursor(self, cursor):
        """The app adds /api/ itself, so `next` is "orders/?cursor=...", not a full link."""
        return super().encode_cursor(cursor).partition("/api/")[2]
