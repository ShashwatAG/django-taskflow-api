# TaskFlow API

I built TaskFlow to get practical experience with Django and Django REST Framework. It is a small task management backend: a user can create an account, log in, and manage their own tasks through REST APIs.

I kept the first version focused on the backend instead of adding a frontend. That makes it easier to understand the request flow, serializers, permissions, database queries, and authentication.

## What it can do

- Register a user and get JWT tokens by logging in.
- Create, view, edit, and delete tasks.
- Keep each user's tasks private. A user cannot access another user's task by changing the task ID.
- Filter tasks by status or priority.
- Search task titles and descriptions.
- Order results and use pagination.
- Run API tests for the main flows and access control.

## Built with

Python, Django, Django REST Framework, Simple JWT, django-filter, and PostgreSQL (with SQLite as the default for local development).

## Run it locally

You need Python 3.11 or newer.

1. Clone the repository and open the project folder:

   ```bash
   git clone https://github.com/ShashwatAG/django-taskflow-api.git
   cd django-taskflow-api
   ```

2. Create and activate a virtual environment.

   Windows PowerShell:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   macOS/Linux:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env`. The defaults use SQLite, so you can start without setting up a separate database. Change `SECRET_KEY` before using the app outside local development.

5. Apply migrations and start Django:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

The API will be available at `http://127.0.0.1:8000/api/`.

## Run it with Docker

Docker Compose starts the API and a PostgreSQL database:

```bash
docker compose up --build
```

The API will be at `http://127.0.0.1:8000/api/`. The compose configuration is for local development, not a production deployment.

## API routes

| Method | Route | Login required | What it does |
|---|---|---:|---|
| `POST` | `/api/auth/register/` | No | Create an account |
| `POST` | `/api/auth/token/` | No | Get access and refresh tokens |
| `POST` | `/api/auth/token/refresh/` | No | Get a new access token |
| `GET` | `/api/tasks/` | Yes | List your tasks |
| `POST` | `/api/tasks/` | Yes | Create a task |
| `GET` | `/api/tasks/{id}/` | Yes | Get one of your tasks |
| `PUT/PATCH` | `/api/tasks/{id}/` | Yes | Update one of your tasks |
| `DELETE` | `/api/tasks/{id}/` | Yes | Delete one of your tasks |

### 1. Create an account

Send this to `POST /api/auth/register/`:

```json
{
  "username": "sam",
  "email": "sam@example.com",
  "password": "a-strong-password-123"
}
```

### 2. Log in

Send your username and password to `POST /api/auth/token/`:

```json
{
  "username": "sam",
  "password": "a-strong-password-123"
}
```

The response includes an access token and a refresh token.

### 3. Create a task

For task routes, pass the access token as a bearer token:

```text
Authorization: Bearer <access-token>
```

Then send this JSON to `POST /api/tasks/`:

```json
{
  "title": "Prepare for the Django interview",
  "description": "Revise serializers, permissions, and the ORM",
  "status": "pending",
  "priority": "high",
  "due_date": "2026-12-05"
}
```

Allowed statuses: `pending`, `in_progress`, `completed`.

Allowed priorities: `low`, `medium`, `high`.

### Filtering, search, and ordering

- `GET /api/tasks/?status=pending`
- `GET /api/tasks/?priority=high`
- `GET /api/tasks/?search=interview`
- `GET /api/tasks/?ordering=due_date`
- `GET /api/tasks/?page=2`

## Run the tests

```bash
python manage.py test
```

The tests cover registration, creating and updating tasks, authentication, and the rule that users can only access their own tasks.

## Project layout

```text
config/       Django project settings and URLs
 tasks/       Task model, serializers, API views, and tests
manage.py     Django command-line entry point
Dockerfile    Container image for the API
docker-compose.yml  Local API + PostgreSQL setup
requirements.txt   Python dependencies
```

## A note on the current version

This is a learning project, and I plan to improve it as I work through Django. The local setup is ready to run, but I have not deployed it publicly. The Docker configuration is for local use. Please don't use the example credentials or development secret in a real deployment.
