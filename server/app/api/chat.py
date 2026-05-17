"""
Kelola.AI — Chat API Endpoints
=================================

📚 PENJELASAN:
Router ini menyediakan endpoint untuk AI chat dan conversation management.

🔐 ENDPOINT TERPROTEKSI AUTH:
- require_business → user harus punya bisnis terdaftar
- Conversation difilter by business_id → isolasi multi-tenancy

📋 DAFTAR ENDPOINT:
- POST   /api/chat/                          → Kirim pesan ke AI (LangGraph)
- POST   /api/chat/messages                  → Simpan pesan ke history
- GET    /api/chat/conversations              → List semua conversation
- GET    /api/chat/conversations/{conv_id}    → History satu conversation
- DELETE /api/chat/conversations/{conv_id}    → Hapus conversation

🔄 DUAL MODE:
Endpoint POST / tetap menggunakan LangGraph AI engine (legacy).
Endpoint baru di bawahnya menggunakan ChatService untuk persistence.
"""

import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import require_business, get_db
from app.schemas.auth import UserContext
from app.schemas.chat import (
    ChatMessageCreate,
    ChatMessageResponse,
    ConversationListResponse,
)
from app.services.chat_service import ChatService

router = APIRouter()


# ═══════════════════════════════════════════════════════════════
# AI CHAT (LangGraph Integration — Sprint 1 legacy)
# ═══════════════════════════════════════════════════════════════

class ChatRequest(BaseModel):
    """Request body untuk AI chat."""
    message: str
    business_id: str
    conversation_id: str = "new_chat"

class ChatResponse(BaseModel):
    """Response dari AI engine."""
    response: str
    intent_detected: str

@router.post("/", response_model=ChatResponse, summary="Chat dengan AI Assistant")
async def chat_with_ai(req: ChatRequest):
    """
    Endpoint utama untuk berkomunikasi dengan AI Business Assistant.
    
    📚 PENJELASAN:
    Ini adalah endpoint legacy dari Sprint 1 yang langsung invoke LangGraph.
    Di masa depan, endpoint ini akan digabung dengan ChatService
    untuk menyimpan history percakapan secara otomatis.
    """
    try:
        from app.agent.graph import app_graph
    except ImportError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI engine belum dikonfigurasi.",
        )

    initial_state = {
        "messages": [{"role": "user", "content": req.message}],
        "business_id": req.business_id,
        "intent": None,
        "context_data": None,
        "error": None,
    }

    try:
        final_state = await app_graph.ainvoke(initial_state)
        last_message = final_state["messages"][-1]
        intent = final_state.get("intent", "unknown")
        return ChatResponse(
            response=last_message.get("content", ""),
            intent_detected=intent,
        )
    except Exception as e:
        print(f"❌ Error LangGraph: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Terjadi kesalahan pada AI engine kami.",
        )


# ═══════════════════════════════════════════════════════════════
# CHAT PERSISTENCE (ChatService — Sprint 2)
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
    """
    Simpan satu pesan chat ke database.
    
    📚 PENJELASAN:
    Digunakan oleh frontend setelah menerima response dari AI.
    Frontend kirim 2 kali: sekali untuk pesan user, sekali untuk pesan AI.
    """
    msg = await ChatService.save_message(
        db=db, business_id=user.business_id, data=data  # type: ignore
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
        db=db, business_id=user.business_id, limit=limit  # type: ignore
    )


@router.get(
    "/conversations/{conversation_id}",
    summary="History satu conversation",
)
async def get_conversation_history(
    conversation_id: uuid.UUID,
    user: UserContext = Depends(require_business),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """Ambil semua pesan dalam satu conversation (chronological)."""
    messages = await ChatService.get_conversation_history(
        db=db,
        business_id=user.business_id,  # type: ignore
        conversation_id=conversation_id,
        limit=limit,
    )
    return {
        "conversation_id": str(conversation_id),
        "items": [ChatMessageResponse.model_validate(m) for m in messages],
        "total": len(messages),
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
        business_id=user.business_id,  # type: ignore
        conversation_id=conversation_id,
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation tidak ditemukan.",
        )
