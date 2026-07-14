import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool

# Make apps/api importable so `from core.database import Base` etc. resolve.
sys.path.append(str(Path(__file__).resolve().parents[2] / "apps" / "api"))

from core.config import settings  # noqa: E402
from core.database import Base  # noqa: E402

# Import all models so they register on Base.metadata for autogenerate.
from modules.auth.models import User  # noqa: E402,F401
from modules.companies.models import Company, CompanyUser, Role  # noqa: E402,F401
from modules.tenders.models import Tender, TenderMetadata, TenderSummary  # noqa: E402,F401

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL_SYNC)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = engine_from_config(config.get_section(config.config_ini_section), poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
