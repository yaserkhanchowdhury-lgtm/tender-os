# TenderOS Bangladesh — Phase 1 Starter

This is the first buildable slice of the architecture in
`docs/architecture/TenderOS_Bangladesh_Architecture.md`: project scaffolding,
Auth, Companies (multi-tenant membership), Tenders (read + admin ingestion
stub), and the Celery worker skeleton with the parser-pipeline task shape.

Not yet implemented (stubs/TODOs left in place, matching the module
hierarchy in the architecture doc): Knowledge Vault, AI Gateway/Retrieval/
Prompt Registry, Proposal Studio, Collaboration, Notifications, Analytics,
Billing, and the Next.js frontend.

## Run locally

```bash
cp .env.example .env
# edit .env — at minimum set APP_SECRET_KEY and ANTHROPIC_API_KEY

docker compose up -d db redis minio
docker compose run --rm api alembic -c infra/migrations/alembic.ini upgrade head

docker compose up -d
```

API will be live at `http://localhost:8000` (docs at `/docs` in dev),
proxied through Nginx at `http://localhost`.

## First requests

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@acme.bd","password":"changeme123","full_name":"Admin User"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@acme.bd","password":"changeme123"}'
# -> copy access_token

# Create a company (caller becomes company_admin)
curl -X POST http://localhost:8000/api/v1/companies \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Acme Bangladesh Ltd"}'

# List tenders (requires X-Company-Id once any tenant-scoped route is called)
curl http://localhost:8000/api/v1/tenders \
  -H "Authorization: Bearer <access_token>"
```

## Where to go next

1. Wire `modules/admin/ingestion/parser_pipeline/*_stage.py` — each stage
   is currently a logged no-op in `workers/tasks.py`.
2. Implement `modules/ai/` (gateway, retrieval, context_builder,
   prompt_registry, output_validator) per architecture doc Section 4.
3. Add `modules/vault/` (company document upload → chunk → embed).
4. Add Row-Level Security policies (architecture doc 9.3) as a second
   isolation layer once the tenant-scoped tables beyond `company_users`
   exist (documents, proposals, etc.).
5. Scaffold `apps/web` (Next.js) against these endpoints.

## Enterprise documentation map

This repository now includes a root-level enterprise documentation set that captures the long-term TenderOS product, architecture, AI, workflow, security, operations, and engineering direction. Start with `PROJECT.md`, `ARCHITECTURE.md`, `DDD_ARCHITECTURE.md`, `DOMAIN_MODEL.md`, `DATABASE_ARCHITECTURE.md`, `DATABASE.md`, `ERD.md`, `prisma/schema.prisma`, `REQUIREMENTS.md`, `API.md`, `REST_API_SPECIFICATION.md`, `OPENAPI.md`, `openapi/tenderos.v1.json`, `WORKFLOW.md`, `FORM_BUILDER.md`, `TEMPLATE_ENGINE.md`, `RULE_ENGINE.md`, `PLUGIN_SDK.md`, `ENTERPRISE_ENGINES.md`, and `AI.md` when planning new production modules.

The `.codex/` directory mirrors the same direction as lightweight agent guidance for coding, architecture, database, security, API, UI, testing, AI, prompting, and review work.
