# Enterprise Dynamic Form Builder

TenderOS includes a schema-driven drag-and-drop form builder similar to Microsoft Forms, Typeform, Retool, Appsmith, and Zoho Forms. Forms are reusable across workflows, tenders, evaluations, vendor onboarding, contracts, invoices, reports, and plugin extensions.

## Supported Fields

- Text, textarea, number, currency, date, time, datetime, email, phone, and password.
- Select, multi select, checkbox, radio, switch, and tag.
- Rich text and Markdown.
- File upload, image upload, PDF upload, and signature.
- Location, barcode, and QR.
- Table, grid, nested section, and repeater.
- Conditional fields, dynamic fields, and calculated fields.

## Builder Features

- Drag-and-drop form designer.
- Field validation with required, min, max, pattern, custom expression, uniqueness, file type, file size, and cross-field rules.
- Conditional visibility and role-based visibility.
- Default values, formula engine, calculated values, and derived fields.
- Auto save, draft, versioning, submission history, approvals, print, export PDF, export Excel, import JSON, template library, public forms, private forms, mobile responsiveness, dark mode, accessibility, multilingual content, and RTL support.

## Schema-Driven Contract

Every form is represented by a versioned schema containing fields, layout, validation, permissions, localization, formulas, workflow bindings, integration hooks, and storage policy. Runtime rendering, server-side validation, exports, approvals, and audits must use the same schema version that was active at submission time.

## Runtime Rules

- Server-side validation is mandatory even when the UI validates fields.
- Form submissions must be tenant-scoped and audit logged.
- Sensitive fields must support encryption and masking policies.
- Uploaded files must use the document service and storage policies.
- Public forms must have rate limits, bot protection, scoped tokens, and abuse monitoring.
