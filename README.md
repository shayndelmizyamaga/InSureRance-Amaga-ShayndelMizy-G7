# InSureRance-Amaga-ShayndelMizy-G7
 An Insurance Literacy Learning and Analytics System for Students and Young Adults

# Proposed Technology / Platform: Python, Django, PostgreSQL/supabase

# Target Users/Beneficiaries
•	Students and Young Adults – access insurance lessons, take quizzes and assessments, and view their learning progress and insurance literacy results.
•	Administrator – manages learning content, user records, and overall system analytics.

# Project Description
InSureRance is a web-based learning and analytics system designed to help students and young adults understand basic insurance concepts through organized lessons, quizzes, real-life scenarios, an Insurance Personality Quiz, and a Scam Checker. The system records users' quiz scores, completed lessons, activities, and assessment results in a relational database.

The stored data is analyzed and presented through a dashboard where users can view their Insurance Literacy Level, learning progress, strengths, and areas that need improvement. Administrators can also manage learning content and view overall user performance and learning analytics.

# Problem Statement
Many students and young adults have limited knowledge about basic insurance concepts because insurance information can be difficult to understand and is often scattered across different sources. Because of this, users may have difficulty knowing how much they understand about insurance and which topics still need improvement.

There is also no organized way for users to track their insurance learning activities, quiz performance, and assessment results. InSureRance addresses this problem by storing learning records in one system and analyzing the data through a dashboard that helps users understand their current level of basic insurance knowledge.

# General Objective
To develop a web-based insurance literacy learning and analytics system that helps students and young adults understand basic insurance concepts and monitor their learning performance.

# Specific Objectives
1. To allow users to create and manage their accounts and personal profiles.
2. To allow the administrator to manage insurance lessons, quizzes, questions, and scenarios.
3. To record users' quiz attempts, scores, completed lessons, and assessment results in a relational database.
4. To provide insurance learning activities such as quizzes, scenario-based learning, an Insurance Personality Quiz, and a Scam Checker.
5. To calculate and display the user's Insurance Literacy Level based on completed quiz results.
6. To allow the administrator to search and filter user records, lessons, quizzes, and quiz attempts.
7. To provide users with an analytics dashboard showing their learning progress, strengths, weak areas, and quiz performance.
8. To generate summary views for the administrator showing overall user performance, lesson completion, and assessment results.



## Project Development 2 — Core Feature

### Insurance Lessons with Progress Tracking

InSureRance is a web-based insurance literacy learning system for
students and young adults.

The core feature allows administrators to create, view, update,
and delete insurance lessons. Students can browse lessons, read
educational content, and mark lessons as completed.

Student progress is saved in Supabase PostgreSQL and displayed
on the student dashboard as completed lesson counts and percentages.

## Learning tools and analytics

- **Insurance Lessons** includes nine starter topics on a fresh database. When
  upgrading an existing catalog, the migration adds missing starter lessons up to
  nine total, skips matching titles, and preserves lesson content and progress.
- **Assessments** connects multiple-choice quizzes and scenarios to lessons.
  Administrators use **Manage Assessments** to add questions, choices, and
  explanations. Students receive a saved score and answer feedback. Each activity
  or pre/post stage saves one attempt per student.
- **Pre-test and post-test** share a starter knowledge check and appear on the
  dashboard once submitted. The post-test opens after the pre-test. Once the
  first student submits either test, its questions are locked so scores remain comparable.
- **Insurance Profile Quiz** saves each student's latest educational result.
  **Scam Checker** counts selected warning signs and displays a risk level.
- **Insurance Corner** provides read-only guides to insurance basics, common
  coverage types, and official Philippine Insurance Commission resources.
- Student and admin dashboards show lesson completion and assessment results.
  Average quiz scores give each attempt equal weight. The admin lesson completion
  rate divides completed lessons by the number of possible student–lesson completions.

The starter lessons use general concepts from the [NAIC consumer guide](https://content.naic.org/consumer/how-does-insurance-work)
and refer students to the [Philippine Insurance Commission](https://site.insurance.gov.ph/faqs/)
for local consumer information.

### Upgrading a PD3 database

From `feature/remaining-functionalities`, review the pending work with
`python manage.py migrate --plan`. A database at PD3 should show these migrations:

| Migration | Effect |
| --- | --- |
| `accounts.0002_insuranceprofile` | Creates the insurance profile results table. |
| `lessons.0004_learning_assessments` | Creates quizzes, questions, and attempts, including the table queried by both dashboards. |
| `lessons.0005_add_knowledge_check` | Adds the shared pre-test and post-test questions. |
| `lessons.0006_insuranceresource` | Creates the Insurance Corner resource table. |
| `lessons.0007_add_insurance_corner_resources` | Adds starter guides and links. |
| `lessons.0008_add_starter_lessons` | Adds missing starter lessons up to nine total. |

Take a database backup before the upgrade, run `python manage.py migrate` once,
and verify with `python manage.py migrate --check`. Apply the migrations before
opening the PD4 dashboards. Use forward migrations so Django creates the tables
and constraints. The new tables start with zero quiz attempts. Both dashboards
show pending scores until students submit assessments.

### User Roles

- **Administrator:** Manages insurance lessons through the Admin Dashboard.
- **Student/Young Adult:** Views lessons and tracks personal learning progress.

### Technologies Used

- Python and Django
- Django Templates, HTML, and CSS
- Supabase PostgreSQL
- Git and GitHub

### Local Setup

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies using `pip install -r requirements.txt`.
4. Create a `.env` file containing `DJANGO_SECRET_KEY`, `DATABASE_URL`, and `DEBUG=True` for local HTTP.
5. Run `python manage.py migrate`.
6. Start the application using `python manage.py runserver`.
7. Open `http://127.0.0.1:8000/` in a browser.

### Render configuration

Use a Python 3.14 web service. Set these values in the Render environment:

| Variable | Value |
| --- | --- |
| `DJANGO_SECRET_KEY` | A generated production secret key. |
| `DATABASE_URL` | The existing Supabase PostgreSQL connection URL. Use the session pooler if the service connects over IPv4. |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | The Render hostname and any custom hostnames, comma-separated and without schemes. |
| `CSRF_TRUSTED_ORIGINS` | The corresponding HTTPS origins, comma-separated, such as `https://your-service.onrender.com`. |

Build command:

```sh
pip install -r requirements.txt && python manage.py collectstatic --noinput
```

Start command:

```sh
gunicorn insurerance.wsgi:application
```

Run `python manage.py migrate --check` against the configured database to verify
its migration state. The build and start commands leave the database schema
unchanged. Production email delivery is unconfigured.

### Core Feature Workflow

**Administrator:**
Log in → Admin Dashboard → Manage Lessons → Add/Edit/Delete Lessons

**Student:**
Log in → Student Dashboard → Insurance Lessons → Read Lesson
→ Mark as Completed → View Updated Learning Progress


## Automated Tests

Activate the virtual environment and install dependencies:

    py -m pip install -r requirements.txt

Set up your private .env with the required Django and PostgreSQL settings.

Run the automated tests:

    py manage.py test

Tests cover lesson validation, authentication, role-based access,
lesson progress ownership, duplicate prevention, and invalid requests.

Django uses a separate test database for its automated tests.

## Future Enhancements

- Badges, reward points, and achievement mechanics. PD4 tracks lesson
  completion and assessment results.
