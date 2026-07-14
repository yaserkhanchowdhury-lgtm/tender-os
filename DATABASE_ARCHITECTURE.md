# TenderOS PostgreSQL Database Architecture

TenderOS uses PostgreSQL as the system of record for an Enterprise AI Procurement Operating System. The design is normalized, tenant-isolated, versioned, auditable, soft-delete aware, partition-ready, full-text-search enabled, JSON-extensible, and compatible with Prisma.

## Design Goals

- 300+ normalized tables across procurement, AI, workflow, form, rule, template, document, reporting, audit, integration, plugin, and operations contexts.
- Strict tenant isolation with `tenant_id`, `organization_id`, and `workspace_id` columns on tenant-owned tables.
- Soft delete through `deleted_at` and `deleted_by`; no hard delete for business records unless retention policy explicitly permits it.
- Audit trail through append-only audit streams, row metadata, outbox events, inbox events, and activity timelines.
- Versioning for documents, templates, workflows, rules, forms, tenders, contracts, purchase orders, schemas, prompts, plugins, and reports.
- JSONB columns for controlled extensibility while preserving normalized relational structure for core invariants.
- Full text search through generated `tsvector` columns and OpenSearch projections for large-scale search.
- Partitioning for high-volume append-only or time-series tables.

## Physical Naming Standards

- Database tables use `snake_case`.
- Prisma models use `PascalCase` with `@@map` to the physical table name.
- Columns use Prisma camelCase mapped by migration SQL to snake_case when needed by the application layer.
- All tenant-owned tables include `tenant_id`, `organization_id`, `workspace_id`, `created_at`, `updated_at`, `deleted_at`, `created_by`, `updated_by`, `deleted_by`, and `version`.

## 300+ Table Catalog

Total tables in this blueprint: **360**.

