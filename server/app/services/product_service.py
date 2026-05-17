"""
Kelola.AI — Product Service
==============================
Business logic layer untuk manajemen produk/katalog bisnis.

📚 PENJELASAN:
ProductService mengelola CRUD produk dan operasi terkait:
- Create/Read/Update/Delete produk
- SKU lookup (untuk POS dan inventory)
- Soft delete (produk nonaktif tetap ada di history)

🔒 MULTI-TENANCY:
Semua method menerima `business_id` — setiap query WAJIB di-filter
agar data bisnis satu tidak bocor ke bisnis lain.

🏗️ PATTERN:
Mengikuti pola yang sama dengan FinanceService:
- Semua method adalah @staticmethod (stateless)
- Menerima db session + business_id
- Return Pydantic-compatible objects
"""

import uuid
import math
from sqlalchemy import select, func, and_, desc, asc, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
)


class ProductService:
    """
    Service class untuk operasi produk.
    
    📚 DESIGN DECISIONS:
    1. Soft delete — produk yang dihapus di-set is_active=False,
       bukan di-DELETE dari DB. Kenapa?
       - Transaksi historis masih referensi ke produk ini
       - Inventory movement masih perlu data produk
       - Bisa di-restore kalau salah hapus
       
    2. SKU uniqueness per business — dua bisnis berbeda boleh
       pakai SKU yang sama ("AG-001"), tapi dalam satu bisnis
       SKU harus unik.
    """

    @staticmethod
    async def create_product(
        db: AsyncSession,
        business_id: uuid.UUID,
        data: ProductCreate,
    ) -> Product:
        """
        Buat produk baru.
        
        📚 FLOW:
        1. Validasi SKU unik (jika diberikan)
        2. Buat object Product dengan business_id dari JWT
        3. Simpan ke database
        4. Return product yang sudah punya ID
        
        🔒 SECURITY:
        business_id HARUS dari JWT token, BUKAN dari request body.
        Ini mencegah user membuat produk di bisnis orang lain.
        
        Raises:
            ValueError: Jika SKU sudah digunakan oleh produk lain di bisnis ini
        """
        # Validasi SKU unik per bisnis (jika SKU diisi)
        if data.sku:
            existing = await ProductService.get_product_by_sku(
                db, business_id, data.sku
            )
            if existing:
                raise ValueError(
                    f"SKU '{data.sku}' sudah digunakan oleh produk '{existing.name}'. "
                    f"Gunakan SKU yang berbeda."
                )
        
        product = Product(
            business_id=business_id,
            name=data.name,
            sku=data.sku,
            category=data.category,
            sell_price=data.sell_price,
            cost_price=data.cost_price,
            unit=data.unit,
        )
        
        db.add(product)
        await db.commit()
        await db.refresh(product)
        
        return product

    @staticmethod
    async def get_product(
        db: AsyncSession,
        business_id: uuid.UUID,
        product_id: uuid.UUID,
    ) -> Product | None:
        """
        Ambil satu produk berdasarkan ID.
        
        📚 SECURITY (IDOR Prevention):
        Filter by KEDUA field: product_id DAN business_id.
        Tanpa filter business_id, user bisa akses produk bisnis lain
        hanya dengan menebak UUID.
        """
        result = await db.execute(
            select(Product).where(
                and_(
                    Product.id == product_id,
                    Product.business_id == business_id,
                )
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_product_by_sku(
        db: AsyncSession,
        business_id: uuid.UUID,
        sku: str,
    ) -> Product | None:
        """
        Cari produk berdasarkan SKU.
        
        📚 USE CASE:
        - POS (Point of Sale): scan barcode → lookup SKU → tampilkan produk
        - Inventory: input stok by SKU
        - Import data: mapping dari spreadsheet
        
        SKU bersifat case-sensitive: "AG-001" ≠ "ag-001"
        """
        result = await db.execute(
            select(Product).where(
                and_(
                    Product.sku == sku,
                    Product.business_id == business_id,
                )
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def list_products(
        db: AsyncSession,
        business_id: uuid.UUID,
        page: int = 1,
        limit: int = 20,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        category: str | None = None,
        is_active: bool | None = None,
        search: str | None = None,
    ) -> ProductListResponse:
        """
        List produk dengan pagination, filter, dan search.
        
        📚 PENJELASAN PARAMETER:
        - category: filter per kategori ("makanan", "minuman")
        - is_active: filter status aktif (True=aktif, False=nonaktif, None=semua)
        - search: pencarian di nama DAN SKU (partial match)
        
        📊 CONTOH URL:
        GET /api/products?page=1&limit=10&category=makanan&search=goreng
        → Cari produk makanan yang namanya mengandung "goreng"
        """
        # Base filter — selalu filter by business_id (WAJIB!)
        base_filter = [Product.business_id == business_id]
        
        # Conditional filters
        if category:
            base_filter.append(Product.category == category)
        if is_active is not None:
            base_filter.append(Product.is_active == is_active)
        if search:
            # Search di nama ATAU SKU (case-insensitive via ilike)
            search_pattern = f"%{search}%"
            base_filter.append(
                or_(
                    Product.name.ilike(search_pattern),
                    Product.sku.ilike(search_pattern),
                )
            )
        
        # Count total
        count_query = select(func.count(Product.id)).where(and_(*base_filter))
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Determine sort column & direction
        sort_column = getattr(Product, sort_by, Product.created_at)
        order = desc(sort_column) if sort_order == "desc" else asc(sort_column)
        
        # Main query with pagination
        offset = (page - 1) * limit
        query = (
            select(Product)
            .where(and_(*base_filter))
            .order_by(order)
            .limit(limit)
            .offset(offset)
        )
        
        result = await db.execute(query)
        products = result.scalars().all()
        
        return ProductListResponse(
            items=[ProductResponse.model_validate(p) for p in products],
            total=total,
            page=page,
            limit=limit,
            total_pages=math.ceil(total / limit) if total > 0 else 0,
        )

    @staticmethod
    async def update_product(
        db: AsyncSession,
        business_id: uuid.UUID,
        product_id: uuid.UUID,
        data: ProductUpdate,
    ) -> Product | None:
        """
        Update produk (partial update — hanya field yang dikirim).
        
        📚 PENJELASAN:
        `data.model_dump(exclude_unset=True)` hanya return field yang
        BENAR-BENAR dikirim oleh client. Field yang tidak dikirim
        tidak akan diubah (PATCH semantics).
        
        Contoh:
        - Client kirim: {"sell_price": 30000}
        - model_dump → {"sell_price": 30000}
        - Hanya sell_price yang berubah, field lain tetap
        """
        product = await ProductService.get_product(db, business_id, product_id)
        if not product:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)
        
        await db.commit()
        await db.refresh(product)
        
        return product

    @staticmethod
    async def delete_product(
        db: AsyncSession,
        business_id: uuid.UUID,
        product_id: uuid.UUID,
    ) -> bool:
        """
        Soft delete produk (set is_active=False).
        
        📚 KENAPA SOFT DELETE?
        1. Transaksi historis masih referensi produk ini
        2. Inventory movement log masih perlu data produk
        3. Laporan keuangan butuh nama produk yang sudah discontinued
        4. User bisa re-activate produk jika salah hapus
        
        Return True jika berhasil, False jika produk tidak ditemukan.
        """
        product = await ProductService.get_product(db, business_id, product_id)
        if not product:
            return False
        
        product.is_active = False
        await db.commit()
        
        return True
