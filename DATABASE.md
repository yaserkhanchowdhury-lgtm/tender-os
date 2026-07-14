# Database

Primary datastore: PostgreSQL.

## Standards
- Use UUID or ULID primary identifiers for distributed safety.
- Include tenant scope, created_at, updated_at, deleted_at, created_by, and updated_by where applicable.
- Apply constraints for financial and workflow invariants.
- Prefer migrations for all schema changes.
- Use Row-Level Security as a defense-in-depth layer for tenant-owned data.
