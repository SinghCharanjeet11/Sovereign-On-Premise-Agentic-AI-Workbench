#!/usr/bin/env bash
# Runtime: local model server on loopback, then the API (serving the UI) on 7860.
set -euo pipefail

# A Space secret named JWT_SECRET_KEY keeps sessions valid across restarts.
# Without one a fresh key is generated, which only signs everyone out.
export JWT_SECRET_KEY="${JWT_SECRET_KEY:-$(python -c 'import secrets; print(secrets.token_urlsafe(48))')}"

ollama serve &
for _ in $(seq 1 60); do curl -sf http://127.0.0.1:11434/api/version >/dev/null && break; sleep 1; done

# llama.cpp starts one thread per *host* core, but a Space only gets a CPU
# quota. Oversubscribing it is about 3x slower, so pin threads to the quota.
read -r quota period < /sys/fs/cgroup/cpu.max 2>/dev/null || quota=max
if [ "$quota" != "max" ]; then THREADS=$(( (quota + period - 1) / period )); else THREADS=$(nproc); fi
for model in qwen3:1.7b bge-m3; do
  printf 'FROM %s\nPARAMETER num_thread %s\n' "$model" "$THREADS" > /tmp/Modelfile
  ollama create "$model" -f /tmp/Modelfile >/dev/null 2>&1 || true
done
echo "ollama: ${THREADS} threads per model"

# Load both models into memory now, so the first visitor does not pay for it.
( curl -s http://127.0.0.1:11434/api/generate -d '{"model":"qwen3:1.7b"}' >/dev/null
  curl -s http://127.0.0.1:11434/api/embed -d '{"model":"bge-m3","input":"warm-up"}' >/dev/null ) &

cd /app/backend
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-7860}" \
  --proxy-headers --forwarded-allow-ips='*'
