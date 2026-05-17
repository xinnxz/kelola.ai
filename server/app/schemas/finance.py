"""
Kelola.AI — Finance Schemas
=============================
Pydantic schemas untuk API keuangan (transaksi, laporan, OCR).

📚 PENJELASAN SCHEMA DESIGN:
Setiap fitur punya beberapa schema yang berbeda tujuannya:

1. **Create** schema  → data yang dikirim saat MEMBUAT record baru
2. **Update** schema  → data yang dikirim saat MENGEDIT record (semua opsional)
3. **Response** schema → data yang DIKEMBALIKAN ke client
4. **Filter** schema   → parameter query untuk MENCARI/FILTER data

Kenapa banyak schema untuk satu model?
- Create butuh validasi ketat (amount wajib diisi)
- Update butuh fleksibilitas (hanya kirim field yang berubah)
- Response bisa hide field sensitif (metadata internal)
- Filter punya logic query khusus (date range, category filter)
"""

import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


# ═══════════════════════════════════════════════════════════════
# TRANSACTION SCHEMAS
# ═══════════════════════════════════════════════════════════════

class TransactionCreate(BaseModel):
    """
    Schema untuk membuat transaksi baru (input manual).
    
    📚 PENJELASAN FIELD:
    - type: 'income' atau 'expense' — menentukan apakah ini pemasukan atau pengeluaran
    - amount: nominal dalam Rupiah — menggunakan Decimal agar presisi (bukan float!)
    - category: kategori transaksi — bisa diisi manual atau auto-categorize oleh AI
    - description: keterangan bebas — "Beli bahan baku", "Penjualan siang"
    - source: dari mana data ini — 'manual', 'ocr', 'bank_feed'
    - recorded_at: kapan transaksi terjadi — bisa berbeda dari saat diinput
    
    Contoh request body:
    ```json
    {
        "type": "expense",
        "amount": 150000,
        "category": "bahan_baku",
        "description": "Beli ayam 5kg untuk stok",
        "source": "manual"
    }
    ```
    """
    type: str = Field(
        ..., 
        description="Tipe transaksi: 'income' (pemasukan) atau 'expense' (pengeluaran)",
        examples=["income", "expense"]
    )
    amount: Decimal = Field(
        ..., 
        gt=0,  # Harus lebih dari 0
        description="Nominal transaksi dalam Rupiah (tanpa Rp, tanpa titik)",
        examples=[150000, 5000000]
    )
    category: str | None = Field(
        None,
        description="Kategori: 'bahan_baku', 'gaji', 'penjualan', 'operasional', dll",
        examples=["bahan_baku", "penjualan", "gaji", "sewa", "utilitas"]
    )
    description: str | None = Field(
        None, 
        max_length=500,
        description="Keterangan transaksi",
        examples=["Beli ayam 5kg untuk stok"]
    )
    source: str = Field(
        default="manual",
        description="Sumber data: 'manual', 'ocr', 'bank_feed'",
    )
    receipt_url: str | None = Field(
        None, 
        description="URL foto struk/nota (jika ada)"
    )
    recorded_at: datetime | None = Field(
        None,
        description="Kapan transaksi terjadi. Default: sekarang.",
    )
    metadata_json: dict = Field(
        default_factory=dict,
        description="Data tambahan dalam format JSON",
    )


class TransactionUpdate(BaseModel):
    """
    Schema untuk mengedit transaksi.
    
    📚 PENJELASAN:
    Semua field OPSIONAL. Client hanya mengirim field yang ingin diubah.
    Ini disebut "partial update" atau "PATCH semantics".
    
    Contoh: user hanya ingin koreksi kategori hasil OCR:
    ```json
    {"category": "bahan_baku"}
    ```
    """
    type: str | None = None
    amount: Decimal | None = Field(None, gt=0)
    category: str | None = None
    description: str | None = Field(None, max_length=500)
    receipt_url: str | None = None
    recorded_at: datetime | None = None
    metadata_json: dict | None = None


class TransactionResponse(BaseModel):
    """
    Schema response untuk satu transaksi.
    
    📚 PENJELASAN:
    `model_config = {"from_attributes": True}` memungkinkan Pydantic
    membaca data langsung dari SQLAlchemy model (ORM mode).
    
    Tanpa ini, kita harus konversi manual:
    ❌ TransactionResponse(id=row.id, type=row.type, ...)
    ✅ TransactionResponse.model_validate(row)  # Otomatis!
    """
    id: uuid.UUID
    business_id: uuid.UUID
    type: str
    amount: Decimal
    category: str | None = None
    description: str | None = None
    source: str | None = None
    receipt_url: str | None = None
    recorded_at: datetime
    created_at: datetime
    
    model_config = {"from_attributes": True}


class TransactionListResponse(BaseModel):
    """
    Response untuk list transaksi dengan pagination info.
    
    📚 PENJELASAN PAGINATION RESPONSE:
    Selain data, kita juga kirim metadata pagination agar frontend
    bisa menampilkan navigasi halaman (prev/next/total).
    
    Contoh response:
    ```json
    {
        "items": [...20 transaksi...],
        "total": 150,
        "page": 1,
        "limit": 20,
        "total_pages": 8
    }
    ```
    """
    items: list[TransactionResponse]
    total: int = Field(..., description="Total seluruh record (tanpa pagination)")
    page: int
    limit: int
    total_pages: int


