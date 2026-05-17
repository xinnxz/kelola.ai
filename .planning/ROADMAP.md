# Development Roadmap — Phase-Based (GSD Format)

> Adaptasi dari `docs/06_DEVELOPMENT_ROADMAP.md` ke format GSD dengan phase boundaries yang eksplisit.

## Overview

```
Phase 01 ──→ Phase 02 ──→ Phase 03 ──→ Phase 04 ──→ Phase 05
Foundation   Finance      Inventory   AI Chat      Billing
(Auth+DB)    (CRUD+Svc)   (Stock+Mvt) (LangGraph)  (Xendit)
   ✅           ✅           🔲           🔲           🔲
```

---

## Phase 01: Foundation (Auth + Database Schema)

**Status:** ✅ Complete
**Sprint:** Week 1-2

**Deliverables:**
- [x] Project scaffolding (FastAPI + Next.js + Supabase)
- [x] Auth system (Supabase JWT, UserContext typed)
- [x] Database schema (core tables via SQLAlchemy models)
- [x] Multi-tenancy via business_id isolation
- [x] Dev bypass for local development

**Boundaries:**
- In scope: Auth, DB models, security middleware, dev tooling
- Out of scope: Business logic, API endpoints, AI features

**Canonical refs:**
- `server/app/core/security.py` — Auth implementation
- `server/app/models/` — All SQLAlchemy models
- `server/app/core/dependencies.py` — Dependency injection

---

## Phase 02: Finance API (Transaction CRUD + Service Layer)

**Status:** ✅ Complete
**Sprint:** Week 2-3

**Deliverables:**
- [x] Transaction CRUD endpoints (GET, POST, PATCH, DELETE)
- [x] FinanceService layer (business logic isolation)
- [x] Finance schemas (Create, Update, Response, Filter)
- [x] Pagination + filtering
- [x] Business-id based data isolation

**Boundaries:**
- In scope: Transaction CRUD, financial dashboard data, basic reporting
- Out of scope: OCR receipt scanning, auto-categorization, cash flow prediction

**Canonical refs:**
- `server/app/api/finance.py` — API endpoints
- `server/app/services/finance_service.py` — Service layer
- `server/app/schemas/finance.py` — Pydantic schemas

---

## Phase 03: Inventory API (Stock + Movement Tracking)

**Status:** 🔲 Next
**Sprint:** Week 3-4

**Deliverables:**
- [ ] Inventory CRUD endpoints
- [ ] Stock adjustment (atomic: Inventory + InventoryMovement)
- [ ] Movement history with pagination
- [ ] Low stock alert logic
- [ ] InventoryService layer

**Boundaries:**
- In scope: Stock CRUD, adjust_stock, movement history, low_stock flag
- Out of scope: AI demand forecasting, marketplace sync, auto-reorder

**Canonical refs:**
- `server/app/models/inventory.py` — Inventory + InventoryMovement models
- `server/app/models/product.py` — Product model
- `.planning/phases/03-inventory/03-SPEC.md` — Phase specification
- `.planning/phases/03-inventory/03-CONTEXT.md` — Implementation decisions

---

## Phase 04: AI Business Chat (LangGraph + Gemini)

**Status:** 🔲 Planned
**Sprint:** Week 5-6

**Deliverables:**
- [ ] LangGraph multi-agent orchestration
- [ ] Finance Agent (query data, auto-categorize)
- [ ] Inventory Agent (stock check, alerts)
- [ ] Natural language query interface
- [ ] Gemini 2.0 Flash integration

**Boundaries:**
- In scope: Chat interface, agent routing, data querying, basic insights
- Out of scope: Cash flow prediction, demand forecasting, WhatsApp integration

**Canonical refs:**
- `docs/05_TECHNICAL_ARCHITECTURE.md` §3 — Agent Architecture
- `docs/AI-SPEC.md` — AI system contract
- `.planning/phases/04-ai-chat/04-SPEC.md` — Phase specification

---

## Phase 05: Billing & Subscription (Xendit Integration)

**Status:** 🔲 Planned
**Sprint:** Week 5-6

**Deliverables:**
- [ ] Xendit payment integration
- [ ] Subscription management (create, upgrade, cancel)
- [ ] Tier-based feature gating
- [ ] Landing page with pricing

**Boundaries:**
- In scope: Payment processing, subscription lifecycle, feature flags
- Out of scope: Complex billing (metered, usage-based), invoicing

**Canonical refs:**
- `docs/03_BUSINESS_MODEL_CANVAS.md` §2 — Pricing tiers
- `.planning/phases/05-billing/05-SPEC.md` — Phase specification

---

## Dependencies

```
Phase 01 (Foundation) ─── required by ALL subsequent phases
     │
     ├── Phase 02 (Finance) ── independent
     │
     ├── Phase 03 (Inventory) ── independent (can parallel with 02)
     │
     ├── Phase 04 (AI Chat) ── depends on 02 + 03 (needs data to query)
     │
     └── Phase 05 (Billing) ── independent (can parallel with 04)
```

---

*Adapted from: docs/06_DEVELOPMENT_ROADMAP.md*
*Last updated: 2026-05-17*
