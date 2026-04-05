"""Application URL routes."""

from django.urls import path

from geography import views

app_name = "geography"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("countries/", views.CountryListView.as_view(), name="countries"),
    path("countries/<slug:slug>/", views.CountryDetailView.as_view(), name="country_detail"),
    path("study-cards/", views.StudyCardListView.as_view(), name="study_cards"),
    path("study-cards/new/", views.StudyCardCreateView.as_view(), name="study_card_create"),
    path("study-cards/<int:pk>/edit/", views.StudyCardUpdateView.as_view(), name="study_card_edit"),
    path("quiz/capitals/", views.CapitalsQuizView.as_view(), name="capitals_quiz"),
    path("quiz/flags/", views.FlagsQuizView.as_view(), name="flags_quiz"),
    path("results/", views.QuizResultsView.as_view(), name="results"),
    path("results/<int:pk>/", views.QuizResultDetailView.as_view(), name="result_detail"),
]
