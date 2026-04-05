"""Tests for the geography app."""

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from geography.models import Country, QuizAttempt, StudyCard
from geography.services import build_quiz_questions


class GeographyViewsTests(TestCase):
    """Smoke tests for public pages and forms."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_geography", verbosity=0)

    def test_public_pages_render_successfully(self):
        """Main pages should respond with HTTP 200."""
        routes = [
            reverse("geography:home"),
            reverse("geography:countries"),
            reverse("geography:study_cards"),
            reverse("geography:capitals_quiz"),
            reverse("geography:flags_quiz"),
            reverse("geography:results"),
            reverse("geography:country_detail", args=["japan"]),
        ]
        for route in routes:
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)

    def test_study_card_form_rejects_short_summary(self):
        """Study cards must stay within the expected word range."""
        payload = {
            "country_name": "Новая Зеландия",
            "flag": "🇳🇿",
            "capital": "Веллингтон",
            "summary": "слишком короткий текст " * 20,
            "source_url": "https://en.wikipedia.org/wiki/New_Zealand",
        }
        response = self.client.post(reverse("geography:study_card_create"), data=payload)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Карточка должна содержать 200-300 слов")

    def test_study_card_form_saves_valid_summary(self):
        """A valid long-form card should be stored in the database."""
        payload = {
            "country_name": "Новая Зеландия",
            "flag": "🇳🇿",
            "capital": "Веллингтон",
            "summary": " ".join(["география"] * 220),
            "source_url": "https://en.wikipedia.org/wiki/New_Zealand",
        }
        response = self.client.post(reverse("geography:study_card_create"), data=payload)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(StudyCard.objects.filter(country_name="Новая Зеландия").exists())

    def test_capitals_quiz_creates_attempt(self):
        """Submitting a quiz should create a stored attempt and answers."""
        questions = build_quiz_questions(Country.objects.all(), QuizAttempt.CAPITALS)
        payload = {
            f"capitals_{question['slug']}": question["correct_answer"]
            for question in questions
        }
        response = self.client.post(reverse("geography:capitals_quiz"), data=payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(QuizAttempt.objects.count(), 1)
        attempt = QuizAttempt.objects.get()
        self.assertEqual(attempt.score, attempt.total)
        self.assertEqual(attempt.answers.count(), attempt.total)
