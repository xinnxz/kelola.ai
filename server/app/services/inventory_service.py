"""
Kelola.AI — Inventory Service
================================
Business logic layer untuk manajemen stok dan pergerakan inventori.

📚 PENJELASAN:
InventoryService mengelola dua entitas yang saling terkait:
1. Inventory — snapshot stok terkini per produk
2. InventoryMovement — audit trail setiap perubahan stok

🔄 FLOW OPERASI:
- Stok masuk (in): quantity bertambah + catat movement
- Stok keluar (out): quantity berkurang + catat movement + cek sufficient
- Adjustment: koreksi ± + catat movement

🔒 MULTI-TENANCY:
Semua method menerima `business_id` — setiap query WAJIB di-filter.

🤖 AI-READY:
- low stock detection → AI agent bisa alert user
- movement history → AI bisa prediksi demand
- stock value calculation → bagian dari financial reporting
"""

import uuid
import math
from decimal import Decimal
from sqlalchemy import select, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.inventory import Inventory, InventoryMovement
from app.models.product import Product
from app.schemas.inventory import (
    StockInitializeRequest,
    StockAdjustRequest,
    InventoryResponse,
    InventoryListResponse,
    InventoryMovementResponse,
    MovementListResponse,
    InventorySummary,
)


class InventoryService:
    """
    Service class untuk operasi inventory.
    
    📚 DESIGN DECISIONS:
    1. Setiap perubahan stok WAJIB dicatat di InventoryMovement
       (audit trail — tidak boleh ada perubahan stok tanpa log)
    2. Stock-out validation — tidak boleh keluar lebih dari yang ada
    3. Inventory dan Product terpisah karena:
       - Produk bisa ada tanpa stok (jasa, pre-order)
       - Satu produk bisa punya stok di beberapa lokasi (future)
    """

    @staticmethod
    async def initialize_stock(
        db: AsyncSession,
        business_id: uuid.UUID,
        data: StockInitializeRequest,
    ) -> Inventory:
        """
        Inisialisasi stok pertama kali untuk sebuah produk.
        
        📚 FLOW:
        1. Cek produk ada dan milik bisnis ini
        2. Cek belum ada inventory record untuk produk ini
        3. Buat Inventory record baru
        4. Catat sebagai movement tipe 'in' (initial stock)
        
        Raises:
            ValueError: Jika produk tidak ditemukan atau stok sudah diinisialisasi
        """
        # Cek produk exists dan milik bisnis ini
        product_result = await db.execute(
            select(Product).where(
                and_(
                    Product.id == data.product_id,
                    Product.business_id == business_id,
                )
            )
        )
        product = product_result.scalar_one_or_none()
        if not product:
            raise ValueError("Produk tidak ditemukan atau bukan milik bisnis Anda.")
        
        # Cek belum ada inventory record
        existing = await db.execute(
            select(Inventory).where(
                and_(
                    Inventory.product_id == data.product_id,
                    Inventory.business_id == business_id,
                )
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError(
                f"Stok untuk produk '{product.name}' sudah diinisialisasi. "
                f"Gunakan adjust_stock() untuk mengubah stok."
            )
        
        # Buat inventory record
        inventory = Inventory(
            business_id=business_id,
            product_id=data.product_id,
            quantity=data.quantity,
            min_threshold=data.min_threshold,
            location=data.location,
        )
        db.add(inventory)
        
        # Catat initial stock sebagai movement
        if data.quantity > 0:
            movement = InventoryMovement(
                business_id=business_id,
                product_id=data.product_id,
                type="in",
                quantity=data.quantity,
                reference="Initial stock",
            )
            db.add(movement)
        
        await db.commit()
        await db.refresh(inventory)
        
        return inventory

    @staticmethod
    async def adjust_stock(
        db: AsyncSession,
        business_id: uuid.UUID,
        data: StockAdjustRequest,
    ) -> Inventory:
        """
        Tambah/kurang/koreksi stok produk.
        
        📚 TIPE ADJUSTMENT:
        - 'in': Stok masuk → quantity += data.quantity
        - 'out': Stok keluar → quantity -= data.quantity (HARUS cukup!)
        - 'adjustment': Koreksi → quantity += data.quantity (bisa negatif)
        
        🔒 VALIDASI:
        - Stok out tidak boleh melebihi stok yang ada (prevent negatif)
        - Tipe harus salah satu: 'in', 'out', 'adjustment'
        
        Raises:
            ValueError: Jika stok tidak cukup, tipe invalid, atau inventory belum ada
        """
        # Validasi tipe
        normalized_type = data.type.strip().lower()
        valid_types = {"in", "out", "adjustment"}
        if normalized_type not in valid_types:
            raise ValueError(f"Tipe movement harus salah satu dari: {valid_types}")
        
        # Cari inventory record
        result = await db.execute(
            select(Inventory).where(
                and_(
                    Inventory.product_id == data.product_id,
                    Inventory.business_id == business_id,
                )
            )
        )
        inventory = result.scalar_one_or_none()
        if not inventory:
            raise ValueError(
                "Inventory belum diinisialisasi untuk produk ini. "
                "Gunakan initialize_stock() terlebih dahulu."
            )
        
        # Hitung quantity baru berdasarkan tipe
        if normalized_type == "in":
            inventory.quantity += data.quantity
        elif normalized_type == "out":
            if inventory.quantity < data.quantity:
                raise ValueError(
                    f"Stok tidak cukup! Stok saat ini: {inventory.quantity}, "
                    f"diminta keluar: {data.quantity}"
                )
            inventory.quantity -= data.quantity
        elif normalized_type == "adjustment":
            new_qty = inventory.quantity + data.quantity
            if new_qty < 0:
                raise ValueError(
                    f"Adjustment akan membuat stok negatif! "
                    f"Stok saat ini: {inventory.quantity}, adjustment: {data.quantity}"
                )
            inventory.quantity = new_qty
        
        # Catat movement (audit trail)
        movement = InventoryMovement(
            business_id=business_id,
            product_id=data.product_id,
            type=normalized_type,
            quantity=data.quantity,
            reference=data.reference,
        )
        db.add(movement)
        
        await db.commit()
        await db.refresh(inventory)
        
        return inventory

    @staticmethod
    async def get_inventory(
        db: AsyncSession,
        business_id: uuid.UUID,
        product_id: uuid.UUID,
    ) -> Inventory | None:
        """Ambil stok satu produk."""
        result = await db.execute(
            select(Inventory).where(
                and_(
                    Inventory.product_id == product_id,
                    Inventory.business_id == business_id,
                )
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def list_inventory(
        db: AsyncSession,
        business_id: uuid.UUID,
        page: int = 1,
        limit: int = 20,
        low_stock_only: bool = False,
    ) -> InventoryListResponse:
        """
        List semua stok per bisnis dengan pagination.
        
        📚 PARAMETER:
        - low_stock_only: jika True, hanya tampilkan produk yang stoknya
          di bawah min_threshold (untuk alert dashboard)
        """
        base_filter = [Inventory.business_id == business_id]
        
        if low_stock_only:
            # Filter: quantity < min_threshold DAN min_threshold is not None
            base_filter.append(Inventory.min_threshold.isnot(None))
            base_filter.append(Inventory.quantity < Inventory.min_threshold)
        
        # Count total
        count_query = select(func.count(Inventory.id)).where(and_(*base_filter))
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Main query
        offset = (page - 1) * limit
        query = (
            select(Inventory)
            .where(and_(*base_filter))
            .order_by(Inventory.quantity.asc())  # Stok paling sedikit dulu
            .limit(limit)
            .offset(offset)
        )
        
        result = await db.execute(query)
        items = result.scalars().all()
        
        return InventoryListResponse(
            items=[InventoryResponse.model_validate(i) for i in items],
            total=total,
            page=page,
            limit=limit,
            total_pages=math.ceil(total / limit) if total > 0 else 0,
        )

    @staticmethod
    async def get_movements(
        db: AsyncSession,
        business_id: uuid.UUID,
        product_id: uuid.UUID | None = None,
        page: int = 1,
        limit: int = 20,
    ) -> MovementListResponse:
        """
        Ambil log pergerakan stok (audit trail).
        
        📚 PENJELASAN:
        - Jika product_id diisi → hanya movement produk tersebut
        - Jika None → semua movement bisnis ini
        - Diurutkan terbaru dulu (desc)
        """
        base_filter = [InventoryMovement.business_id == business_id]
        
        if product_id:
            base_filter.append(InventoryMovement.product_id == product_id)
        
        # Count
        count_query = select(func.count(InventoryMovement.id)).where(
            and_(*base_filter)
        )
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Main query
        offset = (page - 1) * limit
        query = (
            select(InventoryMovement)
            .where(and_(*base_filter))
            .order_by(desc(InventoryMovement.created_at))
            .limit(limit)
            .offset(offset)
        )
        
        result = await db.execute(query)
        movements = result.scalars().all()
        
        return MovementListResponse(
            items=[InventoryMovementResponse.model_validate(m) for m in movements],
            total=total,
            page=page,
            limit=limit,
            total_pages=math.ceil(total / limit) if total > 0 else 0,
        )

    @staticmethod
    async def get_inventory_summary(
        db: AsyncSession,
        business_id: uuid.UUID,
    ) -> InventorySummary:
        """
        Hitung KPI ringkasan inventori.
        
        📚 PENJELASAN:
        - total_products: berapa banyak produk yang punya stok
        - low_stock_count: berapa produk yang stoknya di bawah threshold
        - total_stock_value: estimasi nilai stok (quantity × cost_price)
        
        SQL yang di-generate:
        ```sql
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN quantity < min_threshold THEN 1 ELSE 0 END) as low_stock
        FROM inventory
        WHERE business_id = ?
        ```
        """
        from sqlalchemy import case
        
        # Count total dan low stock
        summary_query = select(
            func.count(Inventory.id).label("total_products"),
            func.coalesce(
                func.sum(
                    case(
                        (
                            and_(
                                Inventory.min_threshold.isnot(None),
                                Inventory.quantity < Inventory.min_threshold,
                            ),
                            1,
                        ),
                        else_=0,
                    )
                ),
                0,
            ).label("low_stock_count"),
        ).where(Inventory.business_id == business_id)
        
        result = await db.execute(summary_query)
        row = result.one()
        
        # Hitung total stock value (quantity × cost_price)
        # Join dengan products untuk dapatkan cost_price
        value_query = select(
            func.coalesce(
                func.sum(Inventory.quantity * Product.cost_price),
                Decimal("0"),
            )
        ).join(
            Product, Inventory.product_id == Product.id
        ).where(
            and_(
                Inventory.business_id == business_id,
                Product.cost_price.isnot(None),
            )
        )
        
        value_result = await db.execute(value_query)
        total_value = value_result.scalar() or Decimal("0")
        
        return InventorySummary(
            total_products=row.total_products,
            low_stock_count=row.low_stock_count,
            total_stock_value=total_value,
        )
