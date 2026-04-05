"""Helper functions used by views and forms."""

from __future__ import annotations

import random
from collections import Counter
from typing import Dict, Iterable, List

from geography.models import Country, QuizAttempt


def count_words(text: str) -> int:
    """Return a simple whitespace-based word count."""
    return len(text.split())


def build_quiz_questions(countries: Iterable[Country], quiz_type: str) -> List[Dict[str, object]]:
    """Build a stable set of quiz questions for the requested mode."""
    countries = list(countries)
    if quiz_type == QuizAttempt.CAPITALS:
        answer_pool = [country.capital for country in countries]
    else:
        answer_pool = [country.name_ru for country in countries]

    questions = []
    for country in countries:
        correct_answer = country.capital if quiz_type == QuizAttempt.CAPITALS else country.name_ru
        distractors = [item for item in answer_pool if item != correct_answer]
        generator = random.Random(f"{quiz_type}-{country.slug}")
        options = generator.sample(distractors, 3)
        options.append(correct_answer)
        generator.shuffle(options)
        questions.append(
            {
                "slug": country.slug,
                "prompt": (
                    f"Какая столица у страны {country.name_ru}?"
                    if quiz_type == QuizAttempt.CAPITALS
                    else "Выберите страну по флагу"
                ),
                "subtitle": country.tagline,
                "flag": country.flag,
                "correct_answer": correct_answer,
                "options": options,
                "country": country,
            }
        )
    return questions


# Proud code:
# Instead of showing a static list of "recommended countries", we derive study hints
# from the student's own quiz mistakes. This keeps the home page personal without
# introducing a separate analytics table or background task.
def build_progress_insights(countries: Iterable[Country], attempts: Iterable[QuizAttempt]):
    """Build lightweight study recommendations from stored quiz attempts."""
    countries_by_name = {country.name_ru: country for country in countries}
    miss_counter: Counter[str] = Counter()
    mode_counter: Counter[str] = Counter()

    for attempt in attempts:
        if attempt.percentage < 70:
            mode_counter[attempt.quiz_type] += 1
        for answer in attempt.answers.all():
            if not answer.is_correct and answer.correct_answer in countries_by_name:
                miss_counter[answer.correct_answer] += 1

    weakest = []
    for country_name, misses in miss_counter.most_common(3):
        country = countries_by_name[country_name]
        weakest.append(
            {
                "name": country.name_ru,
                "slug": country.slug,
                "flag": country.flag,
                "misses": misses,
                "capital": country.capital,
            }
        )

    if mode_counter:
        suggested_mode = mode_counter.most_common(1)[0][0]
    else:
        suggested_mode = QuizAttempt.CAPITALS

    return {
        "weakest_countries": weakest,
        "suggested_mode": suggested_mode,
    }
