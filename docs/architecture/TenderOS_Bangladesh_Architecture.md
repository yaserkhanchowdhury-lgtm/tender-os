# TenderOS Bangladesh
## Enterprise Software Architecture Document

**Version:** 1.0
**Status:** Proposed
**Prepared for:** Development Team / Engineering Leadership
**Scope:** Full-stack architecture for an AI-powered Tender Intelligence & Proposal Management Platform for the Bangladesh market

---

## Table of Contents

1. Executive Summary
2. Functional Architecture
3. Technical Architecture
4. AI Architecture
5. Database Architecture (with ER Diagram)
6. API Architecture
7. Frontend Architecture
8. AI Prompt Architecture
9. Security Architecture
10. DevOps Architecture
11. Folder Structure
12. Module Hierarchy
13. System Diagrams
14. Data Flow Diagrams
15. User Journey
16. Admin Journey
17. Future Roadmap

---

## 1. Executive Summary

### 1.1 Product Statement

TenderOS Bangladesh is a multi-tenant SaaS platform that helps organizations discover, analyze, and respond to public and private tenders in Bangladesh. It is explicitly **not** an e-GP (Electronic Government Procurement) submission system — it does not submit bids on a government portal. Instead, it is an intelligence and drafting layer that sits *before* submission: it helps a company decide whether to bid, understand what a tender requires, and produce a strong first draft of a proposal, backed by that company's own verified knowledge base.

### 1.2 Design Principles

| Principle | Implication |
|---|---|
| **Tenant isolation is non-negotiable** | Every row of tenant-owned data is scoped by `company_id`; no cross-tenant AI context leakage is architecturally possible. |
| **AI must be grounded, never generative-fabricating** | Every AI answer about a company is retrieval-augmented from that company's Knowledge Vault; if no supporting chunk exists, the system returns "Information not found." rather than letting the model guess. |
| **MVP-first, architecture-for-scale** | Data ingestion starts as manual admin paste, but the parser pipeline is source-agnostic so that PDF upload, crawler, and API ingestion can be added later without a schema or pipeline rewrite. |
| **Composable modules over a monolith of features** | Each of the 20 core modules is a bounded context with its own service boundary, even if co-deployed initially inside a modular monolith. |
| **Auditable by default** | Every AI generation, every document access, and every role change is logged for compliance and dispute resolution — important in a procurement context where provenance matters. |

### 1.3 Recommended Stack (Summary)

| Layer | Technology |
|---|---|
| Frontend | Next.js (App Router), TypeScript, Tailwind |
| Backend API | FastAPI (Python), Pydantic v2 |
| Database | PostgreSQL 16 + pgvector extension |
| Cache / Queue broker | Redis |
| Background workers | Celery (or Dramatiq) on Redis/RabbitMQ |
| Object storage | S3-compatible (AWS S3 or MinIO self-hosted for Bangladesh data residency options) |
| AI Layer | LLM API (Claude) via an internal AI Gateway service; pgvector for embeddings |
| Reverse proxy | Nginx |
| Containerization | Docker + Docker Compose (MVP) → Kubernetes (scale phase) |
| CI/CD | GitHub Actions |
| Observability | Prometheus + Grafana, Sentry, structured JSON logs |

### 1.4 High-Level System Shape

TenderOS is architected as a **modular monolith at MVP stage**, decomposed into clearly bounded internal modules (Auth, Tenders, AI, Proposals, Billing, Admin) behind a single FastAPI application, backed by PostgreSQL with pgvector for semantic search. This is deliberate: it avoids premature microservices complexity while the team is small, but every module talks to others only through internal service interfaces (never direct cross-module ORM queries), so it can be split into real microservices later (see Future Roadmap) without a rewrite.

---

## 2. Functional Architecture

### 2.1 Module Inventory

| # | Module | Responsibility |
|---|---|---|
| 1 | Authentication | Login, session/JWT issuance, MFA, password reset, SSO-ready |
| 2 | Company Workspace (Multi-Tenant) | Tenant provisioning, company switching, tenant-scoped context |
| 3 | Company Knowledge Vault | Storage and indexing of company documents used as AI grounding |
| 4 | Dashboard | Aggregated view of deadlines, matched tenders, drafts in progress |
| 5 | Tender Search | Keyword + semantic + filter search over published tenders |
| 6 | Tender Intelligence | Structured view of a single tender: metadata, summary, timeline |
| 7 | AI Tender Analysis | Orchestrates the AI parser pipeline outputs for a tender |
| 8 | Eligibility Checker | Compares tender eligibility clauses against company profile |
| 9 | Compliance Checker | Flags missing/expired certificates, documents, statutory requirements |
| 10 | Required Document Extractor | Extracts the checklist of documents a bidder must submit |
| 11 | BOQ Analyzer | Parses Bill of Quantities tables into structured line items |
| 12 | Technical Requirement Analyzer | Extracts technical specs / scope of work into structured requirements |
| 13 | Proposal Studio | Document-editor workspace for assembling a proposal |
| 14 | Proposal Draft Assistant | AI-assisted section drafting grounded in Knowledge Vault + tender data |
| 15 | Team Collaboration | Comments, assignment, task status within a tender workspace |
| 16 | Calendar & Deadline Manager | Submission deadlines, site-visit dates, clarification deadlines |
| 17 | Notifications | Email/in-app/push alerts for deadlines, mentions, status changes |
| 18 | Analytics | Win-rate, tender-pipeline, team-productivity reporting |
| 19 | Billing & Subscription | Plan management, usage metering, invoicing |
| 20 | Admin Dashboard | Tender ingestion, moderation, platform-wide oversight |

