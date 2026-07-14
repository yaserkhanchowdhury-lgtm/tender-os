# TenderOS Domain-Driven Design Architecture

TenderOS is an Enterprise AI Procurement Operating System. The architecture must be modular, tenant-isolated, auditable, event-driven, and production-ready. This document defines the Domain-Driven Design model, bounded contexts, aggregates, entities, value objects, repositories, domain events, application services, domain services, factories, specifications, CQRS contracts, event sourcing strategy, eventual consistency model, and saga orchestration patterns.

## Architectural Principles

- Use Domain-Driven Design to isolate core procurement complexity into explicit bounded contexts.
- Use SOLID principles inside every module: small interfaces, explicit dependencies, dependency inversion, and behavior-rich domain objects.
- Use CQRS to separate write-side invariants from read-side projections, analytics, reports, dashboards, and search.
- Use Event-Driven Architecture for integration, auditability, workflow progression, notifications, AI enrichment, and reporting.
- Use Clean Architecture layers: domain, application, infrastructure, and interfaces.
- Enforce tenant isolation at application, domain, persistence, search, AI retrieval, event, and reporting boundaries.
- Treat auditability, security, observability, idempotency, and schema versioning as first-class production requirements.

## Target Folder Structure

```text
apps/
  api/
    src/
      main.ts
      modules/
        identity/
          domain/
            aggregates/
            entities/
            value-objects/
            events/
            services/
            factories/
            specifications/
            repositories/
          application/
            commands/
            queries/
            handlers/
            services/
            sagas/
            dto/
          infrastructure/
            persistence/
            event-store/
            messaging/
            read-models/
            integrations/
          interfaces/
            http/
            graphql/
            consumers/
        organization/
        procurement/
        tender/
        vendor/
        evaluation/
        contract/
        finance/
        workflow/
        form-builder/
        rule-engine/
        template-engine/
        document-intelligence/
        ai/
        notification/
        reporting/
        audit/
        integration-hub/
        plugin-sdk/
      shared/
        domain/
          value-objects/
          events/
          errors/
          specifications/
        application/
          cqrs/
          idempotency/
          outbox/
        infrastructure/
          database/
          messaging/
          observability/
          security/
        interfaces/
          filters/
          middleware/
  web/
    app/
    components/
    features/
    lib/
libs/
  contracts/
    openapi/
    events/
    schemas/
  testing/
  observability/
infra/
  migrations/
  kubernetes/
  terraform/
  docker/
docs/
  architecture/
```

## Bounded Context Map

| Bounded Context | Core Responsibility | Upstream/Downstream Relationships |
|---|---|---|
| Identity & Access | Authentication, sessions, credentials, MFA, passkeys, API keys, RBAC, ABAC, policy decisions | Upstream to all protected contexts |
| Organization & Tenancy | Organizations, workspaces, departments, branches, employees, memberships, tenant quotas | Upstream tenant context for every module |
| Procurement Planning | project idea, procurement plan, budget request, APP, procurement category, funding source | Downstream of organization; upstream to BOQ and tender |
| BOQ & Specification | BOQ, technical specs, estimation, line items, measurements, revisions | Upstream to tender and AI generation |
| Tender Management | tender drafting, publishing, amendments, deadlines, bid instructions, tender documents | Consumes planning, BOQ, workflow, template, document, AI |
| Vendor & Supplier | vendor profile, supplier onboarding, rating, blacklist, compliance documents | Upstream to bid, evaluation, contract, risk |
| Bid Submission | bid package, attachments, bid security, submission status, clarifications | Downstream of tender and vendor |
| Committee & Evaluation | committees, evaluators, technical evaluation, financial evaluation, comparative statements | Downstream of bid; upstream to award |
| Award & Contract | winner selection, award notice, contract, agreement, work order, performance security | Downstream of evaluation; upstream to PO/invoice/payment |
| Finance & Inventory | purchase order, invoice, payment, budget consumption, inventory, assets | Downstream of contract; upstream to reporting |
| Workflow & Approval | definitions, versions, instances, tasks, approvals, SLA, escalation, execution history | Cross-cutting orchestrator for procurement contexts |
| Dynamic Form Builder | schema-driven forms, validation, submissions, public/private forms | Cross-cutting UI/data capture engine |
| Business Rule Engine | rule definitions, decision tables, simulations, rule evaluations | Cross-cutting decision support and workflow routing |
| Template Engine | document templates, variables, rendering, multilingual outputs, signatures | Cross-cutting document generation |
| Document Intelligence | files, versions, OCR, extraction, classifications, evidence links | Cross-cutting document understanding |
| AI Platform | prompts, agents, model routing, RAG, output validation, AI tasks | Cross-cutting AI generation/analysis/review |
| Notification | in-app, email, SMS, WhatsApp, webhooks, escalation notices | Downstream event consumer |
| Search & Reporting | OpenSearch indexes, read models, reports, dashboard widgets, analytics | Downstream projection context |
| Audit & Compliance | audit logs, activity timelines, compliance findings, retention, exports | Downstream mandatory event consumer |
| Integration Hub | external connectors, credentials, mappings, retries, webhook delivery | Boundary to external systems |
| Plugin SDK & Marketplace | plugin manifests, permissions, lifecycle, extension points, marketplace review | Controlled extension boundary |

