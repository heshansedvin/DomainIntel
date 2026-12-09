# DomainIntel

DomainIntel is a professional passive domain intelligence console. Phase 1 provides the responsive dashboard UI and a minimal FastAPI service boundary for safe, public-data investigations.

## Phase 1 structure

- `frontend/` React + TypeScript + Vite + Tailwind + Recharts dashboard
- `backend/` FastAPI service with domain validation and test coverage
- `.env.example` environment configuration template

## Run the dashboard

```bash
cd frontend
npm install
npm run dev
```

## Run the API

```bash
cd backend
python -m venv .venv
# activate the environment, then:
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## GitHub OAuth setup

Create a GitHub OAuth App with callback URL `http://localhost:8000/api/v1/auth/github/callback`. Copy its client ID and secret into a local `.env` based on `.env.example`, and set a long random `SESSION_SECRET`. Start PostgreSQL, then apply `backend/migrations/001_auth.sql` (the API also safely creates the auth tables on callback). The frontend uses HttpOnly cookies and never stores tokens in localStorage.

## Test the API

```bash
cd backend
pytest
```

Authentication endpoints are `/api/v1/auth/github/login`, `/api/v1/auth/github/callback`, `/api/v1/auth/me`, and `/api/v1/auth/logout`. Health checks remain public; investigation endpoints require a valid session. Real GitHub OAuth requires configured credentials and a reachable PostgreSQL instance, so it cannot be truthfully verified in this environment without those credentials. All collection is designed to remain passive and limited to publicly available information.
