"""Unit tests of the image API. Run with: python manage.py test"""

import io

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from PIL import Image


def make_png(width=768, height=384, color=(200, 120, 40)):
    """A small in-memory PNG, like the ones Stable Diffusion sends."""
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), color).save(buffer, format="PNG")
    return SimpleUploadedFile("painting.png", buffer.getvalue(), "image/png")


class ServiceInfoTests(SimpleTestCase):
    def test_service_info_returns_version(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"service": "backend-cloud", "version": settings.APP_VERSION},
        )


class GetResolutionTests(SimpleTestCase):
    url = "/get/resolution"

    def test_returns_width_and_height(self):
        response = self.client.post(self.url, {"image": make_png(768, 384)})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual((data["width"], data["height"]), (768, 384))
        self.assertEqual(data["resolution"], "768x384")
        self.assertEqual(data["format"], "PNG")

    def test_missing_image_is_rejected(self):
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_file_that_is_not_an_image_is_rejected(self):
        not_image = SimpleUploadedFile("notes.txt", b"hello", "text/plain")
        response = self.client.post(self.url, {"image": not_image})
        self.assertEqual(response.status_code, 400)

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)


class ConvertGrayscaleTests(SimpleTestCase):
    url = "/convert/grayscale"

    def test_returns_grayscale_png_of_same_size(self):
        response = self.client.post(self.url, {"image": make_png(768, 384)})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/png")
        self.assertEqual(response["X-Image-Resolution"], "768x384")

        gray = Image.open(io.BytesIO(response.content))
        self.assertEqual(gray.mode, "L")  # one channel = grayscale
        self.assertEqual(gray.size, (768, 384))

    def test_gray_value_uses_luminance_weights(self):
        # Pure red (255, 0, 0) -> 0.299 * 255 = 76
        response = self.client.post(self.url, {"image": make_png(4, 4, (255, 0, 0))})
        gray = Image.open(io.BytesIO(response.content))
        self.assertEqual(gray.getpixel((0, 0)), 76)

    def test_missing_image_is_rejected(self):
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, 400)

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
