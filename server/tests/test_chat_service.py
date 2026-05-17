"""
Kelola.AI — Chat Service Unit Tests
=======================================
Test untuk ChatService: manajemen percakapan AI.

🎯 YANG DITEST:
1. Save user message
2. Save assistant response
3. Get conversation ordered
4. List conversations
5. Multi-tenancy isolation (CRITICAL!)
6. Delete conversation

🏃 CARA RUN:
    pytest tests/test_chat_service.py -v
"""

import uuid

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.business import Business
from app.services.chat_service import ChatService
from app.schemas.chat import ChatMessageCreate

from tests.conftest import TEST_BUSINESS_ID, TEST_USER_ID, OTHER_BUSINESS_ID


# ─── Helpers ─────────────────────────────────────────────
async def _create_business(db: AsyncSession, business_id: uuid.UUID, name: str = "Test Biz"):
    biz = Business(id=business_id, name=name, business_type="fnb", owner_id=TEST_USER_ID)
    db.add(biz)
    await db.commit()


CONV_ID = uuid.UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")


@pytest.mark.unit
class TestChatServiceSave:
    """Test ChatService.save_message()"""

    async def test_save_user_message(self, db_session):
        """
        Simpan pesan dari user → harus tersimpan dengan role='user'.
        
        📚 YANG DIVERIFIKASI:
        - Pesan tersimpan di DB
        - Role = 'user'
        - Content sesuai input
        - business_id ter-assign
        - conversation_id ter-generate otomatis jika None
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        result = await ChatService.save_message(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=ChatMessageCreate(
                content="Berapa omzet minggu ini?",
                role="user",
            ),
        )

        assert result is not None
        assert result.role == "user"
        assert result.content == "Berapa omzet minggu ini?"
        assert result.business_id == TEST_BUSINESS_ID
        assert result.conversation_id is not None  # auto-generated

    async def test_save_assistant_response(self, db_session):
        """
        Simpan respons AI → role='assistant', metadata berisi info teknis.
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        result = await ChatService.save_message(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=ChatMessageCreate(
                content="Omzet minggu ini Rp 12.500.000, naik 15%.",
                role="assistant",
                conversation_id=CONV_ID,
                metadata_json={
                    "model": "gemini-2.5-flash",
                    "tokens_used": 450,
                    "latency_ms": 1200,
                },
            ),
        )

        assert result.role == "assistant"
        assert result.conversation_id == CONV_ID
        assert result.metadata_json["model"] == "gemini-2.5-flash"


@pytest.mark.unit
class TestChatServiceRead:
    """Test ChatService.get_conversation() dan list_conversations()"""

    async def test_get_conversation_ordered(self, db_session):
        """
        History satu conversation → terurut waktu (ASC).
        
        📚 KENAPA ASC:
        Chat UI menampilkan pesan dari atas (lama) ke bawah (baru).
        AI juga perlu membaca konteks dari awal percakapan.
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        # Simulasi percakapan
        messages = [
            ("user", "Berapa omzet minggu ini?"),
            ("assistant", "Omzet minggu ini Rp 12.500.000."),
            ("user", "Produk terlaris apa?"),
            ("assistant", "Ayam Goreng, 45 porsi terjual."),
        ]
        for role, content in messages:
            await ChatService.save_message(
                db=db_session,
                business_id=TEST_BUSINESS_ID,
                data=ChatMessageCreate(
                    content=content,
                    role=role,
                    conversation_id=CONV_ID,
                ),
            )

        # Get conversation
        result = await ChatService.get_conversation(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            conversation_id=CONV_ID,
        )

        assert result.total == 4
        assert result.messages[0].role == "user"
        assert result.messages[0].content == "Berapa omzet minggu ini?"
        assert result.messages[3].role == "assistant"

    async def test_list_conversations(self, db_session):
        """
        List conversations → tampilkan semua thread per bisnis.
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        conv_1 = uuid.UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")
        conv_2 = uuid.UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb")

        # Thread 1: 2 pesan
        await ChatService.save_message(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=ChatMessageCreate(content="Halo!", role="user", conversation_id=conv_1),
        )
        await ChatService.save_message(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=ChatMessageCreate(content="Hai!", role="assistant", conversation_id=conv_1),
        )

        # Thread 2: 1 pesan
        await ChatService.save_message(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=ChatMessageCreate(content="Stok ayam?", role="user", conversation_id=conv_2),
        )

        result = await ChatService.list_conversations(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
        )

        assert result.total == 2


@pytest.mark.unit
class TestChatServiceMultiTenancy:
    """Test multi-tenancy isolation — CRITICAL"""

    async def test_multi_tenancy_isolation(self, db_session):
        """
        Business A tidak bisa lihat chat Business B.
        """
        await _create_business(db_session, TEST_BUSINESS_ID, "Warung A")
        await _create_business(db_session, OTHER_BUSINESS_ID, "Warung B")

        conv_a = uuid.UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")
        conv_b = uuid.UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb")

        # Chat Business A
        await ChatService.save_message(
            db=db_session,
            business_id=TEST_BUSINESS_ID,
            data=ChatMessageCreate(content="Chat A", role="user", conversation_id=conv_a),
        )

        # Chat Business B
        await ChatService.save_message(
            db=db_session,
            business_id=OTHER_BUSINESS_ID,
            data=ChatMessageCreate(content="Chat B", role="user", conversation_id=conv_b),
        )

        # A hanya lihat milik A
        result_a = await ChatService.list_conversations(
            db=db_session, business_id=TEST_BUSINESS_ID
        )
        assert result_a.total == 1
        assert result_a.items[0].first_message == "Chat A"

        # B hanya lihat milik B
        result_b = await ChatService.list_conversations(
            db=db_session, business_id=OTHER_BUSINESS_ID
        )
        assert result_b.total == 1
        assert result_b.items[0].first_message == "Chat B"


@pytest.mark.unit
class TestChatServiceDelete:
    """Test ChatService.delete_conversation()"""

    async def test_delete_conversation(self, db_session):
        """
        Hapus conversation → semua pesan di thread itu hilang.
        """
        await _create_business(db_session, TEST_BUSINESS_ID)

        # Buat 3 pesan di satu conversation
        for content in ["Msg 1", "Msg 2", "Msg 3"]:
            await ChatService.save_message(
                db=db_session,
                business_id=TEST_BUSINESS_ID,
                data=ChatMessageCreate(
                    content=content, role="user", conversation_id=CONV_ID
                ),
            )

        # Verifikasi ada 3 pesan
        before = await ChatService.get_conversation(
            db=db_session, business_id=TEST_BUSINESS_ID, conversation_id=CONV_ID
        )
        assert before.total == 3

        # Hapus
        deleted = await ChatService.delete_conversation(
            db=db_session, business_id=TEST_BUSINESS_ID, conversation_id=CONV_ID
        )
        assert deleted is True

        # Verifikasi kosong
        after = await ChatService.get_conversation(
            db=db_session, business_id=TEST_BUSINESS_ID, conversation_id=CONV_ID
        )
        assert after.total == 0
