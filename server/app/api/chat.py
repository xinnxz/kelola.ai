"""
Kelola.AI — Chat API Endpoints
=================================

📚 PENJELASAN:
Router ini menyediakan endpoint untuk AI chat dan conversation management.

🔐 ENDPOINT TERPROTEKSI AUTH:
- require_business → user harus punya bisnis terdaftar
- Conversation difilter by business_id → isolasi multi-tenancy

📋 DAFTAR ENDPOINT:
- POST   /api/chat/                          → Chat dengan AI-COO Engine
- POST   /api/chat/messages                  → Simpan pesan ke history
- GET    /api/chat/conversations              → List semua conversation
- GET    /api/chat/conversations/{conv_id}    → History satu conversation
- DELETE /api/chat/conversations/{conv_id}    → Hapus conversation

🤖 AI ENGINE FLOW (POST /):
1. User kirim pesan → simpan ke DB (role=user)
2. Ambil chat history dari DB → kirim ke AI Engine sebagai konteks
3. AI Engine panggil tools jika perlu → generate response
4. Simpan response AI ke DB (role=assistant)
5. Return response + metadata ke frontend
"""

import uuid
import time
import json
import logging
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import require_business, get_db
from app.schemas.auth import UserContext
from app.schemas.chat import (
    ChatMessageCreate,
    ChatMessageResponse,
    ConversationListResponse,
)
from app.services.chat_service import ChatService
from app.services.ai_engine import ai_engine, AIConfigError

router = APIRouter()
logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════
# AI CHAT — AI-COO Engine (Gemini + Function Calling)
# ═══════════════════════════════════════════════════════════════

class AIChatRequest(BaseModel):
    """
    Request body untuk AI chat.
    
    📚 PENJELASAN FIELD:
    - message: Pertanyaan user dalam bahasa natural
    - conversation_id: UUID thread percakapan (null = thread baru)
    """
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: uuid.UUID | None = None


class AIChatResponse(BaseModel):
    """
    Response dari AI Engine.
    
    📚 PENJELASAN FIELD:
    - response: Jawaban AI dalam format markdown-friendly
    - conversation_id: UUID thread (bisa baru jika conversation_id null)
    - metadata: Info teknis (model, latency) untuk monitoring
    """
    response: str
    conversation_id: str
    metadata: dict = {}


@router.post("/", response_model=AIChatResponse, summary="Chat dengan AI-COO")
async def chat_with_ai(
    req: AIChatRequest,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """
    Endpoint utama untuk berkomunikasi dengan AI Business Assistant.
    
    📚 FLOW LENGKAP:
    1. Tentukan conversation_id (baru atau existing)
    2. Simpan pesan user ke database
    3. Ambil history percakapan sebelumnya
    4. Kirim ke AI Engine (Gemini + Function Calling)
    5. Simpan response AI ke database
    6. Return response + metadata
    
    🔒 KEAMANAN:
    - business_id diambil dari JWT token (require_business dependency)
    - business_id di-inject ke AI Engine → setiap tool call terisolasi
    - User TIDAK bisa query data bisnis lain
    """
    start_time = time.time()
    
    # 1. Tentukan conversation_id
    conversation_id = req.conversation_id or uuid.uuid4()
    
    # 2. Simpan pesan user ke DB
    user_msg_data = ChatMessageCreate(
        conversation_id=conversation_id,
        role="user",
        content=req.message,
    )
    await ChatService.save_message(
        db=db, business_id=user.business_id, data=user_msg_data
    )
    
    # 3. Ambil chat history untuk konteks AI
    chat_history = []
    try:
        history_result = await ChatService.get_conversation(
            db=db,
            business_id=user.business_id,
            conversation_id=conversation_id,
        )
        # Convert ke format yang AI Engine butuhkan
        # Skip pesan terakhir (pesan user yang baru disimpan)
        for msg in history_result.messages[:-1]:
            role = "model" if msg.role == "assistant" else msg.role
            chat_history.append({"role": role, "content": msg.content})
    except Exception as e:
        logger.warning(f"⚠️ Could not load chat history: {e}")
    
    # 4. Kirim ke AI Engine
    try:
        ai_response = await ai_engine.chat(
            message=req.message,
            business_id=str(user.business_id),
            db_session=db,
            chat_history=chat_history if chat_history else None,
        )
    except AIConfigError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI Engine belum dikonfigurasi. Set GEMINI_API_KEY di .env",
        )
    except Exception as e:
        logger.error(f"❌ AI Engine error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Terjadi kesalahan pada AI engine.",
        )
    
    # 5. Simpan response AI ke DB
    latency_ms = round((time.time() - start_time) * 1000)
    ai_msg_data = ChatMessageCreate(
        conversation_id=conversation_id,
        role="assistant",
        content=ai_response,
        metadata_json={
            "model": "gemini-2.0-flash",
            "latency_ms": latency_ms,
        },
    )
    await ChatService.save_message(
        db=db, business_id=user.business_id, data=ai_msg_data
    )
    
    # 6. Return response
    logger.info(f"✅ AI response in {latency_ms}ms for business {user.business_id}")
    return AIChatResponse(
        response=ai_response,
        conversation_id=str(conversation_id),
        metadata={
            "model": "gemini-2.0-flash",
            "latency_ms": latency_ms,
        },
    )