## Aggregates, Entities, and Value Objects

| Context | Aggregate Root | Key Entities | Key Value Objects |
|---|---|---|---|
| Identity & Access | User | Credential, Session, MFAFactor, Passkey, ApiKey | EmailAddress, PasswordHash, SessionId, PolicyDecision, PermissionCode |
| Organization & Tenancy | Organization | Workspace, Department, Branch, Employee, Membership, Role, PolicyBinding | OrganizationId, WorkspaceId, TenantScope, Locale, Timezone, CurrencyCode |
| Procurement Planning | ProcurementProject | ProcurementPlan, BudgetRequest, FundingSource, ProcurementMilestone | Money, FiscalYear, ProcurementMethod, ProcurementCategory, ApprovalStatus |
| BOQ & Specification | BOQ | BOQSection, BOQLineItem, TechnicalSpecification, Revision | Quantity, UnitOfMeasure, Money, SpecificationClause, RevisionNumber |
| Tender Management | Tender | TenderDocument, Amendment, Clarification, Deadline, TenderChecklist | TenderNumber, Deadline, PublicationStatus, TenderValue, DocumentRequirement |
| Vendor & Supplier | Vendor | VendorContact, VendorDocument, VendorRating, BlacklistRecord, ComplianceProfile | TaxIdentifier, VendorStatus, RatingScore, RiskScore, Address |
| Bid Submission | Bid | BidAttachment, BidSecurity, BidChecklistItem, ClarificationResponse | BidStatus, BidAmount, SecurityInstrument, SubmissionTimestamp |
| Committee & Evaluation | Evaluation | Committee, CommitteeMember, TechnicalScore, FinancialScore, EvaluationFinding | Score, Weight, EvaluationStage, Vote, ConflictOfInterestDeclaration |
| Award & Contract | Contract | AwardNotice, Agreement, WorkOrder, PerformanceSecurity, ContractMilestone | ContractNumber, ContractStatus, SignatureStatus, DeliveryTerm |
| Finance & Inventory | PurchaseOrder | POLine, Invoice, Payment, InventoryReceipt, Asset | InvoiceNumber, PaymentStatus, AssetTag, Money, TaxAmount |
| Workflow & Approval | WorkflowDefinition | WorkflowVersion, WorkflowNode, WorkflowEdge, WorkflowInstance, WorkflowTask | NodeType, Expression, SLA, WorkflowStatus, ApprovalDecision |
| Dynamic Form Builder | FormDefinition | FormVersion, FieldDefinition, FormSubmission, SubmissionAttachment | FieldType, ValidationRule, VisibilityRule, FormSchemaVersion |
| Business Rule Engine | RuleSet | RuleVersion, RuleGroup, Rule, DecisionTable, Simulation | RulePriority, RuleExpression, RuleOutcome, FactSet, TraceId |
| Template Engine | Template | TemplateVersion, TemplateBlock, TemplateVariable, RenderedDocument | TemplateCategory, Locale, RenderContextHash, OutputFormat |
| Document Intelligence | Document | DocumentVersion, OCRResult, ExtractionJob, EvidenceLink | StorageKey, FileHash, MimeType, PageRange, ConfidenceScore |
| AI Platform | AITask | PromptVersion, ModelInvocation, RetrievedContext, AIResult, AgentRun | ModelName, PromptHash, TokenUsage, Citation, ConfidenceScore |
| Notification | NotificationRequest | NotificationMessage, Recipient, DeliveryAttempt, Subscription | Channel, DeliveryStatus, NotificationPreference, WebhookSignature |
| Search & Reporting | ReportDefinition | ReportVersion, Dashboard, Widget, ProjectionCheckpoint | QueryFilter, ChartType, ExportFormat, ProjectionVersion |
| Audit & Compliance | AuditStream | AuditEvent, ComplianceFinding, RetentionPolicy, ExportJob | ActorRef, CorrelationId, AuditAction, RetentionPeriod |
| Integration Hub | Connector | Credential, Mapping, IntegrationJob, WebhookEndpoint | ConnectorType, SecretRef, RetryPolicy, ExternalReference |
| Plugin SDK & Marketplace | Plugin | PluginManifest, PluginInstallation, PluginPermissionGrant, MarketplaceReview | PluginVersion, PermissionScope, HookName, CompatibilityRange |

