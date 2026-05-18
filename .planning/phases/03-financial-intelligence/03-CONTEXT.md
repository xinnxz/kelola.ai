# Phase 3: Financial Intelligence - Context

**Gathered:** 2026-05-18
**Status:** Ready for planning

<domain>
## Phase Boundary

Phase 3 fokus pada **proactive AI insights di dashboard** — bukan menunggu user bertanya. Saat user buka aplikasi, mereka langsung lihat analisis bisnis: tren, top expenses, health score, anomali ringan.

Phase 3 TIDAK overlap dengan Phase 4 (Daily Briefing — itu morning summary terjadwal) atau Phase 7 (Anomaly Detection — itu alerting system terpisah). Phase 3 adalah **dashboard widget layer** — on-demand insights yang di-cache per session.

</domain>

<decisions>
## Implementation Decisions

### Insight Categories (4 jenis)
- **D-01:** **Trend insight** — Analisis trend revenue/expense/profit vs periode sebelumnya (this_month vs last_month). Output: arah (naik/turun/stabil) + persentase + 1-2 kalimat narasi AI.
- **D-02:** **Top expenses insight** — Top 3 kategori pengeluaran bulan ini + narasi AI ("Pengeluaran terbesar di kategori X (Rp Y), naik Z% dari bulan lalu, kemungkinan karena ...").
- **D-03:** **Health score insight** — Score 0-100 berbasis 4 metrik tertimbang: profit margin (40%), revenue growth (30%), expense control (20%), cash position (10%). Narasi AI menjelaskan score-nya.
- **D-04:** **Quick recommendation** — 1 saran action item paling impactful saat ini (e.g. "Pengeluaran 'Bahan Baku' naik 25%, cek apakah ada kenaikan harga supplier").

### Calculation Strategy
- **D-05:** Semua angka hitung di **InsightService** (Python), bukan di AI. AI cuma menyusun narasi dari angka yang sudah dihitung.
- **D-06:** Reuse `FinanceService.get_financial_summary()` untuk get aggregate per period.
- **D-07:** Health score formula didefinisikan di kode (deterministic, dapat di-test), bukan minta AI tebak.
- **D-08:** Period comparison: this_month vs last_month (default), customizable later.

### AI Narrative Generation
- **D-09:** Pakai non-streaming `generate_content_async()` (simple model, low temp 0.5, max_tokens 200 per insight).
- **D-10:** Prompt template per insight type — structured prompt minta AI output 1-2 kalimat dalam Bahasa Indonesia.
- **D-11:** Parallel generation: 4 insight di-generate concurrent via `asyncio.gather()` — total wall-time setara 1 AI call.
- **D-12:** Fallback narasi kalau AI gagal: template string dengan placeholder angka.

### Caching
- **D-13:** Cache insight per `business_id` selama **1 jam** (in-memory, simple dict + TTL). Tidak perlu Redis untuk Phase 3 — single-instance backend, restart OK.
- **D-14:** Cache key: `{business_id}:{period}:{insight_type}` (untuk granular invalidation di future).
- **D-15:** Manual invalidate endpoint: `POST /api/insights/refresh` — hapus cache untuk current business, force regenerate.

### API Design
- **D-16:** Single endpoint `GET /api/insights/` return semua 4 insight sekaligus (FE tidak perlu 4 round-trip).
- **D-17:** Response shape:
  ```json
  {
    "generated_at": "2026-05-18T...",
    "period": "this_month",
    "insights": {
      "trend": { "title": "...", "value": "+12%", "narrative": "...", "icon": "trending-up" },
      "top_expenses": { "title": "...", "items": [...], "narrative": "..." },
      "health_score": { "score": 78, "label": "Sehat", "narrative": "...", "breakdown": {...} },
      "recommendation": { "title": "...", "narrative": "...", "action_link": "..." }
    }
  }
  ```

