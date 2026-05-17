"""
Kelola.AI — Finance Service
==============================
Business logic layer untuk semua operasi keuangan.

📚 PENJELASAN ARSITEKTUR SERVICE:
Service layer memisahkan business logic dari API layer.

Kenapa?
1. ✅ Reusable — service bisa dipanggil dari API, AI Agent, atau batch job
2. ✅ Testable — bisa di-unit-test tanpa HTTP request
3. ✅ Clean — endpoint hanya handle request/response, bukan business logic

Contoh tanpa service (semua di endpoint — BURUK):
    @router.get("/summary")
    async def summary(user, db):
        income = await db.execute(select(func.sum(...)).where(...))
        expense = await db.execute(select(func.sum(...)).where(...))
        return {"revenue": income, "expense": expense, "profit": income - expense}

Contoh dengan service (BAIK):
    @router.get("/summary")
    async def summary(user, db):
        return await FinanceService.get_summary(db, user.business_id)
"""

import uuid
import math
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import select, func, and_, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.transaction import Transaction
from app.schemas.finance import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse,
    TransactionListResponse,
    FinancialSummary,
)


class FinanceService:
    """
    Service class untuk operasi keuangan.
    
    📚 PENJELASAN DESIGN:
    Semua method adalah @staticmethod karena tidak perlu menyimpan state.
    Setiap method menerima:
    - db: AsyncSession → koneksi database
    - business_id: UUID → isolasi data per tenant (multi-tenancy!)
    """
    
    @staticmethod
    async def create_transaction(
        db: AsyncSession,
        business_id: uuid.UUID,
        data: TransactionCreate,
    ) -> Transaction:
        """
        Buat transaksi baru.
        
        📚 PENJELASAN FLOW:
        1. Validasi tipe transaksi ('income' atau 'expense')
        2. Buat object Transaction dengan business_id dari user yang login
        3. Simpan ke database
        4. Return object yang sudah punya ID (dari gen_random_uuid())
        
        🔒 MULTI-TENANCY:
        business_id TIDAK boleh datang dari request body!
        Harus dari token JWT → mencegah user menyisipkan data ke bisnis lain.
        """
        # Normalize tipe ke lowercase (case-insensitive)
        # Ini best practice API: user bisa kirim "INCOME", "Income", atau "income"
        normalized_type = data.type.strip().lower()
        
        valid_types = {"income", "expense"}
        if normalized_type not in valid_types:
            raise ValueError(f"Tipe transaksi harus salah satu dari: {valid_types}")
        
        transaction = Transaction(
            business_id=business_id,
            type=normalized_type,
            amount=data.amount,
            category=data.category,
            description=data.description,
            source=data.source,
            receipt_url=data.receipt_url,
            metadata_json=data.metadata_json,
            recorded_at=data.recorded_at or datetime.now(timezone.utc),
        )
        
        db.add(transaction)
        await db.commit()
        await db.refresh(transaction)
        
        return transaction
    
    @staticmethod
    async def get_transaction(
        db: AsyncSession,
        business_id: uuid.UUID,
        transaction_id: uuid.UUID,
    ) -> Transaction | None:
        """
        Ambil satu transaksi berdasarkan ID.
        
        📚 PENJELASAN SECURITY:
        Perhatikan bahwa kita filter by KEDUA field:
        - transaction_id → identifikasi record
        - business_id → pastikan milik bisnis yang benar
        
        Tanpa filter business_id, user bisa akses transaksi bisnis lain
        hanya dengan menebak UUID! (Insecure Direct Object Reference / IDOR)
        """
        result = await db.execute(
            select(Transaction).where(
                and_(
                    Transaction.id == transaction_id,
                    Transaction.business_id == business_id,
                )
            )
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def list_transactions(
        db: AsyncSession,
        business_id: uuid.UUID,
        page: int = 1,
        limit: int = 20,
        sort_by: str = "recorded_at",
        sort_order: str = "desc",
        category: str | None = None,
        type_filter: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> TransactionListResponse:
        """
        List transaksi dengan pagination dan filtering.
        
        📚 PENJELASAN QUERY BUILDING:
        Kita membangun query secara bertahap ("query builder pattern"):
        1. Base query: SELECT * FROM transactions WHERE business_id = ?
        2. + Filter kategori (jika ada)
        3. + Filter tipe (jika ada)
        4. + Filter tanggal (jika ada)
        5. + Sorting
        6. + Pagination (LIMIT + OFFSET)
        
        🚀 PERFORMA:
        Index yang kita buat di model sangat membantu:
        - idx_trx_business_date → cepat untuk filter by date + business
        - idx_trx_category → cepat untuk filter by category + business
        """
        # Base query — selalu filter by business_id (WAJIB!)
        base_filter = [Transaction.business_id == business_id]
        
        # Conditional filters
        if category:
            base_filter.append(Transaction.category == category)
        if type_filter:
            base_filter.append(Transaction.type == type_filter)
        if date_from:
            base_filter.append(Transaction.recorded_at >= datetime.fromisoformat(date_from))
        if date_to:
            # Tambah akhir hari agar inclusive
            date_to_dt = datetime.fromisoformat(date_to).replace(
                hour=23, minute=59, second=59
            )
            base_filter.append(Transaction.recorded_at <= date_to_dt)
        
        # Count total (untuk pagination info)
        count_query = select(func.count(Transaction.id)).where(and_(*base_filter))
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Determine sort column & direction
        sort_column = getattr(Transaction, sort_by, Transaction.recorded_at)
        order = desc(sort_column) if sort_order == "desc" else asc(sort_column)
        
        # Main query with pagination
        offset = (page - 1) * limit
        query = (
            select(Transaction)
            .where(and_(*base_filter))
            .order_by(order)
            .limit(limit)
            .offset(offset)
        )
        
        result = await db.execute(query)
        transactions = result.scalars().all()
        
        return TransactionListResponse(
            items=[TransactionResponse.model_validate(t) for t in transactions],
            total=total,
            page=page,
            limit=limit,
            total_pages=math.ceil(total / limit) if total > 0 else 0,
        )
    
    @staticmethod
    async def update_transaction(
        db: AsyncSession,
        business_id: uuid.UUID,
        transaction_id: uuid.UUID,
        data: TransactionUpdate,
    ) -> Transaction | None:
        """
        Update transaksi yang sudah ada (partial update).
        
        📚 PENJELASAN PARTIAL UPDATE:
        `data.model_dump(exclude_unset=True)` hanya mengembalikan field yang 
        BENAR-BENAR dikirim oleh client.
        
        Contoh:
        - Client kirim: {"category": "bahan_baku"}
        - model_dump(exclude_unset=True) → {"category": "bahan_baku"}
        - Field lain (amount, description, dll) TIDAK tersentuh
        
        Ini berbeda dari exclude_none yang juga mengecualikan field yang diset ke None.
        """
        transaction = await FinanceService.get_transaction(db, business_id, transaction_id)
        if not transaction:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(transaction, field, value)
        
        await db.commit()
        await db.refresh(transaction)
        
        return transaction
    
    @staticmethod
    async def delete_transaction(
        db: AsyncSession,
        business_id: uuid.UUID,
        transaction_id: uuid.UUID,
    ) -> bool:
        """
        Hapus transaksi.
        
        📚 PENJELASAN:
        Return True jika berhasil dihapus, False jika tidak ditemukan.
        Kita tetap filter by business_id untuk keamanan.
        
        Di production, pertimbangkan "soft delete" (set deleted_at instead of DELETE)
        agar data bisa di-recover jika terjadi kesalahan.
        """
        transaction = await FinanceService.get_transaction(db, business_id, transaction_id)
        if not transaction:
            return False
        
        await db.delete(transaction)
        await db.commit()
        
        return True
    
    @staticmethod
    async def get_financial_summary(
        db: AsyncSession,
        business_id: uuid.UUID,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> FinancialSummary:
        """
        Hitung KPI keuangan (revenue, expense, profit).
        
        📚 PENJELASAN SQL AGGREGATION:
        Kita menggunakan SUM + CASE WHEN di SQL agar kalkulasi dilakukan
        di database (efisien), bukan di Python (lambat untuk data besar).
        
        SQL yang di-generate:
        ```sql
        SELECT 
            SUM(CASE WHEN type = 'income'  THEN amount ELSE 0 END) as revenue,
            SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) as expense,
            COUNT(*) as count
        FROM transactions
        WHERE business_id = ? AND recorded_at BETWEEN ? AND ?
        ```
        """
        base_filter = [Transaction.business_id == business_id]
        
        period_start = None
        period_end = None
        
        if date_from:
            period_start = datetime.fromisoformat(date_from)
            base_filter.append(Transaction.recorded_at >= period_start)
        if date_to:
            period_end = datetime.fromisoformat(date_to).replace(
                hour=23, minute=59, second=59
            )
            base_filter.append(Transaction.recorded_at <= period_end)
        
        # Aggregate query — jauh lebih efisien dari fetch all + loop di Python
        from sqlalchemy import case
        
        query = select(
            func.coalesce(
                func.sum(
                    case(
                        (Transaction.type == "income", Transaction.amount),
                        else_=Decimal("0"),
                    )
                ),
                Decimal("0"),
            ).label("revenue"),
            func.coalesce(
                func.sum(
                    case(
                        (Transaction.type == "expense", Transaction.amount),
                        else_=Decimal("0"),
                    )
                ),
                Decimal("0"),
            ).label("expense"),
            func.count(Transaction.id).label("count"),
        ).where(and_(*base_filter))
        
        result = await db.execute(query)
        row = result.one()
        
        revenue = row.revenue
        expense = row.expense
        
        return FinancialSummary(
            total_revenue=revenue,
            total_expense=expense,
            profit=revenue - expense,
            transaction_count=row.count,
            period_start=period_start,
            period_end=period_end,
        )