## Repository Design

Repositories expose aggregate persistence only. They never return partially mutable child entities directly and never bypass tenant scope.

| Repository | Required Methods |
|---|---|
| UserRepository | getById, getByEmail, save, existsByEmail, revokeSessions |
| OrganizationRepository | getById, getByWorkspaceId, save, findMembership, assignRole |
| ProcurementProjectRepository | getById, save, findByPlan, findActiveByWorkspace |
| BOQRepository | getById, save, getRevision, findByProject |
| TenderRepository | getById, getByTenderNumber, save, findPublished, findByDeadlineRange |
| VendorRepository | getById, getByTaxIdentifier, save, findEligible, findBlacklisted |
| BidRepository | getById, save, findByTender, findByVendor |
| EvaluationRepository | getById, save, findByTender, findOpenAssignments |
| ContractRepository | getById, save, findByTender, findActiveByVendor |
| PurchaseOrderRepository | getById, save, findByContract, findPayableInvoices |
| WorkflowDefinitionRepository | getById, getPublishedVersion, save, findTemplates |
| WorkflowInstanceRepository | getById, save, findByCorrelation, findOpenTasks |
| FormDefinitionRepository | getById, getPublishedVersion, save, findTemplates |
| RuleSetRepository | getById, getPublishedVersion, save, findApplicable |
| TemplateRepository | getById, getPublishedVersion, save, findByCategory |
| DocumentRepository | getById, save, findByOwner, findByHash |
| AITaskRepository | getById, save, findByCorrelation, findPendingReview |
| NotificationRepository | getById, save, findPendingDelivery, recordAttempt |
| ReportDefinitionRepository | getById, save, findVisibleToRole |
| AuditStreamRepository | append, readStream, readByCorrelation, export |
| ConnectorRepository | getById, save, findEnabled, findByType |
| PluginRepository | getById, save, findInstalled, findMarketplaceApproved |

## Domain Events

Domain events are immutable facts emitted by aggregates after state changes. Events carry event id, tenant scope, aggregate id, aggregate version, actor, correlation id, causation id, occurred_at, schema version, and payload.

### Core Events

