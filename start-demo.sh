#!/usr/bin/env bash
# One-command demo start: Neo4j container, Ollama check, then the API serving the built UI on :8000.
set -euo pipefail
cd "$(dirname "$0")/backend"

docker start workbench-neo4j >/dev/null
python3 -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:11434/api/version',timeout=3)" \
  || { echo "Ollama is not running on 127.0.0.1:11434 -- start it first."; exit 1; }

# Wait for Neo4j's bolt port so the graph is attached at startup, not on the first search.
for _ in $(seq 1 60); do (echo >/dev/tcp/127.0.0.1/7687) 2>/dev/null && break; sleep 1; done

echo "Workbench: http://127.0.0.1:8000  (admin@mrpl.local / workbench)"
exec .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
