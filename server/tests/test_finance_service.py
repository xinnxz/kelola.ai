"""
Kelola.AI — Finance Service Unit Tests
==========================================
Test untuk FinanceService: business logic keuangan.

📚 PENJELASAN:
- Unit tests = test LOGIC saja, tanpa HTTP
- Kita test FinanceService langsung dengan database session
- Setiap test isolated: database bersih setiap kali

🎯 YANG DITEST:
1. Create transaction (income & expense)
2. List transactions (pagination, filter)
3. Multi-tenancy isolation (business A tidak bisa lihat data business B)
4. Update transaction (partial update)
5. Delete transaction
6. Financial summary (aggregasi income/expense)

🏃 CARA RUN:
    pytest tests/test_finance_service.py -v
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.business import Business
from app.models.transaction import Transaction
from app.services.finance_service import FinanceService
from app.schemas.finance import TransactionCreate, TransactionUpdate

from tests.conftest import TEST_BUSINESS_ID, TEST_USER_ID, OTHER_BUSINESS_ID


# ─── Helper: buat business di DB ──────────────────────────
async def _create_business(db: AsyncSession, business_id: uuid.UUID, name: str = "Test Biz"):
    """Helper untuk buat business record (dibutuhkan oleh foreign key)."""
    biz = Business(id=business_id, name=name, business_type="fnb", owner_id=TEST_USER_ID)
    db.add(biz)
    await db.commit()


@pytest.mark.unit
class TestFinanceServiceCreate:
    """Test FinanceService.create_transaction()"""

    async def test_create_income_transaction(self, db_session):
        """
        Buat transaksi income → harus tersimpan dengan benar.
        
        📚 YANG DIVERIFIKASI:
        - Transaction tersimpan di DB
        - Semua field sesuai input
        - business_id ter-assign
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        data = TransactionCreate(
            type="INCOME",
            amount=Decimal("150000.00"),
            category="Penjualan",
            description="Jual ayam goreng 6 porsi",
        )

        result = await FinanceService.create_transaction(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=data,
        )

        assert result is not None
        # Service normalizes type to lowercase
        assert result.type == "income"
        assert result.amount == Decimal("150000.00")
        assert result.category == "Penjualan"
        assert result.business_id == TEST_BUSINESS_ID

    async def test_create_expense_transaction(self, db_session):
        """Buat transaksi expense → field type harus EXPENSE."""
        await _create_business(db_session, TEST_BUSINESS_ID)

        data = TransactionCreate(
            type="EXPENSE",
            amount=Decimal("75000.00"),
            category="Bahan Baku",
            description="Beli ayam 5kg",
        )

        result = await FinanceService.create_transaction(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=data,
        )

        # Service normalizes type to lowercase
        assert result.type == "expense"
        assert result.amount == Decimal("75000.00")


