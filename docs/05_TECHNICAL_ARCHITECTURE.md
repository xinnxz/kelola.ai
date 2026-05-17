# 🏗️ Technical Architecture

> Arsitektur sistem, tech stack decisions, dan design patterns untuk Kelola.AI.

---

## 1. System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                                  │
│                                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐  │
│  │  Web App     │  │  Mobile PWA  │  │  WhatsApp (Phase 2)      │  │
│  │  (Next.js)   │  │  (Same PWA)  │  │  (Webhook Integration)   │  │
│  └──────┬───────┘  └──────┬───────┘  └────────────┬─────────────┘  │
│         └──────────────────┼──────────────────────-┘                 │
│                            │ HTTPS/WSS                               │
├────────────────────────────┼────────────────────────────────────────┤
│                     API GATEWAY                                      │
│              (Rate Limiting, Auth, CORS)                             │
├────────────────────────────┼────────────────────────────────────────┤
│                     BACKEND LAYER                                    │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │                    FastAPI Application                       │    │
│  │                                                              │    │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │    │
│  │  │ Auth     │ │ Finance  │ │Inventory │ │  Analytics   │  │    │
│  │  │ Service  │ │ Service  │ │ Service  │ │  Service     │  │    │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────────┘  │    │
│  │                                                              │    │
│  │  ┌───────────────────────────────────────────────────────┐  │    │
│  │  │              AI ORCHESTRATOR LAYER                     │  │    │
│  │  │                                                        │  │    │
│  │  │  ┌────────────┐ ┌────────────┐ ┌────────────────────┐│  │    │
│  │  │  │ OCR Agent  │ │ Chat Agent │ │ Recommendation     ││  │    │
│  │  │  │ (Receipt)  │ │ (Business) │ │ Agent              ││  │    │
│  │  │  └────────────┘ └────────────┘ └────────────────────┘│  │    │
│  │  │                                                        │  │    │
│  │  │  ┌────────────┐ ┌────────────┐ ┌────────────────────┐│  │    │
│  │  │  │ Finance    │ │ Inventory  │ │ Report Generator   ││  │    │
│  │  │  │ Agent      │ │ Agent      │ │ Agent              ││  │    │
│  │  │  └────────────┘ └────────────┘ └────────────────────┘│  │    │
│  │  └───────────────────────────────────────────────────────┘  │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                                                                      │
├──────────────────────────────────────────────────────────────────────┤
│                      DATA LAYER                                      │
│                                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐  │
│  │  PostgreSQL   │  │  Redis       │  │  Object Storage (S3)     │  │
│  │  (Primary DB) │  │  (Cache +    │  │  (Receipts, Exports)     │  │
│  │              │  │   Sessions)  │  │                          │  │
│  └──────────────┘  └──────────────┘  └──────────────────────────┘  │
│                                                                      │
├──────────────────────────────────────────────────────────────────────┤
│                    EXTERNAL SERVICES                                  │
│                                                                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ │
│  │ OpenAI / │ │ Google   │ │ Midtrans │ │ Supabase │ │ Sentry   │ │
│  │ Gemini   │ │ Vision   │ │ /Xendit  │ │ Auth     │ │ Monitor  │ │
│  │ (LLM)    │ │ (OCR)    │ │(Payment) │ │          │ │          │ │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘ │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 2. Tech Stack Decisions

