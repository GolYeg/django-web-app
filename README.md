# GeoMentor

GeoMentor is a Django web application for studying world geography.
It combines short country guides, long-form study cards, quizzes about capitals and flags, and a saved results history.

## Project idea

The project is built around geography.
A student can open a catalog of countries, read short educational summaries, revise study cards, and test knowledge with quizzes.

## What is implemented

- Home page with statistics and adaptive study recommendations
- Country catalog with search and region filter
- Detailed country pages with culture, history, facts, and sources
- Study cards page with long revision cards
- Form for creating study cards
- Form for editing study cards
- Quiz about capitals
- Quiz about flags
- Results list page
- Detailed result page for each quiz attempt

## Stack

- Python 3.11 in local virtual environment
- Django 4.2
- SQLite
- Django templates
- Custom CSS
- pylint + pylint-django

## Data

The application starts with:

- 16 countries in the learning catalog
- 16 long study cards based on encyclopedia-style sources
- SQLite as the main storage for countries, cards, and quiz attempts

Starter content is loaded through the management command:

```bash
python manage.py seed_geography
```

## Project structure

```text
django-web-app/
├── config/
├── geography/
│   ├── data/
│   ├── management/commands/
│   ├── migrations/
│   ├── forms.py
│   ├── models.py
│   ├── services.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── static/css/
├── templates/
│   ├── base.html
│   └── geography/
├── manage.py
├── requirements.txt
└── README.md
```

## Local setup

1. Create a virtual environment:

```bash
python3 -m venv .venv
```

2. Activate it:

```bash
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Apply migrations:

```bash
python manage.py migrate
```

5. Load starter data:

```bash
python manage.py seed_geography
```

6. Run the server on a safe local port:

```bash
python manage.py runserver 127.0.0.1:5002
```

7. Open the app in the browser:

```text
http://127.0.0.1:5002/
```

## Quality checks

Run tests:

```bash
python manage.py test
```

Run pylint:

```bash
PYLINTHOME=.pylint_cache pylint config geography --rcfile=.pylintrc
```

During development the Django code was checked with:

- `python manage.py test`
- `pylint config geography --rcfile=.pylintrc`

## Sources

The country summaries and long study cards were prepared from open encyclopedia sources, primarily Wikipedia pages for the included countries.
The public country pages also display source links directly in the interface.
