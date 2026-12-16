"""Django settings for backend-cloud (Backend server 2).

A small image API: it receives an image from the Flutter app and returns
information about it or a converted copy. It has no database, no admin
site and no HTML pages, so only the parts of Django it needs are enabled.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# The current release, written by semantic-release (see publish/bump_version.py).
VERSION_FILE = BASE_DIR / "VERSION"
APP_VERSION = VERSION_FILE.read_text().strip() if VERSION_FILE.exists() else "unknown"

# Secrets and switches come from environment variables (set by "docker run"),
# never from the code. The default key is only good for local development.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or "dev-only-insecure-key"
DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"

# The VM is reached by its public IP address, which can change when the VM is
# restarted, so any host name is accepted. Comma-separated list to restrict.
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "*").split(",")

INSTALLED_APPS = [
    "imagetools",
]

# No sessions, logins or HTML forms -> no CSRF/session middleware is needed.
# The mobile app sends plain multipart POST requests.
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "cloudsite.urls"
WSGI_APPLICATION = "cloudsite.wsgi.application"

# This server stores nothing.
DATABASES = {}

# The PDF asks for the URLs exactly as /get/resolution and /convert/grayscale
# (no trailing slash), so Django must not redirect them to ".../".
APPEND_SLASH = False

# Uploaded images up to 10 MB.
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Europe/Istanbul"
USE_TZ = True

# Everything is printed to stdout, so "docker logs backend-cloud" shows
# every request the Flutter app sends.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "[{asctime}] {levelname} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
    },
    "loggers": {
        "imagetools": {"handlers": ["console"], "level": "INFO"},
        "django": {"handlers": ["console"], "level": "WARNING"},
    },
}
