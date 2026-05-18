# Kelola.AI

## What This Is

Kelola.AI adalah AI Chief Operating Officer (AI-COO) untuk bisnis owner Indonesia dengan omset Rp 50jt - 2M/bulan. Platform ini menganalisis data keuangan secara otomatis, memprediksi masalah sebelum terjadi, dan mengotomasi tugas-tugas operasional repetitif — sehingga bisnis owner bisa fokus pada strategi, bukan administrasi.

## Core Value

Bisnis owner mendapat insight keuangan real-time dan actionable dari AI tanpa perlu keahlian akuntansi — sehingga setiap keputusan bisnis didasarkan pada data, bukan feeling.

## Requirements

### Validated

<!-- Shipped and confirmed valuable. Inferred from existing codebase. -->

- ✓ **AUTH**: User signup/login via Supabase Auth — v0.1 (foundation)
- ✓ **BIZ**: Business onboarding dengan profile setup — v0.1
- ✓ **TXN**: CRUD transaksi keuangan (income/expense) — v0.1
- ✓ **PROD**: Manajemen produk (CRUD, kategorisasi) — v0.1
- ✓ **INV**: Manajemen inventori (stock tracking, movement) — v0.1
- ✓ **CHAT-CRUD**: Chat history CRUD (threading, multi-tenancy) — v0.1
- ✓ **DASH**: Dashboard UI (Next.js, responsive layout) — v0.1
- ✓ **DEPLOY**: Production deployment Railway (backend) + Vercel (frontend) — v0.1
- ✓ **MULTI-TENANT**: Data isolation per business_id di semua query — v0.1

### Active

<!-- Current scope. Building toward these — the AI-COO pivot. -->

- [ ] Gemini AI Engine integration (core AI brain)
- [ ] AI-powered chat yang bisa query data bisnis real-time
- [ ] Financial Intelligence dashboard (proactive AI insights)
- [ ] AI Daily Briefing (morning summary otomatis)
- [ ] Invoice automation (generate, send, track)
- [ ] Cashflow prediction (30/60/90 hari ke depan)
- [ ] Anomaly detection (pengeluaran tidak wajar)
- [ ] Integration Hub (bank import, WhatsApp notif)

### Out of Scope

<!-- Explicit boundaries. Includes reasoning to prevent re-adding. -->

- Mobile native app — Web-first strategy, PWA later jika validated
- Multi-currency support — Target market Indonesia only (IDR)
- POS/Point-of-Sale integration — Terlalu kompleks untuk v1, fokus ke AI value
- Payroll/HR module — Bukan core value, ada tools lain untuk ini
- E-commerce storefront — Bukan marketplace, fokus ke business intelligence
- Blockchain/crypto — Tidak relevan dengan target market

## Context

- **Tech Stack**: Python FastAPI (backend) + Next.js TypeScript (frontend) + PostgreSQL + Supabase Auth
- **Production**: Railway (backend, port 8000) + Vercel (frontend)
- **AI Engine**: Google Gemini API (gemini-2.0-flash) — dipilih karena cost-effective dan Function Calling support
- **Existing Services**: FinanceService, InventoryService, ProductService, ChatService sudah memiliki data aggregation methods yang akan digunakan AI
- **Database Models**: Business, Transaction, Product, Inventory, Chat — semua sudah multi-tenant via business_id
- **Key Gap**: ChatService hanya CRUD, belum terintegrasi LLM. Ini prioritas #1 untuk pivot.

## Constraints

- **Tech Stack**: Harus tetap FastAPI + Next.js (sudah production, tidak bisa ganti)
- **Budget**: Gemini API free tier dulu, upgrade ke paid setelah revenue
- **Security**: API key Gemini HARUS via environment variable, NEVER hardcoded
- **Multi-tenancy**: Setiap AI query WAJIB di-filter per business_id (data isolation)
- **Performance**: AI response < 5 detik untuk chat, < 15 detik untuk analisis kompleks
- **Dependencies**: Minimal new dependencies — google-generativeai, apscheduler saja

## Key Decisions

<!-- Decisions that constrain future work. Add throughout project lifecycle. -->

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Gemini 2.0 Flash sebagai LLM | Cost-effective, function calling support, cepat | — Pending |
| Function Calling untuk data access | AI bisa query database tanpa raw SQL exposure | — Pending |
| Supabase Auth (bukan custom) | Sudah production-proven, OAuth ready | ✓ Good |
| Railway + Vercel deployment | Murah, auto-scaling, GitHub integration | ✓ Good |
| Multi-tenant via business_id filter | Simpel, proven, tidak perlu separate DB | ✓ Good |
| Monorepo structure (server/ + client/) | Satu repo, deploy terpisah, shared types | ✓ Good |

---
*Last updated: 2026-05-18 after GSD initialization (brownfield)*