- UserRegistered, UserAuthenticated, MFAFactorAdded, RoleAssigned, PermissionGranted, ApiKeyCreated, SessionRevoked.
- OrganizationCreated, WorkspaceCreated, DepartmentCreated, EmployeeInvited, MembershipActivated, TenantQuotaChanged.
- ProcurementProjectCreated, BudgetRequested, BudgetApproved, ProcurementPlanPublished.
- BOQCreated, BOQLineAdded, BOQRevised, TechnicalSpecificationApproved.
- TenderDraftCreated, TenderSubmittedForApproval, TenderApproved, TenderPublished, TenderAmended, TenderCancelled, TenderDeadlineChanged.
- VendorRegistered, VendorVerified, VendorRated, VendorBlacklisted, VendorReinstated.
- BidSubmitted, BidWithdrawn, BidSecurityValidated, BidChecklistCompleted.
- CommitteeFormed, EvaluatorAssigned, TechnicalEvaluationCompleted, FinancialEvaluationCompleted, EvaluationApproved.
- ContractAwarded, ContractSigned, WorkOrderIssued, PerformanceSecurityReceived.
- PurchaseOrderIssued, GoodsReceived, InvoiceSubmitted, InvoiceApproved, PaymentReleased, AssetCreated.
- WorkflowDefinitionPublished, WorkflowInstanceStarted, WorkflowTaskAssigned, WorkflowTaskCompleted, WorkflowEscalated, WorkflowCancelled, WorkflowCompleted.
- FormPublished, FormSubmitted, RuleSetPublished, RuleEvaluated, TemplateRendered, DocumentVersionCreated, OCRCompleted, AIResultGenerated.
- NotificationRequested, NotificationDelivered, NotificationFailed, ReportGenerated, ProjectionUpdated, AuditEventRecorded.
- ConnectorEnabled, IntegrationJobCompleted, WebhookDelivered, PluginInstalled, PluginPermissionGranted.

## Application Services

Application services coordinate use cases. They load aggregates, authorize commands, call domain services, persist changes, publish events through the outbox, and return DTOs.

| Service | Responsibilities |
|---|---|
| IdentityApplicationService | register users, authenticate, manage MFA/passkeys/API keys, issue/revoke sessions |
| OrganizationApplicationService | create organizations/workspaces/departments, manage employees, assign roles |
| ProcurementPlanningApplicationService | create project ideas, prepare APP, request/approve budgets |
| BOQApplicationService | create BOQ, revise line items, approve technical specifications |
| TenderApplicationService | draft, submit, approve, publish, amend, cancel tenders |
| VendorApplicationService | onboard, verify, rate, blacklist, reinstate vendors |
| BidApplicationService | submit bids, validate checklist, manage bid securities |
| EvaluationApplicationService | form committees, assign evaluators, record scores, approve evaluations |
| ContractApplicationService | award contracts, sign agreements, issue work orders |
| FinanceApplicationService | issue POs, approve invoices, release payments, create assets |
| WorkflowApplicationService | publish definitions, start instances, complete tasks, retry, cancel, rollback |
| FormApplicationService | publish forms, validate submissions, export submission history |
| RuleApplicationService | publish rules, simulate, evaluate, rollback versions |
| TemplateApplicationService | publish templates, render PDF/DOCX/HTML, manage translations |
| DocumentIntelligenceApplicationService | upload documents, create versions, run OCR/extraction, link evidence |
| AIApplicationService | run AI tasks, retrieve context, validate outputs, queue human review |
| NotificationApplicationService | create notifications, process delivery attempts, manage preferences |
| ReportingApplicationService | define reports, query projections, export reports, schedule dashboards |
| AuditApplicationService | append audit entries, export evidence, enforce retention policies |
| IntegrationApplicationService | configure connectors, execute jobs, deliver webhooks |
| PluginApplicationService | install plugins, validate manifests, grant permissions, manage lifecycle |

## Domain Services

Domain services contain domain logic that does not naturally belong inside a single aggregate.

