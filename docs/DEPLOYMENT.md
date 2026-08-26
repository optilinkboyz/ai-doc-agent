# Deployment

## Local / demo (Docker Compose)

```bash
cp .env.example .env   # fill in at least GOOGLE_CLIENT_ID/SECRET to log in
docker compose up --build
```

This runs Postgres (healthchecked), the API (runs `alembic upgrade head` on
container start, then `uvicorn`), and the frontend, wired together with the
right internal URLs. Verified end-to-end during development: migrations
apply against real Postgres, `/health` responds, CORS is configured for the
frontend origin.

- API: http://localhost:8000 (docs at `/docs`)
- Frontend: http://localhost:3000

## Required environment variables

See [.env.example](../.env.example) for the full list. At minimum for a real
deployment:

| Variable | Why |
|---|---|
| `DATABASE_URL` | Postgres connection string |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` / `GOOGLE_REDIRECT_URI` | OAuth login won't work without these |
| `JWT_SECRET` | Must be overridden -- the default is intentionally insecure and the app logs a warning if it's still set when `ENVIRONMENT != development` |
| `FRONTEND_URL` | Where `/auth/callback` redirects after login |
| `CORS_ORIGINS` | Must include the frontend's real origin |
| `OPENAI_API_KEY` | Optional -- omitted, the pipeline runs against a deterministic mock LLM instead of a real one |
| `GITHUB_WEBHOOK_SECRET` | Strongly recommended -- without it the webhook endpoint accepts unsigned payloads |

## CI/CD

- `.github/workflows/ci.yml` -- runs the backend pytest suite and the
  frontend lint + production build on every push/PR.
- `.github/workflows/docker-publish.yml` -- builds and pushes both images to
  `ghcr.io/<repo>-backend` / `-frontend` on pushes to `main`, on version tags,
  or manually via `workflow_dispatch`.

## What's not wired up

There is no live hosting target -- the publish workflow produces images in
GHCR, but nothing pulls and runs them anywhere (no Fly/Render/ECS/Kubernetes
config exists). Also not done:

- TLS termination / reverse proxy config
- Secrets management beyond plain environment variables (no Vault/SSM/etc.)
- Managed Postgres / backups
- Horizontal scaling, health-based autoscaling
- Load or performance testing of any kind

Standing these up requires picking an actual target platform and provisioning
credentials for it -- a decision for whoever deploys this, not something to
guess at in the repo.
