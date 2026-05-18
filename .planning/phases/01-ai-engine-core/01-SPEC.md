# Phase 1: AI Engine Core — Specification

**Created:** 2026-05-18
**Ambiguity score:** 0.10
**Requirements:** 5 locked

## Goal

Gemini API terintegrasi penuh dengan function calling tools yang bisa membaca data transaksi, produk, dan inventori per business_id — menjadi "otak" AI-COO.

## Background

Backend sudah memiliki FinanceService, ProductService, dan InventoryService dengan metode aggregation yang lengkap. ChatService ada tapi hanya CRUD (save/load chat history), belum terhubung ke LLM manapun. Frontend punya halaman chat tapi hanya mengirim/menerima text tanpa intelligence. Tidak ada dependency `google-generativeai` di project saat ini. Tidak ada file `ai_engine.py` atau `ai_tools.py`.

## Requirements

1. **Gemini Client**: google-generativeai SDK terintegrasi dan bisa memanggil Gemini API.
   - Current: Tidak ada SDK Google AI di project, tidak ada service AI
   - Target: `ai_engine.py` service yang menginisialisasi Gemini client dari `GEMINI_API_KEY` env var dan bisa generate response
   - Acceptance: Unit test memanggil Gemini API dengan prompt sederhana dan mendapat response text dalam < 5 detik

2. **Transaction Tools**: AI bisa query data transaksi via function calling.
   - Current: FinanceService.get_transactions() ada tapi hanya dipanggil dari API endpoint
   - Target: Function calling tool `get_transactions(business_id, date_from, date_to, type)` yang dipanggil AI secara otomatis
   - Acceptance: AI menjawab "berapa total pengeluaran minggu ini?" dengan angka yang cocok dengan database

3. **Product & Inventory Tools**: AI bisa query data produk dan stok via function calling.
   - Current: ProductService dan InventoryService ada tapi hanya via REST API
   - Target: Function calling tools `get_products(business_id)` dan `get_inventory(business_id)` yang bisa dipanggil AI
   - Acceptance: AI menjawab "produk apa yang stoknya hampir habis?" dengan data akurat

4. **Financial Summary Tool**: AI bisa mendapat ringkasan keuangan dalam satu call.
   - Current: FinanceService.get_dashboard_summary() mengembalikan dict aggregation
   - Target: Function calling tool `get_financial_summary(business_id, period)` yang mengembalikan revenue, expenses, profit, transaction count
   - Acceptance: AI menjawab "bagaimana kondisi keuangan bulan ini?" dengan breakdown lengkap

5. **System Prompt**: AI memahami konteks bisnis Indonesia dan merespon sesuai persona.
   - Current: Tidak ada system prompt
   - Target: System prompt yang mendefinisikan AI sebagai "COO virtual" bisnis, merespon dalam Bahasa Indonesia, memahami terminologi bisnis lokal
   - Acceptance: AI merespon dalam Bahasa Indonesia dengan tone profesional tapi friendly

## Boundaries

**In scope:**
- Install google-generativeai dependency
- `ai_engine.py` — Gemini client initialization, chat completion, tool orchestration
- `ai_tools.py` — Function calling tool definitions (get_transactions, get_products, get_inventory, get_financial_summary)
- System prompt design untuk konteks bisnis Indonesia
- Config update (GEMINI_API_KEY di settings)
- Basic error handling (API timeout, rate limit, invalid key)

**Out of scope:**
- Chat UI upgrade — Phase 2
- Dashboard insight cards — Phase 3
- Streaming response — Phase 2
- Daily briefing scheduler — Phase 4
- Invoice generation — Phase 5
- Caching layer — premature optimization, nanti jika perlu

## Constraints

- GEMINI_API_KEY wajib via environment variable (NEVER hardcoded)
- Semua function calling tools WAJIB filter by business_id (multi-tenancy)
- Response time target < 5 detik untuk simple queries
- Gunakan `gemini-2.0-flash` model (cost-effective)

## Acceptance Criteria

- [ ] `google-generativeai` terinstall dan importable di server
- [ ] `ai_engine.py` bisa initialize Gemini client dari env var
- [ ] Function calling tool `get_transactions` mengembalikan data yang benar per business_id
- [ ] Function calling tool `get_products` mengembalikan data yang benar per business_id
- [ ] Function calling tool `get_inventory` mengembalikan data yang benar per business_id
- [ ] Function calling tool `get_financial_summary` mengembalikan aggregated data
- [ ] System prompt merespon dalam Bahasa Indonesia
- [ ] Error handling untuk missing API key, timeout, dan rate limit
- [ ] Semua tools enforce business_id isolation (multi-tenant safe)

## Ambiguity Report

| Dimension          | Score | Min  | Status | Notes                              |
|--------------------|-------|------|--------|----------------------------------  |
| Goal Clarity       | 0.95  | 0.75 | ✓      | Specific: Gemini + function calling |
| Boundary Clarity   | 0.90  | 0.70 | ✓      | Clear in/out scope list            |
| Constraint Clarity | 0.85  | 0.65 | ✓      | Multi-tenancy, env vars, model     |
| Acceptance Criteria| 0.90  | 0.70 | ✓      | 9 pass/fail criteria               |
| **Ambiguity**      | 0.10  | ≤0.20| ✓      |                                    |

## Interview Log

| Round | Perspective     | Question summary               | Decision locked                          |
|-------|-----------------|-------------------------------|------------------------------------------|
| 1     | Researcher      | What AI SDK exists today?     | None — need google-generativeai install  |
| 2     | Researcher      | What data services exist?     | Finance, Product, Inventory services OK  |
| 3     | Simplifier      | Minimum viable AI engine?     | Function calling + 4 tools + system prompt |
| 4     | Boundary Keeper | What's NOT this phase?        | Chat UI, streaming, dashboard insights   |
| 5     | Failure Analyst | What goes wrong?              | Missing API key, rate limits, data leak  |

---

*Phase: 01-ai-engine-core*
*Spec created: 2026-05-18*
*Next step: discuss Phase 1 — implementation decisions (Gemini model config, tool schema design, error handling strategy)*
