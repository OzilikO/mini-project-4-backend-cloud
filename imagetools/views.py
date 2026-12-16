"""Views of the image API (Backend server 2)."""

import logging

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_GET

# Messages from this logger appear in "docker logs backend-cloud".
logger = logging.getLogger(__name__)


@require_GET
def service_info(request):
    """GET / -> name and version of the running server."""
    return JsonResponse({"service": "backend-cloud", "version": settings.APP_VERSION})
