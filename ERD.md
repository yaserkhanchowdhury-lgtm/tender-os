# ERD

```mermaid
erDiagram
  ORGANIZATION ||--o{ WORKSPACE : owns
  ORGANIZATION ||--o{ EMPLOYEE : employs
  WORKSPACE ||--o{ PROJECT : contains
  PROJECT ||--o{ BUDGET : budgets
  PROJECT ||--o{ BOQ : defines
  PROJECT ||--o{ TENDER : publishes
  TENDER ||--o{ BID : receives
  VENDOR ||--o{ BID : submits
  TENDER ||--o{ EVALUATION : evaluated_by
  EVALUATION ||--o{ CONTRACT : awards
  CONTRACT ||--o{ PURCHASE_ORDER : issues
  PURCHASE_ORDER ||--o{ INVOICE : invoices
  INVOICE ||--o{ PAYMENT : paid_by
```
