# DocuMind AI

An AI documentation platform: register a GitHub repository, push a commit,
and a multi-agent pipeline (LangGraph) turns the diff into reviewed Markdown
documentation, persists it, and indexes it for semantic search -- behind
Google-authenticated, department-scoped access, with a Next.js dashboard.

## What's implemented

- **GitHub ingestion** -- repo registration, a signed webhook receiver
  (`POST /webhooks/github`), and a manual `POST /repos/{id}/sync` for demos.
- **Multi-agent pipeline** -- Collector → Analyzer → Documentation → QA
  (bounded revision loop) → Publisher, a real LangGraph `StateGraph`. See
  [docs/AGENTS.md](docs/AGENTS.md).
- **Persistence** -- SQLAlchemy models + Alembic migrations.
- **RAG search** -- ChromaDB-indexed docs, queryable via `GET /search`.
- **Auth** -- Google OAuth login, first-party JWT sessions, admin/member RBAC.
- **Frontend** -- a Next.js dashboard: sign-in, repo list/add, per-repo
  docs/runs/analytics, search.
- **Analytics** -- platform overview, per-repo score trend, a knowledge-gaps
  endpoint (weakly-documented areas).
- **Enterprise** -- departments (multi-tenant repo/user scoping), Slack
  notifications on publish.
- **Production hardening** -- rate limiting, request-id logging, a global
  error handler, security headers, CORS allow-list.
- **CI/CD** -- backend tests + frontend lint/build on every push; a
  GHCR image-publish workflow.
- **LLM-optional** -- runs fully offline against a deterministic mock LLM
  when `OPENAI_API_KEY` is unset (demoable and CI-testable without
  credentials); set the key for real generations.

See [docs/ROADMAP.md](docs/ROADMAP.md) for exact status per sprint and
[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for what's deliberately not done
(a real hosting target, SSO beyond Google, screenshots/video/load-testing).

## Quickstart

### Docker Compose (Postgres + API + frontend)

```bash
cp .env.example .env   # fill in GOOGLE_CLIENT_ID/SECRET to actually log in
docker compose up --build
```

API: http://localhost:8000/docs · Frontend: http://localhost:3000

### Backend only, locally

```bash
cd backend
python3 -m venv venv && venv/bin/pip install -r requirements.txt
cp ../.env.example .env
venv/bin/alembic upgrade head
venv/bin/uvicorn app.main:app --reload
```

### Frontend only, locally

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

### Tests

```bash
cd backend && venv/bin/pytest -v
cd frontend && npx eslint . --max-warnings=0 && npm run build
```

## Docs

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) -- system/sequence/ERD/deployment diagrams
- [docs/AGENTS.md](docs/AGENTS.md) -- the five pipeline agents and the revision loop
- [docs/API_SPEC.md](docs/API_SPEC.md) -- endpoint reference
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) -- env vars, CI/CD, what's not wired up
- [docs/ROADMAP.md](docs/ROADMAP.md) -- status per sprint