| Layer | Technology | Alasan Dipilih |
|---|---|---|
| **Frontend** | Next.js 15 + TypeScript | SSR/SSG, PWA support, React ecosystem |
| **UI Library** | Shadcn/ui + Tailwind | Customizable, modern, accessible components |
| **State Management** | Zustand + TanStack Query | Lightweight, server-state caching optimal |
| **Backend** | Python FastAPI | Async, ecosystem AI/ML terbaik, type-safe |
| **AI Framework** | LangGraph | Production-grade agent orchestration, stateful |
| **LLM Primary** | Google Gemini 2.5 Flash | Murah, cepat, multimodal (OCR built-in) |
| **LLM Fallback** | OpenAI GPT-4o-mini | Backup jika Gemini down |
| **OCR** | Google Vision API / Gemini | Best accuracy untuk teks Indonesia |
| **Database** | PostgreSQL (Supabase) | Managed, realtime subscriptions, RLS |
| **Cache** | Redis (Upstash) | Serverless, session store, rate limiting |
| **Auth** | Supabase Auth | Social login, magic link, RLS integration |
| **Storage** | Supabase Storage / S3 | Foto struk, export files |
| **Payment** | Xendit | Best coverage bank lokal + QRIS |
| **Hosting** | Vercel (FE) + Railway (BE) | Auto-scaling, easy deploy, affordable |
| **Monitoring** | Sentry + Posthog | Error tracking + product analytics |
| **CI/CD** | GitHub Actions | Free tier sufficient for MVP |

---

## 3. AI Agent Architecture

### 3.1 Agent Orchestration Pattern

```
┌─────────────────────────────────────────────────────────┐
│                  ORCHESTRATOR AGENT                      │
│            (Router + Task Decomposition)                 │
│                                                          │
│  Input: User message / System trigger / Scheduled task  │
│                                                          │
│  1. CLASSIFY → Tentukan intent & agent yang tepat       │
│  2. PLAN    → Breakdown task jika multi-step            │
│  3. ROUTE   → Dispatch ke specialist agent              │
│  4. MERGE   → Gabungkan hasil jika multi-agent          │
│  5. RESPOND → Format & kirim response ke user           │
│                                                          │
└──────────┬──────────┬──────────┬──────────┬─────────────┘
           │          │          │          │
    ┌──────▼───┐ ┌────▼────┐ ┌──▼─────┐ ┌─▼──────────┐
    │ Finance  │ │Inventory│ │ Report │ │ Recommend  │
    │ Agent    │ │ Agent   │ │ Agent  │ │ Agent      │
    │          │ │         │ │        │ │            │
    │ TOOLS:   │ │ TOOLS:  │ │ TOOLS: │ │ TOOLS:     │
    │ •query_db│ │ •stock  │ │ •chart │ │ •analyze   │
    │ •calc    │ │  check  │ │ •pdf   │ │ •benchmark │
    │ •categorize│•predict│ │ •email │ │ •suggest   │
    │ •tax_calc│ │ •alert  │ │        │ │            │
    └──────────┘ └─────────┘ └────────┘ └────────────┘
```

### 3.2 LangGraph State Machine

```python
# Simplified Agent Flow
from langgraph.graph import StateGraph, END

class AgentState(TypedDict):
    messages: list[BaseMessage]
    user_id: str
    business_context: dict
    current_agent: str
    tool_results: list

workflow = StateGraph(AgentState)

# Nodes
workflow.add_node("router", route_to_agent)
workflow.add_node("finance_agent", finance_handler)
workflow.add_node("inventory_agent", inventory_handler)
workflow.add_node("analytics_agent", analytics_handler)
workflow.add_node("respond", format_response)

# Edges
workflow.set_entry_point("router")
workflow.add_conditional_edges("router", decide_agent, {
    "finance": "finance_agent",
    "inventory": "inventory_agent",
    "analytics": "analytics_agent",
})
workflow.add_edge("finance_agent", "respond")
workflow.add_edge("inventory_agent", "respond")
workflow.add_edge("analytics_agent", "respond")
workflow.add_edge("respond", END)
```

---

## 4. Database Schema (Core)

