# Feature Flag Service

A REST API for managing feature flags and rolling features out gradually. Team members log in and create or edit flags. A product's backend then asks the service one question: **should this user see this feature?*
**Live demo:** https://feature-flag-service-ixko.onrender.com/docs

> The demo runs on a free hosting plan. After a period of inactivity the first request can take up to a minute while the service wakes up.

## What it does

- Team members register (with a signup code) and log in to receive a JWT access token.
- Logged-in users create, list, view, update and delete feature flags.
- Each flag has an on/off switch and a rollout percentage from 0 to 100.
- A public `/evaluate` endpoint answers whether a given user gets a feature. The same user always gets the same answer, and a higher percentage only ever adds users.

The idea: the code for a new feature is deployed to everyone, but the feature stays hidden. This service decides, per user, whether to show it. If something goes wrong, only a small slice of users is affected, and turning the flag off fixes it without a redeploy.

## How the percentage rollout works

Each user is turned into a stable "bucket" number from 0 to 99 by hashing the flag name together with the user id:

```python
import hashlib

def get_bucket(flag_name, user_id):
    string = flag_name + ":" + str(user_id)
    digest = hashlib.sha256(string.encode()).hexdigest()
    return int(digest, 16) % 100
```

A user is included when their bucket is **below** the flag's rollout percentage.

- **Stable:** the same flag and user id always produce the same bucket, so a user doesn't flip between old and new on every request.
- **Gradual:** raising a flag from 20% to 50% keeps everyone who already had it and adds more users. Nobody is removed.
- **Independent per flag:** the flag name is part of the hash, so one flag's early users aren't always the early users of every other flag.
- **No stored user list:** the service never stores your customers, it just calculates the answer from the id.
- **Why SHA-256 and not Python's `hash()`:** the built-in `hash()` changes between program restarts, which would break stability.

If a flag is switched off, everyone gets `false`, whatever the percentage is.

## Example

Ask whether user `42` should see the `new_checkout` feature:

```bash
curl "https://YOUR-SERVICE.onrender.com/evaluate?flag=new_checkout&user_id=42"
```

```json
{"enabled": true}
```

An unknown flag name returns a 404.

## API overview

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/register` | signup code | Create a team member account |
| POST | `/login` | no | Log in with username and password, returns a JWT |
| GET | `/me` | JWT | Show the logged-in user |
| POST | `/flags` | JWT | Create a flag |
| GET | `/flags` | JWT | List all flags |
| GET | `/flags/{id}` | JWT | Get one flag |
| PATCH | `/flags/{id}` | JWT | Update only the fields you send |
| DELETE | `/flags/{id}` | JWT | Delete a flag |
| GET | `/evaluate?flag=...&user_id=...` | no | Is this feature on for this user? |
| GET | `/health` | no | Checks that the app can reach the database |

Full interactive documentation is available at `/docs`.

## Tech stack

- **Python** and **FastAPI**
- **PostgreSQL** (SQLite for local development and tests)
- **SQLAlchemy** (ORM) and **Alembic** (migrations)
- **JWT** authentication with hashed passwords (Argon2)
- **pytest** for automated tests
- **Docker** and docker-compose
- Deployed on **Render**

## Run locally

### With Docker (app and PostgreSQL together)

1. Create a `.env` file in the project root (no spaces around `=`):

   ```
   DATABASE_URL=sqlite:///./flags.db
   SECRET_KEY=a-long-random-string
   SIGNUP_CODE=a-code-of-your-choice
   ```

   When you run with docker-compose, `DATABASE_URL` is overridden to point at the PostgreSQL container.

2. Start everything:

   ```bash
   docker compose up --build
   ```

3. Open http://localhost:8000/docs

The PostgreSQL data is kept in a Docker volume, so it survives restarts. Use `docker compose down -v` to wipe it. The database password in `docker-compose.yml` is for local use only.

### Without Docker

```bash
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1
# Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Generate a secret key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## Environment variables

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Database connection string (SQLite or PostgreSQL) |
| `SECRET_KEY` | Secret used to sign JWT tokens |
| `SIGNUP_CODE` | Code required to create an account |

## Run the tests

```bash
pytest
```

The tests use a separate SQLite test database and cover registration, login, route protection, flag CRUD and the rollout rules (including that results are stable and that raising the percentage only adds users).

## Project structure

```
.
├── app/
│   ├── main.py          # app setup and /health
│   ├── config.py        # settings from environment variables
│   ├── database.py      # engine, session, get_db
│   ├── models.py        # User and Flag tables
│   ├── schemas.py       # request and response models
│   ├── security.py      # hashing, JWT, get_current_user
│   ├── rollout.py       # bucket calculation
│   └── routers/
│       ├── auth.py      # register, login, me
│       ├── flags.py     # flag CRUD
│       └── evaluate.py  # /evaluate
├── alembic/             # database migrations
├── tests/               # pytest tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── pytest.ini
```

## Limitations and possible next steps

- Every account is an admin over all flags. Roles (admin and viewer) would be a natural extension.
- `/evaluate` is public. A real deployment would give each calling service an API key.
- Possible additions: an audit log of who changed which flag and when, and caching of flag lookups.
ic. A real deployment would give each calling service an API key.
- Possible additions: an audit log of who changed which flag and when, and caching of flag lookups.. A real deployment would give each calling service an API key.
- Possible additions: an audit log of who changed which flag and when, and caching of flag lookups.