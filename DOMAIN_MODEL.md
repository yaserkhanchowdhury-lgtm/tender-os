# Domain Model

TenderOS follows Domain-Driven Design, SOLID, CQRS, and Event-Driven Architecture. The complete production DDD architecture is defined in `DDD_ARCHITECTURE.md`.

## Core Aggregates

- Identity: user, session, credential, MFA factor, passkey, API key.
- Organization: tenant, workspace, department, branch, employee, role, permission, policy.
- Procurement: project, budget, BOQ, tender, vendor, supplier, bid, committee, evaluation, award, contract, purchase order, invoice, payment.
- Workflow: workflow definition, workflow version, workflow instance, node, transition, task, approval, escalation, execution log.
- Forms and Rules: form definition, form version, submission, rule set, decision table, rule evaluation trace.
- Templates and Documents: template, template version, file, storage object, document version, signature, OCR output, rendered document.
- AI: AI task, prompt version, model invocation, retrieved context, AI result, agent run.
- Governance: audit event, activity timeline, risk finding, compliance finding, report, dashboard, projection checkpoint.

## Bounded Context Summary

Identity & Access, Organization & Tenancy, Procurement Planning, BOQ & Specification, Tender Management, Vendor & Supplier, Bid Submission, Committee & Evaluation, Award & Contract, Finance & Inventory, Workflow & Approval, Dynamic Form Builder, Business Rule Engine, Template Engine, Document Intelligence, AI Platform, Notification, Search & Reporting, Audit & Compliance, Integration Hub, and Plugin SDK & Marketplace.