- AuthorizationPolicyService: evaluates RBAC and ABAC decisions using actor, tenant, resource, action, and context.
- TenderEligibilityService: evaluates vendor eligibility for a tender.
- EvaluationScoringService: calculates weighted technical and financial scores.
- BudgetAvailabilityService: validates budget availability and commitment rules.
- WorkflowRoutingService: evaluates transitions, decisions, merge behavior, and escalation paths.
- RuleEvaluationService: evaluates deterministic rules and decision tables.
- TemplateRenderingPolicyService: validates template render context and output constraints.
- DocumentExtractionService: classifies documents and extracts structured procurement facts.
- AIRetrievalPolicyService: enforces tenant- and permission-filtered context retrieval.
- RiskScoringService: combines vendor, tender, budget, compliance, and historical risk signals.
- CompliancePolicyService: evaluates statutory, procurement, document, and internal policy requirements.
- NotificationRoutingService: chooses channels, recipients, fallback, and escalation.

## Factories

Factories create valid aggregates and complex entities with invariants enforced at creation time.

- OrganizationFactory creates organizations with default workspace, admin membership, baseline roles, feature flags, and quotas.
- ProcurementProjectFactory creates project ideas with budget draft, milestones, and default workflow binding.
- BOQFactory creates BOQ drafts with sections, currency, revision number, and owner.
- TenderFactory creates tender drafts from project, BOQ, specification, template, and workflow policy.
- VendorFactory creates vendor profiles with onboarding checklist and compliance requirements.
- EvaluationFactory creates evaluation instances with committee, scoring model, and conflict-of-interest declarations.
- ContractFactory creates contracts from approved award decisions and template versions.
- WorkflowFactory creates workflow definitions from validated graph schemas.
- FormFactory creates form definitions from validated JSON schemas and localization bundles.
- RuleSetFactory creates rule sets from decision tables and expression definitions.
- TemplateFactory creates templates with variable schema and render policy.
- AITaskFactory creates AI tasks with prompt version, model policy, permitted retrieval scope, and output schema.
- PluginFactory creates plugin installations from validated manifests and permission grants.

## Specifications

Specifications encapsulate reusable business predicates and can be composed with `and`, `or`, and `not`.

- UserCanAccessWorkspaceSpecification.
- ActorHasPermissionSpecification.
- VendorIsEligibleForTenderSpecification.
- TenderCanBePublishedSpecification.
- BudgetIsAvailableSpecification.
- BOQRevisionIsApprovedSpecification.
- WorkflowDefinitionIsPublishableSpecification.
- WorkflowTaskCanBeCompletedSpecification.
- RuleSetCanBePublishedSpecification.
- TemplateCanRenderSpecification.
- DocumentCanBeSharedSpecification.
- AIContextIsAuthorizedSpecification.
- EvaluationCanBeFinalizedSpecification.
- ContractCanBeSignedSpecification.
- InvoiceCanBeApprovedSpecification.
- PaymentCanBeReleasedSpecification.
- PluginCanBeInstalledSpecification.

## CQRS Commands

Commands are imperative requests that mutate state. Each command includes command id, tenant scope, actor, idempotency key, correlation id, causation id, and expected aggregate version where concurrency matters.

```text
RegisterUser
CreateOrganization
CreateWorkspace
InviteEmployee
AssignRole
CreateProcurementProject
RequestBudgetApproval
ApproveBudget
CreateBOQ
ReviseBOQ
ApproveTechnicalSpecification
CreateTenderDraft
SubmitTenderForApproval
ApproveTender
PublishTender
AmendTender
CancelTender
RegisterVendor
VerifyVendor
RateVendor
BlacklistVendor
SubmitBid
WithdrawBid
FormCommittee
AssignEvaluator
SubmitTechnicalScore
SubmitFinancialScore
ApproveEvaluation
AwardContract
SignContract
IssueWorkOrder
IssuePurchaseOrder
SubmitInvoice
ApproveInvoice
ReleasePayment
PublishWorkflowDefinition
StartWorkflowInstance
CompleteWorkflowTask
EscalateWorkflowTask
CancelWorkflowInstance
PublishFormDefinition
SubmitForm
PublishRuleSet
SimulateRuleSet
EvaluateRuleSet
PublishTemplate
RenderTemplate
UploadDocument
RunOCR
ExtractDocumentFacts
RunAITask
ApproveAIResult
SendNotification
GenerateReport
EnableConnector
InstallPlugin
GrantPluginPermission
```

