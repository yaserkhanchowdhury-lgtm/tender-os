# Enterprise Business Rule Engine

TenderOS includes a configurable business rule engine similar to Drools and Camunda DMN. It powers procurement decisions, workflow routing, approval requirements, compliance checks, vendor eligibility, and budget controls.

## Builder Features

- No-code rule builder.
- Rule groups and priority.
- Condition builder and expression builder.
- Decision tables.
- If/else and switch logic.
- Mathematical, date, string, and regex expressions.
- Role-based, department, tender value, budget, vendor, and committee rules.

## Example Rules

- If tender value is greater than 10,000,000, require CEO approval.
- If vendor rating is below 70, reject or require additional review.
- If department equals ICT, assign ICT committee.
- If budget exceeds limit, notify finance and block publication until approved.

## Governance Features

- Rule versions, testing, simulation, analytics, history, rollback, import, export, REST API, and event-driven evaluation.
- Published rule versions are immutable.
- Rule simulations must never mutate production data.
- Rule evaluation results must include matched rules, skipped rules, input facts, output decisions, and trace identifiers.

## Production Requirements

- Rules must be configurable per tenant and workspace.
- Rule execution must be deterministic and side-effect free unless explicitly invoking an approved action node.
- Expression execution must be sandboxed and resource-limited.
- Rules must integrate with audit, workflow, reporting, and observability.
