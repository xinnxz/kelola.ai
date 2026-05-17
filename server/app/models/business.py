"""
Kelola.AI — Business (Tenant) Model
=====================================
Tabel paling fundamental di Kelola.AI. Setiap UMKM yang mendaftar 
menjadi satu "business" (tenant) di sistem kita.

📚 PENJELASAN MULTI-TENANCY:
- Setiap data (transaksi, produk, inventori) terhubung ke satu Business
- Business = "wadah" yang memisahkan data antar UMKM
- Owner bisnis = user yang pertama kali mendaftarkan bisnis tersebut

🏪 CONTOH PENGGUNAAN:
- Warung Makan Pak Budi → 1 business record
- Toko Kelontong Bu Ani → 1 business record terpisah
- Masing-masing hanya bisa lihat data milik sendiri
"""

import uuid
from sqlalchemy import String, text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class Business(Base, TimestampMixin):
    """
    Tabel: businesses
    
    Merepresentasikan satu entitas bisnis UMKM di platform Kelola.AI.
    Ini adalah tabel "induk" yang menjadi referensi semua tabel lain
    melalui kolom business_id (foreign key).
    """
    
    __tablename__ = "businesses"
    
    # ─── Primary Key ───────────────────────────────────────
    # UUID lebih aman dari auto-increment integer karena:
    # 1. Tidak bisa ditebak (attacker tidak bisa enumerate /businesses/1, /businesses/2)
    # 2. Bisa di-generate di client tanpa hit database
    # 3. Unik secara global (aman untuk distributed systems)
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    
    # ─── Business Info ─────────────────────────────────────
    # Nama bisnis: "Warung Makan Pak Budi", "Toko Kelontong Bu Ani"
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Tipe bisnis menentukan fitur dan template yang ditampilkan
    # 'fnb' = Food & Beverage (warung, restoran, kafe)
    # 'retail' = Toko (kelontong, fashion, elektronik)
    # 'service' = Jasa (laundry, bengkel, salon)
    business_type: Mapped[str] = mapped_column(String(50), nullable=False)
    
    # UUID user yang memiliki bisnis ini
    # Untuk Sprint 1 ini nullable dulu karena auth belum dibangun
    owner_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,  # Akan jadi NOT NULL setelah auth system siap
    )
    
    # ─── Subscription ─────────────────────────────────────
    # Plan menentukan fitur apa yang bisa diakses
    # 'starter' = gratis, fitur dasar
    # 'growth'  = berbayar, fitur AI penuh
    # 'scale'   = enterprise, multi-cabang
    plan: Mapped[str] = mapped_column(
        String(20), 
        server_default=text("'starter'"),
        nullable=False,
    )
    
    # ─── Flexible Settings ─────────────────────────────────
    # JSONB = kolom JSON yang bisa di-query dan di-index
    # Menyimpan preferensi bisnis yang bervariasi:
    # {"currency": "IDR", "tax_rate": 11, "fiscal_year_start": 1}
    settings: Mapped[dict] = mapped_column(
        JSONB,
        server_default=text("'{}'::jsonb"),
        nullable=False,
    )
    
    # ─── Relationships (ORM Navigation) ───────────────────
    # Ini bukan kolom di database, tapi "jalan pintas" di Python
    # Memungkinkan: business.transactions → semua transaksi bisnis ini
    transactions = relationship("Transaction", back_populates="business", lazy="selectin")
    products = relationship("Product", back_populates="business", lazy="selectin")
    inventory_items = relationship("Inventory", back_populates="business", lazy="selectin")
    chat_messages = relationship("ChatHistory", back_populates="business", lazy="selectin")
    
    def __repr__(self) -> str:
        return f"<Business(id={self.id}, name='{self.name}', type='{self.business_type}')>"
