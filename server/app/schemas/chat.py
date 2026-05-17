"""
Kelola.AI — Chat Schemas
===========================
Pydantic schemas untuk modul percakapan AI Business Assistant.

📚 PENJELASAN:
Chat di Kelola.AI = percakapan antara UMKM owner dan AI assistant.
AI membantu owner memahami bisnisnya melalui bahasa natural:

🤖 CONTOH PERCAKAPAN:
User: "Berapa omzet minggu ini?"
AI: "Omzet minggu ini Rp 12.500.000, naik 15% dari minggu lalu. 
     Produk terlaris: Ayam Goreng (45 porsi). Stok ayam tinggal 5 kg,
     sebaiknya restock sebelum weekend."

📝 KONSEP:
- Conversation = satu thread/sesi percakapan (bisa banyak pesan)
- Message = satu pesan (dari user ATAU assistant)
- Metadata = info teknis AI (model, tokens, latency)
"""

import uuid
from datetime import datetime
from pydantic import BaseModel, Field


# ═══════════════════════════════════════════════════════════════
# REQUEST SCHEMAS
# ═══════════════════════════════════════════════════════════════

class ChatMessageCreate(BaseModel):
    """
    Schema untuk mengirim pesan baru ke AI.
    
    📚 PENJELASAN FIELD:
    - content: Isi pesan dari user (pertanyaan, perintah)
    - role: Siapa yang mengirim — biasanya 'user' dari client
    - conversation_id: ID thread percakapan. Jika None, buat thread baru.
    
    📝 CONTOH:
    ```json
    {
        "content": "Produk mana yang paling laris bulan ini?",
        "role": "user",
        "conversation_id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
    }
    ```
    """
    content: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Isi pesan",
        examples=["Berapa omzet minggu ini?", "Stok ayam tinggal berapa?"]
    )
    role: str = Field(
        default="user",
        description="Role pengirim: 'user', 'assistant', 'system', 'tool'",
        examples=["user", "assistant"]
    )
    conversation_id: uuid.UUID | None = Field(
        None,
        description="ID conversation thread. None = buat thread baru."
    )
    metadata_json: dict | None = Field(
        None,
        description="Metadata teknis (model, tokens, latency, dll)"
    )


# ═══════════════════════════════════════════════════════════════
# RESPONSE SCHEMAS
# ═══════════════════════════════════════════════════════════════

class ChatMessageResponse(BaseModel):
    """
    Response untuk satu pesan chat.
    
    📚 PENJELASAN:
    Setiap pesan punya role (siapa yang bilang) dan content (apa yang dikatakan).
    Metadata berisi info teknis yang berguna untuk monitoring dan debugging.
    """
    id: uuid.UUID
    business_id: uuid.UUID
    conversation_id: uuid.UUID
    role: str
    content: str
    metadata_json: dict = Field(default_factory=dict)
    created_at: datetime
    
    model_config = {"from_attributes": True}


class ChatHistoryResponse(BaseModel):
    """
    Response untuk riwayat chat satu conversation.
    
    📚 PENJELASAN:
    Messages diurutkan dari yang paling lama ke yang terbaru (ASC),
    agar bisa ditampilkan di UI chat dari atas ke bawah.
    """
    conversation_id: uuid.UUID
    messages: list[ChatMessageResponse]
    total: int


class ConversationSummary(BaseModel):
    """
    Ringkasan satu conversation (untuk list sidebar).
    
    📚 PENJELASAN:
    Di sidebar chat UI, user melihat daftar percakapan sebelumnya.
    Setiap item menampilkan preview pesan pertama + waktu terakhir aktif.
    
    Contoh tampilan di sidebar:
    ┌───────────────────────────────────┐
    │ "Berapa omzet minggu ini?"       │
    │ 15 menit yang lalu · 8 pesan     │
    ├───────────────────────────────────┤
    │ "Mau restok ayam berapa kg?"     │
    │ 2 jam yang lalu · 12 pesan       │
    └───────────────────────────────────┘
    """
    conversation_id: uuid.UUID
    first_message: str = Field(
        ..., description="Preview pesan pertama (untuk judul di sidebar)"
    )
    message_count: int = Field(
        ..., description="Total pesan dalam conversation"
    )
    last_activity: datetime = Field(
        ..., description="Waktu pesan terakhir"
    )


class ConversationListResponse(BaseModel):
    """Response untuk list conversations per bisnis."""
    items: list[ConversationSummary]
    total: int