## CQRS Queries

Queries never mutate state and should read optimized projections filtered by tenant, permission, retention, and soft-delete policies.

```text
GetUserProfile
ListUserWorkspaces
GetOrganizationTree
ListEmployees
GetProcurementProjectDashboard
GetBudgetUtilization
GetBOQRevision
ListTenders
GetTenderDetails
SearchTenders
ListEligibleVendors
GetVendorProfile
GetBidSubmissionStatus
GetEvaluationScoreboard
GetComparativeStatement
GetContractSummary
ListPurchaseOrders
ListInvoices
GetPaymentLedger
GetWorkflowDefinition
GetWorkflowInstanceTimeline
ListMyWorkflowTasks
GetFormDefinition
GetFormSubmissionHistory
GetRuleSetDecisionTrace
GetTemplatePreview
GetDocumentVersions
GetDocumentExtractionResult
GetAIResultWithCitations
GetNotificationInbox
GetReportData
GetDashboardWidgets
GetAuditTrail
GetIntegrationJobStatus
ListInstalledPlugins
SearchMarketplacePlugins
```

## Event Sourcing Strategy

TenderOS uses selective event sourcing for domains where historical state, traceability, and replay are critical.

| Event-Sourced Context | Strategy |
|---|---|
| Workflow & Approval | Full event sourcing for workflow instances, task transitions, escalations, retries, cancellations, and completions |
| Audit & Compliance | Append-only audit streams for all high-impact actions and evidence exports |
| Tender Management | Event-sourced lifecycle stream for draft, approval, publication, amendment, cancellation, and deadline changes |
| Evaluation | Event-sourced score submissions, committee decisions, conflicts, approvals, and comparative statements |
| Rule Engine | Event-sourced rule version lifecycle and evaluation traces for explainability |
| AI Platform | Event stream for AI task creation, retrieval, invocation, validation, review, and acceptance/rejection |

Other contexts can use state-based persistence with domain events and outbox records. Snapshotting should be used for long-running workflow instances, large evaluation histories, and high-volume audit streams. Rebuildable projections include tender search indexes, workflow task lists, dashboards, reports, notification inboxes, and AI insight views.

## Eventual Consistency

- Writes commit aggregate state and outbox events in the same transaction.
- Outbox processors publish events to RabbitMQ or the event bus with idempotent delivery keys.
- Consumers update read models, search indexes, reports, notifications, audit streams, and integration jobs asynchronously.
- Read APIs expose projection freshness metadata where data can lag writes.
- User interfaces should show pending states for operations waiting on projections, OCR, AI, webhooks, reports, or workflow jobs.
- Consumers must be idempotent, retryable, observable, and dead-letter aware.
- Cross-context invariants must use sagas or process managers instead of distributed transactions.

## Saga Orchestration

Sagas coordinate long-running business processes across aggregates and bounded contexts.

### Tender Publication Saga

1. TenderSubmittedForApproval starts workflow instance.
2. WorkflowTaskCompleted collects required approvals.
3. RuleEvaluated confirms tender value, department, budget, and committee rules.
4. BudgetApproved or budget reservation is verified.
5. DocumentVersionCreated confirms required tender documents.
6. TenderApproved publishes the tender.
7. Search projection indexes tender.
8. NotificationRequested informs eligible vendors and internal stakeholders.
9. AuditEventRecorded stores the full trace.

### Vendor Onboarding Saga

