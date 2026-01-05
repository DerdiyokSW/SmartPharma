# Alembic yapılandırma dosyası

# Bu alembic ortam yapılandırma dosyasıdır
# Bu dosya alembic'in veritabanına nasıl erişeceğini yapılandırır

import logging
import sys
import os
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# Docker ve lokal ortam için dinamik path ayarlama
if os.path.exists('/app'):
    # Docker ortamı
    sys.path.insert(0, '/app')
else:
    # Lokal ortam
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../..'))

# Modelleri target_metadata'ya dahil etmek için import et
try:
    from app.db.database import Base
    from app.db import models
except ImportError as e:
    logger.error(f"Import hatası: {e}")
    raise

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

logger = logging.getLogger('alembic.env')

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Migration'ları 'offline' modda çalıştır."""
    from app.core.config import settings
    
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = settings.DATABASE_URL

    context.configure(
        url=configuration["sqlalchemy.url"],
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Migration'ları 'online' modda çalıştır."""
    from app.core.config import settings
    
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = settings.DATABASE_URL

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
