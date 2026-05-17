# ============================================================
# Kelola.AI — Graph Orchestrator (Alur Kerja AI)
# ============================================================
# 
# 📚 PENJELASAN GRAPH:
# File ini menghubungkan node-node menjadi satu alur kerja (workflow).
# Konsepnya seperti mesin state:
# Start -> Analyze Intent -> (Cabang) -> Agent Spesifik -> End
# ============================================================

from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.nodes import analyze_intent, finance_agent, inventory_agent, casual_agent

def route_based_on_intent(state: AgentState) -> str:
    """
    Fungsi 'Router'. Menentukan node mana yang harus dieksekusi 
    selanjutnya berdasarkan 'intent' yang ada di state.
    """
    intent = state.get("intent", "casual_chat")
    
    if intent == "finance_record":
        return "finance"
    elif intent == "inventory_query":
        return "inventory"
    else:
        return "casual"

# 1. Inisialisasi Graph dengan model State kita
workflow = StateGraph(AgentState)

# 2. Daftarkan semua Node (tugas) yang sudah kita buat
workflow.add_node("analyzer", analyze_intent)
workflow.add_node("finance", finance_agent)
workflow.add_node("inventory", inventory_agent)
workflow.add_node("casual", casual_agent)

# 3. Tentukan titik masuk (Entry Point)
# Saat user nge-chat, node pertama yang dipanggil adalah 'analyzer'
workflow.set_entry_point("analyzer")

# 4. Tambahkan percabangan bersyarat (Conditional Edges)
# Setelah 'analyzer' selesai, lanjut ke mana? Tanya fungsi `route_based_on_intent`
workflow.add_conditional_edges(
    "analyzer",                 # Node asal
    route_based_on_intent,      # Fungsi penentu arah
    {                           # Mapping hasil fungsi -> Node tujuan
        "finance": "finance",
        "inventory": "inventory",
        "casual": "casual"
    }
)

# 5. Tentukan titik keluar (Exit Point)
# Setelah masing-masing agent selesai bertugas, workflow selesai (END).
workflow.add_edge("finance", END)
workflow.add_edge("inventory", END)
workflow.add_edge("casual", END)

# 6. Compile (gabungkan) workflow menjadi sebuah aplikasi yang siap dijalankan
app_graph = workflow.compile()

# Contoh cara menjalankan:
# result = await app_graph.ainvoke({"messages": [{"role": "user", "content": "stok beras sisa berapa?"}], "business_id": "123"})
