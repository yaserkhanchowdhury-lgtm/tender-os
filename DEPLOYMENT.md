# Deployment

Target deployment uses Docker for local development and Kubernetes for production. Traffic flows through Cloudflare, NGINX, and an API Gateway before reaching services. Deployments must include migrations, health checks, readiness probes, secret management, backups, and rollback plans.
