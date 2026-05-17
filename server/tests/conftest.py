"""
Kelola.AI — Test Configuration (Fixtures)
============================================
File ini menyediakan "fixtures" = setup yang dipakai berulang oleh semua test.

📚 PENJELASAN FIXTURES:
- Fixture = function yang menyiapkan data/resource untuk test
- Setiap test yang butuh database, tinggal tambahkan parameter `db_session`
- pytest otomatis inject fixture yang sesuai berdasarkan nama parameter

🏗️ ARSITEKTUR TEST:
- Kita pakai SQLite async in-memory untuk unit tests (cepat, tanpa Docker)
- Setiap test mendapat database BERSIH (tabel dibuat ulang)
- Ini memastikan test tidak saling mempengaruhi (isolated)

⚠️ KENAPA BUKAN POSTGRESQL UNTUK TEST?
- Unit tests harus CEPAT (<5 detik total)
- SQLite in-memory = instant, tanpa setup
- PostgreSQL-specific features ditest di integration tests (CI pipeline)
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import StaticPool
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.db.base import Base
from app.db.session import get_db
from app.main import app

# Import semua models agar Base.metadata tahu tabel apa saja
from app.models.business import Business          # noqa: F401
from app.models.transaction import Transaction    # noqa: F401
from app.models.product import Product            # noqa: F401
from app.models.inventory import Inventory, InventoryMovement  # noqa: F401
from app.models.chat import ChatHistory            # noqa: F401

# --- SQLite Compatibility for PostgreSQL Types ---
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.sql.elements import TextClause

@compiles(JSONB, "sqlite")
def compile_jsonb(type_, compiler, **kw):
    """Compile PostgreSQL JSONB to SQLite JSON."""
    return "JSON"

@compiles(UUID, "sqlite")
def compile_uuid(type_, compiler, **kw):
    """Compile PostgreSQL UUID to SQLite VARCHAR."""
    return "VARCHAR(36)"

@compiles(TextClause, "sqlite")
def compile_textclause(element, compiler, **kw):
    """Replace PostgreSQL specific raw text clauses with SQLite equivalents."""
    text = element.text
    if text == "'{}'::jsonb":
        return "'{}'"
    if text == "gen_random_uuid()":
        # SQLite approximation of UUID, wrapped in () for default expression parsing
        return "(lower(hex(randomblob(16))))"
    if text == "NOW()":
        return "CURRENT_TIMESTAMP"
    return text



# ─── Test Database Engine (SQLite in-memory) ──────────────
# StaticPool = satu koneksi yang dipakai ulang (SQLite butuh ini untuk in-memory)
TEST_ENGINE = create_async_engine(
    "sqlite+aiosqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestSessionLocal = async_sessionmaker(
    TEST_ENGINE,
    class_=AsyncSession,
    expire_on_commit=False,
)


# ─── Fixed UUIDs untuk konsistensi test ───────────────────
# Pakai UUID tetap agar test results predictable
TEST_BUSINESS_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")
TEST_USER_ID = uuid.UUID("22222222-2222-2222-2222-222222222222")
TEST_PRODUCT_ID = uuid.UUID("33333333-3333-3333-3333-333333333333")
OTHER_BUSINESS_ID = uuid.UUID("99999999-9999-9999-9999-999999999999")


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """
    Auto-fixture: buat ulang semua tabel sebelum SETIAP test.
    
    📚 PENJELASAN:
    - `autouse=True` = otomatis jalan untuk setiap test tanpa perlu di-import
    - create_all → jalankan test → drop_all
    - Ini menjamin setiap test mulai dari keadaan BERSIH
    """
    async with TEST_ENGINE.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with TEST_ENGINE.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Fixture: menyediakan database session untuk test.
    
    📚 CARA PAKAI:
    ```python
    async def test_something(db_session):
        result = await some_service.do_thing(db_session, ...)
        assert result is not None
    ```
    """
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def seeded_db(db_session: AsyncSession) -> AsyncSession:
    """
    Fixture: database dengan data awal (1 business, 1 product).
    
    📚 PENJELASAN:
    Banyak test butuh business dan product yang sudah ada di DB.
    Fixture ini menyiapkan itu agar tidak perlu ditulis berulang.
    """
    # Create test business
    business = Business(
        id=TEST_BUSINESS_ID,
        name="Warung Test",
        business_type="fnb",
        owner_id=TEST_USER_ID,
    )
    db_session.add(business)

    # Create test product
    product = Product(
        id=TEST_PRODUCT_ID,
        business_id=TEST_BUSINESS_ID,
        name="Ayam Goreng",
        sku="AG-001",
        category="Makanan",
        sell_price=Decimal("25000.00"),
        cost_price=Decimal("15000.00"),
        unit="porsi",
    )
    db_session.add(product)

    await db_session.commit()
    return db_session


@pytest_asyncio.fixture
async def async_client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Fixture: HTTP test client untuk integration tests.
    
    📚 PENJELASAN:
    - Override `get_db` dependency agar pakai test database
    - AsyncClient dari httpx = seperti browser yang call API kita
    - Setiap request langsung ke app tanpa network (in-process)
    """
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    
    app.dependency_overrides.clear()
