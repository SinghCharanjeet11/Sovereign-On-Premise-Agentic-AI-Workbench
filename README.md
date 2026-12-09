<div align="center">

# Sovereign On-Premise Agentic AI Workbench

**An AI workbench for confidential plant documents that runs entirely on your own hardware and can prove that nothing left the building.**

**[Live demo](https://charancs2-sovereign-ai-workbench.hf.space)** · CPU-only build on a free Hugging Face Space, sign in as `engineer@mrpl.local` / `workbench`. See [deploy/hf-space](deploy/hf-space/SPACE_README.md) for how it differs from a full deployment.

![Backend](https://img.shields.io/badge/backend-FastAPI-009688?logo=fastapi&logoColor=white)
![Frontend](https://img.shields.io/badge/frontend-React%2019%20%2B%20Vite-61DAFB?logo=react&logoColor=black)
![Agents](https://img.shields.io/badge/agents-LangGraph-1C3C3C)
![Models](https://img.shields.io/badge/models-Ollama%20%2F%20vLLM%2C%20local%20only-black)
![Graph](https://img.shields.io/badge/knowledge-Neo4j-4581C3?logo=neo4j&logoColor=white)
![Network](https://img.shields.io/badge/external%20calls-0-brightgreen)
![Tests](https://img.shields.io/badge/tests-387%20backend%20%C2%B7%20176%20frontend-blue)

</div>

## Table of contents

- [Why this exists](#why-this-exists)
- [How it works](#how-it-works)
- [Features](#features)
- [How it is different](#how-it-is-different)
- [Impact](#impact)
- [Tech stack](#tech-stack)
- [Architecture](#architecture)
- [Engineering highlights](#engineering-highlights)
- [Security posture](#security-posture)
- [Getting started](#getting-started)
- [Local models](#local-models)
- [Testing](#testing)
- [Project structure](#project-structure)
- [Status and roadmap](#status-and-roadmap)
- [Team](#team)

## Why this exists

A refinery, a defence unit or a hospital holds thousands of confidential documents: operating procedures, P&ID drawings, inspection reports, HAZOP studies, incident records. Engineers need answers from them every day. Today they search by hand, or they paste the contents into a cloud chatbot and hope nobody notices.

The hard problem is not wrapping an API around a language model. It is getting useful AI into a place where sending data outside is **not allowed**. Every design decision here follows from that one constraint:

| Constraint | What it forces |
|---|---|
| No internet | Open-weight models served locally. No cloud API anywhere. |
| Confidential documents | Clearance levels, and retrieval filtered by who is asking |
| Regulated industry | Every action, including every denial, written to an append-only audit ledger |
| An answer can be wrong | Every claim carries a citation you can open at the page |
| Modest hardware | A model router that picks the smallest model that will do the job |

The workbench reads your documents, answers questions with clickable citations, runs calculations in a locked container, and writes deliverables such as approval notes. It records each step, so an auditor can check what happened and confirm that no data went out.

## How it works

An engineer signs in, asks a question or attaches a file, and watches the task move through a nine-stage pipeline on a live timeline. Each stage is a real step in the backend, not an animation.

```mermaid
flowchart LR
    A["Ask or attach"] --> B["Identity check"]
    B --> C["Authorization"]
    C --> D["Risk classification"]
    D --> E["Retrieval<br/>filtered by clearance"]
    E --> F["Model selection"]
    F --> G["Execution<br/>reason / code / generate"]
    G --> H["Validation"]
    H --> I{"Highly confidential?"}
    I -->|Yes| J["Human approval checkpoint"]
    I -->|No| K["Answer + citations"]
    J --> K
    K --> L["Audit log + sovereignty receipt"]
```

A plain "hello" gets a normal reply without scanning the corpus. Only questions about the plant trigger a document search.

## Features

| Feature | What it does |
|---|---|
| AI Workbench | Chat in plain English. Grounded answers list their sources with page numbers, and **View source** opens the document at that page. |
| Attachments and voice | A `+` menu for documents, images, drawings and spreadsheets. A microphone button dictates into the box; speech never starts a task on its own. |
| Effort control | Low, Balanced or High. It is a weighted factor in the router, so it really changes which model runs. |
| Live reasoning timeline | The nine stages appear as they happen over SSE. Each one expands to show why it happened. |
| Knowledge Base | Hybrid search (vector + keyword + rerank) with diagnostics showing which backend, which reranker and how many chunks were considered. |
| Equipment graph | Type a tag such as `P-101` and see everything connected to it across every document. |
| Documents | Upload, view and re-ingest. The viewer keeps real page text, OCR output and vision-model descriptions visually separate. |
| Coding Workspace | Describe a calculation. The system writes Python, runs it in a sandbox with no network and a read-only filesystem, and retries once with the error if it crashes. |
| Artifacts | Generated DOCX, XLSX and PPTX deliverables, each with the validator's verdict. An artifact that cites something never retrieved is refused. |
| Approvals | Work drawn from `HIGHLY_CONFIDENTIAL` material pauses and waits for a manager to approve or reject. |
| Security Center | Sovereignty monitor, audit ledger with denials in red, and the policy in force. Oversight roles only. |
| Model Center | Every model, its status and the reason for it. A routing playground explains what the router would pick, without spending GPU time. |
| Dashboard | Recent tasks, activity charts and system status. |

What each role can reach:

| Rank | Backend role | Can see |
|---|---|---|
| Employee | `ENGINEER`, `ANALYST` | Dashboard, AI Workbench, Coding, My Documents, Knowledge Base, Artifacts, Settings |
| Manager | `MANAGER` | Everything above, plus Approvals and Tasks |
| Security | `SECURITY_ADMIN` | Security Center, Models, Audit, Approvals. **No chat and no corpus.** |
| Admin | `ADMIN` | Everything |

A security administrator outranks a manager but cannot read the corpus. Oversight and production work are separate jobs, so the boundary runs both ways.

## How it is different

| | Cloud chatbot | Generic self-hosted RAG | This workbench |
|---|---|---|---|
| Where data goes | To the vendor | Stays local, but nothing proves it | Stays local, and every outbound socket and DNS lookup is counted |
| Who can read what | Whoever has the chat | Usually everyone sees every chunk | Classification read from the document's own markings, retrieval filtered by clearance |
| Hallucinated citations | Shipped to the user | Shipped to the user | Caught by the artifact validator and refused |
| Cross-document reasoning | Text similarity only | Text similarity only | Neo4j equipment graph: "what connects to `P-101`" is a graph query |
| Running calculations | Remote code interpreter | Usually none | Local Docker sandbox: no network, read-only root, all capabilities dropped |
| Audit trail | Vendor logs you cannot inspect | Application logs | Append-only ledger plus a per-task sovereignty receipt |
| Model choice | Fixed | Fixed | Router scores every local model on eight factors and explains its pick |
| Deployment | SaaS | Several services | One Python process serving the built UI. No Node runtime in the facility. |

Three things a generic chatbot cannot do here: the **equipment graph** (cross-document reasoning about physical plant), the **artifact validator** (the system catches its own hallucinations and refuses them), and the **sovereignty receipt** (evidence per task that nothing left the site).

## Impact

- **Confidential work stays inside.** P&IDs and HAZOP studies are trade secrets and safety records. A contract is a promise; an air gap is a fact, and the workbench shows the outbound-call count instead of asserting it.
- **Faster answers with a source attached.** An engineer asks what SOP-204 says about isolating a pump and gets the answer with the exact paragraphs, instead of searching folders by hand.
- **Need-to-know is enforced, not hoped for.** A document above your clearance is reported as *not found*, not *forbidden*, because confirming it exists is itself a disclosure.
- **Audits get evidence.** Every login, permission check, document access, model choice, tool call, sandbox run and download is on the ledger, including the denials that prove the controls are live.
- **It runs on the hardware a plant already has.** The model catalogue adapts to the GPU present, down to a CPU-only fallback.
- **It generalises.** Defence, hospitals, banks and legal firms have the same constraint. The industry-specific parts are equipment tag patterns and document types, which are configuration, not architecture.

## Tech stack

| Layer | Technology |
|---|---|
| API | Python, FastAPI, Pydantic v2, Uvicorn |
| Persistence | SQLAlchemy 2, Alembic (7 migrations), SQLite by default, PostgreSQL via psycopg 3 |
| Agent orchestration | LangGraph state machine with checkpoints and a human-in-the-loop gate |
| Model runtimes | Ollama and vLLM adapters, loopback-only |
| Documents | PyMuPDF, Tesseract (pytesseract), Pillow, local vision model for pages with no text layer |
| Knowledge | Neo4j 5 for the graph and vector index, BGE-M3 embeddings, BGE reranker with a lexical fallback |
| Sandbox | Docker SDK against the local daemon |
| Artifacts | python-docx, openpyxl, python-pptx |
| Storage | Local filesystem by default, self-hosted MinIO optional |
| Auth | PyJWT, bcrypt, per-account and per-source login throttling |
| Live progress | Server-Sent Events |
| Frontend | React 19, TypeScript 6, Vite 8, Tailwind CSS v4 |
| Client state and routing | TanStack Query 5, React Router 7 |
| UI | Framer Motion, Recharts, lucide-react, three.js with React Three Fiber (landing page only, lazy-loaded) |
| Tests and lint | pytest, ruff, Vitest, Testing Library, Playwright, oxlint |

## Architecture

### System

Everything runs on one machine inside the plant. There is no outbound arrow anywhere in this diagram.

```mermaid
flowchart TB
    subgraph Site["Plant network (no internet)"]
        U["Browser"] -->|"same-origin HTTP + SSE"| API

        subgraph API["FastAPI, one process"]
            P1["Foundation<br/>API, auth, tasks, uploads"]
            P2["Model layer<br/>registry, router"]
            P3["Documents + knowledge<br/>ingestion, OCR, RAG"]
            P4["Orchestration<br/>LangGraph, tools, artifacts"]
            P5["Security<br/>RBAC, policy, audit, egress monitor"]
            UI["Static React build"]
        end

        API --> DB[("SQLite / PostgreSQL")]
        API --> FS[("Filesystem / MinIO")]
        API --> NEO[("Neo4j<br/>graph + vectors")]
        API --> OLL["Ollama / vLLM<br/>127.0.0.1"]
        API --> DK["Docker sandbox<br/>network: none"]
    end
    Internet(("Internet")) -.-x|"blocked and counted"| API
```

### Why a modular monolith

The five parts are separate packages that talk only through the protocols in `backend/app/integrations/ports.py`, but they run in one process. This ships to air-gapped sites, where every extra service is another thing plant IT must install, patch and restart with no internet. One process is one thing to deploy, and the clean split means it can be pulled apart later if it ever needs to scale.

```mermaid
flowchart LR
    API["api/<br/>only part with routes"] --> PORTS{{"integrations/ports.py"}}
    PORTS --> M["models/ + routing/"]
    PORTS --> K["documents/ + knowledge/"]
    PORTS --> O["orchestration/ + tools/ + sandbox/"]
    PORTS --> S["security/ + audit/"]
    M & K & O & S --> CORE["core/ + db/<br/>config, auth, storage, events"]
```

### Agent state graph

The agent is a LangGraph state machine, not a prompt loop. Every node is a named step that is logged, tested on its own and drawn on the timeline.

```mermaid
stateDiagram-v2
    [*] --> analyse_request
    analyse_request --> check_permissions
    check_permissions --> converse: conversational
    check_permissions --> analyse_inputs: needs documents
    analyse_inputs --> build_plan
    build_plan --> retrieve
    retrieve --> calculate: calculation
    retrieve --> reason
    calculate --> reason
    reason --> finalise: answer only
    reason --> approval_gate: needs artifact
    approval_gate --> generate_artifact: approved or not required
    approval_gate --> finalise: rejected
    generate_artifact --> validate_artifact
    validate_artifact --> finalise: citations check out
    validate_artifact --> finalise: refused
    converse --> finalise
    finalise --> [*]
```

- **converse** answers small talk directly, with no document search.
- **calculate** writes a program with the coding model, runs it in the sandbox, and retries once with the error.
- **validate_artifact** checks the produced file against the retrieved evidence. An invented citation gets the artifact refused.

### Document ingestion

```mermaid
flowchart LR
    A["Upload"] --> B["Extract text<br/>PyMuPDF"]
    B --> C{"Text layer?"}
    C -->|No| D["Tesseract OCR"]
    D --> E{"Still empty?"}
    E -->|Yes| F["Local vision model<br/>description kept separate"]
    C -->|Yes| G
    E -->|No| G
    F --> G["Classify from markings"]
    G --> H["Chunk"]
    H --> I["Embed<br/>BGE-M3"]
    I --> J[("Neo4j")]
    G --> T["Extract equipment tags<br/>P-101, PSV-107, E-201"]
    T --> J
```

Classification is read from the document, never picked from a dropdown, and the reason is stored against each document:

| Text in the document | Becomes |
|---|---|
| HIGHLY CONFIDENTIAL, TRADE SECRET, BOARD CONFIDENTIAL | `HIGHLY_CONFIDENTIAL` |
| CONFIDENTIAL, PROPRIETARY, INTERNAL USE ONLY, P&ID, HAZOP | `CONFIDENTIAL` |
| FOR PUBLIC RELEASE, UNCLASSIFIED | `PUBLIC` |
| *(no marking)* | `INTERNAL` |

### Model routing

The router runs four stages and explains every decision, including why each rejected model was ruled out.

```mermaid
flowchart LR
    R["Task requirements"] --> F1["Capability filter<br/>vision, JSON, code"]
    F1 --> F2["Policy filter<br/>locality from the registry, fail closed"]
    F2 --> F3["Hardware fit<br/>live VRAM probe"]
    F3 --> SC["Weighted score"]
    SC --> D["Decision + score card"]
    F1 & F2 & F3 -.-> REJ["Rejections with reasons"]
```

| Factor | Weight | Meaning |
|---|---|---|
| task_accuracy | 0.25 | Is this model built for this job? |
| capability_match | 0.20 | Does it have the needed capabilities? |
| context_fit | 0.13 | Will the prompt fit its context window? |
| effort_fit | 0.12 | Did the operator ask for fast or careful? |
| historical_success | 0.09 | Has it worked before on this task type? |
| latency | 0.08 | How fast is it? |
| resource_efficiency | 0.08 | How much VRAM does it need? |
| reliability | 0.05 | How often does it fail? |

### A grounded question, end to end

```mermaid
sequenceDiagram
    actor E as Engineer
    participant UI as React app
    participant API as FastAPI
    participant SEC as Security
    participant KB as Neo4j
    participant R as Router
    participant LLM as Local model
    participant AUD as Audit ledger

    E->>UI: "Which valve isolates P-101?"
    UI->>API: POST task
    API-->>UI: SSE stream opens
    API->>SEC: check permission + clearance
    SEC->>AUD: record decision
    API->>KB: hybrid search, filtered by clearance
    KB-->>API: chunks + graph neighbours
    API->>R: pick model for task + effort
    R-->>API: decision + score card
    API->>LLM: prompt with retrieved evidence
    LLM-->>API: answer
    API->>API: validate citations
    API->>AUD: model, tools, documents, external calls = 0
    API-->>UI: answer, citations, receipt
    UI-->>E: timeline + "View source"
```

## Engineering highlights

- **Sovereignty is enforced in four places, not promised on a slide.** An in-process audit hook on every socket connect and DNS lookup; a sandbox with no network interface at all; model adapters that refuse any non-loopback endpoint at construction; and Compose services bound to `127.0.0.1`. The monitor distinguishes "clean" from "not watching", and it can report BREACHED.
- **Model locality comes from the registry and fails closed.** A model is treated as local only when the registry says so. An unknown model never reaches confidential work.
- **The system refuses its own hallucinations.** The artifact validator compares each citation in a generated file with what retrieval actually returned. A mismatch means no deliverable.
- **Generated text never poses as source text.** OCR output and vision descriptions are stored and shown apart from the page's own words, so a model's description cannot be quoted as the document.
- **An unreadable GPU sensor is "unknown", not "no GPU".** The router keeps working when `nvidia-smi` is blocked, instead of wrongly falling back to CPU.
- **The sandbox reports facts.** If the container cannot start, the task says the code never ran rather than reporting a failed calculation.
- **Roles are one table, enforced three times.** The role chooser, the sidebar and the router guard read the same table, and the server re-checks every request anyway. The frontend decides what is *offered*; the server decides what is *allowed*.
- **A live test suite catches API drift.** Normal frontend tests mock the network. A second suite signs in to a running backend and renders every screen, which is how four screens reading fields the API never sent were found.

## Security posture

| Surface | Exposure |
|---|---|
| `GET /health` | Public, liveness only: `{"status": "ok"}` and nothing else |
| `/docs`, `/redoc`, `/openapi.json` | Disabled unless `ENABLE_API_DOCS=true` |
| `/api/v1/*` | Authenticated and permission-checked per endpoint |
| `/api/v1/system/status` | `ADMIN` and `SECURITY_ADMIN` only |
| `/internal/*` | `ADMIN` only, and kept out of the published schema |

- Login is throttled per account **and** per source. Five failures lock that key, and the lockout applies to the correct password too, so an attacker cannot read success from a changed response.
- Validation errors name the field that failed, never the value submitted.
- Unhandled exceptions return a generic message; detail goes to the log.
- The session token lives in `sessionStorage`, not `localStorage`. This runs on shared industrial workstations, and the token should not outlive the browser session.
- The sandbox container has no network, a read-only root, a tmpfs workspace discarded after the run, all Linux capabilities dropped, `no-new-privileges`, and runs as `nobody`.

The server-side items are covered by the regression tests in `backend/tests/test_security.py`, so a hole cannot silently reopen. Token storage is covered in `frontend/src/test/api.test.ts`. The Compose bindings are configuration, not behaviour, so read `backend/docker-compose.yml` before deploying it anywhere.

## Getting started

### Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer (build machine only; the facility does not need it)
- [Ollama](https://ollama.com) on `127.0.0.1:11434`
- Docker, for Neo4j and the code sandbox
- Tesseract, for OCR on scanned pages

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"   # paste into JWT_SECRET_KEY

uvicorn app.main:app --reload
```

It defaults to SQLite and the local filesystem, so it starts with no external services. API docs are at <http://127.0.0.1:8000/docs> when `ENABLE_API_DOCS=true`.

### Frontend

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173, API proxied to 127.0.0.1:8000
```

`/api`, `/health` and `/internal` are proxied in development, so the app is same-origin in both environments and there is no base URL to get wrong.

### The air-gapped shape

Build the client once with `npm run build` in `frontend/`. The API then serves the whole product at <http://127.0.0.1:8000/> from one process. `./start-demo.sh` does this in one step: it starts the Neo4j container, checks that Ollama is up, waits for the Bolt port and launches the API.

`docker compose up` from `backend/` brings up PostgreSQL, Neo4j, MinIO and the API together, each bound to `127.0.0.1` with credentials from the environment.

### Demo accounts

Password `workbench` for all. The app refuses to seed these unless `DEBUG=true`, so they exist in local development only.

| Email | Role |
|---|---|
| `engineer@mrpl.local` | ENGINEER |
| `analyst@mrpl.local` | ANALYST |
| `manager@mrpl.local` | MANAGER |
| `security@mrpl.local` | SECURITY_ADMIN |
| `admin@mrpl.local` | ADMIN + ENGINEER |

### A five-minute walkthrough

1. Sign in as the engineer and type "hello". You get a normal reply.
2. Ask "Which valve isolates P-101 and what must be confirmed before breaking a flange?" and click **View source** on a citation.
3. Open the Knowledge Base. The two `HIGHLY_CONFIDENTIAL` documents are missing for this user.
4. Type `P-101` into the equipment graph to see everything connected to it across documents.
5. Sign in as `security@mrpl.local`. No chat and no documents, but the Security Center shows zero external calls and the denials in red.
6. Sign in as admin, attach the board note, and watch the approval gate fire.
7. In the Coding Workspace, ask for a calculation over the maintenance readings CSV.

## Local models

The model catalogue is matched to the GPU actually present, in three tiers: 7 GB of VRAM and above, 5 GB and above, and a CPU-sized fallback. On an 8 GB card:

| Model | Role | Pull |
|---|---|---|
| Qwen3 8B | Reasoning, planning, agent JSON | `ollama pull qwen3:8b` |
| Qwen3 1.7B | Fast answers at low effort | `ollama pull qwen3:1.7b` |
| Qwen2.5-Coder 7B | Code for the sandbox | `ollama pull qwen2.5-coder:7b` |
| Gemma3 4B | Vision: scanned pages, P&IDs | `ollama pull gemma3:4b` |
| BGE-M3 | Embeddings | `ollama pull bge-m3` |
| BGE Reranker v2 M3 | Cross-encoder reranking | served by vLLM; lexical fallback otherwise |

Until the models are pulled, the registry reports them unavailable and the router refuses to route. Check `GET /internal/models/health`.

### Demo corpus

18 documents, 1,637 chunks and 353 entities across all four classification levels. It mixes real public documents (a refinery annual report, chemical-safety incident reports, a public inspection report, a CAD asset hierarchy and two P&IDs) with operating documents generated for one imaginary crude unit. The generated SOPs, inspection report, HAZOP worksheet, datasheet register and turnaround note share ISA-5.1 tags such as `P-101`, `V-103` and `PSV-107`, so the graph has something to traverse. Every generated file says in its own text that it is demonstration material.

## Testing

```bash
# backend
cd backend
pytest -q
ruff check app tests

# frontend
cd frontend
npm test              # Vitest
npm run typecheck
npm run build
npm run test:e2e      # Playwright hero flow
```

On the current commit:

| Suite | Result |
|---|---|
| Backend, pytest | 387 tests: API, auth, RBAC, ingestion, retrieval, routing, orchestration, security |
| Frontend, Vitest | 176 passing, 15 skipped (the live suite needs a running API) |
| Live integration | Every screen rendered against a running backend |
| Migrations | 7 Alembic revisions apply in order and reverse to base; `--autogenerate` produces an empty revision, so there is no model drift |
| API schema | 41 published paths; `/internal/*` is deliberately absent |

`backend/scripts/` also holds standalone `verify_*.py` probes, and `backend/docs/testing.md` is the full testing guide.

## Project structure

```text
backend/                 FastAPI modular monolith, one process
├── app/
│   ├── api/             HTTP surface, the only package exposing routes
│   ├── core/            config, auth, storage, events, errors
│   ├── db/              SQLAlchemy models and repositories
│   ├── models/          model registry, Ollama and vLLM adapters, model service
│   ├── routing/         router, scoring, hardware probe, policy wrapper
│   ├── documents/       ingestion, OCR, chunking, embedding
│   ├── knowledge/       Neo4j graph, retrieval, rerank
│   ├── orchestration/   LangGraph executor and run state
│   ├── tools/           tool registry and artifact generators
│   ├── sandbox/         isolated code execution
│   ├── security/        RBAC, policy engine, classification
│   ├── audit/           append-only ledger, network egress monitor
│   └── integrations/    the ports every part plugs into
├── alembic/             schema migrations
├── docs/                design notes for knowledge, orchestration, security, testing
├── scripts/             demo corpus builders and verify_*.py probes
├── tests/
└── docker-compose.yml   PostgreSQL, Neo4j, MinIO and the API, loopback only

frontend/                React single-page app, builds to static files
├── src/
│   ├── lib/             API client, auth, theme, types
│   ├── components/      design system, shell, workbench, state views
│   └── pages/           landing through workbench, documents, security, models
└── e2e/                 Playwright hero flow

start-demo.sh            one-command demo start
```

`backend/README.md` covers the full API surface and the model-routing design. `frontend/README.md` covers the client.

## Status and roadmap

| Area | State |
|---|---|
| API gateway, auth, conversations, tasks, uploads, SSE | Done |
| Model registry, router, Ollama and vLLM adapters | Done |
| Ingestion, OCR, vision, Neo4j graph and hybrid RAG | Done |
| LangGraph orchestration, sandbox, artifact generation and validation | Done |
| RBAC, classification, audit ledger, sovereignty monitor | Done |
| Reranker | Works with a lexical fallback; the cross-encoder needs vLLM |
| Profile settings | Stored in the browser for now, and the panel says so |
| Self-service sign-up | Planned. Accounts are provisioned by an administrator. |
| Policy editor | Planned. The live policy is shown read-only. |
| Runtime model add and remove | Planned. The form generates a catalogue entry instead. |
| Per-user assistant memory | Planned |

Each unbuilt feature is visibly marked in the UI as awaiting its service.

## Ground rules for contributors

- **No external network calls, ever.** This is the project's central claim. Treat it as a hard constraint, not a default.
- **Build interfaces, not dependencies.** Parts talk through `app/integrations/ports.py`, never by importing another part's internals.
- **Fail closed.** An undefined permission is denied. A placeholder must never be more permissive than the real thing will be.
- **Never commit `.env`,** local databases, uploaded files or key material. Copy `.env.example`.

## Team

- [Atul Kumar Singh](https://github.com/mahakaal2005)
- [Chirag Pandey](https://github.com/Chirag240105)
- [Atul Raj Gautam](https://github.com/jackstealer)
- [Rudra Sharma](https://github.com/RudyMontoo)
- [Charanjeet Singh](https://github.com/SinghCharanjeet11)
