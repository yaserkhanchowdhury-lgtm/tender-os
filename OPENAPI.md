# OpenAPI

All HTTP APIs must publish OpenAPI definitions generated from source code or maintained as contract-first specifications. The OpenAPI contract is the source for Swagger UI, SDK generation, API documentation, integration tests, contract tests, and backward compatibility checks.

## TenderOS v1 Contract

- Human-readable REST API specification: `REST_API_SPECIFICATION.md`.
- Machine-readable OpenAPI 3.1 contract: `openapi/tenderos.v1.json`.
- Public base path: `/api/v1`.
- Authentication: JWT bearer tokens for protected APIs.
- Tenant context: `X-Organization-Id` and optional `X-Workspace-Id` headers.
