from typing import Annotated, TypedDict, List, Dict, Any, Optional
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

# ============================================================
# Kelola.AI — Core Agent State
# ============================================================
# 
# 📚 PENJELASAN STATE:
# AgentState adalah "ingatan jangka pendek" dari AI saat dia 
# memproses satu request dari user. State ini dibawa dari node ke node.
# ============================================================

class AgentState(TypedDict):
    """
    State utama yang mengalir di dalam LangGraph.
    Semua node membaca dan memodifikasi state ini.
    """
    
    # 1. Pesan percakapan (list of dicts). 
    # Annotated dengan add_messages agar pesan baru tidak menimpa yang lama, tapi di-append.
    messages: Annotated[list, add_messages]
    
    # 2. Konteks Tenant (UMKM yang sedang aktif)
    business_id: str
    
    # 3. Intent & Tools
    # Niat user: 'finance_query', 'inventory_check', 'casual_chat', dll
    intent: Optional[str]
    
    # Data dari database atau RAGFlow yang ditarik oleh AI
    context_data: Optional[Dict[str, Any]]
    
    # Status error atau feedback jika ada
    error: Optional[str]


# ============================================================
# Contoh Model Output dari Agent (jika kita mau structured output)
# ============================================================

class TransactionIntent(BaseModel):
    """Contoh model untuk mendeteksi intent transaksi keuangan"""
    is_transaction: bool = Field(description="Apakah pesan user bertujuan mencatat transaksi?")
    type: str = Field(description="Jenis transaksi: 'income' atau 'expense'")
    amount: float = Field(description="Jumlah nominal uang yang disebutkan")
    category: str = Field(description="Kategori pengeluaran/pemasukan")
    description: str = Field(description="Catatan transaksi")