| # | Module | Table | Prisma Model |
|---:|---|---|---|
| 1 | identity | `users` | Users |
| 2 | identity | `user_credentials` | UserCredentials |
| 3 | identity | `user_sessions` | UserSessions |
| 4 | identity | `user_refresh_tokens` | UserRefreshTokens |
| 5 | identity | `mfa_factors` | MfaFactors |
| 6 | identity | `mfa_challenges` | MfaChallenges |
| 7 | identity | `passkeys` | Passkeys |
| 8 | identity | `api_keys` | ApiKeys |
| 9 | identity | `oauth_accounts` | OauthAccounts |
| 10 | identity | `sso_providers` | SsoProviders |
| 11 | identity | `ldap_connections` | LdapConnections |
| 12 | identity | `password_resets` | PasswordResets |
| 13 | identity | `email_verifications` | EmailVerifications |
| 14 | identity | `login_attempts` | LoginAttempts |
| 15 | identity | `security_events` | SecurityEvents |
| 16 | identity | `device_sessions` | DeviceSessions |
| 17 | organization | `organizations` | Organizations |
| 18 | organization | `organization_settings` | OrganizationSettings |
| 19 | organization | `workspaces` | Workspaces |
| 20 | organization | `workspace_settings` | WorkspaceSettings |
| 21 | organization | `departments` | Departments |
| 22 | organization | `branches` | Branches |
| 23 | organization | `employees` | Employees |
| 24 | organization | `employee_profiles` | EmployeeProfiles |
| 25 | organization | `memberships` | Memberships |
| 26 | organization | `teams` | Teams |
| 27 | organization | `team_members` | TeamMembers |
| 28 | organization | `roles` | Roles |
| 29 | organization | `permissions` | Permissions |
| 30 | organization | `role_permissions` | RolePermissions |
| 31 | organization | `policy_bindings` | PolicyBindings |
| 32 | organization | `tenant_quotas` | TenantQuotas |
| 33 | organization | `feature_flags` | FeatureFlags |
| 34 | organization | `subscription_plans` | SubscriptionPlans |
| 35 | organization | `tenant_domains` | TenantDomains |
| 36 | procurement_planning | `procurement_projects` | ProcurementProjects |
| 37 | procurement_planning | `project_ideas` | ProjectIdeas |
| 38 | procurement_planning | `annual_procurement_plans` | AnnualProcurementPlans |
| 39 | procurement_planning | `procurement_plan_items` | ProcurementPlanItems |
| 40 | procurement_planning | `budget_requests` | BudgetRequests |
| 41 | procurement_planning | `budget_lines` | BudgetLines |
| 42 | procurement_planning | `funding_sources` | FundingSources |
| 43 | procurement_planning | `cost_centers` | CostCenters |
| 44 | procurement_planning | `approval_limits` | ApprovalLimits |
| 45 | procurement_planning | `procurement_categories` | ProcurementCategories |
| 46 | procurement_planning | `procurement_methods` | ProcurementMethods |
| 47 | procurement_planning | `project_milestones` | ProjectMilestones |
| 48 | procurement_planning | `project_risks` | ProjectRisks |
| 49 | procurement_planning | `project_estimations` | ProjectEstimations |
| 50 | procurement_planning | `budget_revisions` | BudgetRevisions |
| 51 | boq_specification | `boqs` | Boqs |
| 52 | boq_specification | `boq_versions` | BoqVersions |
| 53 | boq_specification | `boq_sections` | BoqSections |
| 54 | boq_specification | `boq_line_items` | BoqLineItems |
| 55 | boq_specification | `boq_item_rates` | BoqItemRates |
| 56 | boq_specification | `boq_import_jobs` | BoqImportJobs |
| 57 | boq_specification | `technical_specifications` | TechnicalSpecifications |
| 58 | boq_specification | `specification_sections` | SpecificationSections |
| 59 | boq_specification | `specification_clauses` | SpecificationClauses |
| 60 | boq_specification | `specification_approvals` | SpecificationApprovals |
| 61 | boq_specification | `measurement_units` | MeasurementUnits |
| 62 | boq_specification | `estimation_templates` | EstimationTemplates |
| 63 | boq_specification | `estimation_lines` | EstimationLines |
| 64 | boq_specification | `scope_of_work_items` | ScopeOfWorkItems |
| 65 | tender | `tenders` | Tenders |
| 66 | tender | `tender_versions` | TenderVersions |
| 67 | tender | `tender_documents` | TenderDocuments |
| 68 | tender | `tender_document_requirements` | TenderDocumentRequirements |
| 69 | tender | `tender_checklists` | TenderChecklists |
| 70 | tender | `tender_amendments` | TenderAmendments |
| 71 | tender | `tender_clarifications` | TenderClarifications |
| 72 | tender | `tender_deadlines` | TenderDeadlines |
| 73 | tender | `tender_publications` | TenderPublications |
| 74 | tender | `tender_invited_vendors` | TenderInvitedVendors |
| 75 | tender | `tender_lots` | TenderLots |
| 76 | tender | `tender_lot_items` | TenderLotItems |
| 77 | tender | `tender_eligibility_criteria` | TenderEligibilityCriteria |
| 78 | tender | `tender_compliance_requirements` | TenderComplianceRequirements |
| 79 | tender | `tender_evaluation_criteria` | TenderEvaluationCriteria |
| 80 | tender | `tender_fees` | TenderFees |
| 81 | tender | `tender_securities` | TenderSecurities |
| 82 | tender | `tender_site_visits` | TenderSiteVisits |
| 83 | tender | `tender_prebid_meetings` | TenderPrebidMeetings |
| 84 | vendor | `vendors` | Vendors |
| 85 | vendor | `vendor_profiles` | VendorProfiles |
| 86 | vendor | `vendor_contacts` | VendorContacts |
| 87 | vendor | `vendor_addresses` | VendorAddresses |
| 88 | vendor | `vendor_documents` | VendorDocuments |
| 89 | vendor | `vendor_document_versions` | VendorDocumentVersions |
| 90 | vendor | `vendor_categories` | VendorCategories |
| 91 | vendor | `vendor_category_assignments` | VendorCategoryAssignments |
| 92 | vendor | `vendor_ratings` | VendorRatings |
| 93 | vendor | `vendor_rating_history` | VendorRatingHistory |
| 94 | vendor | `vendor_blacklist_records` | VendorBlacklistRecords |
| 95 | vendor | `vendor_compliance_profiles` | VendorComplianceProfiles |
| 96 | vendor | `vendor_bank_accounts` | VendorBankAccounts |
| 97 | vendor | `vendor_tax_records` | VendorTaxRecords |
| 98 | vendor | `vendor_certifications` | VendorCertifications |
| 99 | vendor | `vendor_past_experiences` | VendorPastExperiences |
| 100 | vendor | `vendor_references` | VendorReferences |
| 101 | vendor | `supplier_contracts` | SupplierContracts |
| 102 | bid | `bids` | Bids |
| 103 | bid | `bid_versions` | BidVersions |
| 104 | bid | `bid_attachments` | BidAttachments |
| 105 | bid | `bid_attachment_versions` | BidAttachmentVersions |
| 106 | bid | `bid_security_instruments` | BidSecurityInstruments |
| 107 | bid | `bid_checklist_items` | BidChecklistItems |
| 108 | bid | `bid_lot_prices` | BidLotPrices |
| 109 | bid | `bid_boq_responses` | BidBoqResponses |
| 110 | bid | `bid_technical_responses` | BidTechnicalResponses |
| 111 | bid | `bid_financial_responses` | BidFinancialResponses |
| 112 | bid | `bid_clarification_requests` | BidClarificationRequests |
| 113 | bid | `bid_clarification_responses` | BidClarificationResponses |
| 114 | bid | `bid_submission_receipts` | BidSubmissionReceipts |
| 115 | bid | `bid_opening_records` | BidOpeningRecords |
| 116 | evaluation | `committees` | Committees |
| 117 | evaluation | `committee_members` | CommitteeMembers |
| 118 | evaluation | `committee_roles` | CommitteeRoles |
| 119 | evaluation | `committee_meetings` | CommitteeMeetings |
| 120 | evaluation | `committee_attendance` | CommitteeAttendance |
| 121 | evaluation | `evaluator_assignments` | EvaluatorAssignments |
| 122 | evaluation | `evaluations` | Evaluations |
| 123 | evaluation | `evaluation_stages` | EvaluationStages |
| 124 | evaluation | `technical_evaluations` | TechnicalEvaluations |
| 125 | evaluation | `technical_scores` | TechnicalScores |
| 126 | evaluation | `technical_findings` | TechnicalFindings |
| 127 | evaluation | `financial_evaluations` | FinancialEvaluations |
| 128 | evaluation | `financial_scores` | FinancialScores |
| 129 | evaluation | `comparative_statements` | ComparativeStatements |
| 130 | evaluation | `evaluation_approvals` | EvaluationApprovals |
| 131 | evaluation | `evaluation_conflicts` | EvaluationConflicts |
| 132 | evaluation | `evaluation_comments` | EvaluationComments |
| 133 | evaluation | `winner_recommendations` | WinnerRecommendations |
| 134 | contract | `awards` | Awards |
| 135 | contract | `award_notices` | AwardNotices |
| 136 | contract | `contracts` | Contracts |
| 137 | contract | `contract_versions` | ContractVersions |
| 138 | contract | `contract_documents` | ContractDocuments |
| 139 | contract | `contract_milestones` | ContractMilestones |
| 140 | contract | `contract_deliverables` | ContractDeliverables |
| 141 | contract | `contract_amendments` | ContractAmendments |
| 142 | contract | `contract_renewals` | ContractRenewals |
| 143 | contract | `contract_terminations` | ContractTerminations |
| 144 | contract | `agreements` | Agreements |
| 145 | contract | `work_orders` | WorkOrders |
| 146 | contract | `performance_securities` | PerformanceSecurities |
| 147 | contract | `contract_signatures` | ContractSignatures |
| 148 | contract | `contract_obligations` | ContractObligations |
| 149 | contract | `contract_risks` | ContractRisks |
| 150 | finance | `purchase_orders` | PurchaseOrders |
| 151 | finance | `purchase_order_lines` | PurchaseOrderLines |
| 152 | finance | `purchase_order_versions` | PurchaseOrderVersions |
| 153 | finance | `goods_receipts` | GoodsReceipts |
| 154 | finance | `goods_receipt_lines` | GoodsReceiptLines |
| 155 | finance | `service_acceptances` | ServiceAcceptances |
| 156 | finance | `invoices` | Invoices |
| 157 | finance | `invoice_lines` | InvoiceLines |
| 158 | finance | `invoice_attachments` | InvoiceAttachments |
| 159 | finance | `invoice_approvals` | InvoiceApprovals |
| 160 | finance | `payment_requests` | PaymentRequests |
| 161 | finance | `payments` | Payments |
| 162 | finance | `payment_allocations` | PaymentAllocations |
| 163 | finance | `payment_methods` | PaymentMethods |
| 164 | finance | `tax_lines` | TaxLines |
| 165 | finance | `withholding_taxes` | WithholdingTaxes |
| 166 | finance | `budget_commitments` | BudgetCommitments |
| 167 | finance | `budget_consumptions` | BudgetConsumptions |
| 168 | finance | `ledgers` | Ledgers |
| 169 | finance | `ledger_entries` | LedgerEntries |
| 170 | inventory_assets | `inventory_items` | InventoryItems |
| 171 | inventory_assets | `inventory_categories` | InventoryCategories |
| 172 | inventory_assets | `inventory_locations` | InventoryLocations |
| 173 | inventory_assets | `inventory_transactions` | InventoryTransactions |
| 174 | inventory_assets | `inventory_receipts` | InventoryReceipts |
| 175 | inventory_assets | `inventory_issues` | InventoryIssues |
| 176 | inventory_assets | `stock_adjustments` | StockAdjustments |
| 177 | inventory_assets | `asset_registers` | AssetRegisters |
| 178 | inventory_assets | `asset_categories` | AssetCategories |
| 179 | inventory_assets | `asset_assignments` | AssetAssignments |
| 180 | inventory_assets | `asset_maintenance_records` | AssetMaintenanceRecords |
| 181 | inventory_assets | `asset_depreciations` | AssetDepreciations |
| 182 | inventory_assets | `asset_disposals` | AssetDisposals |
| 183 | workflow | `workflow_definitions` | WorkflowDefinitions |
| 184 | workflow | `workflow_versions` | WorkflowVersions |
| 185 | workflow | `workflow_nodes` | WorkflowNodes |
| 186 | workflow | `workflow_edges` | WorkflowEdges |
| 187 | workflow | `workflow_variables` | WorkflowVariables |
| 188 | workflow | `workflow_instances` | WorkflowInstances |
| 189 | workflow | `workflow_instance_events` | WorkflowInstanceEvents |
| 190 | workflow | `workflow_tasks` | WorkflowTasks |
| 191 | workflow | `workflow_task_assignments` | WorkflowTaskAssignments |
| 192 | workflow | `workflow_task_comments` | WorkflowTaskComments |
| 193 | workflow | `workflow_approvals` | WorkflowApprovals |
| 194 | workflow | `workflow_escalations` | WorkflowEscalations |
| 195 | workflow | `workflow_sla_policies` | WorkflowSlaPolicies |
| 196 | workflow | `workflow_timers` | WorkflowTimers |
| 197 | workflow | `workflow_retries` | WorkflowRetries |
| 198 | workflow | `workflow_templates` | WorkflowTemplates |
| 199 | workflow | `workflow_analytics_snapshots` | WorkflowAnalyticsSnapshots |
| 200 | forms | `form_definitions` | FormDefinitions |
| 201 | forms | `form_versions` | FormVersions |
| 202 | forms | `form_fields` | FormFields |
| 203 | forms | `form_field_options` | FormFieldOptions |
| 204 | forms | `form_validation_rules` | FormValidationRules |
| 205 | forms | `form_visibility_rules` | FormVisibilityRules |
| 206 | forms | `form_calculation_rules` | FormCalculationRules |
| 207 | forms | `form_submissions` | FormSubmissions |
| 208 | forms | `form_submission_values` | FormSubmissionValues |
| 209 | forms | `form_submission_files` | FormSubmissionFiles |
| 210 | forms | `form_templates` | FormTemplates |
| 211 | forms | `public_form_links` | PublicFormLinks |
| 212 | forms | `form_approval_bindings` | FormApprovalBindings |
| 213 | rules | `rule_sets` | RuleSets |
| 214 | rules | `rule_set_versions` | RuleSetVersions |
| 215 | rules | `rule_groups` | RuleGroups |
| 216 | rules | `rules` | Rules |
| 217 | rules | `rule_conditions` | RuleConditions |
| 218 | rules | `rule_actions` | RuleActions |
| 219 | rules | `decision_tables` | DecisionTables |
| 220 | rules | `decision_table_rows` | DecisionTableRows |
| 221 | rules | `decision_table_cells` | DecisionTableCells |
| 222 | rules | `rule_simulations` | RuleSimulations |
| 223 | rules | `rule_simulation_results` | RuleSimulationResults |
| 224 | rules | `rule_evaluation_traces` | RuleEvaluationTraces |
| 225 | rules | `rule_import_jobs` | RuleImportJobs |
| 226 | rules | `rule_export_jobs` | RuleExportJobs |
| 227 | templates | `templates` | Templates |
| 228 | templates | `template_versions` | TemplateVersions |
| 229 | templates | `template_categories` | TemplateCategories |
| 230 | templates | `template_blocks` | TemplateBlocks |
| 231 | templates | `template_variables` | TemplateVariables |
| 232 | templates | `template_localizations` | TemplateLocalizations |
| 233 | templates | `template_approvals` | TemplateApprovals |
| 234 | templates | `template_renders` | TemplateRenders |
| 235 | templates | `rendered_documents` | RenderedDocuments |
| 236 | templates | `template_marketplace_items` | TemplateMarketplaceItems |
| 237 | templates | `template_signatures` | TemplateSignatures |
| 238 | templates | `template_qr_codes` | TemplateQrCodes |
| 239 | documents | `documents` | Documents |
| 240 | documents | `document_versions` | DocumentVersions |
| 241 | documents | `document_folders` | DocumentFolders |
| 242 | documents | `document_permissions` | DocumentPermissions |
| 243 | documents | `document_shares` | DocumentShares |
| 244 | documents | `document_signatures` | DocumentSignatures |
| 245 | documents | `document_ocr_jobs` | DocumentOcrJobs |
| 246 | documents | `document_ocr_pages` | DocumentOcrPages |
| 247 | documents | `document_extractions` | DocumentExtractions |
| 248 | documents | `document_extracted_fields` | DocumentExtractedFields |
| 249 | documents | `document_evidence_links` | DocumentEvidenceLinks |
| 250 | documents | `document_retention_policies` | DocumentRetentionPolicies |
| 251 | documents | `document_download_logs` | DocumentDownloadLogs |
| 252 | documents | `storage_objects` | StorageObjects |
| 253 | ai | `ai_agents` | AiAgents |
| 254 | ai | `ai_agent_versions` | AiAgentVersions |
| 255 | ai | `ai_tasks` | AiTasks |
| 256 | ai | `ai_task_steps` | AiTaskSteps |
| 257 | ai | `ai_prompts` | AiPrompts |
| 258 | ai | `ai_prompt_versions` | AiPromptVersions |
| 259 | ai | `ai_model_providers` | AiModelProviders |
| 260 | ai | `ai_model_invocations` | AiModelInvocations |
| 261 | ai | `ai_retrieved_contexts` | AiRetrievedContexts |
| 262 | ai | `ai_citations` | AiCitations |
| 263 | ai | `ai_outputs` | AiOutputs |
| 264 | ai | `ai_output_validations` | AiOutputValidations |
| 265 | ai | `ai_human_reviews` | AiHumanReviews |
| 266 | ai | `ai_embeddings` | AiEmbeddings |
| 267 | ai | `ai_rag_collections` | AiRagCollections |
| 268 | ai | `ai_rag_chunks` | AiRagChunks |
| 269 | ai | `ai_usage_metrics` | AiUsageMetrics |
| 270 | ai | `ai_safety_events` | AiSafetyEvents |
| 271 | notification | `notification_templates` | NotificationTemplates |
| 272 | notification | `notification_template_versions` | NotificationTemplateVersions |
| 273 | notification | `notification_requests` | NotificationRequests |
| 274 | notification | `notification_messages` | NotificationMessages |
| 275 | notification | `notification_recipients` | NotificationRecipients |
| 276 | notification | `notification_delivery_attempts` | NotificationDeliveryAttempts |
| 277 | notification | `notification_preferences` | NotificationPreferences |
| 278 | notification | `notification_subscriptions` | NotificationSubscriptions |
| 279 | notification | `webhook_endpoints` | WebhookEndpoints |
| 280 | notification | `webhook_deliveries` | WebhookDeliveries |
| 281 | notification | `email_messages` | EmailMessages |
| 282 | notification | `sms_messages` | SmsMessages |
| 283 | notification | `whatsapp_messages` | WhatsappMessages |
| 284 | notification | `in_app_notifications` | InAppNotifications |
| 285 | search_reporting | `search_indexes` | SearchIndexes |
| 286 | search_reporting | `search_index_jobs` | SearchIndexJobs |
| 287 | search_reporting | `search_documents` | SearchDocuments |
| 288 | search_reporting | `saved_searches` | SavedSearches |
| 289 | search_reporting | `report_definitions` | ReportDefinitions |
| 290 | search_reporting | `report_versions` | ReportVersions |
| 291 | search_reporting | `report_runs` | ReportRuns |
| 292 | search_reporting | `report_exports` | ReportExports |
| 293 | search_reporting | `report_schedules` | ReportSchedules |
| 294 | search_reporting | `dashboards` | Dashboards |
| 295 | search_reporting | `dashboard_versions` | DashboardVersions |
| 296 | search_reporting | `dashboard_widgets` | DashboardWidgets |
| 297 | search_reporting | `analytics_snapshots` | AnalyticsSnapshots |
| 298 | search_reporting | `projection_checkpoints` | ProjectionCheckpoints |
| 299 | search_reporting | `projection_failures` | ProjectionFailures |
| 300 | audit_compliance | `audit_streams` | AuditStreams |
| 301 | audit_compliance | `audit_events` | AuditEvents |
| 302 | audit_compliance | `activity_timelines` | ActivityTimelines |
| 303 | audit_compliance | `compliance_policies` | CompliancePolicies |
| 304 | audit_compliance | `compliance_policy_versions` | CompliancePolicyVersions |
| 305 | audit_compliance | `compliance_checks` | ComplianceChecks |
| 306 | audit_compliance | `compliance_findings` | ComplianceFindings |
| 307 | audit_compliance | `risk_findings` | RiskFindings |
| 308 | audit_compliance | `risk_scores` | RiskScores |
| 309 | audit_compliance | `retention_policies` | RetentionPolicies |
| 310 | audit_compliance | `retention_jobs` | RetentionJobs |
| 311 | audit_compliance | `evidence_exports` | EvidenceExports |
| 312 | audit_compliance | `data_access_logs` | DataAccessLogs |
| 313 | audit_compliance | `privacy_requests` | PrivacyRequests |
| 314 | integration | `connectors` | Connectors |
| 315 | integration | `connector_versions` | ConnectorVersions |
| 316 | integration | `connector_credentials` | ConnectorCredentials |
| 317 | integration | `integration_mappings` | IntegrationMappings |
| 318 | integration | `integration_jobs` | IntegrationJobs |
| 319 | integration | `integration_job_attempts` | IntegrationJobAttempts |
| 320 | integration | `external_references` | ExternalReferences |
| 321 | integration | `inbound_webhooks` | InboundWebhooks |
| 322 | integration | `outbound_webhooks` | OutboundWebhooks |
| 323 | integration | `api_clients` | ApiClients |
| 324 | integration | `api_client_scopes` | ApiClientScopes |
| 325 | integration | `rate_limit_buckets` | RateLimitBuckets |
| 326 | integration | `integration_audit_logs` | IntegrationAuditLogs |
| 327 | plugins | `plugins` | Plugins |
| 328 | plugins | `plugin_versions` | PluginVersions |
| 329 | plugins | `plugin_manifests` | PluginManifests |
| 330 | plugins | `plugin_installations` | PluginInstallations |
| 331 | plugins | `plugin_permission_grants` | PluginPermissionGrants |
| 332 | plugins | `plugin_hooks` | PluginHooks |
| 333 | plugins | `plugin_routes` | PluginRoutes |
| 334 | plugins | `plugin_menus` | PluginMenus |
| 335 | plugins | `plugin_assets` | PluginAssets |
| 336 | plugins | `plugin_events` | PluginEvents |
| 337 | plugins | `plugin_reviews` | PluginReviews |
| 338 | plugins | `marketplace_listings` | MarketplaceListings |
| 339 | plugins | `marketplace_installations` | MarketplaceInstallations |
| 340 | localization_settings | `locales` | Locales |
| 341 | localization_settings | `translations` | Translations |
| 342 | localization_settings | `translation_keys` | TranslationKeys |
| 343 | localization_settings | `currency_rates` | CurrencyRates |
| 344 | localization_settings | `timezone_settings` | TimezoneSettings |
| 345 | localization_settings | `theme_definitions` | ThemeDefinitions |
| 346 | localization_settings | `theme_tokens` | ThemeTokens |
| 347 | localization_settings | `settings_groups` | SettingsGroups |
| 348 | localization_settings | `settings_values` | SettingsValues |
| 349 | localization_settings | `feature_flag_overrides` | FeatureFlagOverrides |
| 350 | observability | `service_health_checks` | ServiceHealthChecks |
| 351 | observability | `metric_snapshots` | MetricSnapshots |
| 352 | observability | `log_archives` | LogArchives |
| 353 | observability | `trace_spans` | TraceSpans |
| 354 | observability | `error_events` | ErrorEvents |
| 355 | observability | `job_runs` | JobRuns |
| 356 | observability | `job_attempts` | JobAttempts |
| 357 | observability | `dead_letter_messages` | DeadLetterMessages |
| 358 | observability | `outbox_messages` | OutboxMessages |
| 359 | observability | `inbox_messages` | InboxMessages |
| 360 | observability | `event_publications` | EventPublications |

