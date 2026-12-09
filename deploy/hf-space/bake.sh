#!/usr/bin/env bash
# Build-time step (models already pulled): seed one demo account per role,
# then ingest the generated demo corpus through the real upload API.
set -euo pipefail

# Throwaway signing key: settings refuse to load without one. Runtime makes its own.
export JWT_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"

wait_for() { # url, seconds
  for _ in $(seq 1 "$2"); do curl -sf "$1" >/dev/null && return 0; sleep 1; done
  echo "timed out waiting for $1" >&2; return 1
}

ollama serve >/tmp/ollama.log 2>&1 &
OLLAMA_PID=$!
wait_for http://127.0.0.1:11434/api/version 60

cd /app/backend
python scripts/build_demo_corpus.py --out /app/var/corpus
python scripts/seed_demo_roles.py

# DEBUG is on for this one boot only: it is what lets the app seed the admin
# account with the published demo password. The image runs with DEBUG=false.
DEBUG=true SEED_DEMO_USER=true \
  uvicorn app.main:app --host 127.0.0.1 --port 8000 >/tmp/api.log 2>&1 &
API_PID=$!
wait_for http://127.0.0.1:8000/health 120 || { tail -50 /tmp/api.log; exit 1; }

python scripts/ingest_corpus.py /app/var/corpus || { tail -80 /tmp/api.log; exit 1; }

kill "$API_PID" "$OLLAMA_PID"
wait || true
rm -f /tmp/api.log /tmp/ollama.log
echo "bake complete"