# ═══════════════════════════════════════════════════════════════
# AI CHAT — STREAMING (SSE / Server-Sent Events)
# ═══════════════════════════════════════════════════════════════


def _sse_pack(event: dict) -> str:
    """Encode dict ke SSE wire format: 'data: <json>\\n\\n'."""
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


@router.post(
    "/stream",
    summary="Streaming AI chat (SSE)",
    response_class=StreamingResponse,
)
async def chat_with_ai_stream(
    req: AIChatRequest,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """
    Streaming version dari POST /chat/ — return Server-Sent Events.

    📚 SSE EVENT TYPES:
    - `start`        : `{conversation_id}` — kirim sekali di awal
    - `token`        : `{content}` — text token chunk
    - `tool_call`    : `{name}` — AI panggil function
    - `tool_result`  : `{name, ok}` — function selesai
    - `done`         : `{full_text, conversation_id, metadata}` — selesai sukses
    - `error`        : `{detail}` — terminal error

    🔒 SAME SECURITY MODEL sebagai /chat/:
    - business_id dari JWT (require_business)
    - User message saved SEBELUM stream dimulai
    - AI message saved SETELAH "done" event (transactional commit)

    Frontend consumer pattern:
    ```js
    const r = await fetch('/api/chat/stream', { method:'POST', ... });
    const reader = r.body.getReader();
    // split by '\\n\\n', parse JSON after 'data: '
    ```
    """
    start_time = time.time()
    conversation_id = req.conversation_id or uuid.uuid4()

    # 1. Save user message DULU (sebelum stream)
    user_msg_data = ChatMessageCreate(
        conversation_id=conversation_id,
        role="user",
        content=req.message,
    )
    await ChatService.save_message(
        db=db, business_id=user.business_id, data=user_msg_data
    )

    # 2. Load chat history sebagai konteks AI
    chat_history: list[dict] = []
    try:
        history_result = await ChatService.get_conversation(
            db=db,
            business_id=user.business_id,
            conversation_id=conversation_id,
        )
        # Skip pesan user terakhir (yang baru saja kita simpan)
        for msg in history_result.messages[:-1]:
            role = "model" if msg.role == "assistant" else msg.role
            chat_history.append({"role": role, "content": msg.content})
    except Exception as e:
        logger.warning(f"⚠️ Could not load history for stream: {e}")

    async def event_generator():
        """Async generator yang convert ai_engine events → SSE wire format."""
        # Beri tau client conversation_id (untuk track thread)
        yield _sse_pack({
            "type": "start",
            "conversation_id": str(conversation_id),
        })

        full_text = ""
        terminal_event_sent = False

        try:
            async for event in ai_engine.chat_stream(
                message=req.message,
                business_id=str(user.business_id),
                db_session=db,
                chat_history=chat_history if chat_history else None,
            ):
                etype = event.get("type")

                if etype == "token":
                    full_text += event.get("content", "")
                    yield _sse_pack(event)
                    continue

                if etype == "done":
                    # Persist AI message ke DB SEBELUM kirim done ke client
                    latency_ms = round((time.time() - start_time) * 1000)
                    final_text = event.get("full_text") or full_text
                    try:
                        ai_msg_data = ChatMessageCreate(
                            conversation_id=conversation_id,
                            role="assistant",
                            content=final_text,
                            metadata_json={
                                "model": event.get("metadata", {}).get(
                                    "model", "gemini-2.0-flash"
                                ),
                                "latency_ms": latency_ms,
                                "streamed": True,
                                "iterations": event.get("metadata", {}).get(
                                    "iterations", 1
                                ),
                            },
                        )
                        await ChatService.save_message(
                            db=db, business_id=user.business_id, data=ai_msg_data
                        )
                    except Exception as save_err:
                        logger.error(f"❌ Failed to save AI message: {save_err}")

                    # Augment done event dengan conversation_id + latency
                    enriched = {
                        **event,
                        "conversation_id": str(conversation_id),
                        "metadata": {
                            **event.get("metadata", {}),
                            "latency_ms": latency_ms,
                        },
                    }
                    yield _sse_pack(enriched)
                    terminal_event_sent = True
                    logger.info(
                        f"✅ Stream done in {latency_ms}ms for business {user.business_id}"
                    )
                    continue

                if etype == "error":
                    yield _sse_pack(event)
                    terminal_event_sent = True
                    continue

                # tool_call, tool_result, atau type lain → pass-through
                yield _sse_pack(event)

            if not terminal_event_sent:
                # Generator selesai tanpa done/error → kirim done fallback
                yield _sse_pack({
                    "type": "done",
                    "full_text": full_text,
                    "conversation_id": str(conversation_id),
                    "metadata": {"latency_ms": round((time.time() - start_time) * 1000)},
                })

        except AIConfigError:
            yield _sse_pack({
                "type": "error",
                "detail": "AI Engine belum dikonfigurasi. Set GEMINI_API_KEY di environment.",
            })
        except Exception as e:
            logger.exception("Unhandled stream error")
            yield _sse_pack({
                "type": "error",
                "detail": "Terjadi kesalahan pada AI. Silakan coba lagi.",
            })

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # disable proxy buffering (nginx/etc)
            "Connection": "keep-alive",
        },
    )


