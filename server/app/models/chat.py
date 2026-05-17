"""
Kelola.AI — Chat History Model
================================
Menyimpan riwayat percakapan antara user dan AI Business Assistant.

📚 PENJELASAN:
- Setiap pesan (baik dari user maupun AI) disimpan sebagai satu record
- Metadata menyimpan info tambahan: model yang dipakai, token usage, agent type
- Chat history digunakan untuk:
  1. Menampilkan riwayat percakapan di UI
  2. Memberikan konteks ke AI (agar "ingat" percakapan sebelumnya)
  3. Analytics: pertanyaan apa yang sering ditanyakan user?

🤖 ROLE:
- 'user'      = pesan dari pengguna UMKM
- 'assistant'  = respons dari AI (Gemini/GPT)
- 'system'     = instruksi sistem (prompt engineering, tidak ditampilkan ke user)
- 'tool'       = hasil dari tool call (query database, kalkulasi, dll)
"""

import uuid
from sqlalchemy import String, Text, ForeignKey, Index, text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, TenantMixin


class ChatHistory(Base, TimestampMixin, TenantMixin):
    """
    Tabel: chat_history
    
    Menyimpan semua pesan dalam percakapan AI.
    Ordered by created_at untuk merekonstruksi thread percakapan.
    """
    
    __tablename__ = "chat_history"
    
    # Index untuk query riwayat chat per bisnis, diurutkan waktu
    __table_args__ = (
        Index("idx_chat_business_time", "business_id", "created_at"),
    )
    
    # ─── Primary Key ───────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    
    # ─── User Reference ──────────────────────────────────
    # Siapa yang mengirim pesan ini? (nullable karena auth belum ada)
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
    )
    
    # ─── Chat Data ────────────────────────────────────────
    # Conversation ID: mengelompokkan pesan dalam satu sesi percakapan
    # Satu user bisa punya banyak conversation
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        server_default=text("gen_random_uuid()"),
        nullable=False,
    )
    
    # Role: 'user', 'assistant', 'system', 'tool'
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    
    # Isi pesan
    content: Mapped[str] = mapped_column(Text, nullable=False)
    
    # ─── AI Metadata ──────────────────────────────────────
    # Data tambahan tentang respons AI:
    # {
    #   "model": "gemini-2.5-flash",
    #   "tokens_used": 1523,
    #   "agent_type": "finance",
    #   "tools_called": ["query_transactions", "calculate_pnl"],
    #   "latency_ms": 2340
    # }
    metadata_json: Mapped[dict] = mapped_column(
        JSONB,
        server_default=text("'{}'::jsonb"),
        nullable=False,
    )
    
    # ─── Relationships ────────────────────────────────────
    business = relationship("Business", back_populates="chat_messages")
    
    def __repr__(self) -> str:
        preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return f"<ChatHistory(role='{self.role}', content='{preview}')>"
