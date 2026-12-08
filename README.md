# InSureRance-Amaga-ShayndelMizy-G7

An Insurance Literacy Learning and Analytics System for Students and Young Adults

## Technology / Platform

Python, Django, HTML, CSS, JavaScript, PostgreSQL (Supabase), and Render.

## Target Users / Beneficiaries

- **Students and Young Adults** – Access insurance lessons, take quizzes and assessments, and monitor their learning progress.
- **Administrator** – Manages learning content, assessments, educational resources, and overall system analytics.

## Project Description

InSureRance is a web-based learning and analytics system designed to help students and young adults understand basic insurance concepts through organized lessons, quizzes, real-life scenarios, an Insurance Profile Quiz, Insurance Corner, and a Scam Checker.

The system records users' quiz scores, completed lessons, insurance profile results, and assessment results in a relational database.

The stored data is analyzed and presented through dashboards where users can view their learning progress and assessment performance. Administrators can also manage learning content and view overall user performance and learning analytics.

## Problem Statement

Many students and young adults have limited knowledge about basic insurance concepts because insurance information can be difficult to understand and is often scattered across different sources.

There is also a need for an organized way for users to track their insurance learning activities, quiz performance, and assessment results. InSureRance addresses this problem by storing learning records in one system and presenting learning progress through analytics dashboards.

## General Objective

To develop a web-based insurance literacy learning and analytics system that helps students and young adults understand basic insurance concepts and monitor their learning performance.

## Specific Objectives

1. To allow users to create and manage their accounts and personal profiles.
2. To allow administrators to manage insurance lessons, assessments, questions, scenarios, and educational resources.
3. To record users' quiz attempts, scores, completed lessons, and assessment results in a relational database.
4. To provide insurance learning activities such as quizzes, scenario-based learning, an Insurance Profile Quiz, and a Scam Checker.
5. To provide pre-test and post-test assessments for comparing insurance knowledge.
6. To provide educational insurance information and reference links through Insurance Corner.
7. To provide users with an analytics dashboard showing their learning progress and assessment performance.
8. To generate summary views for administrators showing overall user performance, lesson completion, and assessment results.

## Project Development 1 — Account Feature

The account management module allows users to register, log in, manage their profiles, and log out.

The module includes:

- Username and email validation
- Password confirmation and secure password hashing
- Session-based authentication
- Role-based access control
- Protected application pages

## Project Development 2 — Core Feature

### Insurance Lessons with Progress Tracking

The core feature allows administrators to create, view, update, and delete insurance lessons. Students can browse lessons, read educational content, and mark lessons as completed.

Student progress is saved in Supabase PostgreSQL and displayed on the student dashboard as completed lesson counts and percentages.

### Core Feature Workflow

**Administrator:**

Log in → Admin Dashboard → Manage Lessons → Add/Edit/Delete Lessons

**Student:**

Log in → Student Dashboard → Insurance Lessons → Read Lesson → Mark as Completed → View Updated Learning Progress

## Project Development 3 — Hardening of Core Features

The system was improved to ensure security, reliability, and data integrity.

- **Validation and Error Handling** – Server-side input validation, appropriate success and error messages, and controlled handling of invalid requests.
- **Security and Access Control** – Authentication, role-based authorization, CSRF protection, and personal record ownership.
- **Business Rules and Data Integrity** – Prevention of duplicate lesson completion records and enforcement of database constraints.
- **Custom Error Page** – Provides a custom 404 page for invalid URLs.
- **Automated Testing** – Tests for authentication, lesson management, progress tracking, validation, and unauthorized access.

## Learning Tools and Analytics

- **Insurance Lessons** – Includes nine starter lessons on a fresh database. Migrations add missing starter lessons while preserving existing lesson content and progress.
- **Assessments** – Provides multiple-choice quizzes and scenarios connected to lessons. Administrators can manage assessment questions, choices, and explanations.
- **Pre-test and Post-test** – Uses shared knowledge-check questions. The post-test becomes available after completing the pre-test. Questions are locked through the assessment management interface after the first saved submission.
- **Insurance Profile Quiz** – Saves each student's latest educational result based on predefined scoring rules.
- **Scam Checker** – Evaluates selected warning signs and displays an educational risk level.
- **Insurance Corner** – Provides published guides to insurance basics, common insurance types, and external educational resources. Administrators can manage resource content and publication status.
- **Student and Admin Dashboards** – Display lesson completion and assessment statistics.

