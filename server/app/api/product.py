"""
Kelola.AI — Product API Endpoints
====================================

📚 PENJELASAN:
Router ini menyediakan CRUD lengkap untuk manajemen produk/katalog bisnis.

🔐 SEMUA ENDPOINT TERPROTEKSI AUTH:
- require_business → user harus punya bisnis terdaftar
- Data difilter by business_id → user hanya lihat produk sendiri

📋 DAFTAR ENDPOINT:
- POST   /api/products              → Buat produk baru
- GET    /api/products              → List produk (paginated + search)
- GET    /api/products/{id}         → Detail satu produk
- GET    /api/products/sku/{sku}    → Lookup produk by SKU
- PUT    /api/products/{id}         → Update produk
- DELETE /api/products/{id}         → Soft delete produk
"""

import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import require_business, get_db, PaginationParams
from app.schemas.auth import UserContext
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
)
from app.services.product_service import ProductService

router = APIRouter()


# ═══════════════════════════════════════════════════════════════
# PRODUCT CRUD
# ═══════════════════════════════════════════════════════════════

@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Buat produk baru",
)
async def create_product(
    data: ProductCreate,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Tambahkan produk baru ke katalog bisnis."""
    try:
        product = await ProductService.create_product(
            db=db, business_id=user.business_id, data=data  # type: ignore
        )
        return ProductResponse.model_validate(product)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e)
        )


@router.get(
    "/",
    response_model=ProductListResponse,
    summary="List produk (paginated + search)",
)
async def list_products(
    user: UserContext = Depends(require_business),
    pagination: PaginationParams = Depends(),
    category: str | None = Query(None, description="Filter kategori"),
    is_active: bool | None = Query(None, description="Filter status aktif"),
    search: str | None = Query(None, description="Cari di nama/SKU"),
    db: AsyncSession = Depends(get_db),
):
    """Ambil daftar produk dengan pagination, filter, dan search."""
    return await ProductService.list_products(
        db=db,
        business_id=user.business_id,  # type: ignore
        page=pagination.page,
        limit=pagination.limit,
        sort_by=pagination.sort_by,
        sort_order=pagination.sort_order,
        category=category,
        is_active=is_active,
        search=search,
    )


@router.get(
    "/sku/{sku}",
    response_model=ProductResponse,
    summary="Lookup produk by SKU",
)
async def get_product_by_sku(
    sku: str,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Cari produk berdasarkan SKU (untuk POS/barcode scan)."""
    product = await ProductService.get_product_by_sku(
        db=db, business_id=user.business_id, sku=sku  # type: ignore
    )
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produk dengan SKU '{sku}' tidak ditemukan.",
        )
    return ProductResponse.model_validate(product)


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Detail satu produk",
)
async def get_product(
    product_id: uuid.UUID,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Ambil detail satu produk berdasarkan ID."""
    product = await ProductService.get_product(
        db=db, business_id=user.business_id, product_id=product_id  # type: ignore
    )
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Produk tidak ditemukan."
        )
    return ProductResponse.model_validate(product)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Update produk",
)
async def update_product(
    product_id: uuid.UUID,
    data: ProductUpdate,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Update produk (partial update)."""
    product = await ProductService.update_product(
        db=db, business_id=user.business_id, product_id=product_id, data=data  # type: ignore
    )
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Produk tidak ditemukan."
        )
    return ProductResponse.model_validate(product)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Soft delete produk",
)
async def delete_product(
    product_id: uuid.UUID,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Nonaktifkan produk (soft delete — set is_active=False)."""
    deleted = await ProductService.delete_product(
        db=db, business_id=user.business_id, product_id=product_id  # type: ignore
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Produk tidak ditemukan."
        )
