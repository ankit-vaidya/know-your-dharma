# Know Your Dharma: Architecture

**Status:** Living document. It describes the current implementation and the target architecture.  
**Last updated:** 2026-12-21  
**Related:** [PRD](PRD.md) · [SECURITY](SECURITY.md) · [DEVELOPMENT](DEVELOPMENT.md)

The PRD defines *what* the platform must do and *why*. This document describes *how* it is built. When the two conflict, the PRD wins and this document is updated to match.

---

## 1. Implementation Status

| Area | Status |
|---|---|
| Local infrastructure (PostgreSQL, Redis, Qdrant, Keycloak via Docker Compose) | ✅ Implemented |
| FastAPI backend skeleton, health endpoints | ✅ Implemented |
| Keycloak OIDC token validation, `/auth/me`, realm-role RBAC dependency | ✅ Implemented |
| Scripture data model + Alembic migrations | ✅ Implemented |
| Canonical references (`services/references.py`), verse labels, edition rights table | 🟡 Code and unit tests done; migration `5c2e8b1f4a7d` not yet run against PostgreSQL |
| Bhagavad Gita Sanskrit loader (`ingestion/gita`, gita/gita source), verse speakers, GRETIL cross-check | 🟡 Parse step and cross-check done and tested on the real files; 40 differences await review; load step and migration `9d4b7e2a1c6f` not yet run against PostgreSQL |
| Legacy-font (Chanakya) text extraction | ⬜ Planned |
| MinIO object storage | ⬜ Planned |
| Ingestion workers (Celery) | ⬜ Planned |
| OCR pipeline | ⬜ Planned |
| Embeddings, hybrid retrieval, reranking | ⬜ Planned |
| LLM service + RAG + citation validation | ⬜ Planned |
| Next.js frontend | ⬜ Planned |
| Observability stack | ⬜ Planned |
| Production deployment | ⬜ Planned |

### Pending environment work

No development machine currently has Docker (a workstation was factory-reset on 2026-12). Until it is reinstalled, work continues on code that needs no running services. Do these once Docker Desktop (WSL2 backend) is back, following [DEVELOPMENT.md](DEVELOPMENT.md) §3:

1. `wsl --install`, then install Docker Desktop and run `docker compose up -d`.
2. Recreate the Keycloak realm, roles, clients and test user (DEVELOPMENT.md §3.3–3.4). Export the realm to `infrastructure/keycloak/realm-export.json` this time, so the next rebuild is one command.
3. Verify the migrations (`5c2e8b1f4a7d` and `9d4b7e2a1c6f` have never run against PostgreSQL): `uv run alembic upgrade head`, then `uv run alembic downgrade -2`, then `uv run alembic upgrade head`.
4. Check `GET /api/v1/health/database` and the other health endpoints.
5. Run the Bhagavad Gita loader for the first time: `uv run python -m ingestion.gita load --dry-run`, check the report, then run it without `--dry-run`. Run it a second time and confirm everything is reported as unchanged.

Remove this section when it is done.

---

## 2. System Context

```mermaid
flowchart LR
    visitor([Visitor / User]) -->|HTTPS| edge[Edge: DNS · CDN · WAF]
    staff([Content manager / Reviewer / Admin]) -->|HTTPS + MFA| edge
    edge --> web["Next.js web app<br/>{domain}"]
    edge --> api["FastAPI<br/>api.{domain}"]
    edge --> kc["Keycloak<br/>auth.{domain}"]
    web --> api
    web --> kc
    api --> kc
    api --> pg[(PostgreSQL)]
    api --> redis[(Redis)]
    api --> qd[(Qdrant)]
    api --> obj[(Object storage<br/>MinIO / S3)]
    api --> llm[LLM provider<br/>Ollama → vLLM / cloud]
    redis --> workers[Celery workers]
    workers --> pg
    workers --> qd
    workers --> obj
    api --> smtp[Transactional email]
    kc --> smtp
```

---

## 3. Components

| Component | Responsibility | Tech | Code location |
|---|---|---|---|
| Web app | Public verse pages (SSR), search, chat, viewer, admin UI | Next.js, TypeScript, Tailwind, shadcn/ui | `frontend/` |
| API | REST API, authz, orchestration of retrieval/LLM, streaming | FastAPI, SQLAlchemy 2, Pydantic 2 | `backend/app/` |
| Identity | Users, login, MFA, roles, tokens | Keycloak 26 (OIDC) | `docker-compose.yml` |
| Relational store | System of record | PostgreSQL 17 | `backend/app/models/`, `backend/alembic/` |
| Cache / broker | Caching, rate limits, Celery broker | Redis 8 | `backend/app/services/redis.py` |
| Vector store | Dense (and sparse) vectors with metadata payloads | Qdrant 1.18 | `backend/app/services/qdrant.py` |
| Object storage | PDFs, page images, OCR output, eval artifacts | MinIO (dev) → S3-compatible | planned |
| Ingestion | Classification, extraction, OCR, parsing, embedding, indexing | Python, PyMuPDF, OpenCV, PaddleOCR/Tesseract | `ingestion/`, `workers/` |
| Retrieval & RAG | Query understanding, hybrid retrieval, rerank, generation, citation validation | BGE-M3, BGE reranker, LangGraph | `rag/`, `llm/` |
| Evaluation | Gold sets, OCR/retrieval/RAG/safety metrics, CI gates | RAGAS, DeepEval, pytest | `evaluation/` |
| Infrastructure | IaC, deployment manifests | Terraform, Docker, (K8s later) | `infrastructure/` |