# ═══════════════════════════════════════════════════════════════
# SUGGESTED FOLLOW-UP QUESTIONS
# ═══════════════════════════════════════════════════════════════


class SuggestionsRequest(BaseModel):
    """Request body untuk minta 3 pertanyaan lanjutan kontekstual."""
    conversation_id: uuid.UUID


class SuggestionsResponse(BaseModel):
    """Response berisi list pertanyaan lanjutan (0 atau 3 items)."""
    suggestions: list[str] = Field(default_factory=list)


@router.post(
    "/suggestions",
    response_model=SuggestionsResponse,
    summary="Generate 3 suggested follow-up questions",
)
async def get_suggestions(
    req: SuggestionsRequest,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """
    Generate 3 saran pertanyaan lanjutan berdasarkan percakapan terakhir.

    📚 FLOW:
    1. Load conversation history → ambil pesan terakhir user + AI
    2. Kalau salah satu missing → return [] (frontend tidak render chips)
    3. Pass ke ai_engine.generate_suggestions() → 3 pertanyaan kontekstual
    4. Return list

    🔒 SECURITY: business_id dari JWT — multi-tenant isolated via ChatService.

    Error handling: SELALU return SuggestionsResponse (never raise) — chips
    cuma feature opsional, AI failure tidak boleh break chat experience.
    """
    try:
        history = await ChatService.get_conversation(
            db=db,
            business_id=user.business_id,
            conversation_id=req.conversation_id,
        )
    except Exception as e:
        logger.warning(f"⚠️ Could not load conversation for suggestions: {e}")
        return SuggestionsResponse(suggestions=[])

    if not history.messages or len(history.messages) < 2:
        return SuggestionsResponse(suggestions=[])

    # Ambil pesan terakhir user + AI (urutan ASC → iterate reverse)
    last_user = None
    last_ai = None
    for msg in reversed(history.messages):
        if last_ai is None and msg.role == "assistant":
            last_ai = msg
        elif last_user is None and msg.role == "user":
            last_user = msg
        if last_user and last_ai:
            break

    if not last_user or not last_ai:
        return SuggestionsResponse(suggestions=[])

    try:
        suggestions = await ai_engine.generate_suggestions(
            last_user_message=last_user.content,
            last_ai_response=last_ai.content,
        )
        return SuggestionsResponse(suggestions=suggestions)
    except Exception as e:
        logger.error(f"❌ Suggestion endpoint error: {e}")
        return SuggestionsResponse(suggestions=[])


# ═══════════════════════════════════════════════════════════════
# CHAT PERSISTENCE (ChatService)
# ═══════════════════════════════════════════════════════════════

@router.post(
    "/messages",
    response_model=ChatMessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Simpan pesan ke history",
)
async def save_message(
    data: ChatMessageCreate,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Simpan satu pesan chat ke database (untuk manual persistence)."""
    msg = await ChatService.save_message(
        db=db, business_id=user.business_id, data=data
    )
    return ChatMessageResponse.model_validate(msg)


@router.get(
    "/conversations",
    response_model=ConversationListResponse,
    summary="List semua conversation",
)
async def list_conversations(
    user: UserContext = Depends(require_business),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Ambil daftar semua conversation milik bisnis ini."""
    return await ChatService.list_conversations(
        db=db, business_id=user.business_id, limit=limit
    )


@router.get(
    "/conversations/{conversation_id}",
    summary="History satu conversation",
)
async def get_conversation_history(
    conversation_id: uuid.UUID,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Ambil semua pesan dalam satu conversation (chronological)."""
    result = await ChatService.get_conversation(
        db=db,
        business_id=user.business_id,
        conversation_id=conversation_id,
    )
    return {
        "conversation_id": str(conversation_id),
        "items": [ChatMessageResponse.model_validate(m) for m in result.messages],
        "total": result.total,
    }


@router.delete(
    "/conversations/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Hapus conversation",
)
async def delete_conversation(
    conversation_id: uuid.UUID,
    user: UserContext = Depends(require_business),
    db: AsyncSession = Depends(get_db),
):
    """Hapus seluruh thread percakapan (hard delete)."""
    deleted = await ChatService.delete_conversation(
        db=db,
        business_id=user.business_id,
        conversation_id=conversation_id,
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation tidak ditemukan.",
        )
