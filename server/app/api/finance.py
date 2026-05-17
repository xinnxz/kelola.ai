"""
Kelola.AI — Finance API Endpoints
====================================

📚 PENJELASAN:
Router ini menyediakan CRUD lengkap untuk transaksi keuangan,
plus endpoint untuk laporan dan ringkasan keuangan.

🔐 SEMUA ENDPOINT TERPROTEKSI AUTH:
- Minimal require_business → user harus punya bisnis terdaftar
- Data difilter otomatis by business_id → user hanya lihat data sendiri

📋 DAFTAR ENDPOINT:
- POST   /api/finance/transactions           → Buat transaksi baru
- GET    /api/finance/transactions           → List transaksi (paginated)
- GET    /api/finance/transactions/{id}      → Detail satu transaksi
- PUT    /api/finance/transactions/{id}      → Update transaksi
- DELETE /api/finance/transactions/{id}      → Hapus transaksi
- GET    /api/finance/summary                → KPI ringkasan keuangan
"""

import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import require_business, get_db, PaginationParams, DateRangeParams
from app.schemas.auth import UserContext
from app.schemas.finance import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse,
    TransactionListResponse,
    FinancialSummary,
)
from app.services.finance_service import FinanceService

router = APIRouter()


# ═══════════════════════════════════════════════════════════════
# TRANSACTION CRUD
# ═══════════════════════════════════════════════════════════════

@router.post(
    "/transactions",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Buat transaksi baru",
)
async def create_transaction(
    data: TransactionCreate,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """
    Buat transaksi keuangan baru (pemasukan atau pengeluaran).
    
    📚 PENJELASAN:
    - `user: UserContext = Depends(require_business)` → otomatis cek:
      1. Token valid? ✅
      2. User punya bisnis? ✅
    - `business_id` diambil dari token, BUKAN dari request body
      (ini penting untuk keamanan multi-tenancy!)
    
    Body example:
    ```json
    {
        "type": "expense",
        "amount": 150000,
        "category": "bahan_baku",
        "description": "Beli ayam 5kg",
        "source": "manual"
    }
    ```
    """
    try:
        transaction = await FinanceService.create_transaction(
            db=db,
            business_id=user.business_id,  # type: ignore — sudah dijamin oleh require_business
            data=data,
        )
        return TransactionResponse.model_validate(transaction)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )


@router.get(
    "/transactions",
    response_model=TransactionListResponse,
    summary="List transaksi (paginated)",
)
async def list_transactions(
    user: UserContext = Depends(require_business),
    pagination: PaginationParams = Depends(),
    dates: DateRangeParams = Depends(),
    category: str | None = Query(None, description="Filter kategori"),
    type: str | None = Query(None, description="Filter tipe: 'income' atau 'expense'"),
    db: AsyncSession = Depends(get_db),
):
    """
    Ambil daftar transaksi dengan pagination dan filter.
    
    📚 PENJELASAN PARAMETER:
    Semua parameter query OPSIONAL:
    - page & limit → pagination (default: page 1, 20 per page)
    - sort_by & sort_order → sorting (default: recorded_at desc = terbaru dulu)
    - category → filter kategori tertentu
    - type → filter income saja atau expense saja
    - date_from & date_to → filter rentang tanggal
    
    Contoh URL:
    GET /api/finance/transactions?page=1&limit=10&type=expense&category=bahan_baku
    """
    return await FinanceService.list_transactions(
        db=db,
        business_id=user.business_id,  # type: ignore
        page=pagination.page,
        limit=pagination.limit,
        sort_by=pagination.sort_by,
        sort_order=pagination.sort_order,
        category=category,
        type_filter=type,
        date_from=dates.date_from,
        date_to=dates.date_to,
    )


@router.get(
    "/transactions/{transaction_id}",
    response_model=TransactionResponse,
    summary="Detail satu transaksi",
)
async def get_transaction(
    transaction_id: uuid.UUID,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """
    Ambil detail satu transaksi berdasarkan ID.
    
    📚 PENJELASAN SECURITY:
    Endpoint ini aman dari IDOR (Insecure Direct Object Reference) karena:
    - Kita filter by transaction_id DAN business_id
    - User A tidak bisa akses transaksi user B meskipun tahu UUID-nya
    """
    transaction = await FinanceService.get_transaction(
        db=db,
        business_id=user.business_id,  # type: ignore
        transaction_id=transaction_id,
    )
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaksi tidak ditemukan.",
        )
    
    return TransactionResponse.model_validate(transaction)


@router.put(
    "/transactions/{transaction_id}",
    response_model=TransactionResponse,
    summary="Update transaksi",
)
async def update_transaction(
    transaction_id: uuid.UUID,
    data: TransactionUpdate,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """
    Update transaksi (partial update — hanya kirim field yang berubah).
    
    📚 PENJELASAN PARTIAL UPDATE:
    Client hanya perlu kirim field yang ingin diubah.
    Contoh: koreksi kategori saja → {"category": "bahan_baku"}
    """
    transaction = await FinanceService.update_transaction(
        db=db,
        business_id=user.business_id,  # type: ignore
        transaction_id=transaction_id,
        data=data,
    )
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaksi tidak ditemukan.",
        )
    
    return TransactionResponse.model_validate(transaction)


@router.delete(
    "/transactions/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Hapus transaksi",
)
async def delete_transaction(
    transaction_id: uuid.UUID,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """
    Hapus transaksi secara permanen.
    
    📚 PENJELASAN HTTP 204:
    Status code 204 No Content = "berhasil, tapi tidak ada response body"
    Ini standard REST untuk operasi DELETE.
    """
    deleted = await FinanceService.delete_transaction(
        db=db,
        business_id=user.business_id,  # type: ignore
        transaction_id=transaction_id,
    )
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaksi tidak ditemukan.",
        )


# ═══════════════════════════════════════════════════════════════
# FINANCIAL REPORTS
# ═══════════════════════════════════════════════════════════════

@router.get(
    "/summary",
    response_model=FinancialSummary,
    summary="KPI ringkasan keuangan",
)
async def get_financial_summary(
    user: UserContext = Depends(require_business),
    dates: DateRangeParams = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """
    Hitung ringkasan keuangan (revenue, expense, profit, transaction count).
    
    📚 PENJELASAN:
    Data ini digunakan untuk KPI cards di dashboard.
    Bisa difilter per periode (date_from, date_to).
    
    Tanpa filter → hitung dari semua transaksi yang pernah ada.
    Dengan filter → hitung untuk periode tertentu.
    
    Contoh:
    - Bulan ini: ?date_from=2026-05-01&date_to=2026-05-31
    - Minggu ini: ?date_from=2026-05-12&date_to=2026-05-17
    """
    return await FinanceService.get_financial_summary(
        db=db,
        business_id=user.business_id,  # type: ignore
        date_from=dates.date_from,
        date_to=dates.date_to,
    )