### Frontend Component Design
- **D-18:** Single `AIInsightSection` component di dashboard, di atas KPI cards.
- **D-19:** Grid 4 cards (2x2 di tablet, 4x1 di desktop, stack di mobile).
- **D-20:** Setiap card: icon + title + main metric + narrative (max 2 lines). Klik → expand modal atau navigate ke chat dengan konteks.
- **D-21:** Loading state: skeleton cards (jangan kosong/blank). Error state: friendly "Coba muat ulang" button.

### Claude's Discretion
- Exact health score weight tuning (start dengan rasio di D-03, iterasi nanti)
- AI prompt exact wording per insight type
- Cache TTL fine-tuning (start 1 jam)
- Icon choice per insight card

</decisions>

<specifics>
## Specific Ideas

- Health score harus **explainable** — tampilkan breakdown saat klik (profit margin contributes X, growth contributes Y, etc).
- Narrative AI HARUS include angka spesifik (Rp X,XXX,XXX), bukan generalisasi.
- Recommendation card SELALU punya satu CTA — bisa "Tanya AI lebih lanjut" (link ke /chat dengan prefilled question) atau "Lihat detail".
- Saat user belum punya data (new business, no transactions yet), tampilkan empty state edukatif: "Tambahkan transaksi pertamamu untuk dapat insight AI".

</specifics>

<canonical_refs>
## Canonical References

### Existing Services (reusable)
- `server/app/services/finance_service.py::FinanceService.get_financial_summary` — period totals
- `server/app/services/finance_service.py::FinanceService.list_transactions` — filtered transactions for top-expense calc
- `server/app/services/ai_engine.py::ai_engine` — for narrative generation (singleton)

### Existing Models
- `server/app/models/transaction.py::Transaction` — amount, type, category, recorded_at, business_id

### New Files Expected
- `server/app/services/insight_service.py` — NEW core
- `server/app/api/insights.py` — NEW router
- `server/app/schemas/insight.py` — NEW Pydantic schemas
- `client/src/hooks/useInsights.ts` — NEW hook
- `client/src/components/dashboard/AIInsightCard.tsx` — NEW component
- `client/src/components/dashboard/AIInsightSection.tsx` — NEW grid wrapper

### Configuration
- `server/app/main.py` — register new router `app.include_router(insights.router, prefix="/api/insights", ...)`

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable patterns
- `FinanceService` punya `get_financial_summary(db, business_id, date_from, date_to)` — return Pydantic `FinancialSummary {total_revenue, total_expense, profit, transaction_count}`. Pakai dua call untuk get this_month vs last_month.
- `FinanceService.list_transactions(type_filter="expense", ...)` returns transactions — aggregate by category untuk top expenses.
- AI Engine singleton sudah punya `_ensure_initialized()` — tidak perlu re-init untuk insight narratives.
- TanStack Query di FE — pakai `useQuery` dengan staleTime tinggi untuk insight (jarang berubah).

### Patterns to mimic
- KPI Cards di dashboard pakai `<KpiCard>` component — design language insight card sebaiknya konsisten.
- Period helper di `ai_tools.py::_period_to_dates` — bisa di-extract ke `app/core/datetime_utils.py` jika dipakai di insight juga.

### Gotchas
- AI narrative generation parallel via asyncio.gather → kalau salah satu fail, jangan kill semua. Wrap masing-masing dengan try/except, return fallback string.
- In-memory cache di Python process → restart server = cache hilang. Acceptable untuk Phase 3 (warm-up minimal). Pindah ke Redis di Phase 5+.
- Multi-tenancy: cache key WAJIB include business_id — jangan sampai business A lihat insight business B.

</code_context>

<deferred>
## Deferred Ideas

- Redis caching — Phase 5+ jika scale meningkat
- Custom period selector (last 7 days, last 90 days) — Phase 4+
- Multi-business comparison (kalau user punya 2+ bisnis) — v2
- PDF export insight — Phase 5 (invoice phase punya PDF infra)
- Cohort/segment analysis (customer LTV) — v2+
- "Why did profit drop?" deep-dive explanation — bisa jadi Phase 3.5 enhancement

</deferred>

---

*Phase: 03-financial-intelligence*
*Context gathered: 2026-05-18*
