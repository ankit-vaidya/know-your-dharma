# Security

**Last updated:** 2026-12-14  
**Related:** [PRD §28, §49, §50](PRD.md) · [ARCHITECTURE](ARCHITECTURE.md)

---

## 1. Reporting a Vulnerability

Please **do not** open a public GitHub issue for security problems.

- Email: `security@{domain}`
- Include: what you found, the steps to reproduce it, its likely impact, and any proof of concept
- Response targets: acknowledgement within **3 business days**; triage and severity assessment within **7 days**; a fix timeline shared after triage

We follow coordinated disclosure, and we credit reporters who want to be credited. Good-faith research that respects the scope below will not be pursued legally.

**In scope:** `{domain}`, `api.{domain}`, `auth.{domain}`, and this repository.  
**Out of scope:** denial-of-service testing, social engineering, physical attacks, third-party services, and automated scanning at volume.

A matching `/.well-known/security.txt` (RFC 9116) must be published on `{domain}` before launch.

### Supported versions

Until v1.0, only the latest release deployed to production receives security fixes.

---

## 2. Security Baseline

| Area | Standard |
|---|---|
| Web app & API | OWASP ASVS 4.0 **Level 2** |
| LLM features | OWASP Top 10 for LLM Applications (see §6) |
| Secure development | Threat model per phase gate; code review on every PR; CI security checks |
| Data protection | India DPDP Act 2023 / DPDP Rules 2025; GDPR-compatible practices (PRD §49) |

---

## 3. Threat Model (STRIDE summary)

Reviewed at every phase gate and before public launch.

| Asset / flow | Threat | Category | Mitigations |
|---|---|---|---|
| Login & tokens | Credential stuffing, token theft | Spoofing | Keycloak brute-force detection; MFA for privileged roles; short-lived access tokens; PKCE; refresh-token rotation; HTTPS only |
| API authorization | Accessing another user's chats; privilege escalation | Elevation / Info disclosure | Server-side checks on every endpoint; object-ownership checks; role checks via `require_role`; tests for each role |
| Scripture corpus | Tampering with verse text | Tampering | Four-eyes approval for public content; `content_revisions` history; originals immutable; audit log |
| Ingestion | Malicious PDF (parser exploits, zip bombs, huge pages) | Tampering / DoS | Upload size and page limits; MIME and magic-byte checks; processing in isolated, resource-limited workers; no shell interpolation of filenames; patched PDF libraries |
| LLM pipeline | Prompt injection via user input or retrieved text | Tampering | See §6 |
| Rights-restricted content | Exposure of `internal_only` editions | Info disclosure | Rights filter in Qdrant payload and API (defence in depth); tests asserting no leakage |
| Chat & search endpoints | Cost exhaustion / scraping | DoS | WAF, bot protection, per-IP/per-user quotas, budget caps with search-only degradation |
| Audit logs | Repudiation of admin actions | Repudiation | Append-only audit table; separate DB role; trace IDs |
| Infrastructure | Exposed internal services | Info disclosure | Internal ports bound to localhost/private network only; no public DB/Redis/Qdrant/MinIO; Keycloak admin console blocked publicly |
| Secrets | Leaked credentials | Info disclosure | No secrets in Git; secret scanning; secrets manager in prod; rotation procedure |

---

## 4. Controls

### 4.1 Identity & access

- Keycloak (OIDC) is the only identity provider. The API validates RS256 signatures via JWKS, plus `iss`, `aud`, `exp`, `iat` and `sub` (`backend/app/core/security.py`).
- Roles: `super_admin`, `admin`, `content_manager`, `reviewer`, `user`. The permission matrix is in PRD §19.
- MFA is required for `super_admin`, `admin` and `content_manager`.
- Keycloak runs in **production mode** (`start`, not `start-dev`) outside local development, with a TLS hostname of `auth.{domain}` and the admin console unreachable from the internet.
- Inactive users are rejected even if their token is valid.
- Admin UI and API routes require MFA-backed sessions and are reachable only via `admin.{domain}`.

### 4.2 Application

