"""
Kelola.AI — Product Schemas
==============================
Pydantic schemas untuk modul produk/katalog bisnis.

📚 PENJELASAN:
Setiap UMKM punya katalog produk/menu yang berbeda-beda.
Schemas ini mendefinisikan format data untuk:
- Membuat produk baru (ProductCreate)
- Mengedit produk (ProductUpdate)
- Menampilkan produk ke user (ProductResponse)
- Menampilkan daftar produk dengan pagination (ProductListResponse)

🏪 CONTOH PRODUK PER TIPE BISNIS:
- FnB: Nasi Goreng Special (Rp 25.000), Es Teh Manis (Rp 5.000)
- Retail: Kaos Polos Hitam (Rp 85.000), Sepatu Running (Rp 350.000)
- Service: Cuci Kering 5kg (Rp 30.000), Servis AC (Rp 150.000)
"""

import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, computed_field


# ═══════════════════════════════════════════════════════════════
# REQUEST SCHEMAS (data dari client ke server)
# ═══════════════════════════════════════════════════════════════

class ProductCreate(BaseModel):
    """
    Schema untuk membuat produk baru.
    
    📚 PENJELASAN FIELD:
    - name: Nama produk/menu — wajib diisi, ini yang ditampilkan ke user
    - sku: Stock Keeping Unit — kode unik internal bisnis (opsional)
      Contoh: "NG-001" = Nasi Goreng, "KPH-XL" = Kaos Polos Hitam XL
    - category: Kategori untuk grouping — "makanan", "minuman", "pakaian"
    - sell_price: Harga jual ke customer (yang customer bayar)
    - cost_price: Harga modal/beli (untuk hitung profit margin)
    - unit: Satuan penjualan — "pcs", "porsi", "kg", "liter"
    
    📊 PROFIT MARGIN:
    Jika sell_price=25000 dan cost_price=15000:
    → Margin = (25000 - 15000) / 25000 × 100% = 40%
    → Artinya: dari setiap porsi, bisnis untung 40%
    
    Contoh request body:
    ```json
    {
        "name": "Nasi Goreng Special",
        "sku": "NG-001",
        "category": "makanan",
        "sell_price": 25000,
        "cost_price": 15000,
        "unit": "porsi"
    }
    ```
    """
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Nama produk/menu",
        examples=["Nasi Goreng Special", "Kaos Polos Hitam"]
    )
    sku: str | None = Field(
        None,
        max_length=100,
        description="Kode unik produk (Stock Keeping Unit)",
        examples=["NG-001", "KPH-XL"]
    )
    category: str | None = Field(
        None,
        max_length=100,
        description="Kategori produk",
        examples=["makanan", "minuman", "pakaian"]
    )
    sell_price: Decimal | None = Field(
        None,
        ge=0,
        description="Harga jual ke customer (Rupiah)",
        examples=[25000, 85000]
    )
    cost_price: Decimal | None = Field(
        None,
        ge=0,
        description="Harga modal/beli (Rupiah)",
        examples=[15000, 45000]
    )
    unit: str = Field(
        default="pcs",
        max_length=20,
        description="Satuan: 'pcs', 'porsi', 'kg', 'liter', 'box'",
        examples=["pcs", "porsi", "kg"]
    )


class ProductUpdate(BaseModel):
    """
    Schema untuk mengedit produk (partial update).
    
    📚 PENJELASAN:
    Semua field OPSIONAL — client hanya kirim yang ingin diubah.
    
    Contoh: hanya update harga jual:
    ```json
    {"sell_price": 30000}
    ```
    """
    name: str | None = Field(None, min_length=1, max_length=255)
    sku: str | None = Field(None, max_length=100)
    category: str | None = None
    sell_price: Decimal | None = Field(None, ge=0)
    cost_price: Decimal | None = Field(None, ge=0)
    unit: str | None = Field(None, max_length=20)
    is_active: bool | None = None


# ═══════════════════════════════════════════════════════════════
# RESPONSE SCHEMAS (data dari server ke client)
# ═══════════════════════════════════════════════════════════════

class ProductResponse(BaseModel):
    """
    Schema response untuk satu produk.
    
    📚 PENJELASAN:
    `from_attributes = True` memungkinkan Pydantic membaca langsung
    dari SQLAlchemy model object (ORM mode).
    
    `profit_margin` adalah computed field — dihitung otomatis dari
    sell_price dan cost_price, tidak disimpan di database.
    Ini contoh separation of concerns: database simpan data mentah,
    schema yang menghitung derived values.
    """
    id: uuid.UUID
    business_id: uuid.UUID
    name: str
    sku: str | None = None
    category: str | None = None
    sell_price: Decimal | None = None
    cost_price: Decimal | None = None
    unit: str | None = None
    is_active: bool = True
    created_at: datetime
    
    @computed_field
    @property
    def profit_margin(self) -> float | None:
        """
        Hitung profit margin (persentase keuntungan per produk).
        
        📚 FORMULA:
        profit_margin = (sell_price - cost_price) / sell_price × 100
        
        Contoh:
        - sell=25000, cost=15000 → margin = 40.0%
        - sell=10000, cost=10000 → margin = 0.0% (impas)
        - sell=10000, cost=12000 → margin = -20.0% (rugi!)
        
        Return None jika data pricing tidak lengkap.
        """
        if self.sell_price and self.cost_price and self.sell_price > 0:
            margin = float(
                (self.sell_price - self.cost_price) / self.sell_price * 100
            )
            return round(margin, 2)
        return None
    
    model_config = {"from_attributes": True}


class ProductListResponse(BaseModel):
    """
    Response untuk list produk dengan pagination info.
    
    📚 PENJELASAN:
    Sama pattern-nya dengan TransactionListResponse:
    - items: daftar produk di halaman ini
    - total: total seluruh produk (tanpa pagination)
    - page, limit: info halaman saat ini
    - total_pages: berapa halaman total
    """
    items: list[ProductResponse]
    total: int = Field(..., description="Total seluruh produk (tanpa pagination)")
    page: int
    limit: int
    total_pages: int
