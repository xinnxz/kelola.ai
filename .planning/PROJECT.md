# Kelola.AI — Project Summary

> Distilled dari `docs/01-06`. Dibaca oleh AI agents untuk konteks proyek.

## Core Value

**"Karyawan Digital AI yang bekerja 24/7 untuk bisnis UMKM Indonesia — 10-50x lebih murah dari hire karyawan manusia."**

Kelola.AI memecahkan masalah: 65.4 juta UMKM Indonesia kehilangan daya saing karena 87% masih menjalankan operasional secara manual, menghabiskan 30-40% waktu untuk administrasi rutin.

## Target Market

| Segmen | Deskripsi | Beachhead |
|--------|-----------|-----------|
| Primary | UMKM F&B (Resto, Cafe, Catering) | ⭐ Bandung & Jakarta |
| Secondary | UMKM Retail & Online Shop | Phase 2 |
| Tertiary | UMKM Jasa & Bisnis Menengah | Phase 3+ |

**Mengapa F&B duluan:** Pain point paling akut (food waste, margin tipis, volume transaksi tinggi), data-rich, komunitas kuat, willingness to pay tinggi.

## Business Model

- **Revenue:** SaaS Subscription (85% Y1)
- **Tiers:** Starter Rp99K → Growth Rp299K → Business Rp499K → Enterprise Custom
- **LTV:CAC Ratio:** 12-20x (sangat sehat)
- **Gross Margin:** ~79%
- **Break Even:** Month 10
- **Year 1 Target:** 200 paying users, MRR Rp 40jt, ARR Rp 480jt

## Tech Stack

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| **Backend API** | FastAPI (Python 3.12) | Async-first, auto OpenAPI docs, tipe Python |
| **Frontend** | Next.js 15 (React) | SSR, App Router, PWA support |
| **Database** | PostgreSQL (Supabase) | Relational + JSONB, RLS, realtime |
| **Auth** | Supabase Auth + JWT | Managed auth, social login |
| **AI/LLM** | Gemini 2.0 Flash | Cost-effective, vision capable |
| **AI Orchestration** | LangGraph | Multi-agent state machine |
| **RAG Engine** | RAGFlow | Deep document understanding |
| **Payment** | Xendit | Indonesia-focused payment gateway |
| **Deployment** | Vercel (FE) + Railway (BE) | Auto-deploy, scalable |
| **Secrets** | Infisical | Encrypted env management |

## Architecture Principles

1. **3-Layer Architecture:** API → Service → Model (strict separation)
2. **Multi-Tenancy:** `business_id` isolation di setiap query (anti-IDOR)
3. **Typed Context:** `UserContext` Pydantic model di setiap protected endpoint
4. **Atomic Operations:** Critical business logic dalam database transactions
5. **Schema Separation:** Create, Update, Response, Filter schemas terpisah

## Key Decisions

| # | Decision | Rationale | Date |
|---|----------|-----------|------|
| D-01 | Supabase sebagai auth provider | Managed JWT + social login + RLS | 2026-05-15 |
| D-02 | UserContext typed (bukan raw dict) | Type safety untuk business_id isolation | 2026-05-15 |
| D-03 | FinanceService pattern (service layer) | Centralized business logic, testable | 2026-05-16 |
| D-04 | Decimal(15,2) untuk monetary values | Precision, no floating point errors | 2026-05-16 |
| D-05 | PATCH semantics untuk partial updates | Consistent API behavior | 2026-05-16 |
| D-06 | GSD sebagai development methodology | Structured spec → discuss → execute → verify | 2026-05-17 |

## Canonical References

| Dokumen | Path | Isi |
|---------|------|-----|
| Vision & Problem | `docs/01_VISION_AND_PROBLEM.md` | Why Kelola.AI exists |
| Market Research | `docs/02_MARKET_RESEARCH.md` | TAM/SAM/SOM, competitors |
| Business Model | `docs/03_BUSINESS_MODEL_CANVAS.md` | BMC, pricing, unit economics |
| Product Requirements | `docs/04_PRODUCT_REQUIREMENTS.md` | User stories, MVP scope |
| Technical Architecture | `docs/05_TECHNICAL_ARCHITECTURE.md` | System design, DB schema |
| Development Roadmap | `docs/06_DEVELOPMENT_ROADMAP.md` | Phase timeline, milestones |
| Tools Reference | `docs/tools_reference_guide.md` | GSD, Claude Skills overview |

---

*Last updated: 2026-05-17*
*Source: docs/01-06*
