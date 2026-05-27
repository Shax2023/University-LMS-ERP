# University LMS

A full university Learning Management & ERP system built with Django + MySQL.

## Run & Operate

- **Start server**: "University LMS" workflow (gunicorn on port 8000)
- **Migrations**: `cd university_lms && python manage.py migrate`
- **Create superuser**: `cd university_lms && python manage.py createsuperuser`
- **Collect static**: `cd university_lms && python manage.py collectstatic --noinput`
- **Access the app**: open port 8000 in the Replit webview

## Default Admin Credentials

- **Login ID**: `admin`
- **Password**: `Admin@12345`
- **Role**: super_admin

## Stack

- Python 3.11 + Django 5 + Django REST Framework
- MySQL (external, credentials via Replit Secrets)
- Bootstrap 5 + HTMX + KaTeX
- Celery + Redis (background tasks)
- Gunicorn (WSGI server, port 8000)
- Whitenoise (static files)

## Where things live

- `university_lms/` — Django project root
- `university_lms/config/settings.py` — main settings (DB, apps, static, i18n)
- `university_lms/config/urls.py` — root URL routing
- `university_lms/accounts/models.py` — custom User model (AUTH_USER_MODEL)
- `university_lms/templates/` — all HTML templates
- `university_lms/static/css/main.css` — custom design system
- `university_lms/static/js/main.js` — JS helpers (theme, KaTeX, exam timer)

## Apps

| App | Purpose |
|---|---|
| `accounts` | Users, roles, audit log, faculties, groups, login history |
| `students` | Student profiles, attendance |
| `teachers` | Teacher profiles |
| `tutors` | Tutor profiles |
| `courses` | Courses, subjects, materials, enrollments |
| `exams` | Tests, questions, answers, attempts (MCQ, formula, file) |
| `schedules` | Class schedules |
| `livestream` | Jitsi Meet live classes |
| `notifications` | In-app notifications + Telegram bot |
| `dashboard` | Role-based dashboards |

## Roles

- `super_admin` — full access, user/faculty/group management
- `main_admin` — admin with scoped permissions
- `teacher` — course and exam management
- `tutor` — student support, password resets
- `student` — learning, exams, schedules

## Environment Secrets

- `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`
- `SESSION_SECRET` — Django SECRET_KEY
- `TELEGRAM_BOT_TOKEN` — optional, for notifications

## Architecture decisions

- Custom `AUTH_USER_MODEL = 'accounts.User'` with `student_id` as login field (not email/username)
- Multilingual: uz/ru/en via Django i18n (gettext_lazy throughout)
- Dark/light theme via Bootstrap 5 `data-bs-theme` on `<html>` (persisted in localStorage)
- Exam formula questions use SymPy for symbolic math equivalence checking
- Password reset flow: student requests → tutor Telegram notification → admin approves

## Gotchas

- MySQL server must allow connections from this Replit IP (currently `8.231.101.157`)
- Run `makemigrations` before `migrate` when adding new model fields
- Static files served by Whitenoise — run `collectstatic` after any CSS/JS change
- Gunicorn workers=2 to stay within memory limits
- The Django app lives at `university_lms/` (not in `artifacts/`) — it runs via the "University LMS" workflow

## User preferences

- Stack: Django + MySQL + Bootstrap 5 + HTMX + KaTeX + Celery + Telegram bot
- No React — server-side rendering only
- Custom admin dashboard (not Django admin)
- Multilingual: uz/ru/en
- Dark/light theme toggle
- Jitsi Meet for live classes
