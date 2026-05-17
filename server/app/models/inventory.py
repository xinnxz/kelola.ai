"""
Kelola.AI — Inventory & Inventory Movement Models
====================================================
Dua tabel yang bekerja bersama untuk manajemen stok:

1. Inventory = stok SAAT INI (snapshot terkini)
2. InventoryMovement = LOG pergerakan stok (audit trail)

📚 ANALOGI SEDERHANA:
- Inventory = saldo rekening (berapa sekarang?)
- InventoryMovement = mutasi rekening (dari mana masuk/keluar?)

🤖 AI USE CASE:
- Inventory Agent akan monitor min_threshold untuk alert stok rendah
- Movement history akan dianalisis untuk prediksi demand (kapan perlu restok?)
- Pattern recognition: "Setiap Jumat, penjualan ayam naik 40%"
"""

import uuid
from decimal import Decimal
from sqlalchemy import String, Text, Numeric, ForeignKey, Index, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, TenantMixin


class Inventory(Base, TimestampMixin, TenantMixin):
    """
    Tabel: inventory
    
    Menyimpan stok terkini setiap produk per bisnis.
    Satu produk = satu record inventory.
    
    📚 PENJELASAN:
    - quantity = berapa banyak stok saat ini
    - min_threshold = batas minimum sebelum alert "stok hampir habis"
    - Saat quantity < min_threshold → AI kirim notifikasi
    """
    
    __tablename__ = "inventory"
    
    # Composite index untuk query stok per bisnis
    __table_args__ = (
        Index("idx_inventory_business_product", "business_id", "product_id"),
    )
    
    # ─── Primary Key ───────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    
    # ─── Foreign Key ke Product ───────────────────────────
    # Setiap record inventory terkait dengan satu produk
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
    )
    
    # ─── Stock Data ───────────────────────────────────────
    # Jumlah stok saat ini (bisa desimal: 2.5 kg beras)
    # DECIMAL(15,3) = 3 digit desimal untuk satuan berat (gram precision)
    quantity: Mapped[Decimal] = mapped_column(
        Numeric(15, 3), 
        nullable=False,
    )
    
    # Batas minimum stok sebelum alert
    # NULL = tidak ada alert (fitur opsional)
    # Contoh: min_threshold=10 → alert saat stok < 10
    min_threshold: Mapped[Decimal | None] = mapped_column(
        Numeric(15, 3), 
        nullable=True,
    )
    
    # Lokasi penyimpanan (untuk bisnis multi-gudang/cabang)
    # "Gudang Utama", "Cabang Kemang", "Rak A3"
    location: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # ─── Relationships ────────────────────────────────────
    business = relationship("Business", back_populates="inventory_items")
    product = relationship("Product", back_populates="inventory")
    
    def __repr__(self) -> str:
        return f"<Inventory(product={self.product_id}, qty={self.quantity})>"


class InventoryMovement(Base, TimestampMixin, TenantMixin):
    """
    Tabel: inventory_movements
    
    Audit trail: mencatat SETIAP pergerakan stok.
    Tidak pernah dihapus — ini log permanen.
    
    📚 TIPE MOVEMENT:
    - 'in'         = Stok masuk (beli dari supplier, return dari customer)
    - 'out'        = Stok keluar (terjual, rusak, expired)
    - 'adjustment' = Koreksi manual (stok opname, inventaris)
    
    🔍 CONTOH ALUR:
    1. Beli 100 pcs ayam → movement(type='in', qty=100)
    2. Terjual 30 pcs    → movement(type='out', qty=30)
    3. Stok opname: ternyata tinggal 65 → movement(type='adjustment', qty=-5)
    """
    
    __tablename__ = "inventory_movements"
    
    __table_args__ = (
        Index("idx_movement_business_product", "business_id", "product_id"),
    )
    
    # ─── Primary Key ───────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    
    # ─── Foreign Key ke Product ───────────────────────────
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
    )
    
    # ─── Movement Data ────────────────────────────────────
    # Tipe pergerakan: 'in', 'out', 'adjustment'
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    
    # Jumlah yang bergerak (selalu positif, arah ditentukan oleh `type`)
    quantity: Mapped[Decimal] = mapped_column(
        Numeric(15, 3), 
        nullable=False,
    )
    
    # Referensi: "PO-2024-001", "Invoice #123", "Stok Opname Januari"
    reference: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # ─── Relationships ────────────────────────────────────
    business = relationship("Business")
    product = relationship("Product", back_populates="movements")
    
    def __repr__(self) -> str:
        return f"<InventoryMovement(type='{self.type}', qty={self.quantity})>"
