"""Views of the image API (Backend server 2).

The Flutter app sends the painted image as multipart/form-data, in a file
field called "image" (like an HTML <input type="file" name="image">).
"""

import io
import logging

from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_GET, require_POST
from PIL import Image, ImageOps, UnidentifiedImageError

# Messages from this logger appear in "docker logs backend-cloud".
logger = logging.getLogger(__name__)


def read_uploaded_image(request):
    """Return (image, None) for a valid upload, or (None, error response)."""
    upload = request.FILES.get("image")
    if upload is None:
        return None, JsonResponse(
            {"error": 'Send the image as a file field named "image".'}, status=400
        )
    try:
        image = Image.open(upload)
        image.load()  # decode now, so a broken file fails here and not later
    except (UnidentifiedImageError, OSError):
        return None, JsonResponse(
            {"error": "The file is not a valid image."}, status=400
        )
    return image, None


def client_ip(request):
    """IP address of the phone that sent the request (for the logs)."""
    return request.META.get("REMOTE_ADDR", "unknown")


@require_GET
def service_info(request):
    """GET / -> name and version of the running server."""
    return JsonResponse({"service": "backend-cloud", "version": settings.APP_VERSION})


@require_POST
def get_resolution(request):
    """POST /get/resolution -> width and height of the uploaded image."""
    image, error = read_uploaded_image(request)
    if error:
        logger.warning("resolution request from %s rejected", client_ip(request))
        return error

    width, height = image.size
    logger.info(
        "resolution request from %s: %dx%d %s image",
        client_ip(request),
        width,
        height,
        image.format,
    )
    return JsonResponse(
        {
            "width": width,
            "height": height,
            "resolution": f"{width}x{height}",
            "format": image.format,
            "mode": image.mode,
        }
    )


@require_POST
def convert_grayscale(request):
    """POST /convert/grayscale -> the uploaded image in grayscale, as a PNG file."""
    image, error = read_uploaded_image(request)
    if error:
        logger.warning("grayscale request from %s rejected", client_ip(request))
        return error

    # ImageOps.grayscale converts RGB to one luminance channel ("L" mode):
    # L = 0.299 R + 0.587 G + 0.114 B
    gray = ImageOps.grayscale(image)
    buffer = io.BytesIO()
    gray.save(buffer, format="PNG")

    width, height = gray.size
    logger.info(
        "grayscale request from %s: %dx%d %s image -> %d byte PNG",
        client_ip(request),
        width,
        height,
        image.format,
        buffer.tell(),
    )
    response = HttpResponse(buffer.getvalue(), content_type="image/png")
    # The size is also sent in a header, so the app can show it without
    # decoding the image.
    response["X-Image-Resolution"] = f"{width}x{height}"
    return response
