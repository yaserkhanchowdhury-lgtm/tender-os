# TenderOS REST API Specification

TenderOS exposes versioned REST APIs for an Enterprise AI Procurement Operating System. APIs are resource-oriented, tenant-isolated, permission-filtered, auditable, rate-limited, idempotency-aware, and compatible with generated OpenAPI/Swagger documentation.

## API Surface

| Module | Base Path | Primary Resources |
|---|---|---|
| Authentication | `/api/v1/auth` | registration, login, refresh, logout, MFA, passkeys, password reset, sessions |
| Organizations | `/api/v1/organizations` | organizations, workspaces, settings, domains, feature flags, quotas |
| Users | `/api/v1/users` | users, profiles, memberships, roles, permissions, API keys |
| Departments | `/api/v1/departments` | departments, hierarchy, employees, approval limits |
| Branches | `/api/v1/branches` | branches, addresses, contacts, operating metadata |
| Tender | `/api/v1/tenders` | tenders, versions, publication, amendments, clarifications, deadlines, documents |
| Vendor | `/api/v1/vendors` | vendors, onboarding, verification, documents, ratings, blacklist |
| Proposal | `/api/v1/proposals` | proposals, versions, sections, reviews, AI drafting, exports |
| BOQ | `/api/v1/boqs` | BOQs, sections, line items, revisions, imports, analysis |
| Workflow | `/api/v1/workflows` | definitions, versions, nodes, instances, tasks, approvals, escalations |
| Committee | `/api/v1/committees` | committees, members, meetings, attendance, conflict declarations |
| Evaluation | `/api/v1/evaluations` | evaluation stages, technical scores, financial scores, comparative statements, approval |
| Contract | `/api/v1/contracts` | awards, contracts, versions, signatures, work orders, milestones |
| Purchase Order | `/api/v1/purchase-orders` | POs, lines, versions, receipts, service acceptance |
| Invoice | `/api/v1/invoices` | invoices, lines, attachments, approvals, payments |
| Reports | `/api/v1/reports` | report definitions, runs, exports, schedules, dashboards |
| AI | `/api/v1/ai` | agents, prompts, tasks, generation, review, OCR, translation, summarization |
| Search | `/api/v1/search` | global search, module search, saved searches, facets |
| Notification | `/api/v1/notifications` | inbox, preferences, templates, delivery attempts |
| Webhook | `/api/v1/webhooks` | endpoints, deliveries, signatures, retries |
| Generate | `/api/v1/generate` | tender, proposal, contract, BOQ, report, email, minutes, specification generation |

## Authentication and Authorization

- Public endpoints are limited to registration, login, token refresh, password reset, public forms, and verified inbound webhooks.
- Protected endpoints require `Authorization: Bearer <access_token>`.
- Tenant-scoped endpoints require `X-Organization-Id` and, where applicable, `X-Workspace-Id`.
- Write endpoints enforce RBAC and ABAC using actor, tenant, resource, action, workflow state, procurement value, department, committee membership, and ownership.
- High-impact endpoints create audit records and may require workflow approval.

## Standard Headers

| Header | Required | Description |
|---|---:|---|
| `Authorization` | Protected APIs | Bearer access token. |
| `X-Organization-Id` | Tenant APIs | Organization/tenant context. |
| `X-Workspace-Id` | Workspace APIs | Workspace context. |
| `Idempotency-Key` | Mutations | Required for create/submit/approve/pay/generate/webhook retry operations. |
| `X-Correlation-Id` | Recommended | End-to-end request correlation. |
| `If-Match` | Versioned updates | Optimistic concurrency using aggregate version or ETag. |
| `Accept-Language` | Optional | Localization preference. |

## Response Format

All successful responses use a consistent envelope.

```json
{
  "success": true,
  "data": {},
  "meta": {
    "requestId": "req_01J...",
    "correlationId": "corr_01J...",
    "timestamp": "2026-07-14T00:00:00Z",
    "version": "v1"
  }
}
```

Collection responses include pagination metadata.

```json
{
  "success": true,
  "data": [],
  "pagination": {
    "page": 1,
    "pageSize": 25,
    "totalItems": 250,
    "totalPages": 10,
    "hasNextPage": true,
    "nextCursor": "eyJpZCI6..."
  },
  "meta": { "requestId": "req_01J..." }
}
```

## Error Format

All errors use a stable machine-readable envelope.

```json
{
  "success": false,
  "error": {
    "code": "TENDER_NOT_PUBLISHABLE",
    "message": "Tender cannot be published until required approvals are complete.",
    "details": {
      "missingApprovals": ["finance", "committee"]
    },
    "retryable": false,
    "documentationUrl": "https://docs.tenderos.local/errors/TENDER_NOT_PUBLISHABLE"
  },
  "meta": {
    "requestId": "req_01J...",
    "correlationId": "corr_01J...",
    "timestamp": "2026-07-14T00:00:00Z"
  }
}
```

