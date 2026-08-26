# API Reference

The live, authoritative reference is FastAPI's generated OpenAPI docs, served
at `/docs` (Swagger UI) and `/openapi.json` on a running instance. This is a
human-readable summary of the same surface.

Auth: unless noted, every endpoint requires `Authorization: Bearer <jwt>`,
obtained via the OAuth flow below.

## Auth

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/auth/login` | none | Redirects to Google's OAuth consent screen; sets a CSRF `oauth_state` cookie |
| GET | `/auth/callback` | none | OAuth callback; verifies state, upserts the `User`, redirects to `${FRONTEND_URL}/auth/callback#token=...` |
| GET | `/auth/me` | required | Current user profile |

The first user ever created becomes `role=admin`; everyone after that is
`member`.

## Repositories

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/repos` | required | Register a repo (`{full_name, default_branch?}`); scoped to the caller's department |
| GET | `/repos` | required | List repos (admins see all; members see their department's + unassigned) |
| GET | `/repos/{id}` | required | Get one repo |
| POST | `/repos/{id}/sync` | required | Run the pipeline against the latest commit on the default branch |
| GET | `/repos/{id}/documents` | required | List generated documents |
| GET | `/repos/{id}/runs` | required | List pipeline runs |
| GET | `/repos/{id}/analytics` | required | Run count, average score/revisions, score trend |

## Webhooks

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/webhooks/github` | HMAC (`X-Hub-Signature-256`, if `GITHUB_WEBHOOK_SECRET` set) | GitHub push event; triggers the pipeline for a registered repo |

## Search

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/search?q=&top_k=&repository_id=` | required | Semantic search over indexed documentation |

## Analytics

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/analytics/overview` | required | Platform-wide totals and average health score |
| GET | `/analytics/gaps?threshold=&limit=` | required | Documents scoring below `threshold` -- weakly-documented areas |

## Departments (enterprise / multi-tenancy)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/departments` | admin | Create a department (name, optional Slack webhook) |
| GET | `/departments` | required | List departments |
| PATCH | `/departments/{id}` | admin | Update name / Slack webhook |

## Users

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/users` | admin | List all users |
| PATCH | `/users/{id}` | admin | Assign role (`admin`/`member`) and/or department |

## Health

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/health` | none | Liveness check |
