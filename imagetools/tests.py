"""Unit tests of the image API. Run with: python manage.py test"""

from django.conf import settings
from django.test import SimpleTestCase


class ServiceInfoTests(SimpleTestCase):
    def test_service_info_returns_version(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"service": "backend-cloud", "version": settings.APP_VERSION},
        )