### 2.2 Module Dependency Map (Functional)

```
Authentication
   └─▶ Company Workspace ──▶ (scopes everything below)
                 │
                 ├─▶ Knowledge Vault ──▶ AI Layer (embeddings)
                 │
                 ├─▶ Dashboard ◀── Tender Search, Calendar, Analytics
                 │
                 ├─▶ Tender Search ──▶ Tender Intelligence
                 │                          │
                 │                          ├─▶ AI Tender Analysis
                 │                          │        ├─▶ Eligibility Checker
                 │                          │        ├─▶ Compliance Checker
                 │                          │        ├─▶ Required Document Extractor
                 │                          │        ├─▶ BOQ Analyzer
                 │                          │        └─▶ Technical Requirement Analyzer
                 │                          │
                 │                          └─▶ Proposal Studio
                 │                                   ├─▶ Proposal Draft Assistant
                 │                                   ├─▶ Team Collaboration
                 │                                   └─▶ Export
                 │
                 ├─▶ Calendar & Deadline Manager ──▶ Notifications
                 ├─▶ Analytics
                 └─▶ Billing & Subscription

Admin Dashboard (platform-level, cross-tenant, super-admin only)
   └─▶ Data Ingestion ──▶ Parser Pipeline ──▶ Tender Search (publish)
```

### 2.3 Module Boundary Rules

- A module may only read another module's data through a defined internal service interface (a Python module with typed function signatures), never through direct SQLAlchemy queries into another module's tables.
- The **AI Layer** is a shared internal service (not a "module" in the product sense) that every AI-touching module calls through a single `AIGatewayService`.
- The **Knowledge Vault** and **Tender Intelligence** are the only two sources of truth the AI Layer is allowed to retrieve from when grounding an answer for a given company/tender pair.

---

## 3. Technical Architecture

### 3.1 Architecture Style

Modular monolith (MVP) with strict internal module boundaries, deployed as containerized services:

- `web` — Next.js frontend (SSR + client)
- `api` — FastAPI application (all modules mounted as routers)
- `worker` — Celery workers (parsing, embedding generation, AI drafting, notifications)
- `beat` — Celery beat scheduler (deadline reminders, subscription renewals)
- `db` — PostgreSQL + pgvector
- `cache` — Redis (cache, Celery broker/result backend, rate limiting)
- `storage` — S3-compatible object storage (documents, exports)

### 3.2 Component Diagram

```
                              ┌─────────────────────┐
                              │      Nginx (LB)     │
                              └──────────┬───────────┘
                     ┌───────────────────┼───────────────────┐
                     ▼                                        ▼
           ┌───────────────────┐                    ┌───────────────────┐
           │  Next.js Frontend │                    │   FastAPI Backend  │
           │  (SSR + Client)   │◀──── REST/JSON ────▶│   (Modular Monolith)│
           └───────────────────┘                    └─────────┬───────────┘
                                                                │
                     ┌──────────────────────────────────────────┼───────────────────────────┐
                     ▼                                          ▼                            ▼
           ┌───────────────────┐                    ┌───────────────────┐        ┌───────────────────┐
           │   PostgreSQL 16    │                    │       Redis        │        │  Object Storage    │
           │   + pgvector        │                    │ (cache/broker)      │        │  (S3 / MinIO)       │
           └───────────────────┘                    └─────────┬───────────┘        └───────────────────┘
                                                                │
                                                     ┌───────────────────┐
                                                     │  Celery Workers    │
                                                     │  (parse/embed/AI)  │
                                                     └─────────┬───────────┘
                                                                │
                                                     ┌───────────────────┐
                                                     │   AI Gateway        │
                                                     │  (LLM API calls)    │
                                                     └───────────────────┘
```

### 3.3 Why a Modular Monolith (Trade-off Analysis)

| Dimension | Modular Monolith (chosen) | Microservices from day 1 |
|---|---|---|
| Complexity | Low–Medium | High |
| Team size fit | Fits a small team (2–6 engineers) | Needs platform/infra investment |
| Tenant isolation risk | Managed at ORM/query layer with mandatory `company_id` scoping | Same risk, more surfaces to enforce it on |
| Time to MVP | Fast | Slow |
| Future scaling | Split by module boundary later (AI Layer and Parser Pipeline are the first extraction candidates due to CPU/GPU and queue-depth profile) | Already scaled but overbuilt for MVP traffic |

**Decision:** Start modular monolith; design module boundaries so the AI/Parser workers can be extracted into an independently scaled service first, since they are the most resource- and latency-sensitive components.

### 3.4 Request Lifecycle (Synchronous Read)

```
Client → Nginx → FastAPI Router → AuthN Middleware (JWT verify)
       → AuthZ Middleware (role + company_id scope check)
       → Module Service Layer → Repository Layer (SQLAlchemy, company_id filter enforced)
       → PostgreSQL → Response Serialization (Pydantic) → Client
```

### 3.5 Request Lifecycle (Async AI Task)

```
Client → FastAPI → Enqueue Celery task (task_id returned immediately)
       → Client polls /tasks/{task_id} or subscribes via WebSocket/SSE
Worker → Pulls task → Calls AI Gateway → Persists result → Publishes status via Redis pub/sub
Client ← Receives "completed" event ← Fetches result via REST
```

