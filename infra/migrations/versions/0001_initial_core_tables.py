"""initial core tables

Revision ID: 0001
Revises:
Create Date: 2026-07-13

"""
import uuid

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql as pg

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

SYSTEM_ROLES = ["super_admin", "company_admin", "tender_manager", "proposal_writer", "viewer"]


def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    op.create_table(
        "users",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("mfa_enabled", sa.Boolean, server_default=sa.false()),
        sa.Column("status", sa.String(20), server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "plans",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("price_monthly", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("tender_analysis_limit", sa.Integer),
        sa.Column("seat_limit", sa.Integer),
        sa.Column("ai_credit_limit", sa.Integer),
    )

    op.create_table(
        "companies",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("trade_license_no", sa.String(100)),
        sa.Column("bin", sa.String(100)),
        sa.Column("vat_no", sa.String(100)),
        sa.Column("tin", sa.String(100)),
        sa.Column("industry", sa.String(100)),
        sa.Column("plan_id", pg.UUID(as_uuid=True), sa.ForeignKey("plans.id")),
        sa.Column("status", sa.String(20), server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "roles",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(50), nullable=False, unique=True),
        sa.Column("is_system_role", sa.Boolean, server_default=sa.true()),
    )

    op.create_table(
        "company_users",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("company_id", pg.UUID(as_uuid=True), sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("user_id", pg.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("role_id", pg.UUID(as_uuid=True), sa.ForeignKey("roles.id"), nullable=False),
        sa.Column("status", sa.String(20), server_default="active"),
        sa.Column("joined_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_company_users_company_id", "company_users", ["company_id"])
    op.create_unique_constraint(
        "uq_company_users_company_user", "company_users", ["company_id", "user_id"]
    )

    op.create_table(
        "tenders",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("reference_no", sa.String(100)),
        sa.Column("publishing_entity", sa.String(255)),
        sa.Column("category", sa.String(100)),
        sa.Column("status", sa.String(20), server_default="draft"),
        sa.Column("source_type", sa.String(20), server_default="manual"),
        sa.Column("submission_deadline", sa.DateTime(timezone=True)),
        sa.Column("clarification_deadline", sa.DateTime(timezone=True)),
        sa.Column("site_visit_date", sa.DateTime(timezone=True)),
        sa.Column("raw_text", sa.Text, nullable=False),
        sa.Column("created_by_admin", pg.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("published_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_tenders_status_deadline", "tenders", ["status", "submission_deadline"])
    op.execute("CREATE INDEX ix_tenders_title_trgm ON tenders USING gin (title gin_trgm_ops)")

    op.create_table(
        "tender_metadata",
        sa.Column("tender_id", pg.UUID(as_uuid=True), sa.ForeignKey("tenders.id"), primary_key=True),
        sa.Column("procuring_entity", sa.String(255)),
        sa.Column("tender_value_estimate", sa.Numeric(18, 2)),
        sa.Column("procurement_method", sa.String(100)),
        sa.Column("location", sa.String(255)),
        sa.Column("sector", sa.String(100)),
        sa.Column("currency", sa.String(10), server_default="BDT"),
    )

    op.create_table(
        "tender_summaries",
        sa.Column("tender_id", pg.UUID(as_uuid=True), sa.ForeignKey("tenders.id"), primary_key=True),
        sa.Column("summary_text", sa.Text, nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("model_version", sa.String(50)),
    )

    # Seed system roles — application code (see modules/companies/models.py
    # SYSTEM_ROLES) assumes these exact names exist.
    roles_table = sa.table("roles", sa.column("id", pg.UUID), sa.column("name", sa.String), sa.column("is_system_role", sa.Boolean))
    op.bulk_insert(
        roles_table,
        [{"id": uuid.uuid4(), "name": name, "is_system_role": True} for name in SYSTEM_ROLES],
    )


def downgrade():
    op.drop_table("tender_summaries")
    op.drop_table("tender_metadata")
    op.drop_table("tenders")
    op.drop_table("company_users")
    op.drop_table("roles")
    op.drop_table("companies")
    op.drop_table("plans")
    op.drop_table("users")
