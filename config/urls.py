"""Root URL configuration."""

from django.contrib import admin
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path("admin/", admin.site.urls),
    # POST username + password -> returns {"token": "..."}
    path("api/auth/token/", obtain_auth_token, name="api-token"),
    path("api/", include("employees.urls")),
]

# JSON error responses for unknown URLs and server errors
handler404 = "employees.exceptions.json_404"
handler500 = "employees.exceptions.json_500"
