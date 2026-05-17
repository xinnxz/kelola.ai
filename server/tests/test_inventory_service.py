"""
Kelola.AI — Inventory Service Unit Tests
============================================
Test untuk InventoryService: manajemen stok dan pergerakan inventori.

📚 PENJELASAN:
InventoryService punya dua tanggung jawab utama:
1. Mengelola stok saat ini (Inventory table)
2. Mencatat setiap pergerakan stok (InventoryMovement table)

🎯 YANG DITEST:
1. Initialize stock (set stok awal)
2. Stock in (beli dari supplier)
3. Stock out (terjual)
4. Stock out insufficient (stok tidak cukup → error)
5. Stock adjustment (koreksi manual)
6. Movement audit trail
7. Low stock detection
8. Multi-tenancy isolation (CRITICAL!)
9. List inventory with products
10. Inventory summary KPI

🏃 CARA RUN:
    pytest tests/test_inventory_service.py -v
"""

import uuid
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.business import Business
from app.models.product import Product
from app.services.inventory_service import InventoryService
from app.schemas.inventory import StockInitializeRequest, StockAdjustRequest

from tests.conftest import (
    TEST_BUSINESS_ID,
    TEST_USER_ID,
    TEST_PRODUCT_ID,
    OTHER_BUSINESS_ID,
)


# ─── Helpers ─────────────────────────────────────────────
async def _create_business(db: AsyncSession, business_id: uuid.UUID, name: str = "Test Biz"):
    """Buat business record."""
    biz = Business(id=business_id, name=name, business_type="fnb", owner_id=TEST_USER_ID)
    db.add(biz)
    await db.commit()


async def _create_product(
    db: AsyncSession,
    business_id: uuid.UUID,
    product_id: uuid.UUID,
    name: str = "Ayam Goreng",
    cost_price: Decimal | None = Decimal("15000.00"),
):
    """Buat product record."""
    product = Product(
        id=product_id,
        business_id=business_id,
        name=name,
        sku=f"SKU-{str(product_id)[:8]}",
        sell_price=Decimal("25000.00"),
        cost_price=cost_price,
        unit="porsi",
    )
    db.add(product)
    await db.commit()


async def _setup_business_with_product(db: AsyncSession):
    """Setup: business + product (sering dipakai di banyak test)."""
    await _create_business(db, TEST_BUSINESS_ID)
    await _create_product(db, TEST_BUSINESS_ID, TEST_PRODUCT_ID)


# ═══════════════════════════════════════════════════════════════
# TEST CLASSES
# ═══════════════════════════════════════════════════════════════

@pytest.mark.unit
class TestInventoryServiceInitialize:
    """Test InventoryService.initialize_stock()"""

    async def test_initialize_stock(self, db_session):
        """
        Inisialisasi stok pertama kali → harus berhasil.
        
        📚 YANG DIVERIFIKASI:
        - Record inventory dibuat dengan quantity yang benar
        - business_id ter-assign
        - min_threshold tersimpan
        """
        await _setup_business_with_product(db_session)

        result = await InventoryService.initialize_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=TEST_PRODUCT_ID,
                quantity=Decimal("100"),
                min_threshold=Decimal("10"),
                location="Gudang Utama",
            ),
        )

        assert result is not None
        assert result.quantity == Decimal("100")
        assert result.min_threshold == Decimal("10")
        assert result.location == "Gudang Utama"
        assert result.business_id == TEST_BUSINESS_ID
        assert result.product_id == TEST_PRODUCT_ID


