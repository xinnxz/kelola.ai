"""
Kelola.AI — Product Service Unit Tests
==========================================
Test untuk ProductService: business logic produk/katalog.

📚 PENJELASAN:
- Unit tests = test LOGIC saja, tanpa HTTP request
- Kita test ProductService langsung dengan database session
- Setiap test isolated: database bersih setiap kali

🎯 YANG DITEST:
1. Create product (basic + dengan pricing)
2. SKU uniqueness validation
3. List products (empty + with data)
4. Multi-tenancy isolation (CRITICAL!)
5. Update product (partial update)
6. Soft delete product

🏃 CARA RUN:
    pytest tests/test_product_service.py -v
"""

import uuid
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.business import Business
from app.services.product_service import ProductService
from app.schemas.product import ProductCreate, ProductUpdate

from tests.conftest import TEST_BUSINESS_ID, TEST_USER_ID, OTHER_BUSINESS_ID


# ─── Helper: buat business di DB ──────────────────────────
async def _create_business(db: AsyncSession, business_id: uuid.UUID, name: str = "Test Biz"):
    """Helper untuk buat business record (dibutuhkan oleh foreign key)."""
    biz = Business(id=business_id, name=name, business_type="fnb", owner_id=TEST_USER_ID)
    db.add(biz)
    await db.commit()


@pytest.mark.unit
class TestProductServiceCreate:
    """Test ProductService.create_product()"""

    async def test_create_product_basic(self, db_session):
        """
        Buat produk dengan data minimal → harus tersimpan.
        
        📚 YANG DIVERIFIKASI:
        - Product tersimpan di DB dengan ID baru
        - Nama produk sesuai input
        - business_id ter-assign dari parameter (bukan request body)
        - Default values: is_active=True, unit="pcs"
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        data = ProductCreate(
            name="Nasi Goreng Special",
            category="makanan",
        )

        result = await ProductService.create_product(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=data,
        )

        assert result is not None
        assert result.name == "Nasi Goreng Special"
        assert result.category == "makanan"
        assert result.business_id == TEST_BUSINESS_ID
        assert result.is_active is True
        assert result.unit == "pcs"  # default value

    async def test_create_product_with_pricing(self, db_session):
        """
        Buat produk dengan harga jual & modal → profit margin bisa dihitung.
        
        📚 PENJELASAN:
        - sell_price = harga jual ke customer
        - cost_price = harga modal/beli
        - Profit margin = (sell - cost) / sell × 100%
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        data = ProductCreate(
            name="Ayam Goreng",
            sku="AG-001",
            category="makanan",
            sell_price=Decimal("25000.00"),
            cost_price=Decimal("15000.00"),
            unit="porsi",
        )

        result = await ProductService.create_product(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=data,
        )

        assert result.sell_price == Decimal("25000.00")
        assert result.cost_price == Decimal("15000.00")
        assert result.sku == "AG-001"
        assert result.unit == "porsi"

    async def test_create_product_duplicate_sku(self, db_session):
        """
        SKU duplikat dalam satu bisnis → harus raise ValueError.
        
        📚 KENAPA SKU HARUS UNIK PER BISNIS:
        - SKU = identifikasi unik produk (seperti nomor KTP produk)
        - Jika duplikat → ambiguitas saat scan barcode / input stok
        - Tapi bisnis BERBEDA boleh pakai SKU yang sama
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        # Create produk pertama dengan SKU "AG-001"
        await ProductService.create_product(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=ProductCreate(name="Ayam Goreng", sku="AG-001"),
        )

        # Create produk kedua dengan SKU yang sama → HARUS ERROR
        with pytest.raises(ValueError, match="SKU 'AG-001' sudah digunakan"):
            await ProductService.create_product(
                db=db_session,
                business_id=TEST_BUSINESS_ID,
                data=ProductCreate(name="Ayam Geprek", sku="AG-001"),
            )


@pytest.mark.unit
class TestProductServiceRead:
    """Test ProductService.list_products() dan get_product()"""

    async def test_list_products_empty(self, db_session):
        """
        Business baru tanpa produk → harus return list kosong.
        
        📚 KENAPA PENTING:
        - User baru sign up belum punya produk
        - API harus return empty list, bukan 404 error
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        result = await ProductService.list_products(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
        )

        assert result.items == []
        assert result.total == 0

    async def test_list_products_with_data(self, db_session):
        """Setelah create 3 produk → list harus return 3 items."""
        await _create_business(db_session, TEST_BUSINESS_ID)

        products = ["Nasi Goreng", "Mie Goreng", "Es Teh"]
        for name in products:
            await ProductService.create_product(
                db=db_session,
                business_id=TEST_BUSINESS_ID,
                data=ProductCreate(name=name, category="makanan"),
            )

        result = await ProductService.list_products(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
        )

        assert result.total == 3
        assert len(result.items) == 3

    async def test_multi_tenancy_isolation(self, db_session):
        """
        Business A tidak bisa lihat produk Business B.
        
        📚 INI TEST PALING CRITICAL:
        - Multi-tenancy = fondasi keamanan Kelola.AI
        - Jika test ini gagal = data breach potential
        - Business A query → hanya dapat data A, BUKAN data B
        """
        await _create_business(db_session, TEST_BUSINESS_ID, "Warung A")
        await _create_business(db_session, OTHER_BUSINESS_ID, "Warung B")

        # Create produk untuk Business A
        await ProductService.create_product(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=ProductCreate(name="Ayam Goreng A"),
        )

        # Create produk untuk Business B
        await ProductService.create_product(
            db=db_session,
            business_id=OTHER_BUSINESS_ID,
            data=ProductCreate(name="Bakso B"),
        )

        # Business A query → hanya dapat 1 (milik A)
        result_a = await ProductService.list_products(
            db=db_session, business_id=TEST_BUSINESS_ID
        )
        assert result_a.total == 1
        assert result_a.items[0].name == "Ayam Goreng A"
        assert result_a.items[0].business_id == TEST_BUSINESS_ID

        # Business B query → hanya dapat 1 (milik B)
        result_b = await ProductService.list_products(
            db=db_session, business_id=OTHER_BUSINESS_ID
        )
        assert result_b.total == 1
        assert result_b.items[0].name == "Bakso B"
        assert result_b.items[0].business_id == OTHER_BUSINESS_ID