1. VendorRegistered starts onboarding workflow.
2. Documents are uploaded and OCR/extraction runs.
3. CompliancePolicyService validates statutory documents.
4. RuleEvaluationService determines review requirements.
5. Committee or procurement officer approves.
6. VendorVerified or VendorRejected is emitted.
7. Search/reporting/read models update vendor status.

### Evaluation and Award Saga

1. BidSubmissionClosed starts evaluation workflow.
2. CommitteeFormed and EvaluatorAssigned events create tasks.
3. TechnicalEvaluationCompleted gates financial evaluation.
4. FinancialEvaluationCompleted creates comparative statement.
5. Rule engine validates award constraints.
6. EvaluationApproved emits ContractAwarded.
7. ContractFactory creates draft contract from template.
8. Notifications and audit records are emitted.

### Invoice to Payment Saga

1. InvoiceSubmitted starts invoice approval workflow.
2. GoodsReceived or service acceptance is verified.
3. BudgetAvailabilityService checks commitment and payable balance.
4. Rule engine determines approval chain.
5. InvoiceApproved triggers payment authorization.
6. PaymentReleased updates ledger, reports, and audit stream.

## Mermaid Class Diagram

```mermaid
classDiagram
  class AggregateRoot {
    +id
    +version
    +tenantScope
    +pullDomainEvents()
    +record(event)
  }
  class Tender {
    +TenderNumber number
    +PublicationStatus status
    +submitForApproval()
    +approve()
    +publish()
    +amend()
    +cancel()
  }
  class Vendor {
    +VendorStatus status
    +RatingScore rating
    +verify()
    +blacklist()
    +reinstate()
  }
  class Bid {
    +BidStatus status
    +BidAmount amount
    +submit()
    +withdraw()
  }
  class Evaluation {
    +EvaluationStage stage
    +submitTechnicalScore()
    +submitFinancialScore()
    +approve()
  }
  class WorkflowInstance {
    +WorkflowStatus status
    +start()
    +assignTask()
    +completeTask()
    +escalate()
    +cancel()
  }
  class AITask {
    +ModelName model
    +PromptHash promptHash
    +run()
    +validate()
    +requestHumanReview()
  }
  AggregateRoot <|-- Tender
  AggregateRoot <|-- Vendor
  AggregateRoot <|-- Bid
  AggregateRoot <|-- Evaluation
  AggregateRoot <|-- WorkflowInstance
  AggregateRoot <|-- AITask
  Tender "1" --> "0..*" Bid
  Vendor "1" --> "0..*" Bid
  Tender "1" --> "0..1" Evaluation
  WorkflowInstance "1" --> "0..*" AITask
```

## Mermaid Aggregate Diagram

```mermaid
graph TD
  Org[Organization Aggregate] --> Workspace[Workspace]
  Org --> Employee[Employee]
  Org --> Role[Role]
  Project[ProcurementProject Aggregate] --> Budget[BudgetRequest]
  Project --> Plan[ProcurementPlan]
  BOQ[BOQ Aggregate] --> Section[BOQSection]
  BOQ --> Line[BOQLineItem]
  Tender[Tender Aggregate] --> Amendment[Amendment]
  Tender --> Deadline[Deadline]
  Tender --> Checklist[TenderChecklist]
  Vendor[Vendor Aggregate] --> VendorDoc[VendorDocument]
  Vendor --> Rating[VendorRating]
  Bid[Bid Aggregate] --> Attachment[BidAttachment]
  Evaluation[Evaluation Aggregate] --> Committee[Committee]
  Evaluation --> Score[EvaluationScore]
  Contract[Contract Aggregate] --> WorkOrder[WorkOrder]
  PO[PurchaseOrder Aggregate] --> Invoice[Invoice]
  PO --> Payment[Payment]
  Workflow[WorkflowDefinition Aggregate] --> Version[WorkflowVersion]
  Workflow --> Node[WorkflowNode]
  Instance[WorkflowInstance Aggregate] --> Task[WorkflowTask]
```

