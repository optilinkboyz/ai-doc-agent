# DocuMind AI -- frontend

A minimal Next.js (App Router, TypeScript) dashboard for the DocuMind AI backend:
Google sign-in, repository registration, per-repo documentation/runs/analytics, and
semantic search.

## Setup

```bash
npm install
cp .env.local.example .env.local   # point NEXT_PUBLIC_API_URL at the backend
npm run dev
```

Requires the backend running (see [../README.md](../README.md)) with
`FRONTEND_URL` set to this app's origin, so the OAuth callback redirect lands
correctly.