---

## 4. AI Architecture

### 4.1 Core Constraint

> The AI must never invent company information. It must only use uploaded company knowledge and tender documents. If information is unavailable it must explicitly state: **"Information not found."**

This constraint is enforced architecturally, not just by prompting:

1. **Retrieval-gated generation**: Before any company-specific AI call, the system runs a similarity search (pgvector cosine distance) scoped to `company_id`. If retrieval returns zero chunks above a similarity threshold for a required field, that field is marked `NOT_FOUND` and the AI is instructed to state "Information not found." for it — the AI is never given a free-text field to fabricate.
2. **Context assembly is deterministic code, not the model's choice.** A `ContextBuilder` service assembles: (a) the tender chunk(s) relevant to the question, (b) the company chunk(s) relevant to the question, (c) nothing else. The model cannot pull in outside knowledge because no browsing/tool access is granted for these calls.
3. **Output validation layer**: Post-generation, a lightweight verifier checks that any factual claim about the company (license numbers, certificate names, project names) appears in the retrieved context; unverifiable claims are stripped or replaced with "Information not found." before the response reaches the user.

### 4.2 AI Layer Components

| Component | Responsibility |
|---|---|
| **Embedding Service** | Converts text chunks (tender or company documents) into vector embeddings; stores in `embeddings` table |
| **Retrieval Service** | Given a query + `company_id`/`tender_id` scope, returns top-k relevant chunks via pgvector ANN search |
| **Context Builder** | Assembles the minimal, scoped prompt context from retrieved chunks — never the full document |
| **Prompt Registry** | Versioned, named prompt templates per AI feature (see Section 8) |
| **AI Gateway Service** | Single choke point for all LLM API calls; handles retries, timeouts, token budgeting, logging |
| **Output Validator** | Grounding-check pass before returning any company-fact-bearing response |
| **AI Chat Orchestrator** | Manages multi-turn chat sessions, scoped to a tender + company, with conversation memory stored per session |

### 4.3 AI Feature-to-Pipeline Mapping

| AI Feature | Trigger | Grounding Source | Output |
|---|---|---|---|
| Tender Summarization | On tender publish (admin) | Raw tender text | `tender.summary` |
| Metadata Extraction | On tender publish | Raw tender text | Structured metadata row |
| Eligibility Extraction | On tender publish | Raw tender text | `tender_eligibility` rows |
| Required Document Extraction | On tender publish | Raw tender text | `tender_required_documents` rows |
| Technical Requirement Extraction | On tender publish | Raw tender text | `tender_technical_requirements` rows |
| Clause Explanation | On-demand (user clicks a clause) | That clause's chunk only | Plain-language explanation |
| AI Chat | On-demand | Tender chunks + company chunks (RAG) | Conversational answer |
| Proposal Drafting | User requests draft for a section | Tender requirement + company knowledge chunks | Draft paragraph(s) |
| Proposal Review | User requests review | Full proposal draft + tender requirements | Gap/risk list |
| Company Requirement Matching | On tender open (auto) | Company profile chunks + tender eligibility | Match score + gap list |
| Compliance Review | On-demand / on tender open | Company documents (expiry dates, certs) + tender required docs | Compliance checklist w/ status |
| Similar Tender Search | On tender open | Tender embedding vs. historical tender embeddings | Ranked list |
| Semantic Search | User search query | Query embedding vs. tender embeddings | Ranked tender list |

### 4.4 Embedding & Retrieval Design

- **Chunking strategy:** Documents are split by semantic section (headings) first, falling back to ~500-token sliding windows with ~50-token overlap when no heading structure exists.
- **Vector store:** `pgvector` `HNSW` index on the `embeddings.vector` column (cosine distance), partitioned logically by `(owner_type, owner_id)` where `owner_type` is `tender` or `company`.
- **Isolation guarantee:** Every retrieval query includes a mandatory `WHERE company_id = :company_id` (for company-owned chunks) at the SQL level — this is not optional application logic, it is enforced by a repository method that requires a `company_id` argument to compile.

### 4.5 Company Requirement Matching Score (Design)

A deterministic scoring function combines:
- Eligibility clause satisfaction (binary/partial per clause) — weight 50%
- Required document availability in Vault (binary per document) — weight 30%
- Technical requirement keyword/semantic overlap with company's past projects/products — weight 20%

The AI produces the per-clause judgment (satisfied / partial / not satisfied / information not found), and deterministic code aggregates the score — keeping the arithmetic outside the model's hands for auditability.

---

## 5. Database Architecture

### 5.1 Design Notes

- PostgreSQL 16 with `pgvector` and `pg_trgm` (for fuzzy keyword search) extensions.
- Every tenant-owned table carries `company_id UUID NOT NULL REFERENCES companies(id)` with a composite index `(company_id, id)`, and Row-Level Security (RLS) policies as a second line of defense beyond application-level scoping.
- `tenders` and their derived tables (`tender_metadata`, `tender_chunks`, etc.) are **platform-owned**, not tenant-owned — they are visible to all tenants (read-only) once published.
- Soft-delete via `deleted_at` on all tenant-owned tables; hard-delete only via scheduled retention jobs.

### 5.2 Core Tables