@pytest.mark.unit
class TestInventoryServiceAdjust:
    """Test InventoryService.adjust_stock()"""

    async def test_stock_in(self, db_session):
        """
        Stok masuk (beli dari supplier) → quantity bertambah.
        
        📚 FLOW:
        1. Initialize stok = 100
        2. Stock in = 50
        3. Expected result = 150
        """
        await _setup_business_with_product(db_session)

        # Initialize dengan 100
        await InventoryService.initialize_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=TEST_PRODUCT_ID,
                quantity=Decimal("100"),
            ),
        )

        # Stock in 50
        result = await InventoryService.adjust_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockAdjustRequest(
                product_id=TEST_PRODUCT_ID,
                type="in",
                quantity=Decimal("50"),
                reference="PO-2026-001",
            ),
        )

        assert result.quantity == Decimal("150")

    async def test_stock_out(self, db_session):
        """
        Stok keluar (terjual) → quantity berkurang.
        
        📚 FLOW:
        1. Initialize stok = 100
        2. Stock out = 30
        3. Expected result = 70
        """
        await _setup_business_with_product(db_session)

        await InventoryService.initialize_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=TEST_PRODUCT_ID,
                quantity=Decimal("100"),
            ),
        )

        result = await InventoryService.adjust_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockAdjustRequest(
                product_id=TEST_PRODUCT_ID,
                type="out",
                quantity=Decimal("30"),
                reference="Invoice #789",
            ),
        )

        assert result.quantity == Decimal("70")

    async def test_stock_out_insufficient(self, db_session):
        """
        Stok keluar melebihi stok → harus raise ValueError.
        
        📚 KENAPA VALIDASI INI PENTING:
        - Stok negatif = data tidak valid
        - Bisa menyebabkan error di laporan dan perhitungan
        - Harus dicegah di service layer (defense in depth)
        """
        await _setup_business_with_product(db_session)

        await InventoryService.initialize_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=TEST_PRODUCT_ID,
                quantity=Decimal("10"),
            ),
        )

        with pytest.raises(ValueError, match="Stok tidak cukup"):
            await InventoryService.adjust_stock(
                db=db_session,
                business_id=TEST_BUSINESS_ID,
                data=StockAdjustRequest(
                    product_id=TEST_PRODUCT_ID,
                    type="out",
                    quantity=Decimal("50"),  # Melebihi stok (10)!
                ),
            )

    async def test_stock_adjustment(self, db_session):
        """
        Koreksi manual (stok opname) → bisa + atau -.
        
        📚 CONTOH REAL:
        1. Stok di sistem: 100
        2. Stok opname fisik: 97 (ada yang hilang/rusak)
        3. Adjustment: -3
        4. Expected: 97
        """
        await _setup_business_with_product(db_session)

        await InventoryService.initialize_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=TEST_PRODUCT_ID,
                quantity=Decimal("100"),
            ),
        )

        result = await InventoryService.adjust_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockAdjustRequest(
                product_id=TEST_PRODUCT_ID,
                type="adjustment",
                quantity=Decimal("-3"),
                reference="Stok Opname Mei 2026",
            ),
        )

        assert result.quantity == Decimal("97")


@pytest.mark.unit
class TestInventoryServiceMovements:
    """Test InventoryService movement audit trail"""

    async def test_movement_trail(self, db_session):
        """
        Setiap perubahan stok harus tercatat di movement log.
        
        📚 FLOW:
        1. Initialize (100) → 1 movement (in, 100)
        2. Stock in (50) → +1 movement (in, 50)
        3. Stock out (20) → +1 movement (out, 20)
        Total: 3 movements
        """
        await _setup_business_with_product(db_session)

        # Initialize 100
        await InventoryService.initialize_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=TEST_PRODUCT_ID,
                quantity=Decimal("100"),
            ),
        )

        # Stock in 50
        await InventoryService.adjust_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockAdjustRequest(
                product_id=TEST_PRODUCT_ID,
                type="in",
                quantity=Decimal("50"),
                reference="PO-001",
            ),
        )

        # Stock out 20
        await InventoryService.adjust_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockAdjustRequest(
                product_id=TEST_PRODUCT_ID,
                type="out",
                quantity=Decimal("20"),
                reference="Sale-001",
            ),
        )

        # Cek movements
        movements = await InventoryService.get_movements(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            product_id=TEST_PRODUCT_ID,
        )

        assert movements.total == 3

    async def test_low_stock_detection(self, db_session):
        """
        Stok di bawah threshold → is_low_stock = True.
        
        📚 PENJELASAN:
        - min_threshold = 20
        - current quantity = 5
        - 5 < 20 → is_low_stock = True → AI alert!
        """
        await _setup_business_with_product(db_session)

        # Initialize dengan threshold 20, tapi stok cuma 5
        await InventoryService.initialize_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=TEST_PRODUCT_ID,
                quantity=Decimal("5"),
                min_threshold=Decimal("20"),
            ),
        )

        # Get inventory dan cek via InventoryResponse
        from app.schemas.inventory import InventoryResponse
        
        inventory = await InventoryService.get_inventory(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            product_id=TEST_PRODUCT_ID,
        )
        
        response = InventoryResponse.model_validate(inventory)
        assert response.is_low_stock is True


