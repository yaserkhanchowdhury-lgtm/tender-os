# Audit

Audit events are mandatory for authentication, authorization changes, role changes, workflow transitions, approvals, tender publication, evaluations, awards, contracts, purchase orders, invoices, payments, document access, AI generation, and administrative actions.

Audit records must be append-only and include actor, tenant, target, action, timestamp, request id, IP/user agent when available, and before/after metadata where safe.
