"""
Kelola.AI — Inventory Schemas
================================
Pydantic schemas untuk modul manajemen stok/inventori.

📚 PENJELASAN:
Inventory management di Kelola.AI terdiri dari dua konsep utama:

1. **Inventory** = STOK SAAT INI
   Berapa banyak stok setiap produk yang tersedia sekarang?
   Analogi: saldo rekening bank — berapa saldo sekarang?

2. **InventoryMovement** = LOG PERGERAKAN STOK
   Catatan setiap perubahan stok (masuk, keluar, koreksi).
   Analogi: mutasi rekening — dari mana masuk/keluar?

🤖 AI USE CASE:
- Alert stok rendah: "Stok ayam tinggal 5 kg, biasanya habis 3 hari lagi"
- Prediksi demand: "Setiap Jumat, penjualan naik 40%"
- Rekomendasi restok: "Sebaiknya pesan 50kg ayam sebelum akhir pekan"
"""

import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, computed_field


# ═══════════════════════════════════════════════════════════════
# REQUEST SCHEMAS
# ═══════════════════════════════════════════════════════════════

class StockInitializeRequest(BaseModel):
    """
    Schema untuk inisialisasi stok pertama kali.
    
    📚 PENJELASAN:
    Saat produk baru dibuat, stoknya belum ada di tabel inventory.
    Endpoint ini membuat record inventory awal untuk produk tersebut.
    
    Contoh:
    ```json
    {
        "product_id": "33333333-3333-3333-3333-333333333333",
        "quantity": 100,
        "min_threshold": 10,
        "location": "Gudang Utama"
    }
    ```
    """
    product_id: uuid.UUID = Field(
        ..., description="ID produk yang akan diinisialisasi stoknya"
    )
    quantity: Decimal = Field(
        ...,
        ge=0,
        description="Jumlah stok awal",
        examples=[100, 50.5]
    )
    min_threshold: Decimal | None = Field(
        None,
        ge=0,
        description="Batas minimum stok sebelum alert. NULL = tanpa alert.",
        examples=[10, 5]
    )
    location: str | None = Field(
        None,
        max_length=100,
        description="Lokasi penyimpanan",
        examples=["Gudang Utama", "Rak A3"]
    )


class StockAdjustRequest(BaseModel):
    """
    Schema untuk menambah/mengurangi/mengoreksi stok.
    
    📚 TIPE MOVEMENT:
    - 'in'         → Stok MASUK (beli dari supplier, return customer)
    - 'out'        → Stok KELUAR (terjual, rusak, expired, sample)
    - 'adjustment' → KOREKSI manual (stok opname, selisih hitung)
    
    📝 CONTOH PENGGUNAAN:
    
    1. Beli bahan dari supplier:
    ```json
    {"product_id": "...", "type": "in", "quantity": 100, "reference": "PO-2026-001"}
    ```
    
    2. Produk terjual 5 porsi:
    ```json
    {"product_id": "...", "type": "out", "quantity": 5, "reference": "Invoice #456"}
    ```
    
    3. Stok opname (koreksi):
    ```json
    {"product_id": "...", "type": "adjustment", "quantity": -3, "reference": "Opname Mei 2026"}
    ```
    
    ⚠️ PERBEDAAN:
    - Untuk 'in' dan 'out': quantity SELALU positif (arah ditentukan oleh type)
    - Untuk 'adjustment': quantity BISA negatif (koreksi bisa + atau -)
    """
    product_id: uuid.UUID = Field(
        ..., description="ID produk yang stoknya diubah"
    )
    type: str = Field(
        ...,
        description="Tipe: 'in' (masuk), 'out' (keluar), 'adjustment' (koreksi)",
        examples=["in", "out", "adjustment"]
    )
    quantity: Decimal = Field(
        ...,
        description="Jumlah yang bergerak. Positif untuk in/out, bisa negatif untuk adjustment.",
        examples=[100, 5, -3]
    )
    reference: str | None = Field(
        None,
        description="Referensi: nomor PO, invoice, atau catatan",
        examples=["PO-2026-001", "Invoice #456", "Stok Opname Mei"]
    )


# ═══════════════════════════════════════════════════════════════
# RESPONSE SCHEMAS
# ═══════════════════════════════════════════════════════════════

class InventoryResponse(BaseModel):
    """
    Response untuk stok satu produk.
    
    📚 PENJELASAN:
    - quantity = stok saat ini
    - min_threshold = batas minimum sebelum alert
    - is_low_stock = True jika stok di bawah threshold (computed field)
    - product_name = nama produk (join dari tabel products)
    """
    id: uuid.UUID
    business_id: uuid.UUID
    product_id: uuid.UUID
    quantity: Decimal
    min_threshold: Decimal | None = None
    location: str | None = None
    created_at: datetime
    
    @computed_field
    @property
    def is_low_stock(self) -> bool:
        """
        Apakah stok di bawah batas minimum?
        
        📚 LOGIC:
        - Jika min_threshold tidak diset → False (tidak ada alert)
        - Jika quantity < min_threshold → True (ALERT!)
        - Jika quantity >= min_threshold → False (aman)
        """
        if self.min_threshold is not None:
            return self.quantity < self.min_threshold
        return False
    
    model_config = {"from_attributes": True}


class InventoryListResponse(BaseModel):
    """Response untuk list inventory dengan pagination."""
    items: list[InventoryResponse]
    total: int
    page: int
    limit: int
    total_pages: int


class InventoryMovementResponse(BaseModel):
    """
    Response untuk satu record pergerakan stok (audit trail).
    
    📚 PENJELASAN:
    Setiap pergerakan stok dicatat sebagai log permanen.
    Record ini TIDAK PERNAH dihapus — ini audit trail.
    """
    id: uuid.UUID
    business_id: uuid.UUID
    product_id: uuid.UUID
    type: str
    quantity: Decimal
    reference: str | None = None
    created_at: datetime
    
    model_config = {"from_attributes": True}


class MovementListResponse(BaseModel):
    """Response untuk list movements dengan pagination."""
    items: list[InventoryMovementResponse]
    total: int
    page: int
    limit: int
    total_pages: int


class InventorySummary(BaseModel):
    """
    KPI ringkasan inventori untuk dashboard.
    
    📚 PENJELASAN:
    Ditampilkan di KPI cards dashboard:
    ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
    │ 📦 Total SKU │ │ ⚠️ Low Stock │ │ 💰 Est Value │ │ 🔄 Movements │
    │     45       │ │      3       │ │ Rp 12.500.000│ │     127      │
    └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
    """
    total_products: int = Field(..., description="Total produk yang punya stok")
    low_stock_count: int = Field(..., description="Produk dengan stok di bawah threshold")
    total_stock_value: Decimal = Field(
        ..., description="Estimasi nilai total stok (quantity × cost_price)"
    )
