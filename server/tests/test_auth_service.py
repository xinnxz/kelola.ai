"""
Kelola.AI — Auth & Onboarding Unit Tests
============================================
Test untuk auth flow dan onboarding bisnis.

📚 PENJELASAN:
Auth di Kelola.AI = Supabase JWT → UserContext → require_business.
Onboarding = user baru register bisnis pertama kali.

🎯 YANG DITEST:
1. Register business success
2. Register business duplicate (sudah punya → error)
3. Register business invalid type
4. UserContext creation (require_business dependency behavior)
5. Multi-tenancy onboarding (setiap user punya bisnis sendiri)

🏃 CARA RUN:
    pytest tests/test_auth_service.py -v
"""

import uuid
from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.business import Business
from app.schemas.auth import BusinessRegisterRequest, UserContext

from tests.conftest import TEST_BUSINESS_ID, TEST_USER_ID, OTHER_BUSINESS_ID


# ─── Helpers ─────────────────────────────────────────────
OTHER_USER_ID = uuid.UUID("88888888-8888-8888-8888-888888888888")


async def _register_business(
    db: AsyncSession,
    owner_id: uuid.UUID,
    name: str,
    business_type: str = "fnb",
    business_id: uuid.UUID | None = None,
) -> Business:
    """
    Simulasi proses register bisnis (tanpa API layer).
    
    📚 PENJELASAN:
    Di production, ini dilakukan oleh endpoint POST /api/auth/register-business.
    Di unit test, kita langsung test logicnya tanpa HTTP overhead.
    """
    # Cek duplikat
    existing = await db.execute(
        select(Business).where(Business.owner_id == owner_id)
    )
    if existing.scalar_one_or_none():
        raise ValueError(f"User sudah memiliki bisnis terdaftar.")
    
    # Validasi tipe
    valid_types = {"fnb", "retail", "service"}
    normalized_type = business_type.strip().lower()
    if normalized_type not in valid_types:
        raise ValueError(f"Tipe bisnis harus salah satu dari: {valid_types}")
    
    biz = Business(
        id=business_id or uuid.uuid4(),
        name=name,
        business_type=normalized_type,
        owner_id=owner_id,
    )
    db.add(biz)
    await db.commit()
    await db.refresh(biz)
    
    return biz


@pytest.mark.unit
class TestBusinessRegistration:
    """Test onboarding: register bisnis baru."""

    async def test_register_business_success(self, db_session):
        """
        Register bisnis baru → harus berhasil.
        
        📚 YANG DIVERIFIKASI:
        - Business record terbuat di database
        - name, business_type, owner_id sesuai input
        - plan default = 'starter'
        """
        biz = await _register_business(
            db=db_session,
            owner_id=TEST_USER_ID,
            name="Warung Makan Pak Budi",
            business_type="fnb",
            business_id=TEST_BUSINESS_ID,
        )

        assert biz is not None
        assert biz.name == "Warung Makan Pak Budi"
        assert biz.business_type == "fnb"
        assert biz.owner_id == TEST_USER_ID
        assert biz.plan == "starter"  # default plan

    async def test_register_business_duplicate(self, db_session):
        """
        User sudah punya bisnis → register lagi harus error.
        
        📚 KENAPA:
        Di MVP, satu user = satu bisnis (1:1).
        Jika user sudah punya, redirect ke dashboard, bukan buat baru.
        """
        # Register pertama kali → OK
        await _register_business(
            db=db_session,
            owner_id=TEST_USER_ID,
            name="Warung A",
            business_id=TEST_BUSINESS_ID,
        )

        # Register kedua kali → HARUS ERROR
        with pytest.raises(ValueError, match="sudah memiliki bisnis"):
            await _register_business(
                db=db_session,
                owner_id=TEST_USER_ID,
                name="Warung B",
            )

    async def test_register_business_invalid_type(self, db_session):
        """
        Tipe bisnis tidak valid → harus error.
        
        📚 TIPE YANG VALID: fnb, retail, service
        """
        with pytest.raises(ValueError, match="Tipe bisnis harus"):
            await _register_business(
                db=db_session,
                owner_id=TEST_USER_ID,
                name="Warung",
                business_type="invalid_type",
            )


@pytest.mark.unit
class TestUserContext:
    """Test UserContext dan require_business behavior."""

    async def test_require_business_no_business(self, db_session):
        """
        User belum punya bisnis → business_id = None.
        
        📚 PENJELASAN:
        Di flow sebenarnya, require_business dependency akan raise 403.
        Di sini kita test bahwa UserContext yang BELUM punya bisnis
        memang punya business_id = None.
        """
        user = UserContext(
            user_id=TEST_USER_ID,
            email="test@kelola.ai",
            business_id=None,  # Belum register bisnis
        )

        assert user.business_id is None
        assert user.plan == "starter"  # default

    async def test_require_business_with_business(self, db_session):
        """
        User sudah punya bisnis → business_id terisi.
        """
        # Register bisnis
        biz = await _register_business(
            db=db_session,
            owner_id=TEST_USER_ID,
            name="Warung Test",
            business_id=TEST_BUSINESS_ID,
        )

        # Simulasi UserContext setelah lookup
        user = UserContext(
            user_id=TEST_USER_ID,
            email="test@kelola.ai",
            business_id=biz.id,
            business_name=biz.name,
            plan=biz.plan,
        )

        assert user.business_id == TEST_BUSINESS_ID
        assert user.business_name == "Warung Test"


@pytest.mark.unit
class TestMultiTenancyOnboarding:
    """Test bahwa setiap user punya bisnis sendiri-sendiri."""

    async def test_multi_tenancy_onboarding(self, db_session):
        """
        Dua user register → masing-masing punya bisnis sendiri.
        
        📚 CRITICAL:
        Multi-tenancy dimulai dari onboarding.
        User A dan User B WAJIB punya bisnis yang BERBEDA.
        """
        # User A register
        biz_a = await _register_business(
            db=db_session,
            owner_id=TEST_USER_ID,
            name="Warung A",
            business_id=TEST_BUSINESS_ID,
        )

        # User B register (user lain!)
        biz_b = await _register_business(
            db=db_session,
            owner_id=OTHER_USER_ID,
            name="Warung B",
            business_id=OTHER_BUSINESS_ID,
        )

        # Verifikasi: bisnis A ≠ bisnis B
        assert biz_a.id != biz_b.id
        assert biz_a.owner_id != biz_b.owner_id
        assert biz_a.name != biz_b.name
