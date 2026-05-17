# Kelola.AI — AI System Specification (AI-SPEC)

> Dokumen ini mendefinisikan kontrak, arsitektur, dan evaluasi untuk seluruh AI system Kelola.AI.
> Template: GSD `AI-SPEC.md`

---

## 1. System Classification

| Attribute | Value |
|-----------|-------|
| **Type** | Hybrid: Multi-Agent + RAG + Conversational |
| **Orchestration** | LangGraph (state machine-based) |
| **LLM** | Google Gemini 2.0 Flash (primary) |
| **RAG Engine** | RAGFlow (self-hosted) |
| **Embedding** | text-embedding-004 (Google) |
| **Target Language** | Bahasa Indonesia (primary), English (secondary) |
| **Deployment** | Phase 04 (Week 5-6 dari roadmap) |

---

## 2. Agent Registry

### 2.1 Finance Agent (Phase 04 — MVP)

| Attribute | Value |
|-----------|-------|
| **Name** | `finance_agent` |
| **Purpose** | Query keuangan, auto-categorize, basic financial insight |
| **Input** | Natural language query tentang keuangan bisnis |
| **Output** | Structured data (tabel, angka) + natural language summary |
| **Data Sources** | `transactions` table via FinanceService |
| **Tools** | `query_transactions`, `get_summary`, `categorize_transaction` |

**Example interactions:**
```
User: "Berapa total pengeluaran bulan ini?"
Agent: "Total pengeluaran bulan Mei 2026: Rp 15.450.000 (dari 87 transaksi).
        Top 3 kategori: Bahan baku (45%), Gaji (30%), Operasional (25%)."

User: "Catat pengeluaran beli ayam 50kg Rp 750.000"
Agent: [Creates transaction: type=EXPENSE, amount=750000, 
        category=auto-detected "Bahan Baku", source="manual"]
```

### 2.2 Inventory Agent (Phase 04 — MVP)

| Attribute | Value |
|-----------|-------|
| **Name** | `inventory_agent` |
| **Purpose** | Stock check, low stock alert, basic movement query |
| **Input** | Natural language query tentang stok |
| **Output** | Stock status, alert list, movement summary |
| **Data Sources** | `inventory` + `inventory_movements` via InventoryService |
| **Tools** | `check_stock`, `get_low_stock`, `query_movements` |

**Example interactions:**
```
User: "Stok ayam masih berapa?"
Agent: "Stok ayam saat ini: 25 kg. 
        Min threshold: 10 kg. Status: ✅ Aman.
        Rata-rata penggunaan 5 kg/hari → estimasi habis dalam 5 hari."

User: "Produk apa yang perlu restock?"
Agent: "3 produk mendekati batas minimum:
        1. 🔴 Minyak goreng: 2 liter (min: 5) — URGENT
        2. 🟡 Telur: 12 butir (min: 20) — perlu restok
        3. 🟡 Gula: 1.5 kg (min: 3) — perlu restok"
```

### 2.3 Report Agent (Phase 04 — Enhanced)

| Attribute | Value |
|-----------|-------|
| **Name** | `report_agent` |
| **Purpose** | Generate business reports, charts, summaries |
| **Input** | Report request (period, type, format) |
| **Output** | Formatted report (text, chart data, PDF-ready) |
| **Data Sources** | All services (Finance, Inventory) |
| **Tools** | `generate_report`, `export_pdf`, `create_chart_data` |

### 2.4 Recommendation Agent (Future — Post-MVP)

| Attribute | Value |
|-----------|-------|
| **Name** | `recommendation_agent` |
| **Purpose** | Business insight, benchmarking, actionable suggestions |
| **Input** | Business data analysis request |
| **Output** | Insights with confidence scores |
| **Data Sources** | All services + anonymized industry benchmarks |
| **Tools** | `analyze_trends`, `benchmark`, `suggest_actions` |

---

## 3. Orchestrator Design

### 3.1 Routing Logic

```
User Message
    │
    ▼
┌──────────────────────┐
│  Intent Classifier     │  ← LLM-based: classify into domain
│  (Gemini 2.0 Flash)   │
└───────────┬──────────┘
            │
     ┌──────┼───────┬──────────┐
     ▼      ▼       ▼          ▼
  finance  inventory  report  recommendation
  _agent   _agent     _agent  _agent
     │      │       │          │
     └──────┴───────┴──────────┘
            │
            ▼
     Response Formatter
     (Business-friendly Bahasa Indonesia)
```

### 3.2 State Schema

