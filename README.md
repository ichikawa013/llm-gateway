[![CI](https://github.com/ichikawa013/llm-gateway/actions/workflows/ci.yml/badge.svg)](https://github.com/ichikawa013/llm-gateway/actions/workflows/ci.yml)
# my-fastapi-app

A FastAPI + SQLModel + PostgreSQL service with a complete JWT authentication flow: register, login, token issuance, and protected routes.

## Features

- User registration with Argon2 password hashing (`pwdlib`)
- Login with the OAuth2 password flow, returning a JWT access token
- Protected endpoints that validate the token and identify the user
- Response schemas that never expose password hashes
- Alembic migrations for schema changes
- Pytest suite using an in-memory SQLite database, so tests never touch Postgres
- Docker Compose setup that runs migrations on startup

## Tech stack

Python 3.13, FastAPI, SQLModel/SQLAlchemy, PostgreSQL 17, Alembic, PyJWT, pwdlib (Argon2), pytest, Docker, uv

## Endpoints

| Method | Path         | Auth | Description                               |
|--------|--------------|------|-------------------------------------------|
| GET    | `/`          | No   | Health message                            |
| POST   | `/register`  | No   | Create a user (JSON body)                 |
| POST   | `/login`     | No   | Get a JWT (form: `username`, `password`)  |
| GET    | `/me`        | Yes  | Current user, identified from the token   |
| GET    | `/all_users` | Yes  | List users (`offset`, `limit` up to 100)  |

Interactive docs are at `/docs`.

## Quick start (Docker)

1. Create a `.env` file in the project root:

   ```env
   DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5434/fastapi_db
   SECRET_KEY=<generate one, see below>
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

   Generate a secret key:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

2. Start everything:

   ```bash
   docker compose up --build
   ```

   The app container waits for Postgres to be healthy, runs `alembic upgrade head`, then starts the API.

3. Open <http://localhost:8000/docs>, call `/register`, click **Authorize** and log in, then call `/me`.

Inside Compose, the app connects to Postgres at `postgres:5432`. Compose overrides `DATABASE_URL` for that, so the `localhost:5434` value in `.env` is only used for local runs.

To reset the database completely: `docker compose down -v`.

## Local development (without Docker for the app)

```bash
docker compose up -d postgres     # database only
uv sync
uv run alembic upgrade head
uv run uvicorn src.main:app --reload
```

## Migrations

```bash
# after changing a model
uv run alembic revision --autogenerate -m "describe the change"
uv run alembic upgrade head
```

Every new model must be imported in `migrations/env.py`, or autogenerate won't see it.

## Tests

```bash
uv run pytest -v
```

Each test gets a fresh in-memory SQLite database through a `session` fixture, and the `get_session` dependency is overridden so the app uses it. Covered: registration, response shape (no password leak), login success and failure, `/me` with and without a token, and the protected user list.

## Project structure

```
src/
  main.py            # app and endpoints
  database.py        # settings, engine, get_session
  models/user.py     # SQLModel table
  schemas/user.py    # request/response schemas
  utilities/security.py  # hashing, JWT, get_current_user
  conftest.py        # test fixtures
  test_main.py       # tests
migrations/          # Alembic
compose.yml
Dockerfile
```

## Authentication flow

1. `POST /register` hashes the password and stores the user.
2. `POST /login` verifies the credentials and returns a JWT whose `sub` is the user id.
3. The client sends `Authorization: Bearer <token>`.
4. `get_current_user` decodes and verifies the token, loads the user, and returns 401 if anything fails.

## Roadmap

This service is the foundation for an LLM gateway: API keys, a streaming proxy to OpenAI-compatible backends, Redis rate limiting, usage tracking, and Prometheus metrics.
