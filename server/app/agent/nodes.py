# ============================================================
# Kelola.AI — AI Nodes (Tugas spesifik dari AI)
# ============================================================
# 
# 📚 PENJELASAN NODES:
# Setiap fungsi di bawah ini adalah "node" di dalam graph.
# Masing-masing menerima `AgentState`, melakukan sesuatu (panggil LLM/Database),
# lalu mengembalikan state yang sudah di-update.
# ============================================================

import json
from typing import Dict, Any

from app.agent.state import AgentState
from app.core.config import get_settings

settings = get_settings()

async def analyze_intent(state: AgentState) -> Dict[str, Any]:
    """
    Node 1: Menganalisa maksud (intent) dari pesan user.
    Apakah dia mau ngecek stok? Mencatat pengeluaran? Atau cuma nanya?
    """
    print("🤖 [Node: analyze_intent] Membaca pesan user...")
    messages = state.get("messages", [])
    if not messages:
        return {"intent": "unknown"}
        
    last_message = messages[-1].get("content", "").lower()
    
    # TODO: Nanti kita pakai Gemini untuk melakukan klasifikasi ini.
    # Untuk sementara kita pakai rule-based sederhana.
    intent = "casual_chat"
    if "stok" in last_message or "sisa" in last_message:
        intent = "inventory_query"
    elif "jual" in last_message or "beli" in last_message or "keluar" in last_message or "masuk" in last_message:
        intent = "finance_record"
        
    print(f"🎯 Intent terdeteksi: {intent}")
    return {"intent": intent}


async def finance_agent(state: AgentState) -> Dict[str, Any]:
    """
    Node 2A: Spesialis keuangan.
    Akan dipanggil jika intent = 'finance_record' atau 'finance_query'.
    """
    print("💰 [Node: finance_agent] Memproses data keuangan...")
    
    # TODO: Panggil Gemini + RAGFlow untuk membaca struk, 
    # lalu simpan ke database PostgreSQL.
    
    response_msg = {"role": "assistant", "content": "Saya mengerti ini terkait keuangan. Fitur pencatatan otomatis sedang dibangun!"}
    
    return {"messages": [response_msg]}


async def inventory_agent(state: AgentState) -> Dict[str, Any]:
    """
    Node 2B: Spesialis inventori (stok barang).
    """
    print("📦 [Node: inventory_agent] Memeriksa data inventori...")
    
    # TODO: Query ke PostgreSQL untuk ambil stok terkini
    
    response_msg = {"role": "assistant", "content": "Anda bertanya tentang stok barang. Fitur cek stok via AI sedang dibangun!"}
    
    return {"messages": [response_msg]}


async def casual_agent(state: AgentState) -> Dict[str, Any]:
    """
    Node 2C: Menjawab pertanyaan umum (casual chat).
    """
    print("💬 [Node: casual_agent] Merespons obrolan biasa...")
    
    # TODO: Pass ke Gemini langsung sebagai LLM biasa
    
    response_msg = {"role": "assistant", "content": "Halo! Saya Asisten Kelola.AI Anda. Ada yang bisa saya bantu hari ini?"}
    
    return {"messages": [response_msg]}
