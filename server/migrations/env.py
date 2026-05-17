"""
Kelola.AI — Alembic Environment Configuration
================================================
File ini mengkonfigurasi bagaimana Alembic berinteraksi dengan database.

📚 PENJELASAN:
- Alembic perlu tahu 2 hal:
  1. URL database (dari config.py)
  2. Metadata model (dari Base) — agar bisa auto-detect perubahan schema

- File ini support 2 mode:
  1. Offline mode: generate SQL tanpa koneksi ke DB (untuk review)
  2. Online mode: langsung execute ke DB (normal usage)

🔧 CARA KERJA AUTO-GENERATE:
1. Alembic baca metadata dari Base (semua tabel yang didefinisikan di models/)
2. Alembic baca schema aktual di database
3. Bandingkan → generate migration script untuk menutup gap
"""

import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# Import config untuk ambil DATABASE_URL
from app.core.config import get_settings

# ─── PENTING: Import Base agar Alembic tahu semua tabel ───
# Tanpa import ini, Alembic tidak akan detect tabel apapun!
from app.db.base import Base

# Import SEMUA models agar terdaftar di Base.metadata
# (sama seperti di main.py)
from app.models.business import Business          # noqa: F401
from app.models.transaction import Transaction    # noqa: F401
from app.models.product import Product            # noqa: F401
from app.models.inventory import Inventory, InventoryMovement  # noqa: F401
from app.models.chat import ChatHistory            # noqa: F401

# ─── Alembic Config ───────────────────────────────────────
config = context.config
settings = get_settings()

# Override sqlalchemy.url dari environment (JANGAN hardcode!)
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Setup logging dari alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Target metadata — ini yang Alembic compare dengan DB aktual
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    Offline mode: generate SQL tanpa koneksi ke database.
    
    📚 KAPAN PAKAI:
    - Review migration SQL sebelum apply
    - Generate migration untuk DB yang tidak bisa diakses langsung
    
    Contoh: alembic upgrade head --sql > migration.sql
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """Helper: jalankan migration dengan connection yang sudah ada."""
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """
    Online mode (async): koneksi langsung ke database dan jalankan migration.
    
    📚 PENJELASAN:
    - Kita pakai async engine karena DATABASE_URL menggunakan asyncpg
    - async_engine_from_config membaca URL dari alembic config
    - NullPool = tidak perlu connection pooling untuk migration (one-shot)
    """
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Entry point untuk online migration — wrap async dalam asyncio.run()."""
    asyncio.run(run_async_migrations())


# ─── Pilih mode berdasarkan context ──────────────────────
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
