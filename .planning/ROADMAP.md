# Roadmap: Kelola.AI

## Overview

Kelola.AI bertransformasi dari aplikasi bookkeeping sederhana menjadi AI-COO platform. Foundation sudah production-ready (auth, CRUD, deploy). Roadmap ini fokus pada 7 phase untuk membangun layer AI di atas foundation yang sudah ada — dimulai dari AI engine core, lalu chat intelligence, financial insights, daily briefing, invoice automation, predictive analytics, dan anomaly detection.

## Milestones

- ✅ **v0.1 Foundation** - Phase 0 (shipped 2026-05-17)
- 🚧 **v1.0 AI-COO MVP** - Phases 1-7 (in progress)

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

<details>
<summary>✅ v0.1 Foundation (Phase 0) - SHIPPED 2026-05-17</summary>

### Phase 0: Foundation
**Goal**: Production-ready bookkeeping app with auth, CRUD, and deployment
**Plans**: Completed

Plans:
- [x] 00-01: Supabase Auth + login/register pages
- [x] 00-02: Transaction CRUD + finance service
- [x] 00-03: Product & inventory management
- [x] 00-04: Chat history CRUD (threading)
- [x] 00-05: Dashboard UI layout
- [x] 00-06: Railway + Vercel production deployment

</details>

### 🚧 v1.0 AI-COO MVP (In Progress)

**Milestone Goal:** Transform bookkeeping app into intelligent AI-COO that proactively helps business owners make data-driven decisions.

- [x] **Phase 1: AI Engine Core** - Integrate Gemini API with function calling to access business data ✅ 2026-05-18
- [x] **Phase 2: AI Chat Intelligence** - Upgrade chat from CRUD-only to AI-powered conversations ✅ 2026-05-18
- [x] **Phase 3: Financial Intelligence** - AI-generated insights on dashboard (not just raw numbers) ✅ 2026-05-18
- [ ] **Phase 4: Daily Briefing** - Automated morning business summary
- [ ] **Phase 5: Invoice Automation** - Generate, track, and manage invoices with AI assistance
- [ ] **Phase 6: Predictive Analytics** - Cashflow forecasting and stock reorder predictions
- [ ] **Phase 7: Anomaly Detection** - Alert on unusual spending patterns

## Phase Details

### Phase 1: AI Engine Core
**Goal**: Gemini API fully integrated with function calling tools that can read transaction, product, and inventory data per business
**Depends on**: Phase 0 (foundation — complete)
**Requirements**: [AI-01, AI-02, AI-03, AI-04, AI-05]
**Success Criteria** (what must be TRUE):
  1. Gemini API responds to a test prompt within 5 seconds
  2. Function calling successfully queries transactions table filtered by business_id
  3. Function calling successfully queries products and inventory filtered by business_id
  4. System prompt includes Indonesian business context and responds in Bahasa Indonesia
**Plans**: TBD

Plans:
- [x] 01-01: Gemini client setup + config + dependency install ✅
- [x] 01-02: Function calling tools (get_transactions, get_products, get_inventory, get_financial_summary, get_top_products) ✅
- [x] 01-03: AI Engine + Tools integration + Chat API wiring + Frontend hook update ✅

### Phase 2: AI Chat Intelligence
**Goal**: Chat interface upgraded from CRUD-only to AI-powered conversations that answer business questions with real data
**Depends on**: Phase 1
**Requirements**: [CHAT-01, CHAT-02, CHAT-03, CHAT-04, CHAT-05]
**Success Criteria** (what must be TRUE):
  1. User asks "berapa profit bulan ini?" and gets accurate number from database
  2. User asks "produk apa yang paling laku?" and gets correct answer
  3. Chat maintains conversation context within session
  4. Chat history is persisted and reviewable
**Plans**: 3 plans defined (see `.planning/phases/02-ai-chat-intelligence/`)

Plans:
- [x] 02-01: Backend streaming (SSE) + `AIEngine.chat_stream()` method ✅ 2026-05-18
- [x] 02-02: Frontend streaming consumer (fetch+ReadableStream, token-by-token + tool chips) ✅ 2026-05-18
- [x] 02-03: Conversation sidebar + suggested follow-up questions ✅ 2026-05-18

