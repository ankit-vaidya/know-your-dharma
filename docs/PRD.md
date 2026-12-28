# Know Your Dharma

**Product Requirements Document (PRD)**  
**Version:** 1.1  
**Status:** Draft / Foundation  
**Product Type:** Enterprise-grade AI-powered Scripture Intelligence Platform  
**Initial Domain:** Sanatan Dharma  
**Primary Languages:** Sanskrit, Hindi, English  
**Public web domain:** `{domain}`: the project's purchased domain. Replace `{domain}` throughout with the real domain name.

## Document Control

| Field | Value |
|---|---|
| Owner | Project maintainer (product + engineering) |
| Reviewers | Project maintainer; scholarly/editorial advisor once appointed (see §51) |
| Last updated | 2026-12-14 |
| Related documents | [ARCHITECTURE.md](ARCHITECTURE.md), [SECURITY.md](SECURITY.md), [DEVELOPMENT.md](DEVELOPMENT.md), [README](../README.md) |

### Change Log

| Version | Date | Summary |
|---|---|---|
| 1.0 | 2026-08 | Initial foundation PRD. |
| 1.2 | 2026-12-21 | Added a fourth extraction path for Unicode fonts with broken glyph mapping (§8). Added verse labels (`5+1`) and recension marking for unnumbered verses (§9.1, §9.2), based on a survey of the Gita Press Mahabharata and Ramayana PDFs. Recorded the Bhagavad Gita canonical numbering (§9.2). Added licensing guidance per content type (§48.1) and the open question on translation sources, including LLM-generated translations (Q9). |
| 1.1 | 2026-12-14 | Added sections on content rights, privacy, responsible AI, editorial governance, public web presence, hosting and cost, non-functional requirements, operations, user stories, metrics, positioning, launch plan and open questions (§48–§62). Added a legacy-font extraction path, a canonical reference/concordance spec, review states, and anonymous read access. Aligned the data model with the implemented schema. Replaced LangSmith with self-hosted Langfuse. Moved workstation details to DEVELOPMENT.md. |

### Requirement Language

**must** marks a requirement that is mandatory for the release it is scoped to. **should** marks a strong recommendation. **may** marks something optional.

---

## 1. Product Vision

**Know Your Dharma** is an AI-powered Scripture Intelligence Platform designed to help users explore, search, understand, and study authentic Sanatan Dharma scriptures using modern AI technologies.

The platform will combine:

- Digitization of scanned scripture documents
- Sanskrit and Hindi OCR
- Structured scripture extraction
- Multilingual semantic search
- Hybrid RAG
- Local LLM-based response generation
- Citation-backed answers
- Scripture/page-level evidence
- Agentic workflows
- Secure user accounts
- Enterprise-grade storage, monitoring, evaluation, and administration

The primary objective is **not to create an AI that claims to know the scriptures**, but to create an AI system that can **retrieve authoritative source material and explain it to the user while clearly showing the underlying evidence**.

---

# 2. Problem Statement

A significant amount of authentic Hindu/Sanatan Dharma literature is available as scanned PDFs rather than machine-readable digital text.

These documents may contain:

- Sanskrit verses
- Hindi translations
- Sanskrit/Hindi commentary
- Chapter and verse numbering
- Footnotes
- Multiple columns
- Page headers and footers
- Complex layouts
- Scanned images

Traditional PDF text extraction frequently fails on these documents.

This creates several problems:

1. Scripture cannot be reliably searched.
2. Conventional RAG systems cannot directly consume scanned pages.
3. OCR may introduce Sanskrit/Hindi errors.
4. Verse structure can be lost during extraction.
5. AI-generated answers may lack reliable citations.
6. Users cannot easily verify an AI response against the original source.
7. Large scripture collections are difficult to navigate manually.

Know Your Dharma will address these problems through an end-to-end document intelligence and RAG platform.

---

# 3. Product Goals

## 3.1 Primary Goals

### G1 — Digitize Scripture

Convert scanned and digital scripture PDFs into structured, searchable data.

### G2 — Sanskrit/Hindi OCR

Provide reliable OCR for Sanskrit and Hindi scripture content, including scanned pages.

### G3 — Structured Knowledge Base

Transform OCR output into structured entities such as:

- Scripture
- Volume
- Parva/Kanda
- Chapter
- Verse
- Sanskrit text
- Hindi translation
- Commentary
- Page
- Edition
- Publisher

### G4 — Multilingual Search

Allow users to search using:

- Sanskrit
- Hindi
- English
- Transliteration where supported

### G5 — Grounded AI Answers

Generate answers using retrieved scripture evidence rather than relying solely on the model's internal knowledge.

### G6 — Citation and Evidence

Every significant answer should provide source references such as:

- Scripture
- Volume
- Chapter
- Verse
- Page
- Edition/Publisher
- Original scanned page where available

### G7 — Local LLM

Use a locally hosted LLM for final response generation during development and initial deployment.

The model runtime must remain abstracted so that the system can later support larger models or GPU servers.

### G8 — Enterprise Architecture

Support:

- Authentication
- Authorization
- User management
- Persistent storage
- Caching
- Audit logging
- Observability
- Evaluation
- Background processing
- Secure APIs
- Scalable deployment

---

# 4. Non-Goals for Initial Release

The following will not be part of the first production milestone:

- Full multi-religion support
- Native mobile application (the web app must still be mobile-responsive, and may be installable as a PWA; see §54)
- Fine-tuning a foundation model
- Voice-first interaction
- Automatic Sanskrit pronunciation generation
- Complete knowledge graph implementation
- Autonomous religious interpretation
- Replacing qualified scholars or teachers
- Taking a position on which sampradaya (school of thought) is correct
- Hosting content whose rights status has not been cleared (see §48)

These may be considered in future releases, except the last two, which are permanent product constraints.

---

# 5. Target Users

## 5.0 Anonymous Visitors

People who arrive from search engines or shared links. They can read public verse pages and use basic search without creating an account (see §17 and §52).

## 5.1 General Users

People who want to:

- Understand scripture
- Search for teachings
- Ask questions about concepts
- Find relevant verses

## 5.2 Students

Users studying:

- Bhagavad Gita
- Ramayana
- Mahabharata
- Upanishads
- Other scriptures

## 5.3 Researchers

Users who need:

- Source-level search
- Verse references
- Original Sanskrit
- Hindi translations
- Cross-scripture research

## 5.4 Content/Knowledge Managers

Users responsible for:

- Uploading documents
- Reviewing OCR
- Correcting extracted text
- Managing scripture metadata

## 5.5 Administrators

Users responsible for:

- User management
- Permissions
- System monitoring
- Document management
- Audit logs
- Evaluation
- Platform configuration

## 5.6 Editorial / Scholarly Advisor

A qualified person (or small group) who:

- Approves which sources and editions enter the public corpus
- Signs off on structural parsing and canonical references for each scripture
- Reviews responses flagged as doctrinally sensitive
- Advises on responsible-AI policy (§50)

Detailed user stories for each persona are in §57.

---

# 6. Initial Scripture Corpus

The initial corpus will focus on Sanatan Dharma.

Potential initial sources include:

- Bhagavad Gita
- Mahabharata
- Valmiki Ramayana
- Upanishads
- Selected Vedas
- Selected Puranas
- Other authoritative texts added later

Development and internal evaluation will begin with the scripture PDFs already available, including Gita Press material.

> **Rights gate:** content may be used for internal development and evaluation once it is acquired. It may be shown publicly on `{domain}` only after its Edition has a cleared rights status (§48). Gita Press translations, commentaries and page scans must be treated as copyrighted until permission is obtained or public-domain status is verified.

To unblock a public launch, the corpus plan should include public-domain or openly licensed alternatives, each verified individually. Candidates:

- Unicode Sanskrit texts from GRETIL, Sanskrit Documents and Wikisource (check each file's licence)
- Older translations whose authors' copyright has expired, e.g. 19th- and early 20th-century English translations
- Editions whose publishers grant explicit permission

The platform must be designed so additional scriptures can be added without changing the core architecture.

---

# 7. Core Product Capabilities

## 7.1 Document Management

Administrators/content managers should be able to:

- Upload PDFs
- View document metadata
- Track processing status
- View document versions
- Retry failed processing
- Delete documents according to permissions
- View processing history

- Record the source, edition and rights status at upload time (§48)
- Deduplicate uploads by content hash (`documents.file_hash`)

### Document states

```text
UPLOADED
↓
CLASSIFYING            (digital-Unicode / digital-legacy-font / scanned / mixed)
↓
TEXT_EXTRACTION        (digital PDFs)   or   OCR_PROCESSING (scanned pages)
↓
PARSING
↓
NEEDS_REVIEW           (only when quality gates fail; see §40 and §51)
↓
EMBEDDING
↓
INDEXING
↓
READY
```

Other states:

```text
FAILED             unrecoverable error; retry possible after a fix
PARTIALLY_FAILED   some pages or verses failed; the rest are usable and failures can be retried individually
ARCHIVED           withdrawn from retrieval (rights withdrawn, superseded edition, takedown); original kept
```

State transitions must be recorded per document and per page so that ingestion can resume (§34).

---

# 8. Text Extraction & OCR Requirements

The platform must support four kinds of PDF, and must route each page to the right extraction path:

| PDF type | Detection signal | Extraction path |
|---|---|---|
| Digital, Unicode | Extractable text that decodes to valid Devanagari/Latin Unicode | Direct text extraction (PyMuPDF) |
| Digital, legacy font | Extractable text that is mojibake in Unicode; embedded fonts such as Chanakya, Kruti Dev or Walkman-Chanakya | Font-specific glyph→Unicode mapping, then normalisation |
| Digital, Unicode font with broken glyph mapping | Text is in a Unicode font (e.g. Noto Sans Devanagari), but conjuncts and some vowel signs extract as Latin-1/Latin Extended characters because the PDF's ToUnicode map is incomplete | Font-specific glyph→Unicode repair table, then normalisation |
| Scanned | No text layer, or only an image layer | OCR pipeline (below) |

Example of the broken-glyph-mapping case: the Gita Press Mahabharata PDFs (PDF-XChange, Noto Sans Devanagari) render correctly, but `श्लोक` extracts as `Ȏोक` and `प्रकार` as `Ēकार`. Simple letters are correct Unicode; only the conjunct and ligature glyphs need repair. Repair tables follow the same rules as legacy-font mapping tables below.

Many Hindi/Sanskrit publications are typeset in **legacy, non-Unicode fonts**. The text in these PDFs looks correct when rendered but extracts as Latin garbage. Converting them with a verified mapping table is usually far more accurate than OCR, so it must be attempted first. Each mapping table must:

- Be versioned
- Have its own test suite of known glyph sequences → expected Unicode
- Fall back to OCR for any page whose decoded text fails validation (e.g. invalid conjunct sequences, a high rate of unknown glyphs)

All extracted text must be normalised (Unicode NFC, consistent danda/double-danda, nukta and chandrabindu handling) before parsing. Encoding errors that are impossible in Sanskrit (for example a vowel sign straight after a virama, or `श्रृ` for `शृ`) are repaired at the same step, and every repair is recorded. Repairs never cover spelling or reading differences, which go to review.

### OCR pipeline (scanned pages)

```text
PDF
 ↓
Page Extraction
 ↓
Image Preprocessing
 ↓
OCR
 ↓
Layout Detection
 ↓
Language Detection
 ↓
Text Segmentation
 ↓
Quality Validation
```

OCR should support:

- Sanskrit
- Hindi
- English where applicable

### OCR output should include

- Extracted text
- Page number
- Bounding boxes where available
- OCR confidence
- Detected language
- Processing metadata

### Low-confidence OCR

Pages or sections below a configured confidence threshold should be flagged for review rather than silently treated as authoritative.

### Known hard cases

The following must be tracked as separate quality categories in OCR evaluation (§27):

- Vedic accent marks (svaras: udātta, anudātta, svarita) in Vedic texts
- Dense conjuncts and old-style ligatures
- Mixed Sanskrit verse and Hindi prose on the same page
- Footnotes and variant readings
- Faded or skewed scans
- Two-column page layouts, where verse and translation run in parallel columns (e.g. the Gita Press Valmiki Ramayana scans)
- Verses that span three or more lines, and translations numbered as ranges (`१७-१८`) that must not be mistaken for verse numbers

### Pipeline versioning

Every extracted text record must store the extractor or OCR engine name and version, the mapping-table version, and the preprocessing settings that produced it (§51).

---

# 9. Scripture Structure Extraction

OCR output should be transformed into structured scripture entities.

Example conceptual structure:

```text
Scripture
 └── Section (recursive: Volume / Parva / Kanda / Sarga / Adhyaya / Chapter ...)
      └── Verse
           └── VerseContent (per Edition, content type and language)
                ├── Sanskrit (mula)
                ├── Transliteration
                ├── Hindi Translation
                ├── English Translation
                └── Commentary
```

The hierarchy is modelled as a generic, self-referencing `Section` with a `section_type`, not as fixed Volume/Chapter tables. This lets each scripture keep its own traditional divisions.

Volumes are a property of a physical **Edition/Document**, not of the scripture itself. A scripture's canonical structure must not depend on how a publisher split it into volumes.

## 9.1 Canonical Reference Specification

Each verse must have a stable, human-readable **canonical reference** that is unique across the platform.

Format:

```text
<SCRIPTURE-CODE>.<division>.<division>...<verse>
```

| Scripture | Example | Meaning |
|---|---|---|
| Bhagavad Gita | `BG.2.47` | Chapter 2, verse 47 |
| Valmiki Ramayana | `VR.2.40.12` | Ayodhya Kanda, Sarga 40, verse 12 |
| Mahabharata | `MBH.6.24.47` | Parva 6, Adhyaya 24, verse 47 |
| Upanishad | `UP.KATHA.1.2.18` | Katha Upanishad 1.2.18 |

Rules:

- Scripture codes are registered centrally and never reused.
- References are used in URLs (e.g. `/gita/2/47`), citations, APIs and the vector payload.
- A reference, once published, must never change meaning. If it is corrected, the old reference redirects.
- Numbers have no leading zeros (`BG.2.47`, never `BG.02.47`), so each verse has exactly one spelling.
- An **unnumbered verse** printed after verse *n* gets the label `<n>+<k>`, where *k* counts from 1: the first unnumbered verse after verse 5 of Mahabharata 1.9 is `MBH.1.9.5+1`. The suffixes `a`/`b` and `*` are not used, because in Indology `5ab` already means a half-verse (pādas a and b) and `*` marks the critical edition's star passages.
- References are built and validated only through `backend/app/services/references.py`.

(Earlier drafts wrote `BG-02-47`. The dot-separated form replaces it because it handles any depth of division.)

## 9.2 Numbering Systems and Edition Concordance

Different editions number the same text differently. For example, the Gita Press (vulgate) and BORI Critical Edition numberings of the Mahabharata and Ramayana differ, and some verses exist in only one recension. Additional verses are often marked with suffixes such as `*` or `a/b`.

The platform must therefore:

1. Choose one **canonical numbering system** per scripture, recorded in the scripture's metadata.
2. Keep a **concordance table** that maps each edition's native reference to the canonical reference (one-to-one, one-to-many, or "not present").
3. Show users the edition's native reference alongside the canonical one in citations.
4. Never merge verses from different recensions silently. Each verse records its **recension**: empty for the main text, or a value such as `dakshinatya` for southern-recension verses, so search, citations and RAG can label or filter them.

Observed in the source PDFs:

- **Gita Press Mahabharata** prints southern-recension (दाक्षिणात्य) verses in parentheses, **without a number**, inside the main sequence. Each chapter's footer gives the count, e.g. "(दाक्षिणात्य अधिक पाठका १ श्लोक मिलाकर कुल २४ श्लोक हैं)": 23 numbered verses plus one unnumbered. Volume 1 alone has about 1,860 of them; the publisher's foreword gives 86,600 northern and 6,584 southern verses overall. These are stored as `<n>+<k>` verses with `recension = dakshinatya`.
- **Gita Press Valmiki Ramayana** uses plain integer verse numbers within each sarga in the pages checked. Interpolated (प्रक्षिप्त) sargas, if present in the Uttara Kāṇḍa, are a section-level question and still need checking.
- **Bhagavad Gita**: the canonical numbering is the standard 700-verse scheme. The extra verse some editions print at the start of chapter 13 ("prakṛtiṃ puruṣaṃ caiva…") is edition-specific: it is kept as that edition's content and mapped through the concordance, and never shifts canonical `BG.13.x` numbers. It is stored as `BG.13.0+1` (an unnumbered verse before verse 1) with recension `additional`.
- **Speakers.** Each Gita verse records its speaker (Krishna, Arjuna, Sanjaya, Dhritarashtra), taken from the nearest preceding "… उवाच" line. Verse 1.28 counts as Sanjaya's, because "अर्जुन उवाच" falls between its halves. This gives the traditional totals of 574, 84, 41 and 1.

The concordance for each scripture must be approved by the editorial advisor (§51) before that scripture goes public.

---

# 10. Multilingual Knowledge Representation

A verse should maintain relationships between different representations.

Example:

```text
Verse ID: BG.2.47

Sanskrit
    ↓
Hindi Translation
    ↓
English Translation
    ↓
Commentary
```

These should remain linked through the same canonical verse/entity.

The system should not treat each translation as an unrelated document.

### Transliteration

The platform should support these transliteration schemes for both display and input:

- IAST (default for display)
- ITRANS
- Harvard-Kyoto
- ISO 15919
- Plain "loose" romanisation as typed by everyday users (e.g. `karmanye vadhikaraste`)

Search must normalise queries across scripts. A query in Devanagari, IAST or loose romanisation should find the same verse.

---

# 11. Search Requirements

The search system should support:

### Exact Search

Useful for:

- Sanskrit phrases
- Verse numbers
- Names
- Specific terms

### Semantic Search

Useful for conceptual queries such as:

> What does the Gita say about attachment to the results of action?

### Hybrid Search

The target retrieval architecture is:

```text
User Query
    │
    ├── Dense Retrieval
    │
    └── BM25 / Lexical Retrieval
            │
            ▼
       Result Fusion
            │
            ▼
         Reranker
            │
            ▼
      Final Context
```

---

# 12. Vector Database Requirements

Qdrant will initially be used as the vector database.

Vectors may represent:

- Sanskrit
- Hindi
- English
- Commentary

Metadata should support filtering by:

- Scripture
- Volume
- Chapter
- Verse
- Language
- Publisher
- Edition
- Page
- Rights status / visibility (so that results the user is not allowed to see are never retrieved)
- Pipeline version (OCR, embedding model, chunking)

### Index versioning

Embedding-model or chunking changes must build a **new collection** (e.g. `verses_v2`), validate it with the retrieval evaluation (§27), and then switch an alias (blue/green). Never re-embed in place.

---

# 13. RAG Requirements

The RAG pipeline should follow:

```text
User Question
      ↓
Query Understanding
      ↓
Query Routing
      ↓
Hybrid Retrieval
      ↓
Reranking
      ↓
Context Selection
      ↓
Local LLM
      ↓
Citation Generation
      ↓
Citation Validation
      ↓
Final Answer
```

The system should prioritize retrieved source material over unsupported model knowledge.

If sufficient evidence cannot be retrieved, the system should clearly communicate that the available knowledge base does not contain enough information.

Retrieved scripture text, OCR output and uploaded documents are **untrusted input** to the LLM. Prompts must clearly separate system instructions from retrieved content, and the pipeline must defend against indirect prompt injection (§50, SECURITY.md).

Prompts are versioned artifacts. Every answer must record the prompt version, model name and version, retrieval parameters, and the IDs of the evidence it used. This makes any answer reproducible and auditable.

---

# 14. Local LLM Requirements

The initial response-generation system will use a locally hosted LLM.

Initial runtime:

```text
Ollama
```

The model should be selected based on:

- Sanskrit support
- Hindi support
- English support
- Reasoning capability
- Hardware constraints
- Quantized inference support

The application must use an abstraction layer:

```text
FastAPI
   ↓
LLM Service
   ↓
Model Provider Interface
   ↓
Ollama
```

This allows future migration to:

- vLLM
- larger local models
- GPU servers
- cloud inference

without redesigning the RAG system.

The provider interface must support **failover**. If the primary inference backend is unavailable, the system should either fall back to a configured secondary provider or degrade gracefully to search-only mode with a clear message. It must never return an ungrounded answer.

If a cloud inference provider is used, the privacy notice must disclose it and the provider must contractually not retain or train on user data (§49).

---

# 15. Response Generation Requirements

The response generator should:

1. Use retrieved context.
2. Avoid inventing scripture references.
3. Clearly distinguish source material from explanation.
4. Provide citations.
5. Prefer exact verse references where available.
6. Indicate insufficient evidence when necessary.
7. Preserve the meaning of the retrieved source.
8. Avoid presenting generated interpretations as direct scripture quotations.
9. When commentaries from different traditions disagree, present the main views and attribute each to its commentator/tradition rather than choosing one (§50).
10. Answer in the user's language (English or Hindi), while quoting the Sanskrit source verbatim.
11. Label the response as AI-generated.

---

# 16. Citation System

Citations are a core product feature, not an optional enhancement.

A citation should ideally contain:

```text
Scripture
Volume
Parva/Kanda
Chapter
Verse
Page
Edition
Publisher
```

Where available, and where the Edition's rights allow it (§48), users should be able to open the corresponding scanned page.

A citation must link to the canonical verse page (§9.1) and must show the edition's native reference when it differs (§9.2).

**Citation validation** must check that every cited reference exists in the evidence that was actually retrieved for the answer, and that any quoted text matches the stored text. If a citation fails validation, it is removed and the answer is regenerated or flagged. It is never shown unvalidated.

### Evidence viewer

```text
AI Answer
   │
   └── Citation
          │
          ├── Sanskrit
          ├── Hindi Translation
          ├── Commentary
          └── Original Page Image
```

---

# 17. Chat Application

The platform should provide a conversational interface.

Features:

- New conversation
- Continue conversation
- Streaming response
- Citation display
- Source preview
- Regenerate response
- Copy response
- User feedback
- Conversation history
- Delete conversation
- Bookmark useful verses
- Share a verse or answer as a link (shared answers are frozen snapshots that include their citations)

### Access levels

| Capability | Anonymous | Signed-in user |
|---|---|---|
| Read public verse pages | ✅ | ✅ |
| Keyword/semantic search | ✅ (rate-limited) | ✅ |
| AI chat | Limited trial quota (configurable; may be 0) | ✅ (per-user quota) |
| Conversation history, bookmarks | ❌ | ✅ |
| Feedback | ✅ (basic) | ✅ |

Requiring an account for every interaction would block discovery and SEO. Reading and searching are public; personalised and expensive features need an account.

---

# 18. Authentication

The platform must support secure authentication.

Initial technology:

**Keycloak + OIDC/OAuth2**

Capabilities:

- User registration
- Login
- Logout
- Token management
- Role-based authorization
- Password management
- Email verification before chat access
- Social login (Google) as an optional convenience
- MFA: required for `admin`, `super_admin` and `content_manager` from the first public release; optional for users
- Account deletion (self-service; see §49)
- Future enterprise identity providers

Keycloak must run in production mode (not `start-dev`) behind TLS, at `auth.{domain}`. Its admin console must not be reachable from the public internet.

---

# 19. Authorization

The system should support RBAC.

Initial roles:

```text
SUPER_ADMIN
ADMIN
CONTENT_MANAGER
REVIEWER
USER
```

In Keycloak these are realm roles in lowercase (`super_admin`, `admin`, `content_manager`, `reviewer`, `user`). The current implementation checks them via `realm_access.roles` in the access token.

Permissions should determine:

- Document upload
- Document deletion
- OCR review
- User administration
- System administration
- Evaluation access
- Audit-log access

### Permission matrix

| Permission | super_admin | admin | content_manager | reviewer | user |
|---|---|---|---|---|---|
| Chat, search, bookmarks | ✅ | ✅ | ✅ | ✅ | ✅ |
| Upload documents / edit metadata | ✅ | ✅ | ✅ | ❌ | ❌ |
| Review & correct OCR / parsing | ✅ | ✅ | ✅ | ✅ | ❌ |
| Approve content for publication | ✅ | ✅ | ❌ | ✅ (second approver) | ❌ |
| Set rights status | ✅ | ✅ | ❌ | ❌ | ❌ |
| Archive / delete documents | ✅ | ✅ | ❌ | ❌ | ❌ |
| Manage users & roles | ✅ | ✅ (not super_admin) | ❌ | ❌ | ❌ |
| View audit logs | ✅ | ✅ | ❌ | ❌ | ❌ |
| View evaluation dashboards | ✅ | ✅ | ✅ | ✅ | ❌ |
| System configuration | ✅ | ❌ | ❌ | ❌ | ❌ |

Authorisation must be enforced in the API. Hiding things in the UI is not enforcement.

---

# 20. Database Requirements

PostgreSQL will be the primary relational database.

### Implemented entities (as of v1.1)

```text
users             Keycloak-linked application users
scriptures        Canonical works (slug, tradition)
sources           Where material came from (publisher/site/archive, licence)
editions          A specific publication of a scripture (translator, commentator, publisher, language)
sections          Recursive scripture hierarchy (section_type, number, reference, parent)
verses            Canonical verse units (reference, verse_number, verse_label, recension)
verse_contents    Text of a verse per edition × content_type × language
documents         Uploaded files (hash, storage URI, version)
ingestion_jobs    Processing runs with counters and errors
```

### Planned entities

```text
organizations         Tenant boundary (§29)
document_pages        Per-page state, image URI, extraction path, OCR confidence
extraction_runs       Pipeline versions used to produce text (§8, §51)
edition_rights        Rights status, evidence, display policy (§48)
verse_concordance     Edition-native reference ↔ canonical reference (§9.2)
content_revisions     History of every correction with author and approver (§51)
review_tasks          Human review queue
chat_sessions
messages
citations
bookmarks
feedback
audit_logs
consents              Privacy-notice and terms acceptance per version (§49)
model_usage           Tokens, latency, cost per request
prompt_versions
evaluation_runs / evaluation_results
```

(Earlier drafts listed fixed Volume/Chapter/Translation/Commentary tables. These are superseded by `sections`, `editions` and `verse_contents`.)

PostgreSQL will be the **system of record**.

Qdrant will be used for vector retrieval, not as the primary application database.

---

# 21. Object Storage

Original and generated document artifacts should be stored outside PostgreSQL.

Initial development storage:

**MinIO**

Potential production storage:

- Amazon S3
- Azure Blob Storage

Stored artifacts may include:

```text
Original PDFs
Page Images
OCR Output
Processed Documents
Evaluation Artifacts
```

Requirements:

- Buckets are private. Page images are served only through short-lived signed URLs, after a rights check (§48).
- Original uploads are immutable; bucket versioning is enabled.
- Production buckets are replicated or backed up off-site (§54).

---

# 22. Caching

Redis will initially be used for caching.

The system should support:

### Exact Response Cache

Identical queries can reuse previous results when safe.

### Semantic Cache

Semantically similar queries may reuse cached responses when the underlying evidence and system state are compatible.

Cache keys must include the corpus version, index alias version, prompt version and model version. A change to any of them invalidates the affected entries. Answers that depend on conversation context must not be served from the semantic cache, and semantic-cache hits should be sampled for evaluation.

### Application Cache

Cache frequently accessed:

- Scripture metadata
- Search results
- Configuration
- Sessions

### Rate Limiting

Redis may also be used to enforce API rate limits.

---

# 23. Background Processing

Heavy operations must not block API requests.

Background processing will be used for:

- PDF processing
- OCR
- Page extraction
- Scripture parsing
- Embedding generation
- Vector indexing
- Evaluation
- Other long-running tasks

Initial implementation:

```text
FastAPI
   ↓
Redis
   ↓
Celery Workers
```

A durable workflow engine such as Temporal may be introduced later if processing complexity requires it.

---

# 24. Admin Dashboard

Administrators should be able to monitor:

### Users

- Total users
- Active users
- Roles
- Organizations

### Documents

- Total documents
- Processing status
- Failed documents
- OCR confidence
- Processing history

### AI System

- Queries
- Latency
- Model usage
- Cache hit rate
- Retrieval performance

### System

- API health
- Worker health
- Database health
- Vector database health
- Storage health

---

# 25. Audit Logging

Security-sensitive and administrative operations must be logged.

Examples:

```text
LOGIN
LOGOUT
DOCUMENT_UPLOAD
DOCUMENT_DELETE
DOCUMENT_PROCESSING
OCR_REVIEW
USER_CREATED
ROLE_CHANGED
ADMIN_ACTION
CHAT_REQUEST
RIGHTS_STATUS_CHANGED
CONTENT_PUBLISHED
CONTENT_ARCHIVED
DATA_EXPORT_REQUESTED
ACCOUNT_DELETED
```

Audit records should include appropriate metadata such as:

- User
- Action
- Resource
- Timestamp
- Result
- Request/trace ID
- Source IP (stored per the retention policy in §49)

Audit logs must be append-only: the application database role cannot update or delete them. They are kept for a defined period (proposed: 1 year).

`CHAT_REQUEST` audit entries record metadata only. The question text itself lives in the chat history, under that data's own retention rules.

---

# 26. Observability

The platform should provide end-to-end observability.

### Application

- Structured logs
- Error tracking
- Request metrics

### Infrastructure

- CPU
- Memory
- GPU
- Database
- Redis
- Qdrant
- Worker health

### AI pipeline

- Retrieval latency
- Reranking latency
- LLM latency
- Token usage
- Cache hit rate
- Context size

Target technologies:

```text
OpenTelemetry
Prometheus
Grafana
Loki
Langfuse (self-hosted)   LLM traces, prompt versions, evaluation scores
Sentry / GlitchTip       error tracking, with PII scrubbing
```

> **Change from v1.0:** LangSmith has been replaced by self-hosted Langfuse. A hosted LLM-tracing SaaS would send user questions and retrieved context to a third party. That conflicts with the platform's local-LLM, privacy-first positioning (§49).

Logs and traces must not contain access tokens, passwords, or full chat text unless debug capture has been explicitly enabled for a non-production environment.

---

# 27. AI Evaluation

The system must include an evaluation framework.

## Golden datasets (start in Phase 4, not Phase 11)

- **OCR/extraction gold set:** hand-verified pages per scripture and edition, covering the hard cases in §8.
- **Retrieval gold set:** questions with known correct verse references, in English, Hindi, Sanskrit and romanised Sanskrit.
- **Safety/red-team set:** adversarial and sensitive prompts (§50).

Golden datasets are versioned and stored in object storage. Their manifests are kept in Git.

## Quality gates

Evaluation runs in CI for pipeline, prompt and model changes. A change that regresses any of these beyond a set tolerance must not be released:

- CER on the gold set
- Recall@10
- Citation accuracy
- Faithfulness
- Red-team pass rate

## OCR Evaluation

- Character Error Rate
- Word Error Rate
- Verse extraction accuracy
- Legacy-font decoding accuracy (per mapping table)

## Retrieval Evaluation

- Recall@K
- Precision@K
- MRR
- NDCG

## RAG Evaluation

- Faithfulness
- Answer relevance
- Context precision
- Context recall
- Citation accuracy
- Refusal correctness: insufficient-evidence answers given when, and only when, they are appropriate

## Safety Evaluation

- Red-team pass rate
- Multi-perspective attribution on contested topics
- Prompt-injection resistance

## System Evaluation

- P50 latency
- P95 latency
- Error rate
- Cache hit rate

---

# 28. Security Requirements

The application should follow secure development practices.

Requirements include:

- HTTPS/TLS in deployed environments
- Secure authentication
- RBAC
- Input validation
- API rate limiting
- Request-size limits
- Secure CORS configuration
- Secret management
- Database access controls
- Audit logging
- Dependency vulnerability scanning
- Container security scanning
- No secrets in Git
- Secret scanning in CI and pre-commit
- Security headers (HSTS, CSP, X-Content-Type-Options, Referrer-Policy, frame-ancestors)
- SBOM generation and signed container images for releases
- OWASP ASVS Level 2 as the verification baseline for the web application and API
- OWASP Top 10 for LLM Applications mapped to controls
- A STRIDE threat model, reviewed at every phase gate
- An external or self-run penetration test before public launch
- A published vulnerability disclosure policy and `/.well-known/security.txt` on `{domain}`

Full details are in [SECURITY.md](SECURITY.md).

---

# 29. Multi-Tenancy

The architecture should be designed to support multiple organizations in the future.

Relevant records should support:

```text
organization_id
```

This allows future deployments such as:

```text
Organization A
 ├── Users
 ├── Documents
 └── Conversations

Organization B
 ├── Users
 ├── Documents
 └── Conversations
```

The first release may operate as a single-organization deployment while preserving this architectural capability.

The public scripture corpus is shared across organizations. Private uploads, conversations and users are scoped to their organization. Tenant isolation must be enforced in queries (and, once multi-tenancy is enabled, by PostgreSQL row-level security) and in Qdrant payload filters.

---

# 30. Frontend Requirements

Technology:

```text
Next.js
TypeScript
Tailwind CSS
shadcn/ui
TanStack Query
Zustand
PDF.js
```

Primary pages:

```text
Landing Page
Login
Dashboard
Chat
Scripture Library
Scripture Viewer
Search
Bookmarks
Conversation History
Profile
Settings
Admin Dashboard
Review Queue (OCR / parsing / flagged answers)
About, Methodology & Sources
Privacy Policy, Terms of Use, Content & Copyright Policy, AI Disclaimer
Status (link to status.{domain})
```

Frontend requirements:

- Mobile-first responsive design; installable PWA (optional)
- UI available in English and Hindi (i18n framework from day one; no hard-coded strings)
- Correct Devanagari rendering with a bundled, open-licensed Unicode font (e.g. Noto Sans/Serif Devanagari)
- WCAG 2.2 AA accessibility (§54)
- Public verse and scripture pages server-rendered for SEO (§52)
- Light/dark themes

---

# 31. Scripture Viewer

The viewer should allow users to navigate:

```text
Scripture
 ↓
Volume
 ↓
Chapter
 ↓
Verse
```

The interface should support:

- Original Sanskrit
- Hindi translation
- English translation where available
- Commentary
- Page image (only where rights allow; §48)
- Citation information
- Side-by-side comparison of editions/translations
- Transliteration toggle (§10)
- A stable, shareable URL per verse (§9.1)
- "Report an issue" on each verse

---

# 32. User Feedback

Users should be able to indicate:

- Helpful
- Not helpful
- Incorrect citation
- Incorrect answer
- OCR issue
- Missing source
- Offensive or harmful response
- Misrepresents a tradition/commentary

Feedback should be stored and used for evaluation and future improvements. Reports of incorrect citations, harmful answers or misrepresentation create review tasks (§51) and are triaged within a defined target time (proposed: 7 days).

---

# 33. Performance Requirements

Initial targets:

### API

- Typical API response: < 500 ms excluding LLM generation
- P95 API latency should be monitored

### Retrieval

- Target retrieval latency: < 1 second under local development conditions

### Chat

Streaming should begin as quickly as practical after retrieval/context preparation.

### Document Processing

Processing must be asynchronous and resumable.

Performance targets will be refined after benchmarking real scripture documents. Production SLOs are defined in §54.

---

# 34. Reliability Requirements

The system should:

- Retry failed background jobs
- Preserve processing state
- Avoid duplicate document processing
- Support resumable ingestion
- Preserve original documents
- Maintain document versions
- Avoid data loss
- Provide health checks

A failed OCR operation should not require reprocessing an entire multi-volume corpus.

Ingestion tasks must be idempotent. They are keyed by document hash, page number and pipeline version, so a retry never creates duplicate verses or vectors.

Backup, restore and disaster-recovery requirements are in §54.

---

# 35. Development Environment

Development uses two workstations: one for AI/ML and GPU workloads, one for application engineering. Both use the same Git repository and development configuration.

Machine-specific setup, responsibilities and onboarding live in [DEVELOPMENT.md](DEVELOPMENT.md). This PRD records only the requirement: **any environment must be reproducible from the repository plus a filled-in `.env`.**

Development laptops are **not** production infrastructure. Production hosting is defined in §53.

---

# 36. Source Code Management

GitHub will be the source-code repository.

Branch strategy:

```text
main
 │
 └── develop
      │
      ├── feature/authentication
      ├── feature/frontend
      ├── feature/ocr
      ├── feature/ingestion
      ├── feature/rag
      ├── feature/local-llm
      └── feature/evaluation
```

`main` will contain stable releases.

`develop` will contain integrated development work.

Feature branches will be used for individual changes.

Additional conventions:

- Commit messages follow Conventional Commits (`feat(scope): ...`, `fix: ...`, `chore: ...`).
- `main` is protected. It changes only through reviewed pull requests with passing CI.
- Releases are tagged with Semantic Versioning (`v0.x` until public launch), and each release has a CHANGELOG entry.
- Branch names follow `feature/*`, `fix/*`, `docs/*`, `chore/*`.

---

# 37. Data Management Principle

Git must contain:

- Source code
- Configuration templates
- Database migrations
- Documentation
- Tests
- Infrastructure definitions

Git must not contain:

- Large scripture PDFs
- Page images
- OCR datasets
- Embedding databases
- Model weights
- Secrets
- Generated artifacts
- Copyrighted source material of any kind, including small extracts used as test fixtures, unless its licence permits redistribution

The canonical data architecture will be:

```text
GitHub
  ↓
Code + Configuration

Object Storage
  ↓
Documents + Artifacts

PostgreSQL
  ↓
Application Metadata

Qdrant
  ↓
Vector Index
```

---

# 38. Enterprise Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js + TypeScript |
| UI | Tailwind CSS + shadcn/ui |
| Backend | FastAPI |
| ORM | SQLAlchemy |
| Database | PostgreSQL |
| Authentication | Keycloak + OIDC |
| Cache | Redis |
| Object Storage | MinIO → S3/Azure Blob |
| Vector DB | Qdrant |
| Search | BM25 + Dense Retrieval |
| Embeddings | BGE-M3 |
| Reranking | BGE Reranker |
| OCR | PaddleOCR + Tesseract |
| Legacy-font decoding | Custom glyph→Unicode mapping tables (Chanakya, Kruti Dev, …) |
| Transliteration | indic-transliteration (or equivalent) |
| Image Processing | OpenCV |
| PDF Processing | PyMuPDF |
| Layout Processing | DocTR |
| Orchestration | LangGraph |
| Local LLM Runtime | Ollama |
| Local LLM | Hardware-dependent Qwen-family model |
| Background Jobs | Celery + Redis |
| API Gateway | Nginx/Traefik |
| Edge / CDN / WAF | Cloudflare (or equivalent): DNS, TLS, CDN, WAF, DDoS and bot protection |
| Transactional email | SMTP provider with SPF/DKIM/DMARC on `{domain}` |
| Containers | Docker |
| CI/CD | GitHub Actions |
| Monitoring | Prometheus + Grafana |
| Logs | Loki |
| Tracing | OpenTelemetry |
| Error tracking | Sentry / GlitchTip |
| AI Observability | Langfuse (self-hosted) |
| Evaluation | RAGAS + DeepEval |
| Testing | Pytest + Playwright |
| Product analytics | Privacy-friendly, cookieless (e.g. Plausible / Umami, self-hosted) |
| Status page | Uptime Kuma / hosted status page at `status.{domain}` |
| Backups | pgBackRest / WAL-G (PostgreSQL), Qdrant snapshots, object-storage versioning |
| Secrets | Vault / Cloud Secret Manager |
| IaC | Terraform |
| Future deployment | Kubernetes |

---

# 39. High-Level System Architecture

```text
                         USER
                           │
                           ▼
              Edge: DNS / CDN / WAF ({domain})
                           │
                           ▼
                    Next.js Frontend
                           │
                           ▼
                    API Gateway
                           │
                           ▼
                       FastAPI
                           │
             ┌─────────────┼──────────────┐
             │             │              │
             ▼             ▼              ▼
         Keycloak       PostgreSQL       Redis
             │                            │
             │                            │
             │                       Cache / Queue
             │                            │
             │                            ▼
             │                      Background Workers
             │                            │
             │                            ▼
             │                     Document Pipeline
             │                            │
             │                            ▼
             │                     OCR / Parsing
             │                            │
             │                            ▼
             │                       Embeddings
             │                            │
             │                            ▼
             │                          Qdrant
             │
             │
             └──────────────────────────────┐
                                            ▼
                                      LangGraph
                                            │
                                      Hybrid RAG
                                            │
                                        Reranker
                                            │
                                            ▼
                                       Local LLM
                                            │
                                            ▼
                                   Citation Validator
                                            │
                                            ▼
                                       Final Answer
```

---

# 40. Document Intelligence Architecture

```text
Original PDF
     │
     ▼
Object Storage
     │
     ▼
PDF Processor ── per-page classification
     │
     ├── Digital Unicode ─────► Direct Text Extraction ──┐
     │                                                    │
     ├── Digital Legacy Font ─► Glyph→Unicode Mapping ────┤
     │                           (fallback to OCR if      │
     │                            validation fails)       │
     │                                                    │
     └── Scanned ─► Page Images ─► Image Preprocessing    │
                                      │                   │
                                      ▼                   │
                                     OCR ─────────────────┤
                                                          ▼
                                                 Unicode Normalisation
     │
     ▼
Layout Detection
     │
     ▼
Language Detection
     │
     ▼
Scripture Parser
     │
     ▼
Structured Scripture
     │
     ▼
Quality Validation
     │
     ├── High Confidence ──► Embeddings
     │
     └── Low Confidence ───► Human Review ──► (corrected) ──► Embeddings
                                                   
Embeddings ──► Rights/visibility tagging ──► Qdrant (versioned collection)
```

---

# 41. Development Phases

## Phase 0 — Engineering Foundation

- Repository
- Git workflow
- Project structure
- Docker
- WSL2
- Environment configuration
- Documentation

## Phase 1 — Core Infrastructure

- PostgreSQL
- Redis
- Qdrant
- MinIO
- FastAPI
- Next.js

## Phase 2 — Authentication & Security

- Keycloak
- OIDC
- JWT
- RBAC
- Protected APIs
- Audit logging

## Phase 3 — Document Management

- PDF upload
- Object storage
- Document metadata
- Document versions
- Processing state
- Source/edition rights registry (§48)

## Phase 4 — OCR & Document Intelligence

- PDF processing and per-page classification
- Legacy-font (Chanakya etc.) decoding
- OpenCV
- Sanskrit/Hindi OCR
- Layout detection
- OCR confidence
- Scripture parsing
- **OCR/extraction golden dataset started**

## Phase 5 — Scripture Knowledge Base

- Verse entities
- Chapter relationships
- Translation relationships
- Commentary relationships
- Metadata
- Canonical reference scheme and edition concordance (§9.1–9.2)
- Review queue and content revision history (§51)

## Phase 6 — Search & Retrieval

- BGE-M3
- Qdrant
- BM25
- Hybrid retrieval
- RRF
- Reranking
- Transliteration-aware query normalisation
- **Retrieval golden dataset and Recall@K baseline**

## Phase 7 — Local LLM

- Ollama
- Hardware-appropriate local model
- LLM abstraction
- Streaming
- Prompt management
- Caching

## Phase 8 — RAG

- Query analysis
- Retrieval
- Context selection
- Generation
- Citation generation
- Citation validation

## Phase 9 — Agentic System

- LangGraph
- Query router
- Retrieval agent
- Validation
- Response generation
- Safety checks

## Phase 10 — User Application

- Chat
- Search
- Scripture viewer
- Citations
- History
- Bookmarks
- Feedback

## Phase 11 — Evaluation Hardening

Golden datasets are started in Phases 4 and 6. This phase finishes them:

- Golden datasets completed across all launch scriptures
- OCR evaluation
- Retrieval evaluation
- RAG evaluation
- Citation evaluation
- Red-team / safety evaluation (§50)
- Evaluation as a CI quality gate

## Phase 12 — Observability

- OpenTelemetry
- Prometheus
- Grafana
- Loki
- Langfuse (self-hosted)
- Error tracking, alerting, status page

## Phase 13 — Trust, Legal & Launch Readiness

- Rights cleared for every public edition (§48)
- Privacy policy, terms, AI disclaimer, content policy published (§49–§50)
- Account deletion and data export
- Backup/restore drill passed (§54)
- Accessibility audit (§54)
- Threat model reviewed; penetration test done (SECURITY.md)
- Domain, email authentication, WAF and security headers configured (§52)

## Phase 14 — Production

- Docker
- CI/CD
- Security scanning
- Cloud deployment
- Terraform
- Kubernetes where justified
- Staged launch per §60

---

# 42. MVP Definition

The first meaningful MVP is considered complete when:

**Without an account**, a visitor can:

1. Open a public verse page by its canonical URL (e.g. `/gita/2/47`).
2. Search the public corpus in English, Hindi, Devanagari Sanskrit or romanised Sanskrit.

**With an account**, a user can:

3. Create an account (with email verification) and log in securely.
4. Ask a question in English or Hindi.
5. Retrieve relevant Sanskrit/Hindi scripture passages.
6. Receive an answer from the local LLM.
7. See the supporting scripture citation, validated against the retrieved evidence.
8. Open the corresponding source/page, where rights allow.
9. Continue the conversation.
10. View conversation history.
11. Delete their conversations and their account.

**MVP scope constraint:** the MVP corpus is **one scripture (the Bhagavad Gita) with at least one rights-cleared edition**. More scriptures are added only once that one passes its quality gates (§27). This keeps the first release focused on quality rather than breadth.

The ingestion side of the MVP must support:

```text
Scanned PDF
    ↓
OCR
    ↓
Structured Scripture
    ↓
Embeddings
    ↓
Qdrant
    ↓
RAG
```

---

# 43. Success Criteria

Know Your Dharma v1.0 should demonstrate:

### Product

- Users can securely interact with the platform.
- Scripture can be searched across languages.
- Answers provide source evidence.
- Original source material remains accessible.
- Product metrics in §58 are instrumented and reported.

### Trust

- Every public edition has a documented rights status.
- Privacy policy, terms and AI disclaimer are published, and users accept them.
- Responses on contested topics attribute views to their traditions.

### AI

- Retrieval is measurable.
- Responses are grounded.
- Citations are validated.
- Hallucinations are actively evaluated.

### Engineering

- Services are containerized.
- Application state is persisted.
- Background jobs are resilient.
- Authentication and authorization are implemented.
- Logs and metrics are available.
- Tests are automated.
- Code is version-controlled through GitHub.

### Enterprise

- RBAC
- Audit logging
- Secure secrets
- Multi-tenant-ready architecture
- Observability
- CI/CD
- Scalable storage
- Model abstraction
- Reproducible development environment

---

# 44. Future Roadmap

Potential future capabilities:

## Knowledge Graph

```text
Verse
 ├── Concept
 ├── Character
 ├── Location
 ├── Scripture
 └── Related Verse
```

Potential technology: Neo4j.

## Multilingual Expansion

- Marathi
- Gujarati
- Tamil
- Telugu
- Kannada
- Bengali
- Other languages

## Vision-Based Interaction

```text
User uploads photograph of scripture
          ↓
OCR
          ↓
Verse identification
          ↓
Explanation
```

## Voice

- Sanskrit pronunciation
- Audio recitation
- Speech-to-text
- Voice-based scripture assistant

## Comparative Research

Allow users to compare:

```text
Original Sanskrit
        │
Hindi Translation
        │
English Translation
        │
Different Commentaries
```

## Cross-Scripture Knowledge Graph

Enable queries such as:

> Find teachings related to Karma across the Bhagavad Gita and Upanishads.

---

# 45. Product Principles

The following principles should guide development.

### 1. Source First

The original scripture is the source of truth.

### 2. Evidence Before Generation

Retrieve evidence before asking the LLM to generate an answer.

### 3. Never Hide Uncertainty

If evidence is insufficient, say so.

### 4. Preserve Original Text

OCR output must never replace the original document.

### 5. Separate Source and Interpretation

Generated explanations must not be presented as scripture.

### 6. Reproducibility

The same source and processing pipeline should produce traceable results.

### 7. Security by Design

Authentication, authorization, audit logging, and secure data handling are part of the core architecture.

### 8. Model Agnostic

The platform should not be tightly coupled to a single LLM.

### 9. Hardware Agnostic

Local development should work on available hardware while allowing production GPU scaling.

### 10. Build for Measurement

OCR, retrieval, RAG, latency, and citation quality should all be measurable.

### 11. Respect Rights and Traditions

Use content only as its rights allow. Represent every tradition faithfully, and do not favour one over another.

### 12. Privacy by Default

Collect only the data the product needs, keep it only as long as necessary, and do not send user questions to third parties without disclosing it.

---

# 46. Initial Release Philosophy

Know Your Dharma should evolve in the following order:

```text
Reliable Sources
       ↓
Reliable Digitization
       ↓
Reliable Search
       ↓
Reliable Retrieval
       ↓
Reliable Generation
       ↓
Reliable Citations
       ↓
Enterprise Platform
```

The system should **not prioritize adding more AI agents before establishing the quality of the underlying scripture data and retrieval pipeline**.

The quality of the final answer is fundamentally dependent on the quality of:

```text
Source
  ↓
OCR
  ↓
Structure
  ↓
Retrieval
  ↓
Context
  ↓
Generation
```

Therefore, document intelligence and retrieval quality are first-class product capabilities.

---

# 47. Initial Product Milestone

The first major end-to-end demonstration should be:

> **Upload a scanned Sanskrit/Hindi scripture PDF → automatically process it → identify its structure → index the verses → ask a question → retrieve the relevant Sanskrit/Hindi evidence → generate a response using the local LLM → display the answer with exact scripture and page-level citations.**

This is the foundational capability around which the rest of Know Your Dharma will be built.

---

# 48. Content Rights & Licensing

> This section describes product requirements. It is not legal advice. Before any content is shown publicly on `{domain}`, rights decisions should be confirmed with a qualified lawyer.

## 48.1 Why this matters

The original Sanskrit text of most scriptures is in the public domain. **Modern translations, commentaries, critical apparatus, editorial arrangement and scanned page images may still be under copyright.** Under India's Copyright Act, 1957, literary works generally stay protected for 60 years after the year of the author's death, or 60 years after publication for anonymous and some institutional works. Each translator and commentator has to be checked separately.

What this means for each kind of content (general guidance, not legal advice; to be confirmed under Q1 and Q3):

| Content | Risk | Rule |
|---|---|---|
| Sanskrit mūla text of an ancient work | Low | May come from any accurate source **whose terms of use allow it**. Terms bind independently of copyright: e.g. sanskritdocuments.org forbids use in apps or AI models without written permission, and GRETIL files are often CC BY-NC-SA (non-commercial). |
| Critical-edition text (e.g. BORI Mahabharata) | Medium | The reconstructed text is editorial work and may be protected. Check per edition. |
| Modern translations and commentaries | High | Stay `internal_only` unless public domain or licensed. This applies **even if they are never displayed**: storing and embedding them is copying, and RAG answers grounded in them can reproduce them closely. |
| Page images and publisher typography | High | Not shown unless `page_image_allowed`. |

Not displaying full pages does not remove the risk for translations: what matters is what the user ends up seeing, including generated answers (§48.3).

Publisher names and logos (e.g. Gita Press) must never be used in a way that suggests the publisher endorses the platform.

## 48.2 Rights registry

Every **Edition** must have a rights record before any of its content can be shown publicly.

| Field | Description |
|---|---|
| `rights_status` | `public_domain`, `open_licence`, `permission_granted`, `pending`, `internal_only`, `withdrawn` |
| `licence` | e.g. `CC BY-SA 4.0`, `PD (author d. 1890)`, or a reference to a permission letter |
| `evidence_uri` | Link to the permission letter, licence text or public-domain determination (private storage) |
| `display_policy` | `full_text`, `excerpt_only` (≤ N lines plus a link to the source), `metadata_only`, `none` |
| `page_image_allowed` | Whether scanned page images can be shown |
| `attribution_text` | Required credit line shown with every citation |
| `decided_by`, `decided_at` | Who made the determination and when |

These fields live in the `edition_rights` table (one row per edition). The older `sources.license` free-text field must be migrated into it and then removed.

## 48.3 Enforcement

- Retrieval must filter by `rights_status` and `display_policy` (Qdrant payload filter plus an API check).
- `internal_only` and `pending` content may be used for **evaluation and development only**. It must never be returned to public users, including inside LLM answers.
- If an edition's rights are withdrawn, the edition moves to `ARCHIVED` and is removed from the index within 24 hours.

## 48.4 Takedown process

- A published **Content & Copyright Policy** page, with a contact address (`copyright@{domain}`).
- Acknowledgement within 3 business days. Disputed content is disabled until the claim is resolved.
- Every takedown is logged in the audit log (`CONTENT_ARCHIVED`).

## 48.5 Platform content licence

The project must decide on, and publish, licences for:

- The source code
- Original platform content: structure, concordances, corrections and metadata (e.g. CC BY-SA)
- AI-generated answers

See Open Questions (§61).

---

# 49. Privacy & Data Protection

> As with §48, these are requirements, not legal advice.

## 49.1 Applicable regimes

- **India: Digital Personal Data Protection Act, 2023 and DPDP Rules, 2025.** This is the primary regime, because the primary audience is in India. Track the phased compliance timelines.
- **EU/UK GDPR** applies if the product is offered to users there. Default to GDPR-compatible practices, so that expanding later does not require re-architecture.

## 49.2 Data inventory

| Data | Purpose | Retention (proposed) |
|---|---|---|
| Account (email, name, Keycloak ID) | Authentication | Until account deletion |
| Conversations and messages | Chat history feature | User-controlled; deleted with the account; inactive data purged after 24 months |
| Feedback | Quality improvement | 3 years, de-identified after account deletion |
| Audit logs (incl. IP) | Security | 1 year |
| Application logs | Operations | 30 days |
| Analytics | Product metrics | Aggregated, cookieless, no personal data |

## 49.3 Requirements

- A published **Privacy Notice** in English and Hindi, which users accept at sign-up. The accepted version is recorded in the `consents` table.
- **Rights requests:** users can access/export their data, correct it, delete their account, and contact a grievance officer at `privacy@{domain}`.
- **Children:** the DPDP Act requires verifiable parental consent before processing the data of anyone under 18, and prohibits tracking, behavioural monitoring and targeted advertising aimed at children. Until a parental-consent flow exists, **accounts are restricted to users aged 18+**, confirmed by self-declaration at sign-up. Anonymous reading stays open to everyone.
- **Data minimisation:** no advertising trackers and no third-party cookies.
- **Processors:** every third party that receives personal data (email provider, hosting, CDN, any cloud LLM) is listed in the privacy notice.
- **Breach response:** follow the incident process in SECURITY.md, including notifying the Data Protection Board and affected users as the DPDP rules require.
- **Using conversations for evaluation:** only with consent, or after de-identification.

---

# 50. Responsible AI & Religious Sensitivity

## 50.1 Principles

1. **Plurality.** Sanatan Dharma has many valid traditions (e.g. Advaita, Vishishtadvaita, Dvaita, Shaiva, Shakta, and Vaishnava sampradayas). Where interpretations differ, the system presents them and attributes each, rather than declaring one correct.
2. **Humility.** The system explains what sources say. It does not issue religious rulings, personal spiritual directives, or ritual instructions as authoritative.
3. **No harm.** The system must not generate content that demeans any community, caste, gender or religion, even when a user asks it to use scripture for that purpose.
4. **Transparency.** Every answer is labelled as AI-generated and backed by sources. A visible disclaimer explains the system's limits.

## 50.2 Sensitive topic handling

The platform must keep a reviewed **sensitive-topics policy** covering:

- Caste/varna and gender-related passages (e.g. in Dharmashastra texts)
- Violence and war in itihasa
- Comparisons with other religions
- Contemporary political questions
- Medical, legal and financial advice framed as scripture questions
- Self-harm and crisis situations, which must surface appropriate helpline information

For each category the policy defines the expected behaviour, for example: quote the source accurately, give historical and interpretive context, present several scholarly perspectives, and decline to endorse discrimination.

## 50.3 Safety controls

- Input and output safety classification before and after generation
- Defences against prompt injection in user input and retrieved content (SECURITY.md §LLM)
- A red-team dataset that is part of the evaluation quality gate (§27)
- "Report this answer" on every response (§32), feeding the review queue (§51)
- A kill switch to disable chat (search stays available) when something goes wrong

## 50.4 Required public pages

- **AI Disclaimer:** what the system is, what it is not, and its known limitations
- **Methodology & Sources:** how content is digitised, which editions are used, and how answers are generated

---

# 51. Editorial Governance & Content Provenance

## 51.1 Roles

- **Editorial advisor** (§5.6): approves sources, editions, concordances and the sensitive-topics policy.
- **Reviewer:** corrects OCR and parsing errors and handles flagged answers.
- **Content manager:** uploads documents and manages their metadata.

## 51.2 Correction workflow

```text
Issue detected (quality gate / user report / reviewer)
        ↓
Review task created
        ↓
Reviewer proposes correction  ──►  content_revisions (old text, new text, reason, author)
        ↓
Second person approves (four-eyes; required for public content)
        ↓
Published → re-embedded → index updated → cache invalidated
```

## 51.3 Provenance

For every piece of published verse text, the platform must be able to answer:

- Which document, page and bounding box it came from
- Which extraction path and pipeline version produced it
- Every manual correction made to it: who, when, why, and who approved it

This is the concrete form of the **Reproducibility** principle (§45).

---

# 52. Domain, Edge & Public Web Presence

## 52.1 Domain layout

| Host | Purpose | Exposure |
|---|---|---|
| `{domain}`, `www.{domain}` | Public site, verse pages, app | Public |
| `api.{domain}` | Public REST API | Public (rate-limited) |
| `auth.{domain}` | Keycloak (login, registration) | Public login endpoints only; admin console blocked |
| `admin.{domain}` | Admin dashboard, review queue | Restricted (SSO + MFA, and ideally IP allow-list or zero-trust access) |
| `status.{domain}` | Status page | Public, hosted separately from the main infrastructure |
| `docs.{domain}` | Public API and developer docs (later) | Public |
| `staging.{domain}` | Staging environment | Restricted, `noindex` |

Internal services (PostgreSQL, Redis, Qdrant, MinIO, Grafana, Langfuse) must never be exposed on public hostnames.

## 52.2 DNS, TLS and edge

- DNS managed at an edge provider, with DNSSEC enabled
- TLS everywhere: automated certificates, TLS 1.2+, HSTS (preload once stable), and CAA records
- WAF with managed rules, DDoS protection, and bot management on sign-up, login and chat endpoints
- CDN caching for static assets and public verse pages

## 52.3 Email

- Transactional email (verification, password reset) from `no-reply@{domain}`
- SPF, DKIM and DMARC records (start at `p=none` with reporting, then move to `quarantine` or `reject`)
- Role addresses: `security@`, `privacy@`, `copyright@`, `support@`

## 52.4 Abuse prevention

- CAPTCHA or a proof-of-work challenge on registration and anonymous chat
- Per-IP and per-user quotas on search and chat (Redis), with clear messages when a limit is reached
- Blocklisting of disposable email domains (optional)

## 52.5 SEO and discoverability

- Server-rendered, indexable pages per scripture, chapter and verse, at the canonical URLs from §9.1
- `sitemap.xml`, `robots.txt`, canonical link tags, and `hreflang` for English/Hindi
- Structured data (schema.org `Book`/`Chapter`/`CreativeWork`) and Open Graph/Twitter share cards
- AI chat pages and personal pages are `noindex`

---

# 53. Hosting, Environments & Cost

## 53.1 Environments

| Environment | Purpose | Data |
|---|---|---|
| `local` | Development on workstations (DEVELOPMENT.md) | Any internal data |
| `staging` | Release candidates, end-to-end tests, evaluation | Production-like, no real user data |
| `production` | Public service on `{domain}` | Rights-cleared content plus real user data |

Configuration differs only through environment variables and secrets. The same container images are promoted from staging to production.

## 53.2 Production hosting decision (open; see §61)

Options to evaluate:

| Option | Pros | Cons |
|---|---|---|
| A. A single VPS for the app stack, plus a separately rented GPU for inference | Cheapest; simple | One host is a single point of failure; operated by hand |
| B. A managed cloud: managed PostgreSQL, object storage, containers, and GPU on demand | Reliability; managed backups | Higher cost; GPU availability |
| C. App stack in the cloud; LLM through a hosted inference API that does not retain data, with a local LLM kept for development and as fallback | Low operations work; scales with use | Per-token cost; must be disclosed for privacy (§49) |

The LLM provider abstraction (§14) keeps all three options open.

## 53.3 Cost model

The project must track:

- **Monthly fixed cost:** hosting, domain, email, backups, monitoring
- **Variable cost per answered question:** GPU time or tokens, embeddings, reranking
- **A monthly budget cap.** When the cap is approached, the system lowers chat quotas or switches to search-only, never failing silently.

## 53.4 Sustainability

Possible funding models, to be decided (§61):

- Donations or patronage
- Grants (digital humanities, Indic language initiatives)
- A premium tier for researchers: bulk export, advanced comparison, API quota
- Institutional licences for organizations (enabled by multi-tenancy, §29)

The core purpose (free access to read, search and ask about scripture) should remain free.

---

# 54. Non-Functional Requirements

## 54.1 Service Level Objectives (initial production)

| SLI | SLO |
|---|---|
| Availability: public pages and search | 99.5% monthly |
| Availability: AI chat | 99.0% monthly (degrades to search-only) |
| Search latency | P95 < 800 ms |
| Chat time to first token | P95 < 4 s |
| API error rate (5xx) | < 0.5% |
| Ingestion | No job stuck > 1 hour without an alert |

These will be revisited after the first 90 days of production data.

## 54.2 Capacity assumptions (planning baseline)

| Dimension | Year 1 assumption |
|---|---|
| Registered users | 10,000 |
| Peak concurrent chat sessions | 50 |
| Chat questions / day | 2,000 |
| Corpus | Gita, Ramayana, Mahabharata (~100k+ shlokas), principal Upanishads |
| Vectors | ~1–3 million, across languages and content types |
| Page images | ~30,000 pages |

## 54.3 Backup & disaster recovery

| Store | Method | RPO | RTO |
|---|---|---|---|
| PostgreSQL | Continuous WAL archiving plus daily base backups, kept off-site | ≤ 15 min | ≤ 4 h |
| Keycloak (its database) | As PostgreSQL | ≤ 15 min | ≤ 4 h |
| Object storage | Versioning plus a replica in another region or provider | ≤ 24 h | ≤ 8 h |
| Qdrant | Daily snapshots; can always be rebuilt from PostgreSQL and object storage | ≤ 24 h | ≤ 8 h |
| Redis | Cache only; no backup required | n/a | n/a |

- Backups are encrypted and stored in a separate account or provider.
- A restore drill runs **quarterly** and before launch, and its results are recorded.

## 54.4 Accessibility

- WCAG 2.2 Level AA
- Full keyboard navigation and screen-reader support, with correct `lang` attributes on Sanskrit/Hindi/English text so screen readers pronounce each correctly
- Adjustable font size for Devanagari text

## 54.5 Internationalisation

- UI in English and Hindi at launch; framework ready for further Indic languages (§44)
- Locale-aware number and date formatting; Devanagari numerals optional

## 54.6 Browser & device support

- The last two versions of Chrome, Edge, Firefox and Safari; Android Chrome; iOS Safari
- Usable on 360 px-wide screens and on slow 3G (public pages under 200 KB of JS on first load)

---

# 55. Operations & Release Management

- **Monitoring and alerts:** alerts for SLO burn, failed jobs, backup failures, certificate expiry and budget thresholds, routed to the maintainer's phone (e.g. ntfy, Telegram or PagerDuty free tier).
- **Runbooks** for common incidents: LLM backend down, Qdrant index corrupted, Keycloak unreachable, disk full, restore from backup. Stored in `docs/runbooks/`.
- **Incident process:** detect → mitigate → communicate on the status page → post-incident review (blameless) within 7 days.
- **Releases:** SemVer tags; a CHANGELOG; staging sign-off; database migrations that are backward-compatible (expand → migrate → contract); rollback steps for every release.
- **Feature flags** for chat, new scriptures and experimental retrieval strategies.
- **Dependency updates:** automated (Dependabot/Renovate) and reviewed weekly.
- **Architecture Decision Records (ADRs)** for significant decisions, in `docs/adr/`.

---

# 56. Public API

A public, versioned API (`api.{domain}/v1`) may be offered after launch:

- Read-only scripture, verse and search endpoints, subject to each edition's rights (§48)
- API keys with per-key quotas
- An OpenAPI specification and developer docs at `docs.{domain}`
- A deprecation policy: at least 6 months' notice before a breaking change

Internal endpoints (admin, review, ingestion) are never part of the public API surface.

---

# 57. User Stories & Acceptance Criteria (MVP)

| ID | As a… | I want to… | Acceptance criteria |
|---|---|---|---|
| US-01 | Visitor | open `/gita/2/47` from a shared link | The page loads without login; shows Sanskrit, transliteration and each permitted translation; shows edition attribution; is indexable |
| US-02 | Visitor | search "karmanye vadhikaraste" | BG.2.47 is in the top 3 results for Devanagari, IAST and loose romanised input |
| US-03 | User | ask "What does the Gita say about attachment to results?" in Hindi | The answer is in Hindi; it cites ≥ 1 validated verse; every citation links to its verse page; it is labelled AI-generated |
| US-04 | User | ask about something not in the corpus | The system says the corpus lacks enough evidence and does not invent a reference |
| US-05 | User | delete my account | The account, conversations and bookmarks are deleted or de-identified within 30 days, and I get a confirmation |
| US-06 | Content manager | upload a legacy-font PDF | It is classified as digital-legacy; text is decoded to Unicode; pages that fail validation fall back to OCR; progress is visible |
| US-07 | Reviewer | correct a mis-OCR'd verse | The correction is saved as a revision; a second person approves it; it is re-indexed; the history is visible |
| US-08 | Admin | mark an edition's rights as withdrawn | Its content is no longer retrievable or displayed within 24 h; an audit entry is written |
| US-09 | User | report an answer as misrepresenting a tradition | A review task is created; I receive an acknowledgement |
| US-10 | Admin | see that chat is failing | An alert reaches me within 5 minutes; the status page can be updated; chat degrades to search-only |

---

# 58. Product Metrics

**North-star metric:** *weekly questions answered with at least one validated citation that the user did not flag as wrong.*

| Category | Metrics |
|---|---|
| Acquisition | Organic search visits to verse pages; sign-up conversion |
| Engagement | Weekly active users; questions per active user; citation click-through rate; verse pages per session |
| Retention | Week-1 and week-4 retention of signed-up users |
| Quality | 👍 / 👎 ratio; incorrect-citation reports per 1,000 answers; insufficient-evidence rate |
| Trust & safety | Harmful-answer reports; median time to resolve a report |
| Cost | Cost per answered question; monthly spend vs. budget |

Analytics must follow §49: cookieless and aggregated, with no personal profiles.

---

# 59. Competitive Landscape & Positioning

| Product type | Examples | Gap that Know Your Dharma fills |
|---|---|---|
| Single-scripture reading sites | Gita-focused verse/commentary sites, ISKCON's Vedabase | Usually one tradition's translation; limited cross-scripture search; no question answering |
| Academic portals | IIT Kanpur Gita Supersite, GRETIL | Excellent sources but research-oriented; no conversational access; limited Hindi UX |
| "GitaGPT"-style chatbots | Various apps | Often ungrounded; citations missing or unverifiable; no link to the original page; one interpretive lens |

**Positioning:** *the scripture assistant that shows its sources.* What sets it apart:

1. Citations validated against the source and linked to the original page
2. Many editions and commentaries side by side, attributed to their traditions
3. Sanskrit-aware, multilingual search (Devanagari, transliteration, Hindi, English)
4. A transparent methodology, with rights respected

---

# 60. Launch Plan

| Stage | Audience | Entry criteria | Exit criteria |
|---|---|---|---|
| Internal alpha | Maintainer plus invited testers | MVP features complete on staging | Quality gates met on the Gita gold sets |
| Private beta | ~50–200 invited users (students, a few scholars) | Phase 13 checklist complete; privacy/terms live | SLOs met for 30 days; no open high-severity issues; feedback triaged |
| Public beta | Open sign-up on `{domain}` | Pen-test findings fixed; restore drill passed; budget alerts live | 90 days stable; metrics baseline set |
| v1.0 GA | General public | Public beta exit criteria met | — |

Each stage needs explicit go/no-go sign-off, recorded in the decision log (§61).

---

# 61. Open Questions & Decision Log

## Open questions

| # | Question | Owner | Needed by |
|---|---|---|---|
| Q1 | Which editions can be cleared for public display first? Ask Gita Press for permission, or launch on public-domain editions? | Maintainer + legal advice | Phase 13 |
| Q2 | Production hosting option (§53.2) and monthly budget cap | Maintainer | Phase 13 |
| Q3 | Licences for code, platform content and generated answers (§48.5) | Maintainer | Before the repository goes public |
| Q4 | Canonical numbering system per scripture (e.g. Critical Edition vs vulgate for Mahabharata) | Editorial advisor | Phase 5 |
| Q5 | Who is the editorial/scholarly advisor? | Maintainer | Private beta |
| Q6 | Anonymous chat trial quota (0 vs small) | Maintainer | MVP |
| Q7 | Funding/sustainability model (§53.4) | Maintainer | Public beta |
| Q8 | Is a cloud LLM acceptable as fallback, given the privacy positioning? | Maintainer | Phase 7 |
| Q9 | Where do public Hindi and English translations come from? Options: (a) public-domain translations, e.g. K. T. Telang's English Gita (1882); (b) licensed modern translations; (c) our own LLM-generated translations. For (c), known concerns: accuracy of Sanskrit translation, especially with a local model; silently choosing one school's interpretation; the model reproducing memorised copyrighted translations (needs a similarity check); grounding RAG answers in generated text. Safeguards discussed: word-by-word steps before the translation, its own versioned edition with model and prompt recorded, comparison with a public-domain anchor, human review before public display (§51), and the Sanskrit (not the translation) always being what is cited. Needs provenance and review state on `verse_contents` (§51.3). | Maintainer + editorial advisor | Before translations are loaded |

## Decisions

| Date | Decision | Rationale |
|---|---|---|
| 2026-12-14 | Replace LangSmith with self-hosted Langfuse | Keeps user queries on our own infrastructure (§49) |
| 2026-12-14 | Public read and search without login; chat needs an account | SEO, adoption, cost control |
| 2026-12-14 | MVP corpus limited to the Bhagavad Gita | Quality before breadth (§46) |
| 2026-12-14 | Canonical reference format `CODE.div.verse` | Handles any depth of division; URL-friendly |
| 2026-12-14 | Accounts restricted to users aged 18+ until a parental-consent flow exists | DPDP children's data requirements |
| 2026-12-21 | Unnumbered verses get the label `<n>+<k>` (e.g. `MBH.1.9.5+1`) and record their recension | Gita Press Mahabharata prints southern-recension verses without numbers; `a`/`b` and `*` already mean other things in Indology (§9.1–9.2) |
| 2026-12-21 | Bhagavad Gita canonical numbering is the 700-verse scheme; the extra verse at the start of chapter 13 in some editions is edition-specific | Keeps `BG.13.x` stable across editions (§9.2) |
| 2026-12-24 | Text corrections (e.g. typos found by the GRETIL cross-check) are made only through the database review workflow (§51.2: `content_revisions`, review tasks, approval), with no interim corrections file | A file would be thrown away once the workflow exists; corrections need the history and approval the workflow gives |

---

# 62. Glossary

| Term | Meaning |
|---|---|
| Mula | Original root text (usually Sanskrit) |
| Bhashya / Tika | Commentary / sub-commentary |
| Sampradaya | A tradition or lineage of interpretation |
| Parva / Kanda / Sarga / Adhyaya | Traditional divisions of texts (book, section, canto, chapter) |
| Recension | A distinct textual version of a work, e.g. the northern vs southern recensions |
| Critical Edition | A scholarly reconstructed text, e.g. BORI's Mahabharata |
| Vulgate | The commonly circulated text, e.g. the Gita Press editions |
| Concordance | A mapping between the numbering systems of different editions |
| Svara | Vedic pitch-accent marks |
| Legacy font | A pre-Unicode Devanagari font (e.g. Chanakya, Kruti Dev) that maps glyphs to Latin code points |
| IAST | International Alphabet of Sanskrit Transliteration |
| RAG | Retrieval-Augmented Generation |
| RRF | Reciprocal Rank Fusion |
| SLO / RPO / RTO | Service Level Objective / Recovery Point Objective / Recovery Time Objective |
| DPDP | India's Digital Personal Data Protection Act, 2023 |