**Identity & Tenancy**
```
companies (id, name, trade_license_no, bin, vat_no, tin, industry, plan_id, status, created_at)
users (id, email, password_hash, full_name, mfa_enabled, status, created_at)
company_users (id, company_id, user_id, role_id, invited_by, status, joined_at)
roles (id, name, is_system_role)              -- Super Admin, Company Admin, Tender Manager, Proposal Writer, Viewer
permissions (id, code, description)
role_permissions (role_id, permission_id)
```

**Company Knowledge Vault**
```
company_documents (id, company_id, type, title, file_url, uploaded_by, expiry_date, status, created_at)
   -- type ENUM: trade_license, bin, vat, tin, certificate, cv, financial_statement,
   --            similar_project, product, service, past_proposal
company_document_chunks (id, company_document_id, company_id, chunk_text, chunk_index, created_at)
```

**Tenders (platform-owned)**
```
tenders (id, title, reference_no, publishing_entity, category, status, source_type,
         submission_deadline, clarification_deadline, site_visit_date, raw_text,
         created_by_admin, published_at, created_at)
tender_metadata (tender_id PK/FK, procuring_entity, tender_value_estimate, procurement_method,
                  location, sector, currency)
tender_summaries (tender_id PK/FK, summary_text, generated_at, model_version)
tender_eligibility (id, tender_id, clause_text, category, is_mandatory)
tender_required_documents (id, tender_id, document_name, description, is_mandatory)
tender_technical_requirements (id, tender_id, requirement_text, category, boq_item_ref)
tender_boq_items (id, tender_id, item_no, description, unit, quantity, spec_notes)
tender_chunks (id, tender_id, chunk_text, chunk_index, section_label, created_at)
```

**Embeddings (shared vector store)**
```
embeddings (id, owner_type ENUM('tender_chunk','company_chunk'), owner_id UUID,
            company_id UUID NULL,   -- NULL for tender-owned, set for company-owned
            vector VECTOR(1536), model_version, created_at)
```

**Proposals**
```
proposal_drafts (id, company_id, tender_id, title, status, owner_user_id, created_at, updated_at)
proposal_sections (id, proposal_draft_id, section_type, title, content, order_index,
                    ai_generated, last_edited_by, updated_at)
proposal_comments (id, proposal_section_id, user_id, comment_text, resolved, created_at)
proposal_exports (id, proposal_draft_id, format, file_url, generated_at)
```

**AI & Chat**
```
ai_chats (id, company_id, tender_id, user_id, title, created_at)
ai_chat_messages (id, ai_chat_id, role ENUM('user','assistant'), content, created_at)
ai_generation_logs (id, company_id, tender_id, feature, prompt_version, input_tokens,
                     output_tokens, latency_ms, grounded BOOLEAN, created_at)
```

**Collaboration & Operations**
```
tasks (id, company_id, tender_id, assigned_to, title, status, due_date, created_by)
activities (id, company_id, tender_id, user_id, action, entity_type, entity_id, created_at)
notifications (id, user_id, company_id, type, payload_json, read_at, created_at)
```

**Billing**
```
plans (id, name, price_monthly, tender_analysis_limit, seat_limit, ai_credit_limit)
subscriptions (id, company_id, plan_id, status, current_period_end, provider_ref)
invoices (id, company_id, subscription_id, amount, status, issued_at, paid_at)
usage_ledger (id, company_id, metric, quantity, period_start, period_end)
```

**Audit**
```
audit_logs (id, company_id, actor_user_id, action, entity_type, entity_id, ip_address,
            metadata_json, created_at)
```

### 5.3 ER Diagram (textual)

```
companies 1───∞ company_users ∞───1 users
companies 1───∞ company_documents 1───∞ company_document_chunks 1───1 embeddings
companies 1───∞ proposal_drafts ∞───1 tenders
proposal_drafts 1───∞ proposal_sections 1───∞ proposal_comments
tenders 1───1 tender_metadata
tenders 1───1 tender_summaries
tenders 1───∞ tender_eligibility
tenders 1───∞ tender_required_documents
tenders 1───∞ tender_technical_requirements
tenders 1───∞ tender_boq_items
tenders 1───∞ tender_chunks 1───1 embeddings
companies 1───∞ ai_chats ∞───1 tenders
ai_chats 1───∞ ai_chat_messages
companies 1───∞ subscriptions ∞───1 plans
companies 1───∞ invoices
companies 1───∞ audit_logs
roles ∞───∞ permissions (via role_permissions)
company_users ∞───1 roles
```

### 5.4 Indexing Strategy

- `embeddings`: HNSW index on `vector`; btree on `(owner_type, company_id)` for scoped ANN pre-filtering.
- `tenders`: btree on `(status, submission_deadline)` for search/list views; GIN + `pg_trgm` on `title` for fuzzy search.
- All tenant tables: composite `(company_id, deleted_at)` partial index (`WHERE deleted_at IS NULL`).

---

## 6. API Architecture

### 6.1 Conventions

- REST over JSON, versioned at `/api/v1/`.
- Every tenant-scoped route requires a `company_id` derived from the authenticated session's active-company context — never accepted as a raw client-supplied trust boundary without cross-checking membership.
- Standard envelope: `{ "data": ..., "meta": ..., "error": null }`.
- Pagination: cursor-based (`?cursor=...&limit=...`) for tender search and activity feeds.
- Async operations return `202 Accepted` + `task_id`; poll `GET /api/v1/tasks/{task_id}`.

