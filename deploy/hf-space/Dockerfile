# Public demo image for a Hugging Face Docker Space (free CPU tier).
#
# One container: the FastAPI backend serving the built React app, plus Ollama
# on 127.0.0.1 with the CPU-tier catalogue (Qwen3 1.7B + BGE-M3). Neo4j and the
# Docker code sandbox are left out; retrieval uses its built-in fallback path.
#
# The demo accounts and the generated demo corpus are baked in at build time,
# so the Space starts ready and resets to a clean state on every restart.
#
# Build context is the repository root:
#   docker build -f deploy/hf-space/Dockerfile -t workbench-demo .

# ---- 1. Build the single-page app --------------------------------------------
FROM node:22-slim AS ui
WORKDIR /ui
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npx vite build

# ---- 2. Runtime ---------------------------------------------------------------
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/home/user \
    OLLAMA_HOST=127.0.0.1:11434 \
    OLLAMA_MODELS=/opt/ollama/models \
    OLLAMA_KEEP_ALIVE=-1 \
    OLLAMA_NUM_PARALLEL=1

RUN apt-get update \
    && apt-get install --no-install-recommends -y \
        tesseract-ocr tesseract-ocr-eng curl ca-certificates zstd \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://ollama.com/install.sh | sh \
    # The GPU runtimes are dead weight on a CPU Space.
    && rm -rf /usr/local/lib/ollama/cuda_* /usr/local/lib/ollama/rocm* /usr/local/lib/ollama/vulkan*

# Hugging Face runs the container as uid 1000.
RUN useradd --create-home --uid 1000 user \
    && mkdir -p /opt/ollama /app/var \
    && chown -R user:user /opt/ollama /app

# Models in their own layer, so code changes do not re-download 2.5 GB.
USER user
RUN ollama serve >/dev/null 2>&1 & \
    for i in $(seq 1 60); do curl -sf http://127.0.0.1:11434/api/version >/dev/null && break; sleep 1; done \
    && ollama pull qwen3:1.7b && ollama pull bge-m3
USER root

WORKDIR /app
COPY --chown=user:user backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY --chown=user:user backend/ backend/
COPY --chown=user:user --from=ui /ui/dist frontend/dist
COPY --chown=user:user deploy/hf-space/bake.sh deploy/hf-space/entrypoint.sh /app/
RUN chmod +x /app/bake.sh /app/entrypoint.sh

USER user

# Runtime configuration. Every value here is an ordinary setting from
# backend/app/core/config.py; see backend/.env.example for what each one does.
ENV DATABASE_URL=sqlite:////app/var/workbench.db \
    STORAGE_ROOT=/app/var/storage \
    SERVE_FRONTEND=true \
    FRONTEND_DIST=/app/frontend/dist \
    OLLAMA_BASE_URL=http://127.0.0.1:11434 \
    NEO4J_PASSWORD= \
    ENABLE_CODE_SANDBOX=false \
    ENABLE_VISION_PASS=false \
    ENABLE_MODEL_RERANK=false \
    ENABLE_API_DOCS=false \
    MONITOR_NETWORK_EGRESS=true \
    REQUIRE_APPROVAL_ABOVE_INTERNAL=true \
    MAX_UPLOAD_SIZE_MB=10 \
    MODEL_TIMEOUT_S=300 \
    SEED_DEMO_USER=false \
    DEBUG=false

# Seed the demo accounts and ingest the demo corpus.
RUN /app/bake.sh

EXPOSE 7860
CMD ["/app/entrypoint.sh"]
