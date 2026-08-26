# Roadmap

- **Sprint 0-1 — Foundation**: done. FastAPI skeleton, agent/workflow stubs, tests.
- **Sprint 2 — GitHub integration**: done. Repo registration, signed webhook
  receiver, real GitHub REST API client (commit + file content fetch).
- **Sprint 3 — Multi-agent architecture**: done. Real LangGraph `StateGraph`
  with a bounded QA revision loop (Collector/Analyzer/Documentation/QA/Publisher).
  See [AGENTS.md](AGENTS.md).
- **Sprint 4 — Database layer**: done. SQLAlchemy models + Alembic migrations
  for repositories, runs, documents, users, and departments.
- **Sprint 5 — RAG knowledge base**: done. ChromaDB indexing on publish,
  `GET /search` for semantic retrieval.
- **Sprint 6 — Authentication**: done. Google OAuth (authorization code flow,
  CSRF-protected via state cookie), first-party JWT sessions, role-based
  access (`admin`/`member`).
- **Sprint 7 — Frontend dashboard**: done. Minimal Next.js (App Router)
  dashboard: Google sign-in, repo registration, per-repo docs/runs/analytics,
  semantic search.
- **Sprint 8 — Analytics & insights**: done. Platform overview, per-repo
  score trend, a knowledge-gaps endpoint (documents below a score threshold).
- **Sprint 9 — Enterprise features**: done, scoped. Departments (multi-tenant
  repo/user scoping), admin RBAC, Slack webhook notifications on publish.
  Not done: SSO beyond Google, non-Slack integrations (e.g. Jira).
- **Sprint 10 — Production hardening**: done. Rate limiting (slowapi),
  request-id logging, global error handler, security headers, CORS
  allow-list, insecure-JWT-secret startup warning.
- **Sprint 11 — DevOps & deployment**: done, scoped. CI runs backend tests +
  frontend lint/build; a GHCR image-publish workflow exists. Not done: an
  actual hosting target that runs the published images.
- **Sprint 12 — Showcase & portfolio release**: done, scoped. Architecture,
  agent, API, and deployment docs with diagrams (see below). Not done:
  screenshots, a walkthrough video, a case study writeup, and performance
  metrics -- those need a human at a real OAuth-enabled browser session and,
  for metrics, an actual load test; none of that is something to fabricate.

## Docs

- [README.md](../README.md) -- quickstart, feature summary
- [ARCHITECTURE.md](ARCHITECTURE.md) -- system/sequence/ERD/deployment diagrams
- [AGENTS.md](AGENTS.md) -- the five pipeline agents and the revision loop
- [API_SPEC.md](API_SPEC.md) -- endpoint reference
- [DEPLOYMENT.md](DEPLOYMENT.md) -- env vars, CI/CD, what's not wired up