## Core ER Diagram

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

## Indexing Strategy

- Every tenant-owned table has composite indexes on `(tenant_id, deleted_at)`, `(tenant_id, status)`, and `(tenant_id, updated_at)`.
- Business identifiers use tenant-scoped unique indexes such as `(tenant_id, code)` or `(tenant_id, external_reference)`.
- Foreign-key join columns are indexed, especially `organization_id`, `workspace_id`, `parent_id`, tender, vendor, bid, evaluation, contract, invoice, workflow, and document references.
- High-cardinality query filters receive composite indexes matching production query order.
- Full text search uses PostgreSQL `tsvector` and GIN indexes for transactional search; OpenSearch receives event-driven projections for advanced search.
- JSONB data that becomes query-critical must graduate into normalized columns or receive targeted expression/GIN indexes.

## Partitioning Strategy

Partition large append-only tables by time and tenant-aware routing:

- `audit_events`: monthly range partitions by `created_at`.
- `activity_timelines`: monthly range partitions by `created_at`.
- `outbox_messages`: weekly or monthly range partitions by `created_at`.
- `inbox_messages`: weekly or monthly range partitions by `created_at`.
- `event_publications`: monthly range partitions by `created_at`.
- `ai_model_invocations`: monthly range partitions by `created_at`.
- `notification_delivery_attempts`: monthly range partitions by `created_at`.
- `webhook_deliveries`: monthly range partitions by `created_at`.
- `data_access_logs`: monthly range partitions by `created_at`.
- `metric_snapshots`, `trace_spans`, and `log_archives`: time-based partitions with retention automation.

