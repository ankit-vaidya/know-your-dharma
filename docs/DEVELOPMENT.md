# Development Guide

**Last updated:** 2026-12-21  
**Related:** [README](../README.md) · [ARCHITECTURE](ARCHITECTURE.md) · [SECURITY](SECURITY.md)

---

## 1. Workstations

Development is split across two machines that share one Git repository and the same configuration templates (this setup moved here from PRD §35).

| Workstation | Focus |
|---|---|
| **AI/ML workstation** (GPU) | PDF processing, legacy-font decoding, OCR, embeddings, reranking, local LLM (Ollama), RAG experiments, evaluation |
| **Application workstation** | FastAPI, PostgreSQL, Keycloak, authentication, frontend, API, security, integration, documentation |

Rules:

- Any environment must be reproducible from the repository plus a filled-in `.env`.
- Large data (PDFs, page images, OCR output, embeddings, model weights) is **never** committed. It is shared through object storage, or copied between machines manually into `data-sources/`.
- Development laptops are not production. Never expose their services to the internet.

---

## 2. Prerequisites

| Tool | Version |
|---|---|
| Git | recent |
| Docker Desktop (with WSL2 backend on Windows) | recent |
| Python | **3.13** (`requires-python = ">=3.13,<3.14"`) |
| Node.js | 22 LTS (when the frontend lands) |
| Ollama | latest (AI/ML workstation only) |

---

## 3. First-time Setup

### 3.1 Clone and configure

```bash
git clone <repo-url> know-your-dharma
cd know-your-dharma
cp .env.example .env        # then fill in strong values for every password
```

### 3.2 Start infrastructure

```bash
docker compose up -d
docker compose ps           # postgres and redis should become "healthy"
```

| Service | Local address |
|---|---|
| PostgreSQL | `127.0.0.1:5433` |
| Redis | `127.0.0.1:6379` |
| Qdrant | `http://127.0.0.1:6333` (dashboard at `/dashboard`) |
| Keycloak | `http://127.0.0.1:8080` (health/management on `:9000`) |

### 3.3 Keycloak database (automatic)

Keycloak stores its data in a separate database on the same PostgreSQL instance. On the **first start with an empty PostgreSQL volume**, `infrastructure/postgres/init/10-keycloak-database.sh` creates it, using `KEYCLOAK_DB_NAME`, `KEYCLOAK_DB_USER` and `KEYCLOAK_DB_PASSWORD` from `.env`.

The script does not run on an existing volume. If your volume predates it and Keycloak keeps restarting with database errors, create the database once by hand:

```bash
docker exec -it kyd-postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  -c "CREATE USER keycloak_user WITH PASSWORD '<KEYCLOAK_DB_PASSWORD>';" \
  -c "CREATE DATABASE keycloak OWNER keycloak_user;"
docker compose restart keycloak
```

### 3.4 Keycloak realm (automatic, except your test user)

Keycloak starts with `--import-realm` and creates the **`know-your-dharma`** realm from [`infrastructure/keycloak/realm-export.json`](../infrastructure/keycloak/realm-export.json):

- Realm roles `super_admin`, `admin`, `content_manager`, `reviewer`, `user`; `user` is a default role.
- **`kyd-web`**: public client, standard flow with PKCE (S256), no password grant, redirect URIs `http://localhost:3000/*`.
- **`kyd-api`**: bearer-only; the token audience. `kyd-web` has an audience mapper, so access tokens carry `aud: kyd-api`, plus the `email` claim the API requires.
- Brute-force detection, 5-minute access tokens, refresh-token rotation, a 12-character password policy. Self-registration and email verification are off until SMTP is set up. **MFA for privileged roles (SECURITY.md) is not configured yet** and is required before the first public release.

What you still do by hand: log in to `http://localhost:8080` with the bootstrap admin credentials from `.env`, open the `know-your-dharma` realm, create a test user with a password, and assign roles. Users are not in the file, so no passwords are in git.

The import only creates a realm that does not exist yet; an existing realm is never overwritten. To change the realm configuration, edit `realm-export.json` **and** make the same change in the admin console (or delete the realm and restart Keycloak to re-import it).

To get a token for manual testing, run `uv run python scripts/test_oidc.py`. It runs a PKCE login in the browser against `kyd-web`.

### 3.5 Python environment and backend

From the **repository root** (imports are rooted at `backend.app`):