### 6.2 API Groups

**Authentication**
```
POST   /api/v1/auth/register
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh
POST   /api/v1/auth/logout
POST   /api/v1/auth/mfa/verify
POST   /api/v1/auth/password/reset-request
POST   /api/v1/auth/password/reset-confirm
```

**Company**
```
POST   /api/v1/companies
GET    /api/v1/companies/{id}
PATCH  /api/v1/companies/{id}
GET    /api/v1/companies/{id}/members
POST   /api/v1/companies/{id}/members/invite
PATCH  /api/v1/companies/{id}/members/{user_id}/role
DELETE /api/v1/companies/{id}/members/{user_id}
GET    /api/v1/companies/{id}/documents
POST   /api/v1/companies/{id}/documents
DELETE /api/v1/companies/{id}/documents/{doc_id}
```

**Tender**
```
GET    /api/v1/tenders                      -- search/list (query, filters, semantic=true)
GET    /api/v1/tenders/{id}
GET    /api/v1/tenders/{id}/eligibility
GET    /api/v1/tenders/{id}/required-documents
GET    /api/v1/tenders/{id}/technical-requirements
GET    /api/v1/tenders/{id}/boq
GET    /api/v1/tenders/{id}/similar
```

**AI**
```
POST   /api/v1/ai/tenders/{id}/analyze                 -- 202 + task_id
GET    /api/v1/ai/tenders/{id}/match-score?company_id=
POST   /api/v1/ai/tenders/{id}/compliance-check?company_id=
POST   /api/v1/ai/chats
POST   /api/v1/ai/chats/{chat_id}/messages
POST   /api/v1/ai/proposals/{section_id}/draft
POST   /api/v1/ai/proposals/{proposal_id}/review
```

**Proposal**
```
POST   /api/v1/proposals
GET    /api/v1/proposals/{id}
PATCH  /api/v1/proposals/{id}
POST   /api/v1/proposals/{id}/sections
PATCH  /api/v1/proposals/{id}/sections/{section_id}
POST   /api/v1/proposals/{id}/sections/{section_id}/comments
POST   /api/v1/proposals/{id}/export                    -- 202 + task_id
```

**Admin**
```
POST   /api/v1/admin/tenders                            -- paste raw text
POST   /api/v1/admin/tenders/{id}/parse                 -- 202 + task_id
GET    /api/v1/admin/tenders/{id}/review
POST   /api/v1/admin/tenders/{id}/approve
POST   /api/v1/admin/tenders/{id}/publish
GET    /api/v1/admin/companies
PATCH  /api/v1/admin/companies/{id}/status
```

**Analytics**
```
GET    /api/v1/analytics/companies/{id}/overview
GET    /api/v1/analytics/companies/{id}/win-rate
GET    /api/v1/analytics/companies/{id}/pipeline
```

**Billing**
```
GET    /api/v1/billing/plans
GET    /api/v1/companies/{id}/subscription
POST   /api/v1/companies/{id}/subscription/change
GET    /api/v1/companies/{id}/invoices
```

**Notifications**
```
GET    /api/v1/notifications
PATCH  /api/v1/notifications/{id}/read
GET    /api/v1/notifications/stream                     -- SSE
```

### 6.3 Rate Limiting Tiers (by plan)

| Plan | Requests/min | AI generations/day |
|---|---|---|
| Free/Trial | 60 | 10 |
| Standard | 300 | 100 |
| Enterprise | 1000+ | Custom / negotiated |

---

## 7. Frontend Architecture

### 7.1 Structure (Next.js App Router)

```
app/
  (auth)/login, register, forgot-password
  (app)/dashboard
  (app)/tenders/[id]
  (app)/proposals/[id]              -- Proposal Studio
  (app)/vault                        -- Knowledge Vault
  (app)/chat/[id]
  (app)/analytics
  (app)/settings/{team, billing, company}
  (admin)/admin/tenders
  (admin)/admin/companies
```

### 7.2 Layout System

- Persistent **Sidebar** (module navigation, company switcher at top) + **Topbar** (search, notifications, user menu).
- **Tender Detail** page uses a tabbed layout: Overview / Eligibility / Documents / Technical / BOQ / AI Chat.
- **Proposal Studio** uses a three-pane layout: section outline (left), rich-text editor (center), AI assistant + comments (right, collapsible).
- **Dark Mode** via CSS custom properties + `prefers-color-scheme`, toggle persisted per user.
- **Responsive**: sidebar collapses to a bottom nav / drawer under 768px; Proposal Studio right pane becomes a bottom sheet on mobile.

### 7.3 State/Data Layer

- Server Components for initial data fetch (tender detail, dashboard).
- React Query (client) for mutations, polling AI task status, and optimistic UI in Proposal Studio.
- WebSocket/SSE channel per company for real-time notifications and AI-task-completion events.

---

## 8. AI Prompt Architecture

### 8.1 Prompt Registry Design

Each AI feature has a **named, versioned prompt template** stored in a `prompt_templates` table (or config-as-code files under version control), never inline strings in application code:

```
prompt_templates (id, feature_key, version, system_prompt, user_prompt_template,
                   output_schema_json, is_active, created_at)
```