Partition maintenance jobs must create future partitions, detach expired partitions according to retention policy, and verify indexes on each partition.

## Full Text Search Strategy

- Keep `search_text` on Prisma models as a portable source field.
- Production migrations should add generated `search_vector tsvector` columns where needed.
- Add GIN indexes to `search_vector` for tenders, vendors, documents, templates, reports, workflows, forms, rules, and audit evidence.
- Use language-specific dictionaries for English and Bangla content when available.
- Publish domain events to OpenSearch projections for cross-module search, faceting, highlighting, analytics, and permission-filtered search results.

## JSONB Strategy

JSONB is allowed for extension data, plugin payloads, provider responses, dynamic form values, AI metadata, OCR raw output, webhook payloads, and imported external records. JSONB must not hide core invariants such as money, status, tenant scope, approval state, due date, contract value, payment state, or vendor eligibility.

## Prisma Schema

The production blueprint Prisma schema is stored at `prisma/schema.prisma`. It contains **360** Prisma models mapped to normalized PostgreSQL tables and standard tenant/audit/version metadata.

## Migration Strategy

1. Use expand-and-contract migrations for zero-downtime releases.
2. Never drop columns or tables in the same release that stops writing them.
3. Add nullable columns first, backfill in batches, then enforce `NOT NULL` constraints.
4. Create indexes concurrently for large production tables.
5. Use transactional DDL where possible and preflight migration plans against staging data volume.
6. Maintain separate migration tracks for Prisma-managed tables and hand-written PostgreSQL features such as partitions, RLS policies, generated `tsvector` columns, GIN indexes, triggers, and extensions.
7. Version event schemas and projection schemas independently from table migrations.
8. Require rollback scripts or forward-fix plans for every production migration.