# ═══════════════════════════════════════════════════════════════
# FINANCIAL SUMMARY & REPORTING SCHEMAS
# ═══════════════════════════════════════════════════════════════

class FinancialSummary(BaseModel):
    """
    KPI (Key Performance Indicators) keuangan.
    
    📚 PENJELASAN:
    Ini adalah data yang ditampilkan di "KPI Cards" di dashboard.
    Biasanya 4 card di bagian atas halaman:
    
    ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
    │ 💰 Revenue   │ │ 💸 Expense   │ │ 📈 Profit    │ │ 💵 Balance   │
    │ Rp 15.000.000│ │ Rp 8.000.000 │ │ Rp 7.000.000 │ │ Rp 25.000.000│
    │ ▲ +12%       │ │ ▼ -5%        │ │ ▲ +25%       │ │              │
    └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
    
    Calculation:
    - total_revenue = SUM(amount) WHERE type = 'income'
    - total_expense = SUM(amount) WHERE type = 'expense'
    - profit = total_revenue - total_expense
    - transaction_count = COUNT(*) dalam periode
    """
    total_revenue: Decimal = Field(
        ..., description="Total pemasukan dalam periode"
    )
    total_expense: Decimal = Field(
        ..., description="Total pengeluaran dalam periode"
    )
    profit: Decimal = Field(
        ..., description="Laba bersih (revenue - expense)"
    )
    transaction_count: int = Field(
        ..., description="Jumlah transaksi dalam periode"
    )
    period_start: datetime | None = None
    period_end: datetime | None = None


class ProfitLossCategory(BaseModel):
    """Satu baris dalam laporan laba rugi per kategori."""
    category: str
    total: Decimal
    percentage: float = Field(
        ..., description="Persentase dari total revenue/expense"
    )
    transaction_count: int


class ProfitLossReport(BaseModel):
    """
    Laporan Laba Rugi (Profit & Loss / Income Statement).
    
    📚 PENJELASAN:
    Ini adalah laporan keuangan standar yang menunjukkan:
    - Dari mana uang masuk (per kategori: penjualan, jasa, dll)
    - Ke mana uang keluar (per kategori: bahan, gaji, sewa, dll)
    - Berapa sisa bersih (laba atau rugi)
    
    Dipakai oleh pemilik UMKM untuk:
    1. Tahu apakah bisnis untung atau rugi
    2. Identifikasi pengeluaran terbesar
    3. Banding dengan periode sebelumnya
    """
    period: str = Field(..., description="Periode: 'daily', 'weekly', 'monthly'")
    period_start: datetime
    period_end: datetime
    
    income_categories: list[ProfitLossCategory] = Field(
        ..., description="Breakdown pemasukan per kategori"
    )
    expense_categories: list[ProfitLossCategory] = Field(
        ..., description="Breakdown pengeluaran per kategori"
    )
    
    total_income: Decimal
    total_expense: Decimal
    net_profit: Decimal = Field(
        ..., description="Laba bersih = total_income - total_expense"
    )


# ═══════════════════════════════════════════════════════════════
# OCR SCHEMAS
# ═══════════════════════════════════════════════════════════════

class OCRReceiptItem(BaseModel):
    """Satu item yang di-extract dari foto struk."""
    name: str = Field(..., description="Nama barang/jasa")
    quantity: int = Field(default=1, description="Jumlah")
    unit_price: Decimal = Field(..., description="Harga satuan")
    total_price: Decimal = Field(..., description="Total (qty × unit_price)")


class OCRReceiptResult(BaseModel):
    """
    Hasil OCR dari foto struk/nota.
    
    📚 PENJELASAN:
    Gemini Vision akan menganalisis foto struk dan mengekstrak:
    - Nama toko/merchant
    - Tanggal transaksi
    - Daftar item + harga
    - Total pembayaran
    - Confidence score (seberapa yakin AI dengan hasilnya)
    
    Jika confidence < 0.7, frontend menampilkan warning agar user
    mengecek dan mengoreksi data sebelum menyimpan.
    """
    merchant_name: str | None = Field(None, description="Nama toko/merchant")
    transaction_date: str | None = Field(None, description="Tanggal di struk (YYYY-MM-DD)")
    items: list[OCRReceiptItem] = Field(default_factory=list)
    subtotal: Decimal | None = None
    tax: Decimal | None = None
    total: Decimal | None = Field(None, description="Total pembayaran")
    confidence: float = Field(
        ..., 
        ge=0, le=1,
        description="Confidence score 0-1. Di bawah 0.7 = perlu koreksi manual"
    )
    raw_text: str | None = Field(
        None, description="Raw text yang terdeteksi (untuk debugging)"
    )
    
    # Field untuk auto-fill form transaksi
    suggested_type: str = Field(
        default="expense", 
        description="Tipe transaksi yang disarankan (biasanya expense untuk struk)"
    )
    suggested_category: str | None = Field(
        None, description="Kategori yang disarankan AI berdasarkan merchant/items"
    )
