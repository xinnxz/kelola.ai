"""
Kelola.AI — Transaction Model
===============================
Tabel inti untuk pencatatan keuangan. Setiap pemasukan dan pengeluaran
UMKM dicatat sebagai satu record di tabel ini.

📚 PENJELASAN:
- Transaksi bisa berasal dari: input manual, scan struk (OCR), atau bank feed
- Kolom `source` menandai dari mana data berasal
- Kolom `metadata` (JSONB) menyimpan data tambahan yang bervariasi:
  - Dari OCR: confidence score, raw text, merchant name
  - Dari bank: transaction ID bank, reference number

💰 TIPE TRANSAKSI:
- 'income'  = Pemasukan (penjualan, terima pembayaran)
- 'expense' = Pengeluaran (beli bahan baku, bayar listrik, gaji)
"""

import uuid
from decimal import Decimal
from datetime import datetime
from sqlalchemy import String, Text, Numeric, DateTime, ForeignKey, Index, text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, TenantMixin


class Transaction(Base, TimestampMixin, TenantMixin):
    """
    Tabel: transactions
    
    Menyimpan semua transaksi keuangan bisnis.
    Ini adalah data yang akan dianalisis oleh Finance Agent AI.
    """
    
    __tablename__ = "transactions"
    
    # ─── Indexes ───────────────────────────────────────────
    # Composite index: query "semua transaksi bisnis X di bulan Y" jadi cepat
    __table_args__ = (
        Index("idx_trx_business_date", "business_id", "recorded_at"),
        Index("idx_trx_category", "business_id", "category"),
    )
    
    # ─── Primary Key ───────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    
    # ─── Transaction Data ─────────────────────────────────
    # Tipe: 'income' atau 'expense'
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    
    # Amount menggunakan DECIMAL bukan FLOAT
    # 📚 KENAPA DECIMAL?
    # FLOAT: 0.1 + 0.2 = 0.30000000000000004 (salah!)
    # DECIMAL: 0.1 + 0.2 = 0.3 (benar!)
    # Untuk uang, presisi WAJIB. Maka kita pakai Decimal(15,2)
    # 15 digit total, 2 digit desimal → max Rp 9.999.999.999.999,99
    amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2), 
        nullable=False,
    )
    
    # Kategori transaksi: 'food', 'transport', 'salary', 'sales', dll
    # AI akan belajar mengkategorikan otomatis dari deskripsi
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Deskripsi bebas: "Beli bahan baku ayam 5kg", "Penjualan hari Senin"
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Dari mana transaksi ini diinput?
    # 'manual' = user ketik sendiri
    # 'ocr'    = hasil scan struk/nota (AI-powered)
    # 'bank_feed' = sinkronisasi dari rekening bank
    source: Mapped[str | None] = mapped_column(String(50), nullable=True)
    
    # URL foto struk/nota (jika ada), tersimpan di object storage
    receipt_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Data tambahan fleksibel (JSON)
    # Contoh: {"ocr_confidence": 0.95, "merchant": "Alfamart", "items": [...]}
    metadata_json: Mapped[dict] = mapped_column(
        JSONB,
        server_default=text("'{}'::jsonb"),
        nullable=False,
    )
    
    # Kapan transaksi terjadi (bisa berbeda dari created_at)
    # Contoh: scan struk kemarin, tapi input hari ini
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=text("NOW()"),
        nullable=False,
    )
    
    # ─── Relationships ────────────────────────────────────
    business = relationship("Business", back_populates="transactions")
    
    def __repr__(self) -> str:
        return f"<Transaction(id={self.id}, type='{self.type}', amount={self.amount})>"
