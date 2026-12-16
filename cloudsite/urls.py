"""Root URL configuration: every URL is handled by the imagetools app."""

from django.urls import include, path

urlpatterns = [
    path("", include("imagetools.urls")),
]
