"""Views for the geography app."""

from django.contrib import messages
from django.db import transaction
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DetailView,
    FormView,
    ListView,
    TemplateView,
    UpdateView,
)

from geography.forms import DynamicQuizForm, StudyCardForm
from geography.models import Country, QuizAnswer, QuizAttempt, StudyCard
from geography.services import build_progress_insights, build_quiz_questions


class HomeView(TemplateView):
    """Landing page with quick stats and adaptive study hints."""

    template_name = "geography/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        countries = list(Country.objects.all())
        attempts = list(
            QuizAttempt.objects.prefetch_related("answers", "answers__country")[:6]
        )
        context.update(
            {
                "featured_countries": countries[:3],
                "recent_attempts": attempts[:4],
                "summary_stats": {
                    "countries": len(countries),
                    "cards": StudyCard.objects.count(),
                    "attempts": QuizAttempt.objects.count(),
                    "best_score": max(
                        (attempt.percentage for attempt in attempts), default=0
                    ),
                },
                "insights": build_progress_insights(countries, attempts),
            }
        )
        return context


class CountryListView(ListView):
    """Catalog of countries with region filter and search."""

    template_name = "geography/country_list.html"
    context_object_name = "countries"

    def get_queryset(self):
        queryset = Country.objects.all()
        region = self.request.GET.get("region", "").strip()
        query = self.request.GET.get("q", "").strip()
        if region:
            queryset = queryset.filter(region=region)
        if query:
            queryset = queryset.filter(name_ru__icontains=query)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        regions = Country.objects.values_list("region", flat=True).distinct().order_by(
            "region"
        )
        context["regions"] = regions
        context["active_region"] = self.request.GET.get("region", "").strip()
        context["query"] = self.request.GET.get("q", "").strip()
        return context


class CountryDetailView(DetailView):
    """Detailed country page."""

    model = Country
    slug_field = "slug"
    slug_url_kwarg = "slug"
    template_name = "geography/country_detail.html"
    context_object_name = "country"


class StudyCardListView(ListView):
    """List of long-form study cards."""

    model = StudyCard
    template_name = "geography/studycard_list.html"
    context_object_name = "cards"


class StudyCardCreateView(CreateView):
    """Create a new study card."""

    model = StudyCard
    form_class = StudyCardForm
    template_name = "geography/studycard_form.html"
    success_url = reverse_lazy("geography:study_cards")
    extra_context = {
        "page_title": "Новая учебная карточка",
        "submit_label": "Сохранить карточку",
    }

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Карточка сохранена и добавлена в ваш набор.")
        return response


class StudyCardUpdateView(UpdateView):
    """Edit an existing study card."""

    model = StudyCard
    form_class = StudyCardForm
    template_name = "geography/studycard_form.html"
    success_url = reverse_lazy("geography:study_cards")
    extra_context = {
        "page_title": "Редактирование карточки",
        "submit_label": "Обновить карточку",
    }

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Карточка обновлена.")
        return response


class QuizResultsView(ListView):
    """History of completed quiz attempts."""

    model = QuizAttempt
    template_name = "geography/result_list.html"
    context_object_name = "attempts"

    def get_queryset(self):
        return QuizAttempt.objects.prefetch_related("answers").all()


class QuizResultDetailView(DetailView):
    """Detailed breakdown for one quiz attempt."""

    model = QuizAttempt
    template_name = "geography/result_detail.html"
    context_object_name = "attempt"

    def get_queryset(self):
        return QuizAttempt.objects.prefetch_related("answers", "answers__country")


class BaseQuizView(FormView):
    """Shared logic for both quiz modes."""

    form_class = DynamicQuizForm
    template_name = "geography/quiz.html"
    quiz_type = None
    page_title = ""
    page_intro = ""

    def dispatch(self, request, *args, **kwargs):
        if self.quiz_type not in {QuizAttempt.CAPITALS, QuizAttempt.FLAGS}:
            raise Http404("Quiz mode is not configured.")
        return super().dispatch(request, *args, **kwargs)

    def get_questions(self):
        """Return deterministic questions for the current quiz."""
        return build_quiz_questions(Country.objects.all(), self.quiz_type)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["questions"] = self.get_questions()
        kwargs["quiz_type"] = self.quiz_type
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        form = context["form"]
        context["title"] = self.page_title
        context["intro"] = self.page_intro
        context["quiz_mode"] = self.quiz_type
        context["question_cards"] = [
            {**question, "field": form[question["field_name"]]}
            for question in form.questions
        ]
        return context

    def form_valid(self, form):
        questions = form.questions
        answers = form.get_answers()
        with transaction.atomic():
            score = sum(
                1
                for question in questions
                if answers[question["slug"]] == question["correct_answer"]
            )
            attempt = QuizAttempt.objects.create(
                quiz_type=self.quiz_type,
                score=score,
                total=len(questions),
                percentage=round(score / len(questions) * 100),
            )
            for question in questions:
                QuizAnswer.objects.create(
                    attempt=attempt,
                    country=question["country"],
                    prompt=question["prompt"],
                    flag_snapshot=(
                        question["flag"] if self.quiz_type == QuizAttempt.FLAGS else ""
                    ),
                    selected_answer=answers[question["slug"]],
                    correct_answer=question["correct_answer"],
                    is_correct=answers[question["slug"]] == question["correct_answer"],
                )

        messages.success(self.request, "Результат квиза сохранен в истории попыток.")
        return redirect(reverse("geography:result_detail", args=[attempt.pk]))


class CapitalsQuizView(BaseQuizView):
    """Quiz about country capitals."""

    quiz_type = QuizAttempt.CAPITALS
    page_title = "Квиз по столицам"
    page_intro = "Проверьте, насколько хорошо вы знаете столицы разных стран."


class FlagsQuizView(BaseQuizView):
    """Quiz about country flags."""

    quiz_type = QuizAttempt.FLAGS
    page_title = "Квиз по флагам"
    page_intro = "Определите страну по флагу и закрепите визуальные ассоциации."
