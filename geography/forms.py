"""Forms used by the geography app."""

from django import forms

from geography.models import StudyCard
from geography.services import count_words


class StudyCardForm(forms.ModelForm):
    """Create and edit long-form study cards."""

    class Meta:
        model = StudyCard
        fields = ("country_name", "flag", "capital", "summary", "source_url")
        widgets = {
            "country_name": forms.TextInput(attrs={"placeholder": "Например, Япония"}),
            "flag": forms.TextInput(attrs={"placeholder": "Например, 🇯🇵"}),
            "capital": forms.TextInput(attrs={"placeholder": "Например, Токио"}),
            "summary": forms.Textarea(
                attrs={
                    "rows": 12,
                    "placeholder": (
                        "Напишите учебную карточку на 200-300 слов: география, столица, "
                        "культура, история и ключевые особенности страны."
                    ),
                }
            ),
            "source_url": forms.URLInput(attrs={"placeholder": "https://..."}),
        }

    def clean_summary(self):
        """Ensure the study card has enough detail for revision."""
        summary = " ".join(self.cleaned_data["summary"].split())
        word_count = count_words(summary)
        if word_count < 200 or word_count > 300:
            raise forms.ValidationError(
                f"Карточка должна содержать 200-300 слов. Сейчас около {word_count} слов."
            )
        return summary


# Proud code:
# One dynamic form powers both quiz pages. The fields are assembled from the question
# set at runtime, so rendering and validation stay in one place instead of being split
# across two nearly identical form classes and a pile of manual request.POST checks.
class DynamicQuizForm(forms.Form):
    """Runtime-generated quiz form for capitals and flags."""

    def __init__(self, *args, questions, quiz_type, **kwargs):
        self.questions = questions
        self.quiz_type = quiz_type
        super().__init__(*args, **kwargs)

        for question in self.questions:
            field_name = f"{self.quiz_type}_{question['slug']}"
            question["field_name"] = field_name
            self.fields[field_name] = forms.ChoiceField(
                label=question["prompt"],
                choices=[(option, option) for option in question["options"]],
                widget=forms.RadioSelect,
                error_messages={"required": "Нужно выбрать один вариант ответа."},
            )

    def clean(self):
        """Guard against tampered answers outside the offered options."""
        cleaned_data = super().clean()
        for question in self.questions:
            field_name = question["field_name"]
            selected_answer = cleaned_data.get(field_name)
            if selected_answer and selected_answer not in question["options"]:
                self.add_error(field_name, "Выбранный ответ не найден в списке вариантов.")
        return cleaned_data

    def get_answers(self):
        """Return answers keyed by country slug after validation."""
        return {
            question["slug"]: self.cleaned_data[question["field_name"]]
            for question in self.questions
        }