- `feature_key` examples: `tender.metadata_extraction`, `tender.eligibility_extraction`, `tender.summarization`, `proposal.section_draft`, `proposal.review`, `compliance.check`, `company.matching`.
- Exactly one `is_active = true` row per `feature_key` at a time; new versions are created, tested against a golden test set, then flipped active — old versions retained for rollback and for audit-log replay.
- Every `ai_generation_logs` row stores the `prompt_version` used, so any historical output is traceable to the exact prompt that produced it.

### 8.2 Prompt Families

| Family | Behavior contract |
|---|---|
| **Tender Analysis** | Input: raw tender text only. Output: strict JSON matching a schema (metadata fields, eligibility array, required-docs array). No company data in context. |
| **Eligibility** | Input: one eligibility clause + relevant company chunks. Output: `{status: satisfied\|partial\|not_satisfied\|information_not_found, reasoning}`. |
| **Compliance** | Input: tender required-document list + company document metadata (names + expiry dates only, not full file content). Output: per-document status + expiry warnings. |
| **Metadata Extraction** | Input: raw tender text. Output: strict JSON, no free text outside schema. |
| **Company Matching** | Input: tender eligibility + technical requirements + company profile chunks. Output: match score components (see 4.5) + evidence citations (which chunk supported which judgment). |
| **Proposal Drafting** | Input: target section type + tender requirement text + company knowledge chunks. Output: drafted prose, each factual claim traceable to a chunk id in a hidden metadata field used by the Output Validator. |

### 8.3 Versioning Workflow

1. Draft new prompt version in a sandbox (not `is_active`).
2. Run against a fixed regression set of ~30–50 real (anonymized) tenders with known-good expected outputs.
3. Compare grounding-failure rate, schema-validity rate, and human-reviewed quality score against the current active version.
4. Promote only if it does not regress grounding-failure rate — this metric is prioritized above fluency, given the "never invent" constraint.
5. Roll out behind a feature flag to a subset of companies before full activation.

---

## 9. Security Architecture

### 9.1 Authentication & Authorization

- Password auth (Argon2id hashing) + optional TOTP MFA at MVP; SSO (SAML/OIDC) reserved for Enterprise tier in roadmap.
- JWT access tokens (short-lived, ~15 min) + refresh tokens (rotating, stored hashed, revocable).
- Every API request resolves `(user_id, company_id, role)` from the token + active-company session; `company_id` is **never** trusted from client-supplied request bodies for authorization decisions — it is always re-derived from the verified membership row.

### 9.2 Role-Based Access Control

| Role | Scope |
|---|---|
| Super Admin | Platform-wide; tender ingestion/publishing; cross-tenant support access (logged) |
| Company Admin | Full control within their company: billing, members, vault, all tenders |
| Tender Manager | Create/manage proposal workspaces, assign tasks, run AI analysis |
| Proposal Writer | Edit assigned proposal sections, use AI drafting, comment |
| Viewer | Read-only access to tenders and proposals within their company |

### 9.3 Tenant Isolation

- Application-layer: every repository method for tenant-owned tables requires a `company_id` parameter (enforced by type signature / lint rule — a query without it fails code review checks and a runtime guard).
- Database-layer: PostgreSQL Row-Level Security policies on all tenant-owned tables as defense-in-depth, keyed to a session variable set per request (`SET LOCAL app.current_company_id`).
- Object storage: per-company key prefixes (`s3://tenderos-docs/{company_id}/...`) with signed URLs, never public buckets.

### 9.4 Encryption

- TLS 1.2+ in transit everywhere (Nginx terminates, internal traffic within VPC).
- At rest: database volume encryption; object storage server-side encryption (SSE-S3/KMS); sensitive fields (BIN/TIN/VAT numbers) additionally encrypted at the application layer with envelope encryption, decrypted only for authorized display.

### 9.5 Audit Logging

- `audit_logs` captures: authentication events, role changes, document access/downloads, AI generation events, exports, and admin cross-tenant access.
- Immutable (append-only, no update/delete grants for the application role) — supports procurement-dispute evidentiary needs.

### 9.6 Rate Limiting & Abuse Prevention

- Redis-backed sliding-window rate limiting per user and per company, tiered by subscription plan (Section 6.3).
- AI endpoints additionally metered against a per-company daily AI-credit budget to control LLM cost exposure.

### 9.7 Backup & Recovery

- Automated daily PostgreSQL snapshots + point-in-time-recovery WAL archiving (retain 30 days minimum).
- Object storage versioning enabled; deleted-document soft-delete with 30-day grace period before hard purge.
- Documented RPO ≤ 24h, RTO ≤ 4h at MVP; tightened as Enterprise SLAs are sold.

### 9.8 Monitoring

- Sentry for exception tracking (frontend + backend).
- Prometheus metrics: request latency/error rate per route, Celery queue depth, AI Gateway latency/error/token-usage.
- Alerting on: elevated 5xx rate, queue backlog growth, AI grounding-failure rate spike, failed-login burst (brute force signal).

---

## 10. DevOps Architecture

### 10.1 Deployment Topology (MVP)

```
docker-compose services:
  nginx     -- reverse proxy, TLS termination, static asset serving
  web       -- Next.js (Node runtime)
  api       -- FastAPI (Uvicorn/Gunicorn workers)
  worker    -- Celery worker (parsing, embeddings, AI tasks queue)
  beat      -- Celery beat (scheduled: deadline reminders, renewal checks)
  db        -- PostgreSQL 16 + pgvector
  redis     -- cache + broker + result backend
  minio     -- object storage (or swap for managed S3 in production)
```

