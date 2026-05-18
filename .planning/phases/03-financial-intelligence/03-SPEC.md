# Phase 3: Financial Intelligence — Specification

**Created:** 2026-05-18
**Ambiguity score:** 0.13
**Requirements:** 5 locked (FIN-01 through FIN-05)

## Goal

Dashboard menampilkan **4 AI-generated insight cards** di atas KPI cards: trend analysis, top expenses, business health score, dan quick recommendation. Insight di-generate proaktif (tidak menunggu user tanya) dengan narasi AI yang mention angka spesifik.

## Background

Dashboard saat ini hanya menampilkan angka mentah (KPI cards: revenue, expense, profit, stock alert). Itu tidak unique — semua aplikasi bookkeeping punya itu. **Diferensiator Kelola.AI = proaktif menjelaskan "kenapa" di balik angka, bukan cuma "berapa".**

Stack siap untuk ini: `FinanceService` punya aggregation methods, `AIEngine` singleton sudah ready dari Phase 1. Yang perlu: orchestrator service (`InsightService`) yang gabungkan data calculation + AI narrative, plus dashboard UI section baru.

## Requirements

1. **Trend Insight**: Dashboard tampilkan trend revenue/expense/profit (vs bulan lalu) dengan narasi AI.
   - Current: Tidak ada — user hanya lihat angka absolute
   - Target: Card "Trend Bulanan" dengan: arrow icon (up/down/flat), % change, narrative AI 1-2 kalimat
   - Acceptance: Card menampilkan misal "+12% revenue, AI: 'Revenue bulan ini Rp 45jt, naik 12% dari bulan lalu. Faktor utama: penjualan produk X meningkat.'"

2. **Top Expenses Insight**: Top 3 kategori pengeluaran + narrative AI.
   - Current: User harus drill ke /transactions dan sort manual
   - Target: Card list top 3 categories dengan amount + total share %, narrative AI singkat
   - Acceptance: Card list misal "Bahan Baku Rp 8jt (32%), Sewa Rp 5jt (20%), Listrik Rp 3jt (12%). AI: 'Pengeluaran bahan baku naik 25%, cek apakah ada kenaikan harga supplier.'"

3. **Business Health Score**: Score 0-100 dengan label dan breakdown.
   - Current: Tidak ada — user tidak punya satu metric tunggal "bisnis lo sehat atau ngga"
   - Target: Card dengan score 0-100, label (Bahaya/Hati-hati/Cukup/Sehat/Sangat Sehat), narrative AI
   - Acceptance: Card tampilkan "Score: 78 / Sehat. AI: 'Profit margin lo 22%, growth 12% MoM. Yang perlu diperhatikan: expense control sedikit longgar.'"
   - Formula: profit_margin (40%) + revenue_growth (30%) + expense_control (20%) + cash_position (10%)

4. **Quick Recommendation**: Satu actionable suggestion paling impactful.
   - Current: Tidak ada — user harus cari sendiri opportunity di data
   - Target: Card dengan 1 saran tindakan + CTA "Tanya AI lebih lanjut" (link ke chat)
   - Acceptance: Card tampilkan misal "💡 Produk 'Paket Hemat' laku 3x lebih banyak di weekend. Consider tambah promo weekend khusus."

5. **Insight Refresh**: Insights di-cache dan auto-refresh saat transaction berubah.
   - Current: N/A
   - Target: Cache 1 jam per business; manual refresh button; auto-invalidate saat user create/delete transaction (Phase 3.5 — atau just respect cache TTL untuk MVP)
   - Acceptance: First load generate (3-5 detik); subsequent load instant (cached); klik refresh → regenerate

## Boundaries

**In scope:**
- `InsightService` di backend (calculation + AI narrative orchestration)
- `POST /api/insights/refresh` + `GET /api/insights/` endpoints
- In-memory cache (1 jam TTL)
- Pydantic schemas untuk insight response
- Frontend `useInsights()` hook
- `AIInsightSection` component (4-card grid)
- `AIInsightCard` reusable card component
- Empty state untuk new business (no transactions)
- Loading state (skeleton cards)
- Error state (friendly retry button)

**Out of scope:**
- Daily briefing morning summary — Phase 4
- Anomaly alerts (push notification, dashboard banner) — Phase 7
- Cashflow prediction — Phase 6
- Redis caching — defer ke Phase 5+
- Custom period selector (last 7d, last 90d) — defer
- Multi-business comparison — v2
- PDF export insight — defer (Phase 5 punya PDF infra)
- Insight historical archive (lihat insight 1 bulan lalu) — v2

## Constraints

- Total insight generation latency < 8 detik (4 parallel AI calls + DB queries)
- AI narrative max 200 tokens per insight (cost control)
- Health score formula deterministic (test-able)
- Multi-tenancy enforced: cache key + DB query filter by business_id
- Tidak boleh blocking dashboard load — kalau AI gagal, tetap render dengan fallback narrative
- Bundle size: tidak boleh tambah heavy dependency (gunakan existing recharts kalau perlu chart)

## Acceptance Criteria

- [ ] `GET /api/insights/` returns 4 insight categories dengan struktur konsisten
- [ ] Health score 0-100 dengan label yang benar (test 5 cases: <30, <50, <70, <85, >=85)
- [ ] Top expenses correctly aggregated by category (test dengan fixture transactions)
- [ ] Trend correctly compares this_month vs last_month
- [ ] AI narrative include angka spesifik (regex check: contains "Rp " or "%")
- [ ] Cache hit second call: < 100ms response time
- [ ] `POST /api/insights/refresh` clears cache, returns fresh insights
- [ ] Empty state rendered jika business punya 0 transactions
- [ ] 4 cards render di dashboard (di atas KPI cards)
- [ ] Skeleton loading state saat first fetch
- [ ] Click card → opens chat dengan prefilled context question (optional, Phase 3.5)
- [ ] Mobile responsive (stack 4 cards vertically)

## Ambiguity Report

| Dimension          | Score | Min  | Status | Notes                              |
|--------------------|-------|------|--------|------------------------------------|
| Goal Clarity       | 0.92  | 0.75 | ✓      | 4 insight types defined            |
| Boundary Clarity   | 0.90  | 0.70 | ✓      | In/out scope explicit               |
| Constraint Clarity | 0.82  | 0.65 | ✓      | Latency, cache, multi-tenancy     |
| Acceptance Criteria| 0.88  | 0.70 | ✓      | 12 criteria, mostly measurable     |
| **Ambiguity**      | 0.13  | ≤0.20| ✓      |                                    |

## Interview Log

| Round | Perspective | Question                              | Decision locked                       |
|-------|-------------|--------------------------------------|---------------------------------------|
| 1     | Researcher  | Calculate in Python or via AI?       | Python (deterministic) + AI narrative |
| 2     | Simplifier  | Cache: Redis or in-memory?           | In-memory, 1h TTL, Redis di Phase 5+ |
| 3     | Boundary    | One endpoint or four?                | One — frontend tidak perlu 4 round-trip |
| 4     | Failure     | Apa kalau AI gagal narrative?        | Fallback template string + log warning |
| 5     | Researcher  | Health score formula?                | profit_margin 40% + growth 30% + expense_control 20% + cash 10% |
| 6     | Researcher  | Empty state for new biz?             | Educative empty state with CTA "tambah transaksi" |

---

*Phase: 03-financial-intelligence*
*Spec created: 2026-05-18*