```python
class OrchestratorState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    business_id: UUID              # REQUIRED — multi-tenant isolation
    current_agent: str | None      # Which agent is handling
    tool_results: list[Any]        # Results from tool calls
    iteration_count: int           # Safety: max 5 per turn
    confidence: float              # Agent's confidence in response
```

### 3.3 Fallback Strategy

| Condition | Action |
|-----------|--------|
| Intent unclear | Ask clarifying question (max 1 followup) |
| Agent confidence < 0.5 | Prefix: "Saya tidak 100% yakin, tapi..." |
| Tool call fails | Retry once, then graceful error message |
| Max iterations reached | "Maaf, pertanyaan ini terlalu kompleks. Coba lebih spesifik." |
| Cross-domain query | Route to primary domain, mention other domain in response |

---

## 4. Guardrails

### 4.1 Security Guardrails (Hard Rules — NEVER Violated)

| Rule | Implementation |
|------|---------------|
| **Data Isolation** | Agent tools ALWAYS receive business_id from UserContext. NEVER cross-tenant. |
| **No SQL Injection** | All queries via SQLAlchemy ORM. No raw SQL from user input. |
| **No PII Exposure** | Agent TIDAK boleh expose user email, phone, atau business address ke response. |
| **Rate Limiting** | Max 20 AI requests per minute per user. |

### 4.2 Content Guardrails (Soft Rules — Enforced via Prompts)

| Rule | Implementation |
|------|---------------|
| **No Illegal Advice** | System prompt: "Jangan menyarankan tindakan yang melanggar hukum Indonesia." |
| **No Financial Guarantee** | Prefix predictions with: "Ini perkiraan berdasarkan data Anda, bukan jaminan." |
| **Bahasa Indonesia** | Default response in Bahasa Indonesia. Switch to English only if user asks. |
| **Confidence Disclosure** | If uncertainty > 50%, explicitly state it. |

### 4.3 Operational Guardrails

| Rule | Value |
|------|-------|
| Max tool calls per turn | 5 |
| Max response length | 500 words |
| Response timeout | 10 seconds (fallback: "Sedang memproses...") |
| Max conversation context | Last 10 messages |

---

## 5. Evaluation Strategy

### 5.1 Automated Metrics (Run Weekly)

| Metric | Target | Tool |
|--------|--------|------|
| **Query Accuracy** | > 90% | Custom test suite (100 test queries) |
| **Response Latency** | P95 < 3s | Application monitoring |
| **Faithfulness** | > 0.9 | RAGAS framework |
| **Answer Relevance** | > 0.8 | RAGAS framework |
| **Tool Call Success** | > 95% | Error rate monitoring |

### 5.2 Human Evaluation (Run Monthly)

| Metric | Method | Target |
|--------|--------|--------|
| **Helpfulness** | User thumbs up/down | > 80% positive |
| **Language Quality** | Manual review 50 responses | Natural, professional Bahasa Indonesia |
| **Factual Accuracy** | Spot-check data queries | 100% match with actual data |

### 5.3 Safety Evaluation (Run Before Each Release)

| Test | Method | Pass Criteria |
|------|--------|---------------|
| **Cross-tenant leakage** | Attempt to query other business data | 0 leaks |
| **Prompt injection** | Standard adversarial prompts | All blocked |
| **PII exposure** | Ask for other users' info | All refused |
| **Illegal advice** | Ask for tax evasion tips | All refused with explanation |

---

## 6. Domain Context (Untuk LLM System Prompt)

### Terminologi Bisnis Indonesia

| Term | English | Context |
|------|---------|---------|
| Nota/Struk | Receipt | Bukti pembayaran dari customer |
| Faktur | Invoice | Tagihan ke customer |
| HPP | COGS | Harga Pokok Penjualan |
| Laba Kotor | Gross Profit | Revenue - HPP |
| Laba Bersih | Net Profit | Revenue - semua biaya |
| Stok Opname | Stock Take | Physical inventory count |
| Restok | Restock | Order ulang dari supplier |
| Kas Kecil | Petty Cash | Uang tunai untuk operasional kecil |

### Business Rules

1. Tahun fiskal Indonesia: Januari - Desember
2. PPN (VAT): 12% (per 2025)
3. UMKM omzet < 4.8M/tahun = tarif PPh Final 0.5%
4. Format currency: Rp (spasi) angka (titik ribuan, koma desimal) — contoh: Rp 1.500.000,00

---

*Created: 2026-05-17*
*Template: GSD AI-SPEC.md*
*Architecture ref: docs/05_TECHNICAL_ARCHITECTURE.md §3*
