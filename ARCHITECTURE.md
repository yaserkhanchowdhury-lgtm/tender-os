# Architecture

```text
Browser -> Cloudflare -> NGINX -> API Gateway -> Services -> Data and Observability
```

## Target Services
Identity, Organization, Tender, Vendor, Evaluation, Workflow, Notification, Search, AI, Reporting, Document, and Audit services.

## Platform
Redis, RabbitMQ, PostgreSQL, MinIO, OpenSearch, Prometheus, Grafana, Loki, and Tempo.

## Implementation Note
The current repository contains a Phase 1 FastAPI starter. This document records the enterprise target architecture so the implementation can migrate deliberately without losing the current runnable foundation.