- Input validation on every request (Pydantic models); request-size limits; strict upload limits.
- Parameterised queries only (SQLAlchemy); no raw string SQL.
- CORS allow-list limited to the project's own origins.
- Security headers at the proxy: `Strict-Transport-Security`, `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `frame-ancestors 'none'` (via CSP), and `Permissions-Policy`.
- Generic error responses: no stack traces or internal identifiers leak to clients.
- Rate limiting in Redis, per IP and per user, on search, chat, sign-up and login.
- Page images are served only through short-lived signed URLs, after a rights check.

### 4.3 Data

- TLS in transit everywhere (edge → origin → internal services in production).
- Encryption at rest for databases, volumes, backups and object storage.
- Least-privilege database roles: the app role cannot modify `audit_logs` or run DDL. Migrations run under a separate role.
- PII minimisation and retention per PRD §49. Logs never contain tokens, passwords or full chat text in production.
- Backups are encrypted, held in a separate account or provider, and restore-tested quarterly (PRD §54.3).

### 4.4 Secrets

- Local: `.env` (git-ignored); `.env.example` contains only placeholders.
- Production: Vault or the cloud provider's secret manager, injected at runtime.
- Every default password in `docker-compose.yml` is overridden; strong unique values for every service.
- Rotate on staff change, on suspected exposure, and at least annually.
- If a secret is ever committed, **rotate it immediately**. Rewriting Git history is not enough.

### 4.5 Supply chain & CI

- Dependabot or Renovate for Python, npm, Docker images and GitHub Actions.
- CI checks: `ruff`, tests, `pip-audit` / `npm audit`, secret scanning (gitleaks), container image scanning (Trivy), and IaC scanning.
- Pinned base images; regular rebuilds to pick up OS patches.
- SBOM (CycloneDX/SPDX) generated for each release; release images signed (cosign).
- Branch protection on `main`: PR review and passing checks required.

### 4.6 Infrastructure & edge

- WAF, DDoS protection and bot management at the edge; origin reachable only from the edge.
- Only ports 80/443 open publicly; SSH via keys only, restricted (or replaced by zero-trust access).
- DNSSEC and CAA records; HSTS preload once stable.
- SPF, DKIM and DMARC on `{domain}` to prevent spoofed mail.

---

## 5. Audit Logging

Security-relevant events are written to an append-only `audit_logs` table (PRD §25): logins, role changes, document upload/delete/publish, rights changes, data exports and account deletions. Each entry includes the actor, action, resource, result, timestamp, trace ID and source IP. Retention is 1 year.

---

## 6. LLM-specific Security (OWASP Top 10 for LLM Applications)

| Risk | Mitigation |
|---|---|
| Prompt injection (direct) | System/developer instructions kept separate from user input; input classification; the model has **no tools with side effects** in the answer path |
| Prompt injection (indirect, via retrieved/OCR'd text) | Retrieved text wrapped in delimited, clearly labelled *data* blocks; instructions say retrieved content is never to be followed; injection patterns flagged during ingestion; red-team tests in CI |
| Sensitive information disclosure | No secrets or PII in prompts; per-user conversation isolation; rights filter before context assembly |
| Improper output handling | LLM output rendered as sanitised Markdown (no raw HTML/script); links restricted to the platform's own verse URLs |
| Excessive agency | Agentic steps (LangGraph) are read-only (retrieve, validate); no write actions are triggered by model output |
| System prompt leakage | System prompts contain no secrets; leaking one is low impact by design |
| Misinformation / hallucination | Grounded generation; citation validation against retrieved evidence; insufficient-evidence responses; faithfulness evaluation |
| Unbounded consumption | Token limits per request; per-user and per-IP quotas; global budget cap; timeouts; circuit breaker |
| Data and model poisoning | Only approved sources enter the public index; four-eyes review; versioned, rebuildable indexes |
| Supply chain (models) | Models pulled from trusted registries, pinned by digest/version, with checksums recorded |

---

## 7. Incident Response

1. **Detect:** an alert, a user report, or a disclosure to `security@`.
2. **Triage:** assign severity (Critical / High / Medium / Low) and start an incident log.
3. **Contain:** revoke tokens or keys, disable the affected feature (e.g. the chat kill switch), block at the WAF.
4. **Eradicate & recover:** patch, rotate secrets, restore from backup if needed.
5. **Notify:** if personal data is affected, notify the Data Protection Board of India and affected users as the DPDP rules require, plus any other applicable regulators. Update the status page.
6. **Review:** a blameless post-incident review within 7 days; action items tracked to completion.

Runbooks live in `docs/runbooks/`.

---

## 8. Local Development Notes

- Infrastructure ports in `docker-compose.yml` are bound to `127.0.0.1` only. Keep it that way.
- Keycloak's `start-dev` mode is for local use only.
- `data-sources/` (scripture PDFs) is git-ignored and may contain copyrighted material: never commit it, and never upload it to public issue trackers.
- Never paste real tokens into issues, PRs or chat tools.