Python dependencies are managed with [uv](https://docs.astral.sh/uv/). The root `pyproject.toml` is a uv workspace with `backend` as a member, and `uv.lock` pins every version. `uv` installs Python 3.13 itself if needed (see `.python-version`).

```bash
uv sync                                                     # create .venv, install backend + dev tools
uv run alembic upgrade head                                 # apply migrations
uv run uvicorn backend.app.main:app --reload --port 8000    # start the API
```

- No need to activate `.venv`: `uv run` uses it.
- Add a dependency with `uv add <pkg>` (run inside `backend/` for backend runtime dependencies) or `uv add --group dev <pkg>` for tooling. Always commit `uv.lock`.
- Run `uv sync` after pulling.

- API docs: `http://localhost:8000/docs`
- Health: `GET /api/v1/health`, `/api/v1/health/database`, `/api/v1/health/redis`, `/api/v1/health/qdrant`
- Current user: `GET /api/v1/auth/me` with `Authorization: Bearer <token>`

---

## 4. Everyday Workflow

### Tests and linting

```bash
uv run python -m pytest     # from repo root
uv run ruff check .
uv run ruff format .
```

Unit tests must not need running infrastructure: mock Keycloak, Redis and Qdrant, as `tests/test_rbac.py` does. Integration tests that do need it will be marked `@pytest.mark.integration`.

### Database migrations

```bash
uv run alembic revision --autogenerate -m "short description"
# review the generated file in backend/alembic/versions/ — autogenerate is not always right
uv run alembic upgrade head
uv run alembic downgrade -1        # verify the downgrade works too
uv run alembic upgrade head --sql  # preview the SQL without a database
```

Migrations must be backward-compatible with the previous release: expand → migrate data → contract in a later release.

### Branches and commits

- Branch from `develop`: `feature/<name>`, `fix/<name>`, `docs/<name>`, `chore/<name>`.
- Use Conventional Commits, e.g. `feat(ingestion): add Chanakya glyph mapping`.
- Open PRs into `develop`. `main` receives releases only.
- Every PR needs passing CI (lint, tests, security scans) and a review, even a self-review checklist.

### Definition of Done

- [ ] Tests added/updated; CI green
- [ ] Migration included (if schema changed) and downgrade tested
- [ ] Docs updated (PRD/ARCHITECTURE/README) if behaviour or architecture changed
- [ ] No secrets, PDFs or generated data in the diff
- [ ] Security impact considered (authz, input validation, logging of PII)
- [ ] For pipeline/prompt/model changes: evaluation run and results attached

---

## 5. Working with Source Data

- Put source PDFs in `data-sources/`. It is git-ignored except `.gitkeep`, and `*.pdf` is ignored everywhere.
- Treat everything there as **potentially copyrighted** (PRD §48). Use it for development and evaluation only.
- One-off investigation scripts live in `scripts/`. Code that graduates to production moves into `ingestion/`, gets tests, and gets a pipeline version.
- Font binaries extracted for analysis (`*.bin`) are git-ignored. Do not commit them.
- Parser output goes to `data-sources/processed/` (git-ignored).

### Loading the Bhagavad Gita

Put gita/gita's `verse.json` and `chapters.json` in `data-sources/gita_gita/`, then from the repository root:

```bash
uv run python -m ingestion.gita parse            # → data-sources/processed/bg_gita_gita.jsonl
uv run python -m ingestion.gita load --dry-run   # needs PostgreSQL; rolls back
uv run python -m ingestion.gita load             # commits; report in data-sources/processed/
uv run python -m ingestion.gita crosscheck       # compare with GRETIL → *.crosscheck-gretil.md
```

`parse` warns if the input files differ from the ones the parser was checked against, and lists every encoding repair it made in the output header (`encoding_repairs`). `load` never overwrites stored text: differences are listed in the load report.

`crosscheck` needs GRETIL's `bhgce__u.htm` in `data-sources/gretil/`. It writes a Markdown table of every verse whose text differs from GRETIL, ignoring spacing, dandas, avagraha and nasal spelling. Each difference is either a typo in one source or a genuine vulgate-vs-critical-edition reading, and has to be classified by hand. It never changes any text.

### Known source files

What a survey of a few pages of each file found (PRD §8, §9.2). Extend this table as files are examined.

| File | Pages | Text layer | Extraction path | Numbering notes |
|---|---|---|---|---|
| `Mahabharata Volume 1.pdf` (… Volume 6) | 2,256 (Vol. 1) | Yes: Noto Sans Devanagari, but conjuncts extract as Latin characters (`Ȏोक` for श्लोक) | Glyph→Unicode repair table; check that one table fits all six volumes | Southern-recension verses are unnumbered and in parentheses; chapter footers give the count. Hindi translation is often numbered as ranges (`१—३`) |
| `Valmiki Ramayan Part 1 Gita press.pdf` (and Part 2) | 944 (Part 1) | No: scanned images only | OCR with two-column layout detection; running headers give kāṇḍa and sarga | Plain integer verse numbers; some verses span three lines. Part 2 not yet checked for interpolated sargas |
| `gita_gita/verse.json`, `gita_gita/chapters.json` | — | Unicode JSON from [github.com/gita/gita](https://github.com/gita/gita) (Unlicense), commits `700c0159` (verse.json, 2022-10-22) and `5e6c3774` (chapters.json, 2021-12-29) | Direct load. Use **only** `verse.json → text` and `chapters.json → chapter_number, name, verses_count`; the translations, transliteration, word meanings and summaries are modern copyrighted works | 701 verses: its 13.1 is the edition-specific extra verse, so its 13.n is canonical `BG.13.(n-1)`. Uses `।।` instead of `॥`, Arabic numerals in verse markers, and sometimes runs the speaker line into the verse. Puts 1.28's "अर्जुन उवाच" at the top, where standard editions print it between the halves (the parser attributes 1.28 to Sanjaya). Has typos from the glued lines, e.g. `येचाप्यक्षरमव्यक्तं` for `ये चाप्यक्षरमव्यक्तं` in 12.1, to be caught by the GRETIL cross-check. Encoding errors in 42 verses (i-sign before a conjunct, `श्रृ` for `शृ`, `ृ`+nukta for `ॄ`) are repaired by the parser. After that, 660 of 700 verses match GRETIL; the other 40 are listed by `crosscheck` |
| `gretil/bhgce__u.htm` | — | Unicode IAST (romanised) HTML from [GRETIL](https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/2_epic/mbh/ext/bhgce__u.htm): BORI critical edition, entered by M. Tokunaga, revised by J. Smith. "For reference purposes only" | **Internal cross-check only**: never loaded or shown (PRD §48.1) | 700 verses; one half-verse per line (`Bhg_02.047a`); speaker lines as `Bhg_13.001`. No speaker lines at 1.21, 1.24, 1.28 and 1.47 |
| `final_geeta.pdf` | 170 | Yes: Chanakya legacy fonts (regular, bold, italic) | Legacy-font mapping table | Gita: 700-verse canonical numbering |

### Known source files

What a survey of a few pages of each file found (PRD §8, §9.2). Extend this table as files are examined.

| File | Pages | Text layer | Extraction path | Numbering notes |
|---|---|---|---|---|
| `Mahabharata Volume 1.pdf` (… Volume 6) | 2,256 (Vol. 1) | Yes: Noto Sans Devanagari, but conjuncts extract as Latin characters (`Ȏोक` for श्लोक) | Glyph→Unicode repair table; check that one table fits all six volumes | Southern-recension verses are unnumbered and in parentheses; chapter footers give the count. Hindi translation is often numbered as ranges (`१—३`) |
| `Valmiki Ramayan Part 1 Gita press.pdf` (and Part 2) | 944 (Part 1) | No: scanned images only | OCR with two-column layout detection; running headers give kāṇḍa and sarga | Plain integer verse numbers; some verses span three lines. Part 2 not yet checked for interpolated sargas |
| `final_geeta.pdf` | 170 | Yes: Chanakya legacy fonts (regular, bold, italic) | Legacy-font mapping table | Gita: 700-verse canonical numbering |

---

## 6. AI/ML Workstation Notes

```bash
ollama pull <model>     # choose per PRD §14 and available VRAM
ollama serve            # default http://localhost:11434
```

- Record the model name and quantisation used for each experiment.
- Evaluation results are stored as artifacts (object storage), with a summary in the PR.
- GPU-heavy dependencies (OCR, embeddings, torch) will live in separate optional dependency groups, so the application workstation does not need them.

---

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| `postgres_password` / `redis_password` validation error on startup | `.env` is missing or you are not running from the repo root |
| `401 Invalid token audience` | Add the `kyd-api` audience mapper (§3.4, step 4) |
| `401 Email claim is missing` | Add the email scope/mapper to the token and give the user an email |
| Keycloak restarts repeatedly | The `keycloak` database/user does not exist yet (§3.3) |
| `ModuleNotFoundError: backend` | Run commands from the repository root, with the venv active |
| Port 5433/6379/6333/8080 in use | Stop the conflicting local service, or change the host port in `docker-compose.yml` |