@pytest.mark.unit
class TestFinanceServiceRead:
    """Test FinanceService.get_transactions() dan get_transaction()"""

    async def test_get_transactions_empty(self, db_session):
        """
        Business baru tanpa transaksi → harus return list kosong, bukan error.
        
        📚 KENAPA INI PENTING:
        - User baru sign up belum punya transaksi
        - API harus return empty list, bukan 404
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        result = await FinanceService.list_transactions(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
        )

        # list_transactions returns TransactionListResponse object, not dict
        assert result.items == []
        assert result.total == 0

    async def test_get_transactions_returns_data(self, db_session):
        """Setelah create 2 transaksi → list harus return 2 items."""
        await _create_business(db_session, TEST_BUSINESS_ID)

        # Create 2 transactions
        for i in range(2):
            await FinanceService.create_transaction(
                db=db_session,
                business_id=TEST_BUSINESS_ID,
                data=TransactionCreate(
                    type="INCOME",
                    amount=Decimal(f"{(i + 1) * 50000}"),
                    category="Test",
                ),
            )

        result = await FinanceService.list_transactions(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
        )

        assert result.total == 2
        assert len(result.items) == 2

    async def test_multi_tenancy_isolation(self, db_session):
        """
        Business A tidak bisa lihat transaksi Business B.
        
        📚 INI TEST PALING CRITICAL:
        - Multi-tenancy = fondasi keamanan Kelola.AI
        - Jika test ini gagal = data breach potential
        - Business A query → hanya dapat data A, BUKAN data B
        """
        await _create_business(db_session, TEST_BUSINESS_ID, "Warung A")
        await _create_business(db_session, OTHER_BUSINESS_ID, "Warung B")

        # Create transaction untuk Business A
        await FinanceService.create_transaction(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=TransactionCreate(type="INCOME", amount=Decimal("100000")),
        )

        # Create transaction untuk Business B
        await FinanceService.create_transaction(
            db=db_session,
            business_id=OTHER_BUSINESS_ID,
            data=TransactionCreate(type="EXPENSE", amount=Decimal("200000")),
        )

        # Business A query → hanya dapat 1 (milik A)
        result_a = await FinanceService.list_transactions(
            db=db_session, business_id=TEST_BUSINESS_ID
        )
        assert result_a.total == 1
        assert result_a.items[0].business_id == TEST_BUSINESS_ID

        # Business B query → hanya dapat 1 (milik B)
        result_b = await FinanceService.list_transactions(
            db=db_session, business_id=OTHER_BUSINESS_ID
        )
        assert result_b.total == 1
        assert result_b.items[0].business_id == OTHER_BUSINESS_ID


@pytest.mark.unit
class TestFinanceServiceUpdate:
    """Test FinanceService.update_transaction()"""

    async def test_update_transaction_partial(self, db_session):
        """
        Update sebagian field → field lain tidak berubah.
        
        📚 PENJELASAN PATCH SEMANTICS:
        - PATCH = update hanya field yang dikirim
        - Field yang tidak dikirim tetap seperti semula
        - Ini berbeda dari PUT yang replace seluruh resource
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        trx = await FinanceService.create_transaction(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=TransactionCreate(
                type="INCOME",
                amount=Decimal("100000"),
                category="Penjualan",
                description="Original description",
            ),
        )

        updated = await FinanceService.update_transaction(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            transaction_id=trx.id,
            data=TransactionUpdate(description="Updated description"),
        )

        assert updated.description == "Updated description"
        # Field lain tidak berubah
        assert updated.amount == Decimal("100000")
        assert updated.category == "Penjualan"


@pytest.mark.unit
class TestFinanceServiceDelete:
    """Test FinanceService.delete_transaction()"""

    async def test_delete_transaction(self, db_session):
        """Delete transaksi → tidak muncul lagi di list."""
        await _create_business(db_session, TEST_BUSINESS_ID)

        trx = await FinanceService.create_transaction(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=TransactionCreate(type="INCOME", amount=Decimal("50000")),
        )

        # Delete
        await FinanceService.delete_transaction(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            transaction_id=trx.id,
        )

        # Verify hilang dari list
        result = await FinanceService.list_transactions(
            db=db_session, business_id=TEST_BUSINESS_ID
        )
        assert result.total == 0


@pytest.mark.unit
class TestFinanceServiceSummary:
    """Test FinanceService.get_summary()"""

    async def test_summary_calculates_correctly(self, db_session):
        """
        Summary harus hitung total income, expense, dan profit dengan benar.
        
        📚 FORMULA:
        - total_income = sum of all INCOME transactions
        - total_expense = sum of all EXPENSE transactions  
        - net_profit = total_income - total_expense
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        # Income: 100k + 200k = 300k
        await FinanceService.create_transaction(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=TransactionCreate(type="INCOME", amount=Decimal("100000")),
        )
        await FinanceService.create_transaction(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=TransactionCreate(type="INCOME", amount=Decimal("200000")),
        )

        # Expense: 50k
        await FinanceService.create_transaction(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=TransactionCreate(type="EXPENSE", amount=Decimal("50000")),
        )

        summary = await FinanceService.get_financial_summary(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
        )

        # FinancialSummary schema uses: total_revenue, total_expense, profit
        assert summary.total_revenue == Decimal("300000")
        assert summary.total_expense == Decimal("50000")
        assert summary.profit == Decimal("250000")
