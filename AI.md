# AI Procurement Platform

TenderOS is not a CRUD application. TenderOS is an AI-powered Enterprise Procurement Operating System. Every major module must expose AI capabilities while preserving tenant isolation, authorization, auditability, and human review for high-impact decisions.

## Platform AI Capabilities

AI should be able to generate, analyze, review, compare, summarize, translate, predict, recommend, and optimize. Every screen should have an AI assistant panel, every document should have AI actions, every workflow should support AI tasks, every report should have AI insights, and every dashboard should support AI analytics.

## AI Modules

- AI Tender Writer.
- AI Proposal Writer.
- AI Contract Writer.
- AI BOQ Generator.
- AI Technical Specification.
- AI Financial Analysis.
- AI Vendor Recommendation.
- AI Risk Detection.
- AI Compliance Checker.
- AI Tender Review.
- AI Project Estimation.
- AI Budget Planner.
- AI Procurement Chat.
- AI OCR.
- AI Translation.
- AI Summarization.
- AI Meeting Minutes.
- AI Email Writer.
- AI Report Writer.

## AI Agents

Tender Agent, Proposal Agent, Vendor Agent, Legal Agent, Financial Agent, Risk Agent, Compliance Agent, Project Manager Agent, Reporting Agent, Meeting Agent, Research Agent, and Translator Agent.

## Architecture Requirements

- Clean Architecture boundaries between prompts, orchestration, retrieval, model providers, validation, and persistence.
- DDD language for procurement tasks, documents, vendors, evaluations, budgets, contracts, and workflows.
- Event-driven AI jobs for long-running OCR, extraction, analysis, report generation, and workflow AI tasks.
- CQRS read models for AI insights, analytics, recommendations, and search.
- Enterprise security: permission-filtered retrieval, tenant-scoped prompts, redaction, audit logs, and data retention policies.

## Production Guardrails

- Never generate demo-only code in production modules.
- Validate AI outputs against schemas before storing or using them in workflows.
- Store prompt version, model, provider, input references, output schema, citations, actor, tenant, and request id for every AI operation.
- AI recommendations must be explainable with supporting evidence or clearly marked as unsupported.
- High-impact actions such as rejection, award, blacklist, contract approval, payment approval, and legal changes require human approval.
