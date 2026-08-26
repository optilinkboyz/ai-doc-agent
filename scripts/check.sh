#!/bin/bash
set -e

HOST="${1:-http://localhost:8000}"

echo "GET /health"
curl -sf "$HOST/health" && echo

echo "GET /repos (expect 401 without a bearer token -- this endpoint is auth-protected)"
curl -s -o /dev/null -w "%{http_code}\n" "$HOST/repos"
