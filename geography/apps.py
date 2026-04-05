"""Application configuration for the geography app."""

from django.apps import AppConfig


class GeographyConfig(AppConfig):
    """Register the geography app with Django."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "geography"
