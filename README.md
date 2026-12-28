# Know Your Dharma

**An AI-powered scripture intelligence platform for Sanatan Dharma: search, read and ask questions about authentic scriptures, with every answer traced back to the original verse and page.**

> 🚧 **Status: early development (v0.1).** The backend foundation, authentication and scripture data model are in place. Ingestion, retrieval and the user interface are under active development. See [Roadmap](#roadmap).

---

## Why

Much of the authentic Hindu scripture literature exists only as scanned PDFs, or as PDFs typeset in legacy, non-Unicode Devanagari fonts. It cannot be searched reliably, and generic AI chatbots answer questions about it without verifiable sources.

Know Your Dharma takes a different approach:

> It is **not** an AI that claims to know the scriptures. It **retrieves** authoritative source text, **explains** it, and **shows the evidence**.

## Key Features (planned for v1)

- 📜 **Digitised scripture**: scanned and legacy-font PDFs converted into structured, verse-level Unicode text
- 🔎 **Multilingual search**: Sanskrit (Devanagari or transliterated), Hindi and English, with hybrid semantic and keyword retrieval
- 💬 **Grounded Q&A**: answers generated from retrieved verses by a locally hosted LLM, saying so when the evidence is insufficient
- 🔗 **Validated citations**: every citation is checked against the retrieved evidence and links to the verse page and, where permitted, the original scanned page
- 📖 **Scripture viewer**: Sanskrit, transliteration, translations and commentaries side by side, with stable URLs like `/gita/2/47`
- 🧭 **Respect for traditions**: differing interpretations are presented and attributed, not flattened into one
- 🔐 **Enterprise foundations**: Keycloak SSO and RBAC, audit logging, observability, evaluation-gated releases, and privacy by default

## Initial Corpus

The Bhagavad Gita (MVP), then the Valmiki Ramayana, the Mahabharata, the principal Upanishads, and selected Vedas and Puranas.

Content appears publicly only when its edition's rights are cleared. See [Content & Licensing](#content--licensing).

---

## Architecture at a Glance

```text
Browser ─► Edge (CDN/WAF) ─► Next.js ─► FastAPI ─┬─► Keycloak (OIDC)
                                                 ├─► PostgreSQL (system of record)
                                                 ├─► Redis (cache, rate limits, queue) ─► Celery workers
                                                 ├─► Qdrant (vector index)                   │
                                                 ├─► Object storage (PDFs, page images) ◄────┘
                                                 └─► LLM provider (Ollama → vLLM / hosted)

Ingestion:  PDF ─► classify ─► Unicode text | legacy-font decode | OCR ─► parse verses ─► review ─► embed ─► index
Answering:  question ─► hybrid retrieval ─► rerank ─► LLM ─► citation validation ─► answer + sources
```

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.13, FastAPI, SQLAlchemy 2, Pydantic 2, Alembic |
| Data | PostgreSQL 17, Redis 8, Qdrant, MinIO / S3 |
| Identity | Keycloak 26 (OIDC, PKCE, realm-role RBAC) |
| Document AI | PyMuPDF, OpenCV, PaddleOCR / Tesseract, custom legacy-font decoders |
| Retrieval & AI | BGE-M3 embeddings, BM25, RRF, BGE reranker, LangGraph, Ollama |
| Frontend | Next.js, TypeScript, Tailwind CSS, shadcn/ui, TanStack Query |
| Ops | Docker, GitHub Actions, OpenTelemetry, Prometheus, Grafana, Loki, Langfuse, Terraform |
| Quality | pytest, Playwright, ruff, RAGAS, DeepEval |

---

## Getting Started

**Prerequisites:** Docker, Python 3.13, Git.

```bash
# 1. Configure
cp .env.example .env              # fill in strong passwords

# 2. Start infrastructure (PostgreSQL, Redis, Qdrant, Keycloak)
docker compose up -d

# 3. Backend
uv sync                           # needs uv: https://docs.astral.sh/uv/
uv run alembic upgrade head
uv run uvicorn backend.app.main:app --reload --port 8000

# 4. Check
curl http://localhost:8000/api/v1/health
```

Keycloak's database and realm are created automatically on first start; you only create a test user. That, along with tests, migrations and troubleshooting, is covered in **[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)**.

### Run tests

```bash
uv run python -m pytest
uv run ruff check .
```

## Repository Structure

```text
backend/          FastAPI app (api, core, db, models, schemas, services) + Alembic migrations
site/             Static public site for knowyourdharma.in (deployed to GitHub Pages from main)
frontend/         Next.js web app (planned)
ingestion/        Source parsers and loaders (Bhagavad Gita implemented; OCR planned)
workers/          Background workers (planned)
rag/  llm/        Retrieval, RAG orchestration, model providers (planned)
evaluation/       Golden datasets and evaluation harness (planned)
infrastructure/   IaC and deployment (planned)
scripts/          Investigation and maintenance scripts
tests/            Test suite
docs/             PRD, architecture, security, development guides
data-sources/     Local-only source PDFs (git-ignored)
```

## Documentation

| Document | Purpose |
|---|---|
| [Product Requirements (PRD)](docs/PRD.md) | Vision, scope, requirements, launch plan, open questions |
| [Architecture](docs/ARCHITECTURE.md) | Components, data model, pipelines, deployment |
| [Security](docs/SECURITY.md) | Vulnerability reporting, threat model, controls |
| [Development](docs/DEVELOPMENT.md) | Local setup, workflow, conventions |

---

## Roadmap

| Phase | Focus | Status |
|---|---|---|
| 0–1 | Engineering foundation, core infrastructure | ✅ Done |
| 2 | Keycloak authentication & RBAC | ✅ Done (audit logging pending) |
| 3 | Document management, object storage, rights registry | ⬜ Next |
| 4 | Text extraction (legacy fonts), OCR, parsing | 🟡 In progress |
| 5 | Scripture knowledge base, canonical references, concordance | 🟡 Data model done |
| 6–8 | Hybrid retrieval, local LLM, grounded RAG with citation validation | ⬜ Planned |
| 9–10 | Agentic orchestration, web application | ⬜ Planned |
| 11–12 | Evaluation hardening, observability | ⬜ Planned |
| 13–14 | Trust/legal readiness, production launch | ⬜ Planned |

Full phase definitions: [PRD §41](docs/PRD.md). Launch stages: [PRD §60](docs/PRD.md).

## Principles

**Source first** · **Evidence before generation** · **Never hide uncertainty** · **Separate source from interpretation** · **Respect rights and traditions** · **Privacy by default** · **Build for measurement**

---

## Content & Licensing

- **Scripture content:** the original Sanskrit texts are generally in the public domain, but modern translations, commentaries and page scans may be under copyright. This repository contains **no scripture PDFs or extracted copyrighted text**. Source material is kept locally and is shown publicly only under a documented rights status ([PRD §48](docs/PRD.md)).
- **Rights holders:** if you believe content on the platform infringes your rights, contact `copyright@{domain}`.
- **Code licence:** not yet chosen. Until one is published, all rights are reserved.

## Security

Please report vulnerabilities privately to `security@{domain}`. See [SECURITY.md](docs/SECURITY.md). Do not open public issues for security problems.

## Disclaimer

Know Your Dharma is an AI-assisted study tool. It is not a religious authority and does not replace qualified teachers or scholars. AI-generated explanations may contain errors. Always check the cited source.
