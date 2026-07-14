# ERD

The complete database ERD strategy is in `DATABASE_ARCHITECTURE.md`. Core procurement relationships are shown below.

```mermaid
erDiagram
  organizations ||--o{ workspaces : owns
  organizations ||--o{ departments : contains
  organizations ||--o{ employees : employs
  workspaces ||--o{ procurement_projects : contains
  procurement_projects ||--o{ budget_requests : requests
  procurement_projects ||--o{ boqs : defines
  boqs ||--o{ boq_line_items : contains
  procurement_projects ||--o{ tenders : creates
  tenders ||--o{ tender_documents : includes
  tenders ||--o{ tender_lots : splits
  vendors ||--o{ bids : submits
  tenders ||--o{ bids : receives
  bids ||--o{ bid_attachments : includes
  tenders ||--o{ committees : evaluated_by
  committees ||--o{ committee_members : has
  tenders ||--o{ evaluations : evaluated_by
  evaluations ||--o{ technical_scores : records
  evaluations ||--o{ financial_scores : records
  evaluations ||--o{ comparative_statements : produces
  evaluations ||--o{ awards : recommends
  awards ||--o{ contracts : creates
  contracts ||--o{ work_orders : issues
  contracts ||--o{ purchase_orders : authorizes
  purchase_orders ||--o{ purchase_order_lines : contains
  purchase_orders ||--o{ invoices : billed_by
  invoices ||--o{ payments : paid_by
  workflow_definitions ||--o{ workflow_versions : versions
  workflow_versions ||--o{ workflow_nodes : contains
  workflow_versions ||--o{ workflow_edges : connects
  workflow_instances ||--o{ workflow_tasks : assigns
  form_definitions ||--o{ form_versions : versions
  form_versions ||--o{ form_fields : contains
  rule_sets ||--o{ rule_set_versions : versions
  templates ||--o{ template_versions : versions
  documents ||--o{ document_versions : versions
  ai_tasks ||--o{ ai_model_invocations : invokes
  audit_streams ||--o{ audit_events : records
```