```sql
-- Multi-tenant: semua tabel punya business_id untuk isolasi data

-- Bisnis / Tenant
CREATE TABLE businesses (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name          VARCHAR(255) NOT NULL,
    type          VARCHAR(50) NOT NULL,  -- 'fnb', 'retail', 'service'
    owner_id      UUID REFERENCES auth.users(id),
    plan          VARCHAR(20) DEFAULT 'starter',
    settings      JSONB DEFAULT '{}',
    created_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Transaksi Keuangan
CREATE TABLE transactions (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id   UUID REFERENCES businesses(id),
    type          VARCHAR(20) NOT NULL,  -- 'income', 'expense'
    amount        DECIMAL(15,2) NOT NULL,
    category      VARCHAR(100),
    description   TEXT,
    source        VARCHAR(50),  -- 'manual', 'ocr', 'bank_feed'
    receipt_url   TEXT,
    metadata      JSONB DEFAULT '{}',
    recorded_at   TIMESTAMPTZ DEFAULT NOW(),
    created_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Produk / Menu
CREATE TABLE products (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id   UUID REFERENCES businesses(id),
    name          VARCHAR(255) NOT NULL,
    sku           VARCHAR(100),
    category      VARCHAR(100),
    sell_price    DECIMAL(15,2),
    cost_price    DECIMAL(15,2),
    unit          VARCHAR(20),
    is_active     BOOLEAN DEFAULT TRUE,
    created_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Inventori / Stok
CREATE TABLE inventory (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id   UUID REFERENCES businesses(id),
    product_id    UUID REFERENCES products(id),
    quantity      DECIMAL(15,3) NOT NULL,
    min_threshold DECIMAL(15,3),
    location      VARCHAR(100),
    updated_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Inventory Movements (log)
CREATE TABLE inventory_movements (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id   UUID REFERENCES businesses(id),
    product_id    UUID REFERENCES products(id),
    type          VARCHAR(20),  -- 'in', 'out', 'adjustment'
    quantity      DECIMAL(15,3) NOT NULL,
    reference     TEXT,
    created_at    TIMESTAMPTZ DEFAULT NOW()
);

-- AI Chat History
CREATE TABLE chat_history (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id   UUID REFERENCES businesses(id),
    user_id       UUID REFERENCES auth.users(id),
    role          VARCHAR(20),  -- 'user', 'assistant', 'system'
    content       TEXT NOT NULL,
    metadata      JSONB DEFAULT '{}',
    created_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_trx_business_date ON transactions(business_id, recorded_at);
CREATE INDEX idx_inventory_business ON inventory(business_id, product_id);
CREATE INDEX idx_chat_business ON chat_history(business_id, created_at);
```

---

## 5. API Design (Core Endpoints)

```
BASE URL: https://api.kelola.ai/v1

AUTH
├── POST   /auth/register          → Sign up
├── POST   /auth/login             → Login (email/social)
├── POST   /auth/refresh           → Refresh token
└── GET    /auth/me                → Current user profile

BUSINESS
├── POST   /businesses             → Create business profile
├── GET    /businesses/:id         → Get business details
├── PATCH  /businesses/:id         → Update settings
└── GET    /businesses/:id/stats   → Dashboard summary stats

TRANSACTIONS
├── POST   /transactions           → Record transaction (manual)
├── POST   /transactions/ocr       → Record via receipt photo
├── GET    /transactions           → List (filter, paginate, date range)
├── GET    /transactions/summary   → P&L summary
├── PATCH  /transactions/:id       → Edit transaction
└── DELETE /transactions/:id       → Delete transaction

INVENTORY
├── GET    /inventory              → Current stock levels
├── POST   /inventory/movements    → Record stock in/out
├── GET    /inventory/alerts       → Low stock alerts
└── GET    /inventory/predictions  → AI demand forecast

PRODUCTS
├── CRUD   /products               → Standard CRUD operations
└── GET    /products/profitability  → Profit analysis per product

AI CHAT
├── POST   /chat                   → Send message to AI
├── GET    /chat/history           → Chat history
└── POST   /chat/actions           → Execute AI-suggested action

REPORTS
├── GET    /reports/pnl            → Profit & Loss report
├── GET    /reports/cashflow       → Cash flow report
└── POST   /reports/export         → Export to PDF/Excel

SUBSCRIPTIONS
├── GET    /subscriptions/plans    → Available plans
├── POST   /subscriptions          → Subscribe/upgrade
└── POST   /subscriptions/webhook  → Payment webhook (Xendit)
```