### 10.2 Environment Strategy

| Environment | Purpose |
|---|---|
| `dev` | Local docker-compose, seeded fixture data |
| `staging` | Mirrors production topology, used for prompt-version regression testing and QA |
| `production` | Managed infra (e.g., ECS/Kubernetes on AWS, or a Bangladesh/region-appropriate cloud for data residency) |

### 10.3 CI/CD Pipeline

```
On PR:
  lint → type-check → unit tests → build docker images (cache layers)
On merge to main:
  build → push images to registry → run migration dry-run against staging
  → deploy to staging → run smoke tests + AI regression suite
On tag/release:
  promote staging images to production → run DB migrations (backward-compatible only)
  → rolling deploy `api`/`worker` → health-check gate → deploy `web`
```

### 10.4 Background Worker Queues

| Queue | Tasks | Priority |
|---|---|---|
| `parsing` | Tender text parsing pipeline stages | High |
| `embeddings` | Chunk embedding generation (tender + company docs) | Medium |
| `ai_generation` | Draft, review, chat, compliance/eligibility AI calls | Medium |
| `notifications` | Email/push dispatch | Low |
| `exports` | Proposal PDF/DOCX export rendering | Medium |
| `scheduled` (beat) | Deadline reminders, subscription renewal checks, expiry-warning scans | Low |

### 10.5 Scaling Levers

- `api`: horizontal scale behind Nginx/load balancer, stateless (session in JWT + Redis).
- `worker`: scale `ai_generation` and `parsing` queues independently by splitting into separate Celery worker pools with distinct concurrency settings, since AI calls are I/O-bound (waiting on LLM API) while parsing/embedding is more CPU-bound.
- `db`: read replicas for analytics/reporting queries once tender-search volume grows; pgvector index tuning (HNSW `ef_search`) as embedding count grows.

---

## 11. Folder Structure

```
tenderos/
├── apps/
│   ├── web/                          # Next.js frontend
│   │   ├── app/
│   │   ├── components/
│   │   ├── lib/
│   │   └── styles/
│   └── api/                          # FastAPI backend
│       ├── main.py
│       ├── core/                     # config, security, dependencies
│       ├── modules/
│       │   ├── auth/
│       │   ├── companies/
│       │   ├── vault/
│       │   ├── tenders/
│       │   ├── ai/
│       │   │   ├── gateway.py
│       │   │   ├── retrieval.py
│       │   │   ├── context_builder.py
│       │   │   ├── prompt_registry.py
│       │   │   └── output_validator.py
│       │   ├── proposals/
│       │   ├── collaboration/
│       │   ├── notifications/
│       │   ├── analytics/
│       │   ├── billing/
│       │   └── admin/
│       │       └── ingestion/
│       │           └── parser_pipeline/
│       │               ├── metadata_stage.py
│       │               ├── summary_stage.py
│       │               ├── eligibility_stage.py
│       │               ├── documents_stage.py
│       │               ├── technical_stage.py
│       │               ├── chunking_stage.py
│       │               └── embedding_stage.py
│       ├── repositories/             # DB access, company_id-scoped
│       ├── schemas/                  # Pydantic models
│       ├── workers/                  # Celery tasks
│       └── tests/
├── infra/
│   ├── docker/
│   ├── nginx/
│   ├── migrations/                   # Alembic
│   └── k8s/                          # future
├── docs/
│   └── architecture/                 # this document + ADRs
└── .github/workflows/
```

---

## 12. Module Hierarchy

```
Platform
├── Tenant Layer
│   ├── Authentication
│   └── Company Workspace
│       ├── Knowledge Vault
│       ├── Team & Roles
│       └── Billing & Subscription
├── Discovery Layer
│   ├── Tender Search
│   └── Tender Intelligence
├── Intelligence Layer  (AI-heavy)
│   ├── AI Tender Analysis
│   │   ├── Eligibility Checker
│   │   ├── Compliance Checker
│   │   ├── Required Document Extractor
│   │   ├── BOQ Analyzer
│   │   └── Technical Requirement Analyzer
│   └── Company Requirement Matching
├── Production Layer
│   ├── Proposal Studio
│   │   └── Proposal Draft Assistant
│   └── Team Collaboration
├── Operations Layer
│   ├── Calendar & Deadline Manager
│   ├── Notifications
│   └── Analytics
└── Platform Admin Layer
    ├── Admin Dashboard
    └── Data Ingestion / Parser Pipeline
```

---

## 13. System Diagrams

### 13.1 Deployment View

```
Internet
   │
   ▼
[ Nginx / TLS ]
   │
   ├──▶ [ Next.js web (N instances) ]
   │
   └──▶ [ FastAPI api (N instances) ] ──▶ [ PostgreSQL primary + replica ]
              │                        └─▶ [ Redis ]
              │                        └─▶ [ Object Storage ]
              │
              └──▶ enqueue ──▶ [ Celery workers (parsing / embeddings / ai_generation / notifications / exports) ]
                                       │
                                       └──▶ [ AI Gateway ] ──▶ [ External LLM API ]
```

### 13.2 AI Grounding Flow