### Phase 3: Financial Intelligence
**Goal**: Dashboard displays AI-generated business insights instead of just raw financial numbers
**Depends on**: Phase 1
**Requirements**: [FIN-01, FIN-02, FIN-03, FIN-04, FIN-05]
**Success Criteria** (what must be TRUE):
  1. Dashboard shows AI insight cards (trend analysis, top expenses, health score)
  2. Health score (0-100) calculated from real financial data
  3. Insights refresh when new transactions are added
  4. AI explains "why" behind each insight in plain language
**Plans**: 3 plans defined (see `.planning/phases/03-financial-intelligence/`)

Plans:
- [x] 03-01: `InsightService` — calculation (trend, top expenses, health score) + AI narrative + in-memory cache ✅ 2026-05-18
- [x] 03-02: Insight API endpoints (`GET /api/insights/`, `POST /api/insights/refresh`) ✅ 2026-05-18
- [x] 03-03: Dashboard `AIInsightSection` (4-card grid above KPI cards) ✅ 2026-05-18

### Phase 4: Daily Briefing
**Goal**: AI generates automated morning briefing summarizing yesterday's business activity with action items
**Depends on**: Phase 3
**Requirements**: [BRIEF-01, BRIEF-02, BRIEF-03, BRIEF-04]
**Success Criteria** (what must be TRUE):
  1. Briefing generated automatically containing revenue, expenses, profit summary
  2. Briefing includes anomalies and action items
  3. Briefing visible on dashboard when user logs in
**Plans**: TBD

Plans:
- [ ] 04-01: Briefing generation service + scheduler
- [ ] 04-02: Briefing API + storage
- [ ] 04-03: Briefing card UI on dashboard

### Phase 5: Invoice Automation
**Goal**: Users can generate professional PDF invoices from transaction data with AI-suggested recurring invoices
**Depends on**: Phase 2
**Requirements**: [INV-01, INV-02, INV-03, INV-04]
**Success Criteria** (what must be TRUE):
  1. User generates PDF invoice from transaction data
  2. Invoice has professional template with business branding
  3. Invoice status tracking works (sent, paid, overdue)
**Plans**: TBD

Plans:
- [ ] 05-01: Invoice model + service
- [ ] 05-02: PDF generation (WeasyPrint or ReportLab)
- [ ] 05-03: Invoice management UI

### Phase 6: Predictive Analytics
**Goal**: AI predicts cashflow 30/60/90 days ahead and stock reorder points based on historical patterns
**Depends on**: Phase 3
**Requirements**: [PRED-01, PRED-02, PRED-03, PRED-04]
**Success Criteria** (what must be TRUE):
  1. Cashflow prediction chart shows 30-day forecast
  2. Early warning displayed when predicted cashflow goes negative
  3. Stock reorder suggestions generated for low-inventory items
**Plans**: TBD

Plans:
- [ ] 06-01: Prediction engine (time-series analysis using historical data)
- [ ] 06-02: Prediction API endpoints
- [ ] 06-03: Prediction charts + alerts UI

### Phase 7: Anomaly Detection
**Goal**: AI automatically detects unusual spending patterns and alerts business owner
**Depends on**: Phase 3
**Requirements**: [ANOM-01, ANOM-02, ANOM-03]
**Success Criteria** (what must be TRUE):
  1. System detects transactions > 2x standard deviation from category average
  2. Alert shown on dashboard with explanation
  3. User can mark alert as "expected" or "investigate"
**Plans**: TBD

Plans:
- [ ] 07-01: Anomaly detection service (statistical analysis)
- [ ] 07-02: Alert system (model + API + notifications)
- [ ] 07-03: Alert management UI

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5 → 6 → 7
Note: Phase 2 and 3 can run in parallel (both depend on Phase 1 only).

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 0. Foundation | 6/6 | Complete | 2026-05-17 |
| 1. AI Engine Core | 3/3 | Complete | 2026-05-18 |
| 2. AI Chat Intelligence | 3/3 | Complete | 2026-05-18 |
| 3. Financial Intelligence | 3/3 | Complete | 2026-05-18 |
| 4. Daily Briefing | 0/3 | Not started | - |
| 5. Invoice Automation | 0/3 | Not started | - |
| 6. Predictive Analytics | 0/3 | Not started | - |
| 7. Anomaly Detection | 0/3 | Not started | - |
