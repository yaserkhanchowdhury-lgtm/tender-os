# Enterprise Plugin SDK

TenderOS includes a modular plugin SDK similar to the VS Code Extension API and WordPress plugin ecosystem. Third-party developers can extend TenderOS without modifying core code.

## Architecture

- Plugin loader.
- Plugin registry.
- Plugin manifest.
- Plugin marketplace.
- Plugin sandbox.
- Plugin permission system.
- Plugin lifecycle.
- Hooks, events, middleware, dependency injection, and plugin APIs.

## Extension Points

- Menu extension.
- Sidebar extension.
- Dashboard widget.
- Page extension.
- Workflow extension.
- Form extension.
- Rule extension.
- Template extension.
- Notification extension.
- AI extension.
- Search extension.
- REST API extension.
- CLI extension.

## Supported Integrations

- e-GP, ERP, SAP, Oracle, Microsoft Dynamics, QuickBooks, Google Workspace, Microsoft 365, Slack, Teams, WhatsApp, SMS Gateway, Payment Gateway, SSO, LDAP, and OAuth.

## Plugin Manifest

`plugin.json` must declare name, version, author, permissions, hooks, routes, menus, dependencies, assets, compatibility, required TenderOS version, sandbox policy, data access policy, and lifecycle scripts.

## Production Requirements

- Plugins must support hot reload in development and controlled rollout in production.
- Plugin permissions must be explicit and reviewable by tenant administrators.
- Plugin APIs must enforce tenant isolation, RBAC, ABAC, rate limits, audit logging, and version compatibility.
- Marketplace submissions require automated security scanning, manifest validation, dependency review, and manual approval for privileged permissions.