```
User Question (company_id, tender_id, query)
        │
        ▼
Retrieval Service ──▶ pgvector ANN search (scoped: company_id AND/OR tender_id)
        │
        ▼
   top-k chunks found?
   ├── NO  ──▶ mark field/answer as "information_not_found"
   └── YES ──▶ Context Builder assembles minimal prompt context
                     │
                     ▼
              Prompt Registry (active version for feature_key)
                     │
                     ▼
              AI Gateway → LLM API
                     │
                     ▼
              Output Validator (checks claims against retrieved chunks)
                     │
                     ▼
              Response to user + ai_generation_logs entry
```

---

## 14. Data Flow Diagrams

### 14.1 Tender Ingestion (Admin Paste → Publish)

```
Admin pastes raw text
        │
        ▼
[tenders] row created (status=draft)
        │
        ▼
Parser Pipeline (Celery, sequential stages, each idempotent + resumable):
   1. Metadata Extraction   → tender_metadata
   2. Summary               → tender_summaries
   3. Eligibility            → tender_eligibility
   4. Required Documents     → tender_required_documents
   5. Technical Requirements → tender_technical_requirements
   6. BOQ parsing (if table present) → tender_boq_items
   7. Chunking               → tender_chunks
   8. Embedding               → embeddings (owner_type=tender_chunk)
        │
        ▼
Admin Review screen (diff of extracted vs. raw, editable)
        │
        ▼
Approve → status=approved
        │
        ▼
Publish → status=published, visible in Tender Search for all tenants
```

### 14.2 Company Document Ingestion (Knowledge Vault)

```
User uploads document (or pastes text) into Vault
        │
        ▼
[company_documents] row created
        │
        ▼
Chunking → company_document_chunks
        │
        ▼
Embedding → embeddings (owner_type=company_chunk, company_id=X)
        │
        ▼
Available for retrieval in AI grounding for that company only
```

### 14.3 Proposal Drafting Flow

```
User opens Proposal Studio → selects section → "Draft with AI"
        │
        ▼
Request: {tender_id, company_id, section_type}
        │
        ▼
Retrieval Service: fetch tender requirement chunks (this section's scope)
                    + fetch company knowledge chunks (relevant to section_type)
        │
        ▼
Context Builder → Prompt Registry (proposal.section_draft, active version)
        │
        ▼
AI Gateway → LLM → draft text + chunk-citation metadata
        │
        ▼
Output Validator checks each factual claim against citations
        │
        ▼
Draft inserted into proposal_sections (ai_generated=true), shown to user for edit
```

---

## 15. User Journey

```
1. Login
2. Select Company (or land directly if single-company user)
3. Dashboard
   → sees: upcoming deadlines, newly matched tenders, drafts in progress
4. Search Tender
   → keyword / semantic / filter (category, deadline window, location, value range)
5. Open Tender → Tender Intelligence view
   → Overview / Eligibility / Required Documents / Technical / BOQ tabs
6. Run AI Analysis (if not already available)
   → Eligibility Checker result against company profile
   → Compliance Checker result (missing/expired docs flagged)
7. Decide to bid → Create Proposal Workspace
8. Proposal Studio
   → outline sections → invite team members → assign sections
   → use Proposal Draft Assistant per section (AI-grounded draft)
   → team comments/edits → mark sections complete
9. Review (AI Proposal Review pass surfaces gaps vs. requirements)
10. Export Proposal (PDF/DOCX)
11. (Outside platform) Submit via e-GP or manual channel
12. Mark tender outcome (won/lost) → feeds Analytics
```

---

## 16. Admin Journey

```
1. Admin logs into Admin Dashboard
2. Paste Tender Text (from source document/notice)
3. Trigger AI Parser (async; progress shown per pipeline stage)
4. Review Extracted Metadata
   → side-by-side raw text vs. structured fields, inline edit/correct
   → review eligibility clauses, required docs, technical requirements, BOQ
5. Approve
   → locks the reviewed structured data as source of truth
6. Publish
   → tender becomes visible/searchable to all tenant companies
7. (Ongoing) Monitor companies: status, plan, usage
8. (Ongoing) Platform analytics: tender volume ingested, AI cost/usage, active tenants
9. (Support, logged) Cross-tenant read access for support tickets, fully audit-logged
```

---

## 17. Future Roadmap

| Phase | Additions |
|---|---|
| **Phase 2 — Ingestion Expansion** | PDF upload ingestion (OCR for scanned notices), crawler for public e-GP/tender-notice sources, third-party ingestion API — all plugging into the same Parser Pipeline interface defined in Phase 1, no schema change required. |
| **Phase 3 — Collaboration Depth** | Real-time co-editing in Proposal Studio (CRDT-based), @mentions, section-level approval workflows, e-signature integration for internal sign-off. |
| **Phase 4 — Intelligence Depth** | Cross-tender historical analytics (win-rate by category/value/procuring-entity), competitor-pattern insights (anonymized/aggregated), predictive win-probability scoring. |
| **Phase 5 — Enterprise Readiness** | SSO (SAML/OIDC), custom RBAC roles, dedicated tenant infrastructure option, on-premise/regional data residency deployment for government-adjacent clients. |
| **Phase 6 — Service Extraction** | Extract AI Layer and Parser Pipeline into independently deployed/scaled services (already boundary-clean per Section 3.3), introduce an internal message bus (e.g., NATS/Kafka) in place of direct Celery coupling if cross-service event needs grow beyond queue semantics. |
| **Phase 7 — Ecosystem** | Public API for partners (e.g., accounting/ERP integrations for financial-statement sync into the Vault), marketplace for proposal template libraries. |

---

*End of document.*
