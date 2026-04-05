"""Load starter geography content into the database."""

import json
from pathlib import Path

from django.core.management.base import BaseCommand

from geography.models import Country, StudyCard


class Command(BaseCommand):
    """Seed countries and study cards from local JSON files."""

    help = "Import countries and study cards into the local database."

    def handle(self, *args, **options):
        data_dir = Path(__file__).resolve().parents[2] / "data"
        countries_path = data_dir / "countries.json"
        cards_path = data_dir / "study_cards.json"

        with countries_path.open("r", encoding="utf-8") as file_obj:
            countries = json.load(file_obj)

        with cards_path.open("r", encoding="utf-8") as file_obj:
            cards = json.load(file_obj)

        for payload in countries:
            country_values = {
                key: payload[key]
                for key in (
                    "name_ru",
                    "flag",
                    "capital",
                    "region",
                    "focus",
                    "tagline",
                    "summary",
                    "riches",
                    "culture",
                    "history",
                    "facts",
                    "sources",
                )
            }
            Country.objects.update_or_create(slug=payload["slug"], defaults=country_values)

        for payload in cards:
            StudyCard.objects.update_or_create(
                country_name=payload["country"],
                defaults={
                    "flag": payload["flag"],
                    "capital": payload["capital"],
                    "summary": payload["fact"],
                    "source_url": "https://en.wikipedia.org/",
                    "is_seeded": True,
                },
            )

        self.stdout.write(self.style.SUCCESS("GeoMentor seed data imported."))