@pytest.mark.unit
class TestProductServiceUpdate:
    """Test ProductService.update_product()"""

    async def test_update_product_partial(self, db_session):
        """
        Update sebagian field → field lain tidak berubah.
        
        📚 PATCH SEMANTICS:
        - Hanya field yang dikirim yang berubah
        - Field yang tidak dikirim tetap seperti semula
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        product = await ProductService.create_product(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=ProductCreate(
                name="Ayam Goreng",
                sell_price=Decimal("25000"),
                category="makanan",
            ),
        )

        # Update hanya harga jual
        updated = await ProductService.update_product(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            product_id=product.id,
            data=ProductUpdate(sell_price=Decimal("30000")),
        )

        assert updated.sell_price == Decimal("30000")
        # Field lain tidak berubah
        assert updated.name == "Ayam Goreng"
        assert updated.category == "makanan"


@pytest.mark.unit
class TestProductServiceDelete:
    """Test ProductService.delete_product()"""

    async def test_soft_delete_product(self, db_session):
        """
        Delete produk → is_active menjadi False, bukan dihapus dari DB.
        
        📚 KENAPA SOFT DELETE:
        - Transaksi historis masih referensi produk ini
        - Inventory movement log masih butuh data produk
        - User bisa re-activate jika salah hapus
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        product = await ProductService.create_product(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=ProductCreate(name="Menu Lama"),
        )

        # Soft delete
        deleted = await ProductService.delete_product(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            product_id=product.id,
        )
        assert deleted is True

        # Verify: produk masih ada tapi is_active=False
        product_after = await ProductService.get_product(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            product_id=product.id,
        )
        assert product_after is not None
        assert product_after.is_active is False

        # Verify: list default (is_active=None) masih menampilkan
        # tapi list dengan filter is_active=True tidak menampilkan
        result_active = await ProductService.list_products(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            is_active=True,
        )
        assert result_active.total == 0
