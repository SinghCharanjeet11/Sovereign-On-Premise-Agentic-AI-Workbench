---
title: Sovereign Agentic AI Workbench
emoji: 🛡️
colorFrom: gray
colorTo: green
sdk: docker
app_port: 7860
pinned: false
short_description: Air-gapped agentic AI over confidential plant documents
---

# Sovereign On-Premise Agentic AI Workbench: live demo

An AI workbench for confidential industrial documents that runs entirely on its own
hardware: local open-weight models, clearance-filtered retrieval, cited answers, an
approval gate for highly confidential work, and an audit ledger that counts every
outbound network call.

Source: https://github.com/SinghCharanjeet11/Sovereign-On-Premise-Agentic-AI-Workbench

## Demo accounts

Password `workbench` for all:

| Email | Role |
|---|---|
| `engineer@mrpl.local` | Engineer |
| `analyst@mrpl.local` | Analyst |
| `manager@mrpl.local` | Manager (approvals) |
| `security@mrpl.local` | Security admin (audit, no corpus) |
| `admin@mrpl.local` | Admin |

Try: sign in as the engineer and ask *"Which valve isolates P-101 and what must be confirmed
before breaking a flange?"*, then click **View source** on a citation.

## How this demo differs from the full deployment

This Space runs on a free 2-vCPU machine, so it uses the system's CPU tier:

- **Qwen3 1.7B** for reasoning and **BGE-M3** for embeddings, served by Ollama on loopback
  inside the container. A grounded answer takes about one to two minutes on CPU;
  "hello" is much quicker.
- Retrieval uses the built-in fallback instead of Neo4j, so the equipment graph is limited.
- The Docker code sandbox is off, because a Space cannot start containers.
- The corpus is the generated demonstration set: synthetic documents for one imaginary unit.
- Everything resets when the Space restarts.