Each student may have one saved attempt per quiz and assessment stage. Average assessment scores give each attempt equal weight. The admin lesson completion rate divides completed student–lesson records by the number of possible student–lesson completions.

The starter lessons use general concepts from the [NAIC Consumer Guide](https://content.naic.org/consumer/how-does-insurance-work) and refer students to the [Philippine Insurance Commission](https://site.insurance.gov.ph/faqs/) for local consumer information.

## User Roles

- **Administrator:** Manages insurance lessons, assessments, educational resources, and overall learning analytics.
- **Student/Young Adult:** Accesses learning materials, completes lessons and assessments, and tracks personal learning progress.

## Technologies Used

- Python and Django
- Django Templates, HTML, CSS, and JavaScript
- Supabase PostgreSQL
- Render, Gunicorn, and WhiteNoise
- Git and GitHub

## Database Migrations

The following migrations extend the PD3 database to support additional learning features:

| Migration | Effect |
| --- | --- |
| `accounts.0002_insuranceprofile` | Creates the insurance profile results table. |
| `lessons.0004_learning_assessments` | Creates quizzes, questions, and attempts. |
| `lessons.0005_add_knowledge_check` | Adds shared pre-test and post-test questions. |
| `lessons.0006_insuranceresource` | Creates the Insurance Corner resource table. |
| `lessons.0007_add_insurance_corner_resources` | Adds starter guides and links. |
| `lessons.0008_add_starter_lessons` | Adds missing starter lessons up to nine total. |


## Project Development 4 — Deployment

InSureRance is deployed online using Render as its hosting platform and Supabase PostgreSQL as its production database.

### Deployment Link

https://insurerance-amaga-shayndelmizy-g7.onrender.com

### Test Accounts

The following test accounts are provided for academic evaluation and system demonstration purposes only.

| Role | Username | Password |
| --- | --- | --- |
| Administrator | admin | `P@ssw0rd!` |
| User | student | `stud_P@ssw0rd!` |

### Deployment Steps

1. Prepared the Django application for production deployment.
2. Configured Supabase PostgreSQL as the hosted database.
3. Configured Gunicorn and WhiteNoise for production hosting and static files.
4. Set `DEBUG=False` and configured the required environment variables, allowed hosts, and trusted CSRF origins.
5. Applied the required database migrations to Supabase PostgreSQL.
6. Connected the GitHub repository to Render and configured deployment from the `main` branch.
7. Configured the build and start commands.
8. Prepared test accounts and sample learning data for system evaluation.

### Render Configuration

Python 3.14 Web Service

| Environment Variable | Configuration |
| --- | --- |
| `DJANGO_SECRET_KEY` | Private production secret key |
| `DATABASE_URL` | Supabase PostgreSQL connection URL |
| `DEBUG` | False |
| `ALLOWED_HOSTS` | insurerance-amaga-shayndelmizy-g7.onrender.com |
| `CSRF_TRUSTED_ORIGINS` | https://insurerance-amaga-shayndelmizy-g7.onrender.com |

Secret keys and database credentials are stored privately as environment variables and are not included in the repository.

**Build Command:**

    pip install -r requirements.txt && python manage.py collectstatic --noinput

**Start Command:**

    gunicorn insurerance.wsgi:application

**Database Migration Verification:**

    python manage.py migrate --check

Database migrations are applied separately. The build and start commands leave the database schema unchanged. Production email delivery is unconfigured.

**Hosting Limitation:** Render's free hosting service may become inactive when unused, resulting in a slower initial loading time.

## Automated Tests

Activate the virtual environment and install dependencies:

    py -m pip install -r requirements.txt

Configure the required private Django and PostgreSQL environment variables.

Run the automated tests:

    py manage.py test

Tests cover authentication, role-based access, lesson validation, progress ownership, duplicate prevention, assessment submissions, pre-test and post-test sequencing, dashboard statistics, insurance profiles, resource publication, and Scam Checker validation.

Django uses a separate test database for automated testing.

## Final Software Requirements Specification

The Final SRS is available in the `docs/` directory.

[View InSureRance Final SRS (PDF)](docs/InSureRance-Amaga-ShayndelMizy-G7-SRS.pdf)

## Future Enhancements

- Badges, reward points, and achievement mechanics.
- Insurance Literacy Level classification.
- Dedicated insurance topic management.
- More detailed learning analytics and topic-level recommendations.
- Expanded administrator search and filtering.
- Additional learning materials and assessment formats.
- Accessibility improvements.