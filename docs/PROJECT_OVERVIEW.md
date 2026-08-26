# Project Overview

DocuMind AI connects to a GitHub repository, and on each push runs a
multi-agent LangGraph pipeline that analyzes the change, drafts Markdown
documentation, self-reviews it against quality heuristics (revising up to a
configured cap), publishes the result to Postgres, and indexes it into
ChromaDB for semantic search. Google-authenticated users browse and search
that documentation through a Next.js dashboard, scoped by department, with
Slack notifications on publish and platform-wide analytics on documentation
health.

Sprints 2 through 11 are implemented and covered by an automated test suite
(30 backend tests + a verified frontend build); see
[docs/ROADMAP.md](ROADMAP.md) for exact status per sprint,
[docs/ARCHITECTURE.md](ARCHITECTURE.md) for diagrams of the request flow,
database, and deployment, and [docs/AGENTS.md](AGENTS.md) for how the
pipeline's five agents fit together.

Deliberately out of scope: SSO beyond Google, non-Slack integrations, a real
hosting target for the published Docker images, and anything requiring a
human (screenshots, a demo video, load testing) -- see
[docs/DEPLOYMENT.md](DEPLOYMENT.md) for the exact boundary.