---

## 4. Repository Layout

```text
know-your-dharma/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI routers (v1) and dependencies (auth, RBAC)
│   │   ├── core/           # settings, security (JWT/JWKS)
│   │   ├── db/             # SQLAlchemy base + session
│   │   ├── models/         # ORM models
│   │   ├── schemas/        # Pydantic request/response models
│   │   ├── services/       # Redis, Qdrant, user services
│   │   └── main.py         # FastAPI app
│   ├── alembic/            # migrations
│   └── pyproject.toml
├── frontend/               # Next.js app (planned)
├── ingestion/              # parse sources → reviewable JSONL → load into PostgreSQL (Gita loader implemented; OCR planned)
├── workers/                # Celery worker entrypoints (planned)
├── rag/                    # retrieval + RAG orchestration (planned)
├── llm/                    # model provider interface + adapters (planned)
├── evaluation/             # gold-set manifests, eval harness (planned)
├── infrastructure/         # Terraform / deployment (planned)
├── database/               # DB init scripts (planned)
├── scripts/                # one-off investigation and maintenance scripts
├── tests/                  # API/integration tests
├── data-sources/           # LOCAL ONLY: source PDFs; git-ignored
├── docs/                   # PRD, architecture, security, development
├── docker-compose.yml      # local infrastructure
└── alembic.ini
```

Python imports are rooted at the repository: `backend.app...`. Run tools from the repo root.

---

## 5. Data Model

### 5.1 Implemented

```mermaid
erDiagram
    SCRIPTURE ||--o{ EDITION : "has"
    SCRIPTURE ||--o{ SECTION : "has"
    SOURCE ||--o{ EDITION : "provides"
    SOURCE ||--o{ DOCUMENT : "provides"
    EDITION ||--o{ DOCUMENT : "physical files"
    EDITION ||--o{ VERSE_CONTENT : "text of"
    EDITION ||--o| EDITION_RIGHTS : "governed by"
    SECTION ||--o{ SECTION : "parent of"
    SECTION ||--o{ VERSE : "contains"
    VERSE ||--o{ VERSE_CONTENT : "rendered as"
    DOCUMENT ||--o{ INGESTION_JOB : "processed by"

    SCRIPTURE {
        uuid id
        string name
        string slug
        string code
        string numbering_system
        string tradition
    }
    SOURCE {
        uuid id
        string name
        string source_type
        string url
        string license
    }
    EDITION {
        uuid id
        string title
        string language
        string translator
        string commentator
        string publisher
        string edition_identifier
    }
    EDITION_RIGHTS {
        uuid edition_id
        string rights_status
        string licence
        string display_policy
        bool page_image_allowed
        string attribution_text
    }
    SECTION {
        uuid id
        uuid parent_id
        string section_type
        int number
        string name
        string reference
        int sort_order
    }
    VERSE {
        uuid id
        int verse_number
        string verse_label
        string speaker
        string recension
        string reference
        int sort_order
    }
    VERSE_CONTENT {
        uuid id
        string content_type
        string language
        text text
        string source_reference
    }
    DOCUMENT {
        uuid id
        string title
        string document_type
        string file_hash
        string storage_uri
        string version
    }
    INGESTION_JOB {
        uuid id
        string status
        int records_processed
        int records_created
        int records_skipped
    }
    USER {
        uuid id
        uuid keycloak_user_id
        string email
        string display_name
        bool is_active
    }
```

Key design choices:

