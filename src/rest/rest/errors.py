import logging

from pymongo.errors import ConnectionFailure
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def handle_error(exc, context):
    """Send every API error as {"error": "..."}; a database that can't be reached is a 503."""
    if isinstance(exc, ConnectionFailure):
        logger.exception("Database unreachable")
        return Response(
            {"error": "Could not reach the database. Please try again later."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    response = exception_handler(exc, context)
    if response is not None and "detail" in response.data:
        response.data = {"error": response.data["detail"]}
    return response
