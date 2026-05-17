"""
Kelola.AI — Inventory API Endpoints
======================================

📚 PENJELASAN:
Router ini menyediakan manajemen stok dan inventory movement tracking.

🔐 SEMUA ENDPOINT TERPROTEKSI AUTH:
- require_business → user harus punya bisnis terdaftar
- Data difilter by business_id → isolasi multi-tenancy

📋 DAFTAR ENDPOINT:
- POST   /api/inventory/init              → Inisialisasi stok produk
- POST   /api/inventory/stock-in          → Catat barang masuk
- POST   /api/inventory/stock-out         → Catat barang keluar
- POST   /api/inventory/adjust            → Adjustment stok (koreksi manual)
- GET    /api/inventory/{product_id}      → Detail stok satu produk
- GET    /api/inventory/                  → List semua stok (paginated)
- GET    /api/inventory/{product_id}/movements → Audit trail pergerakan stok
- GET    /api/inventory/summary           → KPI ringkasan inventory
"""

import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import require_business, get_db, PaginationParams
from app.schemas.auth import UserContext
from app.schemas.inventory import (
    StockInitializeRequest,
    StockAdjustRequest,
    InventoryResponse,
    InventoryListResponse,
    InventoryMovementResponse,
    InventorySummary,
)
from app.services.inventory_service import InventoryService

router = APIRouter()


# ═══════════════════════════════════════════════════════════════
# STOCK LIFECYCLE
# ═══════════════════════════════════════════════════════════════

@router.post(
    "/init",
    response_model=InventoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Inisialisasi stok produk",
)
async def init_stock(
    data: StockInitializeRequest,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """
    Set stok awal untuk produk yang belum punya inventory record.
    
    📚 PENJELASAN:
    Dipanggil sekali saat produk baru dibuat atau saat migrasi data.
    Jika produk sudah punya stok → error (gunakan stock-in/adjust).
    """
    try:
        inv = await InventoryService.init_stock(
            db=db, business_id=user.business_id,  # type: ignore
            product_id=data.product_id, quantity=data.quantity,
        )
        return InventoryResponse.model_validate(inv)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e)
        )


@router.post(
    "/stock-in",
    response_model=InventoryResponse,
    summary="Catat barang masuk",
)
async def stock_in(
    data: StockAdjustRequest,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Tambah stok (pembelian, return dari customer, dll)."""
    try:
        inv = await InventoryService.stock_in(
            db=db, business_id=user.business_id,  # type: ignore
            product_id=data.product_id, quantity=data.quantity,
            reference=data.reference,
        )
        return InventoryResponse.model_validate(inv)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e)
        )


@router.post(
    "/stock-out",
    response_model=InventoryResponse,
    summary="Catat barang keluar",
)
async def stock_out(
    data: StockAdjustRequest,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Kurangi stok (penjualan, rusak, expired, dll)."""
    try:
        inv = await InventoryService.stock_out(
            db=db, business_id=user.business_id,  # type: ignore
            product_id=data.product_id, quantity=data.quantity,
            reference=data.reference,
        )
        return InventoryResponse.model_validate(inv)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e)
        )


@router.post(
    "/adjust",
    response_model=InventoryResponse,
    summary="Adjustment stok manual",
)
async def adjust_stock(
    data: StockAdjustRequest,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """
    Koreksi manual stok setelah stock opname.
    Quantity bisa positif (tambah) atau negatif (kurang).
    """
    try:
        inv = await InventoryService.adjust_stock(
            db=db, business_id=user.business_id,  # type: ignore
            product_id=data.product_id, quantity=data.quantity,
            reference=data.reference or "stock_opname",
        )
        return InventoryResponse.model_validate(inv)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e)
        )


# ═══════════════════════════════════════════════════════════════
# STOCK QUERIES
# ═══════════════════════════════════════════════════════════════

@router.get(
    "/summary",
    response_model=InventorySummary,
    summary="KPI ringkasan inventory",
)
async def get_inventory_summary(
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Hitung total produk, stok, dan low-stock alert count."""
    return await InventoryService.get_summary(
        db=db, business_id=user.business_id  # type: ignore
    )


@router.get(
    "/{product_id}",
    response_model=InventoryResponse,
    summary="Detail stok satu produk",
)
async def get_inventory(
    product_id: uuid.UUID,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Ambil detail stok satu produk."""
    inv = await InventoryService.get_stock(
        db=db, business_id=user.business_id, product_id=product_id  # type: ignore
    )
    if not inv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stok produk tidak ditemukan.",
        )
    return InventoryResponse.model_validate(inv)


@router.get(
    "/{product_id}/movements",
    summary="Audit trail pergerakan stok",
)
async def get_movements(
    product_id: uuid.UUID,
    user: UserContext = Depends(require_business),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """Lihat riwayat pergerakan stok (in/out/adjust) untuk satu produk."""
    movements = await InventoryService.get_movements(
        db=db, business_id=user.business_id,  # type: ignore
        product_id=product_id, limit=limit,
    )
    return {"items": [InventoryMovementResponse.model_validate(m) for m in movements]}
