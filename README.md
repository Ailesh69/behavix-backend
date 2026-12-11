# Behavix Backend

Product-analytics API built with FastAPI, SQLAlchemy and PostgreSQL. One
HTTP endpoint for events, aggregates for the last 30 days, and a written
analysis from Groq `openai/gpt-oss-120b` on request.

- **Live API:** https://behavix-backend.onrender.com/docs
- **Frontend:** https://github.com/Ailesh69/behavix-frontend
- **Index:** https://github.com/Ailesh69/Behavix

## Features
- Company registration with auto-generated 64-char hex API keys
- Event ingestion (`page_visit`, `button_click`, `signup`, `feature_usage`), enforced server-side
- Analytics (overview, 30-day trends, top pages/buttons/features, suspicious IPs)
- Written analysis from Groq `openai/gpt-oss-120b` on request
- JWT dashboard auth, API-key event auth
- Rate limits, body-size caps, Alembic migrations run before the server starts
- Public demo workspace + hourly synthetic traffic simulator

## Tech
- **Framework:** FastAPI
- **Database:** PostgreSQL (SQLAlchemy + Alembic)
- **LLM:** Groq `openai/gpt-oss-120b` (switched from the retired `llama-3.3-70b-versatile`)
- **Auth:** PyJWT + bcrypt (passlib)
- **Rate limiting:** slowapi
- **Deployment:** Render

## Setup

1. Clone the repo:
```bash
git clone https://github.com/Ailesh69/behavix-backend.git
cd behavix-backend
```

2. Create virtual environment:
```bash
python -m venv env
source env/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/behavix
SECRET_KEY=your-secret-key
ALGORITHM=HS256
GROQ_API_KEY=your-groq-api-key
```

5. Run migrations:
```bash
alembic upgrade head
```

6. Start server:
```bash
uvicorn app.main:app --reload
```

API docs available at `http://127.0.0.1:8000/docs`

## Docker
```bash
docker-compose up --build
```

## API Endpoints

### Authentication
- `POST /auth/register` — Register company, get API key
- `POST /auth/login` — Login, get JWT token

### Events
- `POST /events` — Ingest event (X-API-Key header)
- `GET /events` — Get events (JWT)

### Analytics
- `GET /analytics/overview` — Total events, signups, active users
- `GET /analytics/trends` — 30-day event trends
- `GET /analytics/pages` — Top visited pages
- `GET /analytics/buttons` — Top clicked buttons
- `GET /analytics/features` — Feature usage
- `GET /analytics/suspicious-ips` — Flagged IPs

### AI Insights
- `GET /insights/` — AI-generated insights

### Company
- `GET /company/me` — Company profile + API key
- `POST /company/regenerate-key` — Regenerate API key

## Project structure

```
behavix-backend/
├── alembic/
│   └── versions/                migrations
├── app/
│   ├── routes/
│   │   ├── auth.py              register, login
│   │   ├── company.py           profile, regenerate key
│   │   ├── events.py            X-API-Key ingestion
│   │   ├── analytics.py         overview, trends, top-N, suspicious IPs
│   │   ├── insights.py          written analysis from Groq
│   │   └── demo.py              public demo workspace
│   ├── auth.py                  JWT + API-key dependencies
│   ├── config.py                env config
│   ├── crud.py                  database operations
│   ├── db.py                    SQLAlchemy engine/session
│   ├── limiter.py               slowapi Limiter
│   ├── main.py                  FastAPI app + body-size middleware
│   ├── models.py                Company, Event, Sessions
│   └── schemas.py               pydantic request/response
├── scripts/
│   └── simulate_traffic.py      hourly demo traffic (GitHub Actions)
├── tests/
│   └── test_security.py
├── Dockerfile
├── alembic.ini
├── docker-compose.yml
└── requirements.txt
```

## Security

- **Rate limits** — per-route via `slowapi` (`app/limiter.py`), keyed off the remote address.
- **Body size cap** — a 64 KB limit on every request via middleware in `app/main.py`; schema validation still bounds chunked bodies without a `Content-Length`.
- **JWT** — `PyJWT 2.15` (not `python-jose`, which has had several CVEs); HS256; expiry enforced on decode.
- **Password hashing** — `bcrypt` via `passlib`.
- **API keys** — `secrets.token_hex(32)` → 64 hex chars; regenerable from `/company/regenerate-key`.
- **CORS** — `allow_credentials=False`; auth is always a Bearer header, never a cookie.
- **Event type allowlist** — `page_visit`, `button_click`, `signup`, `feature_usage`; anything else is rejected at the schema layer.
- **Migrations before startup** — `alembic upgrade head` runs before `uvicorn` in the Render start command, so a deploy never serves a mismatched schema.

## License
MIT