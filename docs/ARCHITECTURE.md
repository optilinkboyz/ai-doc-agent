# Architecture

## System overview

```mermaid
flowchart TD
    GH[GitHub push webhook] -->|HMAC-signed| API[FastAPI]
    UI[Next.js dashboard] -->|JWT bearer| API
    API -->|OAuth code exchange| Google[Google OAuth]
    API --> Graph[LangGraph pipeline]
    Graph --> PG[(PostgreSQL)]
    Graph --> Chroma[(ChromaDB)]
    API -->|search query| Chroma
    API -->|Slack notification| Slack[Slack webhook]
    API --> PG
```

- **API** (`backend/app/main.py`) -- FastAPI, JWT auth, rate limiting, CORS,
  request-id logging, a global error handler.
- **Graph** (`backend/app/workflows/graph.py`) -- the documentation pipeline,
  see [AGENTS.md](AGENTS.md).
- **PG** -- SQLAlchemy models + Alembic migrations (`backend/alembic/`).
- **Chroma** -- persistent vector store for generated documentation.
- **UI** -- `frontend/`, a minimal Next.js App Router dashboard.

## Request flow: a push triggers a documentation run

```mermaid
sequenceDiagram
    participant GH as GitHub
    participant API as FastAPI
    participant Graph as LangGraph pipeline
    participant PG as PostgreSQL
    participant Chroma as ChromaDB

    GH->>API: POST /webhooks/github (push, HMAC-signed)
    API->>API: verify signature, look up Repository
    API->>Graph: invoke(repository, commit_sha)
    Graph->>GH: fetch changed files (Collector)
    Graph->>Graph: summarize change (Analyzer, LLM)
    loop up to QA_MAX_REVISIONS
        Graph->>Graph: draft docs (Documentation, LLM)
        Graph->>Graph: score draft (QA, heuristic)
    end
    Graph->>PG: persist Document + DocumentationRun (Publisher)
    Graph->>Chroma: index document embedding (Publisher)
    API->>API: Slack notification (if configured)
    API-->>GH: 200 + run result
```

The LLM is pluggable (`app/services/llm.py`): `OpenAILLMClient` when
`OPENAI_API_KEY` is set, otherwise a deterministic `MockLLMClient`, so the
whole path runs and is tested without live credentials.

## Database ERD

```mermaid
erDiagram
    DEPARTMENT ||--o{ USER : employs
    DEPARTMENT ||--o{ REPOSITORY : owns
    REPOSITORY ||--o{ DOCUMENTATION_RUN : produces
    REPOSITORY ||--o{ DOCUMENT : has
    DOCUMENTATION_RUN ||--o| DOCUMENT : yields

    DEPARTMENT {
        int id PK
        string name
        string slack_webhook_url
    }
    USER {
        int id PK
        string email
        string google_sub
        string role
        int department_id FK
    }
    REPOSITORY {
        int id PK
        string full_name
        string default_branch
        string last_processed_sha
        int department_id FK
    }
    DOCUMENTATION_RUN {
        int id PK
        int repository_id FK
        string commit_sha
        string status
        int qa_score
        int revisions
    }
    DOCUMENT {
        int id PK
        int repository_id FK
        int run_id FK
        string title
        text content
        int health_score
    }
```

## Deployment

```mermaid
flowchart LR
    subgraph Docker Compose
        FE[frontend :3000]
        BE[api :8000]
        DB[(postgres :5432)]
        FE --> BE
        BE --> DB
        BE --> Vol[/chroma volume/]
    end
    Browser --> FE
    Browser -.direct API calls.-> BE
```

`docker-compose.yml` runs all three services with a healthchecked Postgres
dependency; see [DEPLOYMENT.md](DEPLOYMENT.md) for environment variables and
what's still missing for a real production deployment (hosting target,
managed Postgres, TLS termination).

## Cross-cutting concerns (Sprint 10)

- **Auth**: Google OAuth (authorization code flow) issues a first-party JWT;
  `get_current_user` guards all routes except `/health` and the GitHub
  webhook (which is HMAC-verified instead).
- **Rate limiting**: `slowapi`, a configurable requests/minute default
  applied globally.
- **Observability**: every request gets an `X-Request-ID`, logged with
  method/path/status/duration; unhandled exceptions return a clean 500
  instead of leaking a stack trace.
- **CORS**: origin allow-list via `CORS_ORIGINS`.

## Not yet implemented

- SSO / enterprise identity providers beyond Google OAuth
- Integrations beyond Slack notifications (e.g. Jira)
- A real hosting target for the Docker images (the publish pipeline pushes
  to GHCR; nothing pulls and runs them anywhere)
- Load/performance testing
