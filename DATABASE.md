# Database

Primary datastore: PostgreSQL. The complete enterprise database blueprint is defined in `DATABASE_ARCHITECTURE.md`, with the Prisma schema in `prisma/schema.prisma`.

## Standards

- Use UUID or ULID primary identifiers for distributed safety.
- Include tenant scope, created_at, updated_at, deleted_at, created_by, and updated_by where applicable.
- Apply constraints for financial and workflow invariants.
- Prefer migrations for all schema changes.
- Use Row-Level Security as a defense-in-depth layer for tenant-owned data.
- Use append-only audit streams, transactional outbox, idempotent inbox, and projections for event-driven consistency.
- Use partitioning for high-volume audit, event, notification, AI invocation, trace, and log tables.
