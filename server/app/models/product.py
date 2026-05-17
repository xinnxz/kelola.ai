"""
Kelola.AI — Product Model
===========================
Tabel untuk mencatat semua produk/menu yang dijual oleh UMKM.

📚 PENJELASAN:
- Produk bisa berupa barang fisik (retail) atau menu makanan (FnB)
- Setiap produk punya harga jual (sell_price) dan harga modal (cost_price)
- Selisihnya = margin keuntungan per produk
- AI Profitability Agent akan menganalisis produk mana yang paling menguntungkan

📦 SKU (Stock Keeping Unit):
- Kode unik untuk identifikasi produk
- Contoh: "AYM-001" = Ayam Goreng, "MNM-001" = Minum Teh
- Memudahkan pencarian dan pelacakan stok
"""

import uuid
from decimal import Decimal
from sqlalchemy import String, Boolean, Numeric, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, TenantMixin


class Product(Base, TimestampMixin, TenantMixin):
    """
    Tabel: products
    
    Katalog produk/menu bisnis UMKM.
    Terhubung ke inventory untuk tracking stok.
    """
    
    __tablename__ = "products"
    
    # ─── Primary Key ───────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    
    # ─── Product Info ──────────────────────────────────────
    # Nama produk: "Nasi Goreng Special", "Kaos Polos Hitam"
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # SKU: kode unik produk (opsional untuk UMKM kecil)
    sku: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Kategori: "makanan", "minuman", "pakaian", "elektronik"
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # ─── Pricing ───────────────────────────────────────────
    # Harga jual ke customer
    sell_price: Mapped[Decimal | None] = mapped_column(
        Numeric(15, 2), 
        nullable=True,
    )
    
    # Harga modal/beli (untuk hitung profit margin)
    # 📚 PROFIT MARGIN = (sell_price - cost_price) / sell_price × 100%
    cost_price: Mapped[Decimal | None] = mapped_column(
        Numeric(15, 2), 
        nullable=True,
    )
    
    # Satuan: "pcs", "kg", "liter", "porsi", "box"
    unit: Mapped[str | None] = mapped_column(String(20), nullable=True)
    
    # Apakah produk masih aktif dijual?
    # False = produk discontinued tapi data historis tetap ada
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=text("true"),
        nullable=False,
    )
    
    # ─── Relationships ────────────────────────────────────
    business = relationship("Business", back_populates="products")
    inventory = relationship("Inventory", back_populates="product", uselist=False)
    movements = relationship("InventoryMovement", back_populates="product")
    
    def __repr__(self) -> str:
        return f"<Product(id={self.id}, name='{self.name}', price={self.sell_price})>"
