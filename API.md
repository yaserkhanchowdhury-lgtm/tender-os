# API

TenderOS REST APIs are specified in `REST_API_SPECIFICATION.md` and the machine-readable OpenAPI/Swagger contract is stored in `openapi/tenderos.v1.json`.

## Standards

- REST APIs use resource-oriented URLs and JSON payloads.
- Internal and public APIs must be versioned under `/api/v1`.
- Public APIs require authentication, authorization, request validation, rate limiting, audit logging, and idempotency where applicable.
- Workflow, document, payment, evaluation, award, webhook, AI generation, and security APIs require strong audit metadata.
- Tenant-scoped APIs must enforce `X-Organization-Id`, optional `X-Workspace-Id`, RBAC, ABAC, and trusted server-side tenant context.
- Collection APIs must support pagination, filtering, sorting, and stable response envelopes.
- Mutating APIs must support idempotency keys and optimistic concurrency where aggregate versioning applies.
