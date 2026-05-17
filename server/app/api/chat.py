import os
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any

from app.agent.graph import app_graph

router = APIRouter()

# Schema request body dari frontend
class ChatRequest(BaseModel):
    message: str
    business_id: str
    conversation_id: str = "new_chat"

# Schema response ke frontend
class ChatResponse(BaseModel):
    response: str
    intent_detected: str

@router.post("/", response_model=ChatResponse)
async def chat_with_ai(req: ChatRequest):
    """
    Endpoint utama untuk berkomunikasi dengan AI Business Assistant.
    """
    
    # 1. Siapkan input awal untuk AgentState
    initial_state = {
        "messages": [{"role": "user", "content": req.message}],
        "business_id": req.business_id,
        "intent": None,
        "context_data": None,
        "error": None
    }
    
    try:
        # 2. Jalankan LangGraph Workflow secara async
        print(f"🚀 Memulai alur kerja AI untuk chat: '{req.message}'")
        final_state = await app_graph.ainvoke(initial_state)
        
        # 3. Ambil pesan terakhir (jawaban dari AI)
        last_message = final_state["messages"][-1]
        intent = final_state.get("intent", "unknown")
        
        return ChatResponse(
            response=last_message.get("content", ""),
            intent_detected=intent
        )
        
    except Exception as e:
        print(f"❌ Error saat menjalankan LangGraph: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan pada AI engine kami.")
