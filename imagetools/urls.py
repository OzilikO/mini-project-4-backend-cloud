"""URLs of the image API."""

from django.urls import path

from . import views

urlpatterns = [
    # GET / -> which service and version is running (used by the CD health check)
    path("", views.service_info, name="service-info"),
    # POST /get/resolution -> {"width": ..., "height": ...} of the sent image
    path("get/resolution", views.get_resolution, name="get-resolution"),
]