@pytest.mark.unit
class TestInventoryServiceMultiTenancy:
    """Test multi-tenancy isolation — CRITICAL SECURITY"""

    async def test_multi_tenancy_isolation(self, db_session):
        """
        Business A tidak bisa lihat/akses inventory Business B.
        
        📚 CRITICAL SECURITY TEST:
        - Multi-tenancy = fondasi keamanan
        - Jika gagal = data breach potential
        """
        # Setup 2 businesses dengan masing-masing produk
        OTHER_PRODUCT_ID = uuid.UUID("44444444-4444-4444-4444-444444444444")
        
        await _create_business(db_session, TEST_BUSINESS_ID, "Warung A")
        await _create_business(db_session, OTHER_BUSINESS_ID, "Warung B")
        await _create_product(db_session, TEST_BUSINESS_ID, TEST_PRODUCT_ID, "Ayam A")
        await _create_product(db_session, OTHER_BUSINESS_ID, OTHER_PRODUCT_ID, "Bakso B")

        # Initialize stok masing-masing
        await InventoryService.initialize_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=TEST_PRODUCT_ID, quantity=Decimal("100")
            ),
        )
        await InventoryService.initialize_stock(
            db=db_session,
            business_id=OTHER_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=OTHER_PRODUCT_ID, quantity=Decimal("200")
            ),
        )

        # Business A → hanya lihat stok A
        result_a = await InventoryService.list_inventory(
            db=db_session, business_id=TEST_BUSINESS_ID
        )
        assert result_a.total == 1
        assert result_a.items[0].product_id == TEST_PRODUCT_ID

        # Business B → hanya lihat stok B
        result_b = await InventoryService.list_inventory(
            db=db_session, business_id=OTHER_BUSINESS_ID
        )
        assert result_b.total == 1
        assert result_b.items[0].product_id == OTHER_PRODUCT_ID


@pytest.mark.unit
class TestInventoryServiceSummary:
    """Test InventoryService.get_inventory_summary()"""

    async def test_inventory_summary(self, db_session):
        """
        Summary harus hitung total products, low stock, dan stock value.
        
        📚 FORMULA:
        - total_products: count semua inventory records
        - low_stock_count: count(quantity < min_threshold)
        - total_stock_value: sum(quantity × cost_price)
        """
        await _setup_business_with_product(db_session)

        # Create produk kedua
        PRODUCT_2_ID = uuid.UUID("55555555-5555-5555-5555-555555555555")
        await _create_product(
            db_session, TEST_BUSINESS_ID, PRODUCT_2_ID, 
            "Es Teh", cost_price=Decimal("3000.00")
        )

        # Initialize stok:
        # - Ayam: 10 pcs @ Rp15.000 = Rp150.000 (low stock, threshold=20)
        # - Es Teh: 50 pcs @ Rp3.000 = Rp150.000 (aman, threshold=10)
        await InventoryService.initialize_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=TEST_PRODUCT_ID,
                quantity=Decimal("10"),
                min_threshold=Decimal("20"),
            ),
        )
        await InventoryService.initialize_stock(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=StockInitializeRequest(
                product_id=PRODUCT_2_ID,
                quantity=Decimal("50"),
                min_threshold=Decimal("10"),
            ),
        )

        summary = await InventoryService.get_inventory_summary(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
        )

        assert summary.total_products == 2
        assert summary.low_stock_count == 1  # Ayam saja
        # Value = (10 × 15000) + (50 × 3000) = 150000 + 150000 = 300000
        assert summary.total_stock_value == Decimal("300000.00")
