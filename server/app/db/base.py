"""
Kelola.AI — SQLAlchemy Base Model
==================================
File ini mendefinisikan "Base" class yang menjadi fondasi SEMUA model database.

📚 PENJELASAN:
- Semua tabel di database kita akan "inherit" dari Base ini
- DeclarativeBase = cara modern SQLAlchemy 2.0 untuk definisi model
- TimestampMixin = kolom created_at/updated_at otomatis di semua tabel
- TenantMixin = kolom business_id untuk multi-tenancy (isolasi data per bisnis)

🏢 MULTI-TENANCY:
- Setiap UMKM (tenant) hanya bisa melihat data miliknya sendiri
- Ini dijamin oleh kolom `business_id` yang ada di setiap tabel
- Di level API, kita filter query berdasarkan business_id user yang login
"""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """
    Base class untuk semua model SQLAlchemy.
    
    Semua tabel HARUS inherit dari class ini.
    Contoh: class Business(Base): ...
    
    📚 DeclarativeBase adalah pengganti dari declarative_base() di SQLAlchemy 2.0.
    Lebih type-safe dan mendukung type hints modern Python.
    """
    pass


class TimestampMixin:
    """
    Mixin yang menambahkan kolom created_at dan updated_at ke tabel.
    
    📚 PENJELASAN MIXIN:
    - Mixin = class yang "ditempelkan" ke class lain untuk menambah fitur
    - Dengan ini, kita tidak perlu menulis kolom created_at/updated_at berulang
    - Cukup: class Business(Base, TimestampMixin): ...
    
    ⏰ TIMEZONE:
    - Kita pakai UTC untuk semua timestamp di database
    - Konversi ke WIB (UTC+7) dilakukan di frontend/API response
    - Ini best practice agar data konsisten meski server di timezone berbeda
    """
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        # server_default = PostgreSQL yang generate nilainya, bukan Python
        # Ini lebih akurat karena pakai clock server database
        server_default=text("NOW()"),
        nullable=False,
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=text("NOW()"),
        # onupdate = otomatis update saat row dimodifikasi
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class TenantMixin:
    """
    Mixin untuk multi-tenancy: menambahkan kolom business_id.
    
    📚 MULTI-TENANCY PATTERN:
    - Setiap data di Kelola.AI "milik" sebuah bisnis (UMKM)
    - Kolom business_id = foreign key ke tabel businesses
    - Index di business_id = query per-bisnis jadi cepat
    
    🔒 KEAMANAN:
    - Di setiap API endpoint, kita WAJIB filter by business_id
    - User A tidak bisa melihat data User B, meskipun di database yang sama
    - Ini disebut "Row Level Security" di level aplikasi
    """
    
    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,  # Index untuk performa query per-bisnis
    )