- **Generic hierarchy.** `sections` is self-referencing and has a `section_type`, so each scripture keeps its own divisions (Parva/Adhyaya, Kanda/Sarga, Chapter).
- **Verse vs. content.** A `verse` is the canonical unit. Its text lives in `verse_contents`, which is unique per `(verse, edition, content_type, language)`. Different translations of the same verse therefore stay linked (PRD §10).
- **Canonical references.** `scriptures.code` + the section path + the verse label form the reference (`BG.2.47`, `MBH.1.9.5+1`). Section and verse references are unique, and every reference is built by `services/references.py`. `verses.verse_label` is `"5"` for a numbered verse and `"5+1"` for an unnumbered one; `verse_number` keeps the integer part for sorting, and a check constraint keeps the two consistent. `verses.recension` marks verses outside the main text (PRD §9.2).
- **Rights are explicit.** `edition_rights` defaults to `pending` / display `none`, so nothing is public until someone records a decision (PRD §48).
- **Volumes belong to documents, not scriptures.** How a publisher splits a work into volumes is a property of the physical files.
- **Users mirror Keycloak.** `users.keycloak_user_id` = the token's `sub`. The row is created just in time on first authenticated request (`services/users.get_or_create_user`).

### 5.2 Planned additions

See PRD §20 for the full list. The most architecturally significant are:

- Rights enforcement at query time, using `edition_rights` (PRD §48.3)
- `verse_concordance`: edition-native ↔ canonical references (PRD §9.2)
- `document_pages` and `extraction_runs`: per-page state and pipeline provenance
- `content_revisions` and `review_tasks`: editorial workflow (PRD §51)
- `organizations`: tenant boundary. The public corpus is shared; private data is scoped per organization.
- `chat_sessions`, `messages`, `citations`, `feedback`, `audit_logs`, `consents`, `model_usage`, `prompt_versions`

---

## 6. Ingestion Pipeline

```mermaid
flowchart TD
    up[Upload PDF] --> hash{Hash seen before?}
    hash -->|yes| dup[Link to existing document]
    hash -->|no| store[Store original in object storage<br/>immutable, versioned]
    store --> classify[Per-page classification]
    classify -->|Unicode text layer| direct[Direct extraction · PyMuPDF]
    classify -->|Legacy font: Chanakya, Kruti Dev…| legacy[Glyph→Unicode mapping table]
    classify -->|Image only| ocr[Render → OpenCV preprocess → OCR]
    legacy -->|validation fails| ocr
    direct --> norm[Unicode NFC normalisation]
    legacy --> norm
    ocr --> norm
    norm --> layout[Layout + language detection]
    layout --> parse[Scripture parser → sections / verses / contents]
    parse --> gate{Quality gates}
    gate -->|pass| embed[Embed · BGE-M3]
    gate -->|fail| review[Review queue] --> embed
    embed --> index[Upsert to versioned Qdrant collection<br/>payload: reference, edition, lang, rights, pipeline version]
```

Properties:

- **Idempotent and resumable.** Each work unit is keyed by `(file_hash, page, pipeline_version)`, so a retry never duplicates verses or vectors.
- **Page-level state.** One bad page cannot fail a whole volume; the document goes to `PARTIALLY_FAILED`.
- **Provenance.** Every text record points to its document, page, bounding box and extraction run.
- **Legacy fonts.** Glyph→Unicode mapping tables will live in `ingestion/`, be versioned, and have their own unit tests.

### 6.1 Implemented: structured-source loader

For sources that are already Unicode text (no OCR), ingestion runs in two steps:

1. **Parse** (`python -m ingestion.<scripture> parse`): source files → a JSONL file of records (`ingestion/records.py`) in `data-sources/processed/`. No database needed. The parser cleans the text (`ingestion/text.py`), assigns canonical references, and records its own name, version and the inputs' SHA-256 checksums in the file header.
   Known encoding errors (a vowel sign after a virama, `श्रृ` for `शृ`, `ृ`+nukta for `ॄ`) are repaired here, and every repair is listed in the header.
