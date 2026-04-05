"""Views for the geography app."""

from django.views.generic import TemplateView


class HomeView(TemplateView):
    """Temporary home page while the rest of the app is under construction."""

    template_name = "home.html"
