"""Database models for the geography learning app."""

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Country(models.Model):
    """Learning material for one country."""

    slug = models.SlugField("slug", unique=True)
    name_ru = models.CharField("Название", max_length=120, unique=True)
    flag = models.CharField("Флаг", max_length=8)
    capital = models.CharField("Столица", max_length=120)
    region = models.CharField("Регион", max_length=120, db_index=True)
    focus = models.CharField("Фокус изучения", max_length=255)
    tagline = models.CharField("Краткое описание", max_length=255)
    summary = models.TextField("Кратко о стране")
    riches = models.TextField("Чем страна богата")
    culture = models.TextField("Культура")
    history = models.TextField("История")
    facts = models.JSONField("Факты", default=list, blank=True)
    sources = models.JSONField("Источники", default=list, blank=True)

    class Meta:
        ordering = ["name_ru"]
        verbose_name = "Страна"
        verbose_name_plural = "Страны"

    def __str__(self):
        return self.name_ru

    def get_absolute_url(self):
        """Return the country detail URL for templates and admin."""
        return reverse("geography:country_detail", args=[self.slug])


class StudyCard(models.Model):
    """Long-form revision card used for self-study."""

    country_name = models.CharField("Страна", max_length=120, unique=True)
    flag = models.CharField("Флаг", max_length=8)
    capital = models.CharField("Столица", max_length=120)
    summary = models.TextField("Текст карточки")
    source_url = models.URLField("Источник", blank=True)
    is_seeded = models.BooleanField("Системная карточка", default=False)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        ordering = ["country_name"]
        verbose_name = "Карточка"
        verbose_name_plural = "Карточки"

    def __str__(self):
        return self.country_name


class QuizAttempt(models.Model):
    """One completed quiz session."""

    CAPITALS = "capitals"
    FLAGS = "flags"
    QUIZ_CHOICES = [
        (CAPITALS, "Квиз по столицам"),
        (FLAGS, "Квиз по флагам"),
    ]

    quiz_type = models.CharField("Тип квиза", max_length=20, choices=QUIZ_CHOICES)
    score = models.PositiveSmallIntegerField("Правильных ответов")
    total = models.PositiveSmallIntegerField("Всего вопросов")
    percentage = models.PositiveSmallIntegerField(
        "Процент",
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    created_at = models.DateTimeField("Дата", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Попытка квиза"
        verbose_name_plural = "Попытки квизов"

    def __str__(self):
        return f"{self.get_quiz_type_display()} ({self.score}/{self.total})"


class QuizAnswer(models.Model):
    """A stored answer for a single country inside a quiz attempt."""

    attempt = models.ForeignKey(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name="answers",
        verbose_name="Попытка",
    )
    country = models.ForeignKey(
        Country,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="quiz_answers",
        verbose_name="Страна",
    )
    prompt = models.CharField("Вопрос", max_length=255)
    flag_snapshot = models.CharField("Флаг", max_length=8, blank=True)
    selected_answer = models.CharField("Ответ пользователя", max_length=120)
    correct_answer = models.CharField("Правильный ответ", max_length=120)
    is_correct = models.BooleanField("Верно")

    class Meta:
        verbose_name = "Ответ квиза"
        verbose_name_plural = "Ответы квиза"

    def __str__(self):
        return self.prompt
