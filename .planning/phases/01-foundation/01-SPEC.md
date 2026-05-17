# Phase 01 Specification: Foundation (Auth + Database Schema)

> **Status:** ✅ Complete — Documented retroactively on 2026-05-17

---

## Goal

Membangun fondasi teknis Kelola.AI: autentikasi aman, schema database multi-tenant, dan skeleton project yang siap untuk development fitur berikutnya.

## Background

Kelola.AI membutuhkan fondasi yang menerapkan keamanan sejak hari pertama. Sebagai SaaS multi-tenant, setiap bisnis harus terisolasi data-nya dari bisnis lain. Arsitektur 3-layer (API → Service → Model) dipilih untuk memudahkan testing dan maintenance jangka panjang.

## Requirements

### R-01: Authentication System

| Aspek | Detail |
|-------|--------|
| **Current** | ✅ Implemented |
| **Target** | JWT-based auth via Supabase dengan typed UserContext |
| **Acceptance** | Protected endpoint menolak request tanpa valid JWT. UserContext berisi user_id, email, dan business_id. |

### R-02: Database Schema

| Aspek | Detail |
|-------|--------|
| **Current** | ✅ Implemented |
| **Target** | SQLAlchemy models untuk: User, Business, Product, Category, Inventory, InventoryMovement, Transaction, TransactionCategory |
| **Acceptance** | Semua model memiliki id (UUID), business_id (FK), created_at, updated_at. |

### R-03: Multi-Tenancy Isolation

| Aspek | Detail |
|-------|--------|
| **Current** | ✅ Implemented |
| **Target** | Setiap query di-filter by business_id dari UserContext |
| **Acceptance** | User A tidak bisa membaca/mengubah data milik User B. |

### R-04: Development Tooling

| Aspek | Detail |
|-------|--------|
| **Current** | ✅ Implemented |
| **Target** | Dev bypass untuk development tanpa Supabase credentials |
| **Acceptance** | `DEV_BYPASS_AUTH=true` memungkinkan akses tanpa JWT token. |

## Boundaries

### In Scope
- JWT verification and decoding
- UserContext typed model
- SQLAlchemy model definitions
- Database session management
- Dev bypass for local development

### Out of Scope
- Business logic (no endpoints beyond health check)
- Role-based access control (RBAC)
- API rate limiting
- Database migrations (Alembic)

## Ambiguity Report

| # | Ambiguity | Resolution |
|---|-----------|------------|
| 1 | Which auth provider? | Resolved: Supabase (managed JWT) |
| 2 | How to handle multi-tenancy? | Resolved: business_id in every model, filtered via UserContext |
| 3 | Typed or untyped auth context? | Resolved: Typed Pydantic model (UserContext) |

**Score:** 0.00 (all ambiguities resolved)

---

*Created retroactively: 2026-05-17*
*Canonical refs: server/app/core/security.py, server/app/models/*