## Mermaid Sequence Diagram

```mermaid
sequenceDiagram
  autonumber
  actor Officer as Procurement Officer
  participant API as API/Application Service
  participant Auth as AuthorizationPolicyService
  participant TenderRepo as TenderRepository
  participant Workflow as WorkflowApplicationService
  participant Rule as RuleApplicationService
  participant Outbox as Outbox
  participant Bus as Event Bus
  participant Search as Search Projection
  participant Notify as Notification Service
  participant Audit as Audit Service

  Officer->>API: SubmitTenderForApproval(command)
  API->>Auth: authorize(actor, tender, submit)
  Auth-->>API: allow
  API->>TenderRepo: getById(tenderId, tenantScope)
  TenderRepo-->>API: Tender aggregate
  API->>Rule: Evaluate tender publication rules
  Rule-->>API: Decision trace
  API->>Workflow: Start approval workflow
  Workflow-->>API: WorkflowInstanceStarted
  API->>TenderRepo: save(TenderSubmittedForApproval)
  API->>Outbox: persist domain events
  Outbox->>Bus: publish events
  Bus->>Search: update tender read model
  Bus->>Notify: notify approvers
  Bus->>Audit: append audit trail
```

## Mermaid Context Diagram

```mermaid
graph LR
  Identity[Identity & Access] --> Org[Organization & Tenancy]
  Org --> Planning[Procurement Planning]
  Planning --> BOQ[BOQ & Specification]
  BOQ --> Tender[Tender Management]
  Vendor[Vendor & Supplier] --> Bid[Bid Submission]
  Tender --> Bid
  Bid --> Evaluation[Committee & Evaluation]
  Evaluation --> Contract[Award & Contract]
  Contract --> Finance[Finance & Inventory]
  Workflow[Workflow & Approval] -.orchestrates.-> Tender
  Workflow -.orchestrates.-> Evaluation
  Workflow -.orchestrates.-> Finance
  Form[Dynamic Form Builder] -.supports.-> Workflow
  Rule[Business Rule Engine] -.decides.-> Workflow
  Template[Template Engine] -.generates.-> Tender
  Document[Document Intelligence] -.extracts.-> Tender
  AI[AI Platform] -.assists.-> Tender
  Notification[Notification] -.reacts.-> Workflow
  Reporting[Search & Reporting] -.projects.-> Tender
  Audit[Audit & Compliance] -.records.-> Tender
  Integration[Integration Hub] -.connects.-> Finance
  Plugin[Plugin SDK] -.extends.-> Workflow
```

## Best Practices

- Model aggregates around invariants, not database tables.
- Keep aggregates small; reference other aggregates by identity rather than object graphs.
- Put cross-aggregate workflows in sagas/process managers, not aggregate methods.
- Never mutate state from queries.
- Always include tenant scope in commands, events, repositories, projections, search documents, AI retrieval filters, and audit logs.
- Use optimistic concurrency with aggregate versions for command handlers.
- Use idempotency keys for commands triggered by users, integrations, queues, and webhooks.
- Use the transactional outbox pattern for reliable event publication.
- Keep domain events immutable and schema-versioned.
- Use projections for reporting, search, dashboards, notification inboxes, and AI insights.
- Make every event consumer idempotent and observable.
- Prefer explicit domain errors over generic exceptions.
- Validate external input at interface boundaries and enforce invariants inside aggregates.
- Keep domain layers free of framework, database, HTTP, queue, and AI provider dependencies.
- Use specifications for reusable predicates and policy checks.
- Use factories for complex aggregate creation.
- Use anti-corruption layers for ERP, e-GP, payment gateways, SSO, LDAP, and third-party plugins.
- Treat AI outputs as suggestions or structured facts requiring validation, provenance, and permissions.
- Require human approval for high-impact procurement, legal, financial, vendor-blacklist, and payment decisions.
