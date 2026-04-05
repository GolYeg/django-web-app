"""Admin configuration for the geography app."""

from django.contrib import admin

from geography.models import Country, QuizAnswer, QuizAttempt, StudyCard


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    """Country editor in the Django admin."""

    list_display = ("name_ru", "capital", "region")
    list_filter = ("region",)
    prepopulated_fields = {"slug": ("name_ru",)}
    search_fields = ("name_ru", "capital", "region")


@admin.register(StudyCard)
class StudyCardAdmin(admin.ModelAdmin):
    """Study cards in the admin panel."""

    list_display = ("country_name", "capital", "is_seeded", "updated_at")
    list_filter = ("is_seeded",)
    search_fields = ("country_name", "capital")


class QuizAnswerInline(admin.TabularInline):
    """Show stored answers next to a quiz attempt."""

    model = QuizAnswer
    extra = 0
    readonly_fields = (
        "country",
        "prompt",
        "flag_snapshot",
        "selected_answer",
        "correct_answer",
        "is_correct",
    )
    can_delete = False


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    """Quiz result history in the admin panel."""

    list_display = ("quiz_type", "score", "total", "percentage", "created_at")
    list_filter = ("quiz_type",)
    readonly_fields = ("quiz_type", "score", "total", "percentage", "created_at")
    inlines = [QuizAnswerInline]
