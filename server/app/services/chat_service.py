"""
Kelola.AI — Chat Service
===========================
Business logic layer untuk manajemen percakapan AI.

📚 PENJELASAN:
ChatService mengelola riwayat percakapan antara user dan AI:
- Simpan pesan (user/assistant/system/tool)
- Ambil history per conversation thread
- List semua conversations per bisnis
- Hapus conversation

🔒 MULTI-TENANCY:
Semua method menerima `business_id` — setiap query WAJIB di-filter
agar percakapan bisnis satu tidak bocor ke bisnis lain.

🤖 AI CONTEXT:
Chat history digunakan untuk memberikan konteks ke AI model.
Saat user bertanya "bagaimana penjualan kemarin?", AI perlu tahu
konteks percakapan sebelumnya untuk memberikan jawaban yang relevan.
"""

import uuid
from sqlalchemy import select, func, and_, asc, desc, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat import ChatHistory
from app.schemas.chat import (
    ChatMessageCreate,
    ChatMessageResponse,
    ChatHistoryResponse,
    ConversationSummary,
    ConversationListResponse,
)


class ChatService:
    """
    Service class untuk operasi chat/percakapan AI.
    
    📚 DESIGN DECISIONS:
    1. Conversation grouping via conversation_id — pesan dikelompokkan
       dalam thread berdasarkan UUID ini
    2. Messages ordered by created_at ASC — agar AI membaca dari
       konteks awal ke terbaru
    3. Metadata_json menyimpan info teknis AI (model, tokens, latency)
       yang berguna untuk cost monitoring dan debugging
    """

    @staticmethod
    async def save_message(
        db: AsyncSession,
        business_id: uuid.UUID,
        data: ChatMessageCreate,
    ) -> ChatHistory:
        """
        Simpan satu pesan ke database.
        
        📚 FLOW:
        1. Jika conversation_id kosong → generate UUID baru (thread baru)
        2. Buat record ChatHistory
        3. Simpan ke DB + return hasilnya
        
        🤖 KAPAN DIPANGGIL:
        - User kirim pesan → save_message(role='user')
        - AI selesai generate → save_message(role='assistant')
        - System prompt → save_message(role='system')
        """
        conversation_id = data.conversation_id or uuid.uuid4()
        
        message = ChatHistory(
            business_id=business_id,
            conversation_id=conversation_id,
            role=data.role,
            content=data.content,
            metadata_json=data.metadata_json or {},
        )
        
        db.add(message)
        await db.commit()
        await db.refresh(message)
        
        return message

    @staticmethod
    async def get_conversation(
        db: AsyncSession,
        business_id: uuid.UUID,
        conversation_id: uuid.UUID,
    ) -> ChatHistoryResponse:
        """
        Ambil semua pesan dalam satu conversation thread.
        
        📚 PENJELASAN:
        - Diurutkan ASC (lama → baru) agar UI menampilkan dari atas ke bawah
        - Filter by business_id + conversation_id (double security)
        
        🤖 AI USE:
        Saat user kirim pesan baru, kita ambil semua history conversation ini
        lalu kirim ke AI sebagai konteks agar AI "ingat" percakapan sebelumnya.
        """
        query = (
            select(ChatHistory)
            .where(
                and_(
                    ChatHistory.business_id == business_id,
                    ChatHistory.conversation_id == conversation_id,
                )
            )
            .order_by(asc(ChatHistory.created_at))
        )
        
        result = await db.execute(query)
        messages = result.scalars().all()
        
        return ChatHistoryResponse(
            conversation_id=conversation_id,
            messages=[ChatMessageResponse.model_validate(m) for m in messages],
            total=len(messages),
        )

    @staticmethod
    async def list_conversations(
        db: AsyncSession,
        business_id: uuid.UUID,
        limit: int = 20,
    ) -> ConversationListResponse:
        """
        List semua conversation threads per bisnis.
        
        📚 PENJELASAN:
        Untuk sidebar chat UI — menampilkan daftar percakapan sebelumnya.
        Setiap item berisi:
        - Preview pesan pertama (sebagai "judul")
        - Jumlah pesan total
        - Waktu aktivitas terakhir
        
        Diurutkan: terbaru dulu (conversation yang baru aktif di atas).
        
        📊 SQL STRATEGY:
        Kita pakai subquery karena perlu aggregate per conversation_id,
        lalu ambil first message content sebagai preview.
        """
        from sqlalchemy import literal_column
        
        # Subquery: aggregate per conversation
        subq = (
            select(
                ChatHistory.conversation_id,
                func.count(ChatHistory.id).label("message_count"),
                func.max(ChatHistory.created_at).label("last_activity"),
                func.min(ChatHistory.created_at).label("first_time"),
            )
            .where(ChatHistory.business_id == business_id)
            .group_by(ChatHistory.conversation_id)
            .order_by(desc(func.max(ChatHistory.created_at)))
            .limit(limit)
            .subquery()
        )
        
        result = await db.execute(select(subq))
        rows = result.all()
        
        # Untuk setiap conversation, ambil pesan pertama sebagai preview
        summaries = []
        for row in rows:
            # Ambil pesan pertama
            first_msg_query = (
                select(ChatHistory.content)
                .where(
                    and_(
                        ChatHistory.business_id == business_id,
                        ChatHistory.conversation_id == row.conversation_id,
                    )
                )
                .order_by(asc(ChatHistory.created_at))
                .limit(1)
            )
            first_msg_result = await db.execute(first_msg_query)
            first_content = first_msg_result.scalar() or "..."
            
            # Truncate preview
            preview = first_content[:100] + "..." if len(first_content) > 100 else first_content
            
            summaries.append(
                ConversationSummary(
                    conversation_id=row.conversation_id,
                    first_message=preview,
                    message_count=row.message_count,
                    last_activity=row.last_activity,
                )
            )
        
        return ConversationListResponse(
            items=summaries,
            total=len(summaries),
        )

    @staticmethod
    async def delete_conversation(
        db: AsyncSession,
        business_id: uuid.UUID,
        conversation_id: uuid.UUID,
    ) -> bool:
        """
        Hapus semua pesan dalam satu conversation.
        
        📚 PENJELASAN:
        Hard delete — pesan chat dihapus permanen.
        Berbeda dengan produk (soft delete), chat tidak perlu disimpan
        untuk referensi historis. User bisa hapus percakapan yang
        sudah tidak relevan.
        
        🔒 SECURITY:
        Harus filter by business_id agar user tidak bisa hapus
        percakapan bisnis lain.
        
        Return True jika ada yang dihapus, False jika tidak ditemukan.
        """
        result = await db.execute(
            delete(ChatHistory).where(
                and_(
                    ChatHistory.business_id == business_id,
                    ChatHistory.conversation_id == conversation_id,
                )
            )
        )
        
        await db.commit()
        
        return result.rowcount > 0
