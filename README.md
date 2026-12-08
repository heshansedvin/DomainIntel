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

## Test the API

```bash
cd backend
pytest
```

All collection is designed to remain passive and limited to publicly available information. Future phases will add DNS, WHOIS, TLS, CT, IP intelligence, persistence, rate limiting, SSRF protections, and report generation behind the validated API boundary.