## Error Codes

| HTTP | Code | Meaning |
|---:|---|---|
| 400 | `VALIDATION_ERROR` | Request body, query, or path parameters failed validation. |
| 400 | `INVALID_STATE_TRANSITION` | Resource cannot move to requested state. |
| 401 | `AUTHENTICATION_REQUIRED` | Missing or invalid token. |
| 401 | `TOKEN_EXPIRED` | Access token is expired. |
| 403 | `PERMISSION_DENIED` | Actor lacks RBAC/ABAC permission. |
| 403 | `TENANT_ACCESS_DENIED` | Actor cannot access requested tenant/workspace. |
| 404 | `RESOURCE_NOT_FOUND` | Resource not found or not visible to actor. |
| 409 | `CONFLICT` | Unique constraint, version conflict, or business conflict. |
| 409 | `IDEMPOTENCY_CONFLICT` | Idempotency key reused with a different payload. |
| 412 | `PRECONDITION_FAILED` | `If-Match` or expected version failed. |
| 422 | `BUSINESS_RULE_FAILED` | Domain rule prevented the operation. |
| 423 | `WORKFLOW_LOCKED` | Resource is locked by an active workflow step. |
| 429 | `RATE_LIMIT_EXCEEDED` | Rate limit exceeded. |
| 500 | `INTERNAL_ERROR` | Unexpected server error. |
| 502 | `UPSTREAM_UNAVAILABLE` | External dependency unavailable. |
| 503 | `SERVICE_UNAVAILABLE` | Service is temporarily unavailable. |

## Pagination

- Offset pagination: `page` and `pageSize` for admin tables and small lists.
- Cursor pagination: `cursor` and `limit` for high-volume event, audit, notification, search, and reporting endpoints.
- Default `pageSize` is 25; maximum is 100 unless an endpoint explicitly allows exports.

## Filtering

Filtering uses explicit query parameters for common fields and `filter[...]` for advanced filters.

```text
GET /api/v1/tenders?status=published&departmentId=...&filter[deadline][gte]=2026-08-01&filter[value][lte]=10000000
```

All filters are permission- and tenant-scoped. Unsupported filters return `VALIDATION_ERROR`.

## Sorting

Sorting uses `sort` with comma-separated fields. Prefix with `-` for descending order.

```text
GET /api/v1/tenders?sort=-publishedAt,deadlineAt,name
```

Unsupported sorts return `VALIDATION_ERROR`. Stable secondary ordering by `id` is always applied.

## Versioning

- Public API version appears in the URL: `/api/v1`.
- Backward-compatible fields can be added in the same version.
- Breaking changes require `/api/v2` or a new media type.
- Deprecated fields include sunset metadata in documentation and response headers.
- Event and webhook schemas are versioned independently from REST API versions.

## Rate Limiting

Rate limits apply per tenant, actor, token, IP, endpoint class, and subscription tier. Responses include:

```text
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 950
X-RateLimit-Reset: 1770000000
Retry-After: 60
```

AI generation, document OCR, exports, webhook retries, and public endpoints have stricter quotas.

## Idempotency

- Required for POST endpoints that create resources, submit approvals, publish tenders, submit bids, release payments, generate AI output, send notifications, and process webhooks.
- Idempotency keys are scoped by tenant, actor, method, route, and payload hash.
- Replayed requests return the original response when payloads match.
- Reuse with a different payload returns `IDEMPOTENCY_CONFLICT`.

## Endpoint Design by Module

Each module supports the standard CRUD pattern where appropriate:

```text
GET    /api/v1/{resource}
POST   /api/v1/{resource}
GET    /api/v1/{resource}/{id}
PATCH  /api/v1/{resource}/{id}
DELETE /api/v1/{resource}/{id}
```

Domain actions use sub-resources and verbs only when the operation is a workflow transition or command:

```text
POST /api/v1/tenders/{id}/submit-for-approval
POST /api/v1/tenders/{id}/publish
POST /api/v1/vendors/{id}/blacklist
POST /api/v1/workflows/{id}/publish
POST /api/v1/workflow-tasks/{id}/complete
POST /api/v1/invoices/{id}/approve
POST /api/v1/generate/tender
```

## OpenAPI and Swagger

The machine-readable OpenAPI 3.1 contract is stored in `openapi/tenderos.v1.json`. It is suitable for Swagger UI, SDK generation, contract tests, and API review.
