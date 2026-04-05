"""Application URL routes."""

from django.urls import path

from geography import views

app_name = "geography"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
]