## Backup Strategy

- Enable continuous WAL archiving for point-in-time recovery.
- Take daily full backups and frequent incremental backups according to RPO.
- Encrypt backups at rest and in transit.
- Store backups in geographically separate storage with immutable retention.
- Test restore procedures at least monthly.
- Back up PostgreSQL, MinIO object metadata references, event streams, migration history, and secrets metadata separately according to security policy.

## Disaster Recovery Strategy

- Define RPO and RTO per environment and tenant tier.
- Use streaming replication for hot standby and failover.
- Keep PITR runbooks with exact restore steps and validation queries.
- Verify application startup against restored databases before declaring recovery complete.
- Rebuild projections, OpenSearch indexes, reports, dashboards, notification inboxes, and AI insight read models from event/outbox/audit streams after recovery.
- Run disaster recovery exercises and document actual recovery timings.

## Production Controls

- Enable Row-Level Security for tenant-owned tables as defense in depth.
- All write paths must set tenant scope from trusted authentication context, not request body alone.
- Use optimistic concurrency with `version` for aggregate updates.
- Use transactional outbox for reliable event publishing.
- Use inbox tables for idempotent event consumers.
- Use append-only audit records for high-impact procurement, AI, financial, workflow, security, and integration actions.
- Apply retention policies through scheduled jobs rather than ad hoc deletes.
