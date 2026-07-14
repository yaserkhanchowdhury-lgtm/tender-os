# Business Rules

- Every tenant-owned entity must be scoped by organization/workspace identifiers.
- Authorization checks must combine RBAC permissions and ABAC policies where context matters.
- Procurement actions that affect awards, budgets, payments, evaluations, or contracts must be auditable.
- AI output must be traceable to source documents or explicit user-provided context.
- Published workflow definitions are immutable; changes create a new version.
- Soft-deleted records remain excluded from normal queries but available to authorized audit processes.