2. **Cross-check** (optional, `python -m ingestion.gita crosscheck`): compare the parsed text with an independent source (GRETIL's BORI text, transliterated by `ingestion/transliterate.py`) and write a review table. Internal only; changes nothing.
3. **Load** (`python -m ingestion.<scripture> load [--dry-run]`): JSONL → PostgreSQL (`ingestion/load.py`). Rows are matched on natural keys, so re-runs are idempotent. If a stored row differs from the input, the stored values are kept and the difference is written to a load report for review. Rights records are created once and never overwritten.

Verse content for the Gita is stored as `mula` (the Sanskrit verse, normalised) and, where the edition prints one, `speaker_line` (e.g. "अर्जुन उवाच"). `verses.speaker` is the canonical speaker key (`krishna`, `arjuna`, `sanjaya`, `dhritarashtra`): the speaker of the nearest preceding speaker line, so a narrator quoting someone keeps the narrator as speaker.

---

## 7. Retrieval & Answer Generation

```mermaid
flowchart TD
    q[User question] --> guard_in[Input safety + rate limit]
    guard_in --> qu[Query understanding<br/>language, script, transliteration normalisation, intent]
    qu --> route{Route}
    route -->|verse lookup| exact[Exact reference lookup]
    route -->|concept| hybrid
    subgraph hybrid[Hybrid retrieval]
        dense[Dense · Qdrant] --> fuse[RRF fusion]
        lex[BM25 / sparse] --> fuse
    end
    fuse --> rerank[BGE reranker]
    exact --> ctx
    rerank --> ctx[Context selection<br/>rights filter, diversity across commentaries]
    ctx --> enough{Enough evidence?}
    enough -->|no| insuff[Insufficient-evidence response]
    enough -->|yes| gen[LLM generation · streamed<br/>versioned prompt]
    gen --> cite["Citation validation<br/>references ⊆ retrieved evidence, quotes match"]
    cite --> guard_out[Output safety]
    guard_out --> ans[Answer + citations + AI label]
```

### LLM provider interface

```text
FastAPI route → LLMService → ModelProvider (interface)
                                 ├── OllamaProvider      (dev / initial)
                                 ├── VLLMProvider        (GPU server)
                                 └── HostedProvider      (optional fallback; privacy-disclosed)
```

The interface exposes `generate(stream=True)`, `health()`, and model metadata. The service handles timeouts, failover order, and the circuit breaker. If no provider is available, the API degrades to search-only.

### Caching

| Cache | Key includes | Notes |
|---|---|---|
| Exact response | normalised query + corpus/index/prompt/model versions | Single-turn questions only |
| Semantic | query embedding + same versions | Similarity threshold; sampled for evaluation |
| Application | scripture metadata, verse pages | Invalidated on publish |

---

## 8. Authentication & Authorization

- **Flow:** the browser uses Authorization Code + PKCE against Keycloak. The SPA/SSR app sends the access token to the API as a `Bearer` token.
- **Validation** (`backend/app/core/security.py`): signature checked against the JWKS (RS256); `iss`, `aud` (= `kyd-api`), `exp`, `iat` and `sub` are required.
- **Identity:** `api/dependencies.get_current_user` maps `sub` to the user record and rejects inactive users.
- **RBAC:** `require_role("<role>")` checks `realm_access.roles`. The roles are `super_admin`, `admin`, `content_manager`, `reviewer` and `user` (PRD §19).
- **Planned:** cache the JWKS client at module level instead of creating it per request; permission-level checks (not only roles); and organization scoping.

---

## 9. Deployment Topology (target)

```text
Internet
   │
Edge (DNS, TLS, CDN, WAF)  ── status.{domain} (separate host)
   │
Reverse proxy (Traefik/Nginx) ─ TLS to origin
   ├── web        {domain}
   ├── api        api.{domain}
   ├── keycloak   auth.{domain}   (admin console blocked at proxy)
   └── admin      admin.{domain}  (restricted access)
   │
Private network
   ├── PostgreSQL (app DB + keycloak DB)   → WAL archive → off-site backup
   ├── Redis
   ├── Qdrant                               → snapshots → object storage
   ├── Object storage (S3-compatible)       → versioned + replicated
   ├── Celery workers (CPU)
   ├── GPU inference (Ollama/vLLM)          → or hosted provider
   └── Observability: Prometheus, Grafana, Loki, Langfuse, error tracking
```

Environments: `local` → `staging` → `production`. The same images are promoted between them; configuration comes only from environment variables and secrets (PRD §53).

---

## 10. Cross-cutting Concerns

| Concern | Approach |
|---|---|
| Configuration | `pydantic-settings` reading `.env`; no secrets in code |
| Migrations | Alembic, expand → migrate → contract for zero-downtime |
| Observability | OpenTelemetry traces (API → retrieval → LLM), Prometheus metrics, structured JSON logs to Loki, Langfuse for LLM traces |
| Error handling | Consistent JSON error envelope; no stack traces to clients |
| API versioning | `/api/v1/...` prefix; breaking changes → `/v2` |
| Multi-tenancy | `organization_id` on private records; RLS when enabled; Qdrant payload filter |
| Rights enforcement | Filter at retrieval and again at render (defence in depth) |

---

## 11. Architecture Decision Records

Significant decisions are recorded in `docs/adr/NNNN-title.md` (context → decision → consequences). The initial set, to be written:

| ADR | Decision |
|---|---|
| 0001 | PostgreSQL is the system of record; Qdrant is a rebuildable index |
| 0002 | Keycloak for identity (OIDC), with roles in realm roles |
| 0003 | Generic `sections` hierarchy instead of fixed volume/chapter tables |
| 0004 | Canonical reference format `CODE.div…verse`, `+k` labels for unnumbered verses, plus a concordance table |
| 0005 | Legacy-font decoding and glyph-map repair are preferred over OCR for digital PDFs |
| 0006 | Self-hosted Langfuse instead of LangSmith |
| 0007 | Blue/green Qdrant collections for re-embedding |