---

## 6. Security Architecture

```
┌──────────────────────────────────────────────┐
│              SECURITY LAYERS                  │
│                                               │
│  Layer 1: NETWORK                             │
│  ├── Cloudflare WAF + DDoS protection        │
│  ├── TLS 1.3 everywhere                       │
│  └── IP allowlist for admin APIs              │
│                                               │
│  Layer 2: APPLICATION                         │
│  ├── JWT + Refresh token rotation             │
│  ├── RBAC (Owner, Manager, Staff)             │
│  ├── Rate limiting (per user, per endpoint)   │
│  └── Input validation (Pydantic schemas)      │
│                                               │
│  Layer 3: DATA                                │
│  ├── Row Level Security (Supabase RLS)        │
│  ├── AES-256 encryption at rest               │
│  ├── Per-tenant data isolation                │
│  └── PII masking in logs                      │
│                                               │
│  Layer 4: AI-SPECIFIC                         │
│  ├── Prompt injection protection              │
│  ├── Output sanitization                      │
│  ├── Cost guardrails (max tokens per request) │
│  └── Business data never sent as training     │
│                                               │
│  Layer 5: COMPLIANCE                          │
│  ├── UU PDP (Personal Data Protection) ready  │
│  ├── Data residency: Indonesia region          │
│  ├── Audit logging for all data access         │
│  └── Right to deletion (GDPR-like)            │
│                                               │
└──────────────────────────────────────────────┘
```

---

## 7. Deployment Architecture

```
┌─────────── PRODUCTION ──────────────────────┐
│                                              │
│  Vercel (Frontend)                           │
│  ├── Next.js SSR/SSG                        │
│  ├── Edge functions (middleware)             │
│  └── CDN (global, but ID-optimized)         │
│                                              │
│  Railway (Backend)                           │
│  ├── FastAPI containers (auto-scale)         │
│  ├── Background workers (Celery/ARQ)        │
│  └── Cron jobs (daily reports, alerts)       │
│                                              │
│  Supabase (Database + Auth + Storage)        │
│  ├── PostgreSQL (Singapore region)           │
│  ├── Auth (social login, magic link)         │
│  ├── Realtime subscriptions                  │
│  └── Storage (receipts, exports)             │
│                                              │
│  Upstash (Redis)                             │
│  ├── Session cache                           │
│  ├── Rate limiting                           │
│  └── AI response cache                       │
│                                              │
└──────────────────────────────────────────────┘

CI/CD Pipeline:
  main branch → GitHub Actions → Auto deploy
  
  PR → Lint + Type check + Unit tests
     → Preview deploy (Vercel)
     → Merge → Production deploy
```

---

## 8. Cost Estimation (Monthly - MVP Phase)

| Service | Tier | Estimated Cost |
|---|---|---|
| Vercel | Pro | Rp 300K/bln |
| Railway | Starter | Rp 75-150K/bln |
| Supabase | Pro | Rp 375K/bln |
| Upstash Redis | Pay-as-you-go | Rp 0-75K/bln |
| Gemini API | Pay-per-use | Rp 1-5jt/bln (scales with users) |
| Google Vision | Pay-per-use | Rp 500K-2jt/bln |
| Xendit | Transaction fee | 0.7% per transaction |
| Domain + SSL | Annual | Rp 250K/tahun |
| Sentry | Developer | Free |
| Posthog | Free tier | Free |
| **TOTAL** | | **Rp 3-8jt/bln** |

---

> **Dokumen berikutnya:** [06 — Development Roadmap →](06_DEVELOPMENT_ROADMAP.md)
