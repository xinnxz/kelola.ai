# 📋 KELOLA.AI — Growth Strategy Document (GSD)
> **Version:** 1.0  
> **Last Updated:** 2026-05-18  
> **Status:** Planning → Awaiting Approval  
> **Target Market:** Bisnis Owner Indonesia (Omset Rp 50jt - 2M/bulan)

---

## 1. 🎯 PRODUCT VISION

### One-Liner
> "Kelola.AI adalah AI Business Assistant yang membantu bisnis owner Indonesia mengelola, menganalisis, dan mengoptimalkan bisnis mereka secara otomatis."

### Problem Statement
Bisnis owner Indonesia yang sudah punya usaha jalan (3-30 karyawan) menghadapi:
- **Tidak tahu kondisi bisnis real-time** (untung/rugi baru ketahuan akhir bulan)
- **Semua masih manual** (invoice, tagihan, laporan, reorder stok)
- **Keputusan berdasarkan feeling** bukan data
- **Terlalu sibuk operasional** → tidak sempat mikir strategi

### Solution
AI Assistant yang:
1. **Menganalisis** data bisnis secara otomatis dan proaktif
2. **Memprediksi** masalah sebelum terjadi (cashflow, stok, anomali)
3. **Mengotomasi** tugas repetitif (invoice, reminder, laporan)
4. **Memberikan saran** berbasis data untuk keputusan bisnis

---

## 2. 🏗️ ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────────┐
│                     KELOLA.AI STACK                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  FRONTEND (Vercel)              BACKEND (Railway)           │
│  ┌───────────────┐              ┌───────────────────┐       │
│  │ Next.js 15    │   REST API   │ FastAPI (Python)   │      │
│  │ TypeScript    │◄────────────►│ SQLAlchemy Async   │      │
│  │ Zustand       │              │ Pydantic v2        │      │
│  │ TanStack Query│              │ Alembic Migrations │      │
│  └───────────────┘              └────────┬──────────┘       │
│                                          │                  │
│                    ┌─────────────────────┼──────────┐       │
│                    │                     │          │       │
│              ┌─────▼─────┐    ┌─────────▼───┐  ┌──▼──┐    │
│              │ Supabase   │    │ PostgreSQL  │  │Gemini│   │
│              │ Auth       │    │ Database    │  │ API  │   │
│              └────────────┘    └─────────────┘  └─────┘    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. 📊 CURRENT STATE (Baseline)

### ✅ Sudah Selesai (Foundation — Sprint 0)

| Module | Status | Detail |
|--------|--------|--------|
| Auth System | ✅ Done | Supabase Auth, JWT, Login/Register |
| Multi-tenancy | ✅ Done | business_id isolation di semua query |
| Transaction CRUD | ✅ Done | Create, Read, Update, Delete + pagination |
| Financial Summary | ✅ Done | Revenue, Expense, Profit calculation |
| Inventory CRUD | ✅ Done | Product management + stock tracking |
| Chat History | ✅ Done | Save/List/Delete conversations (tanpa AI) |
| Dashboard UI | ✅ Done | KPI Cards + Recent Transactions |
| Onboarding | ✅ Done | Business setup wizard |
| Production Deploy | ✅ Done | Vercel (FE) + Railway (BE) |
| CI/CD | ✅ Done | GitHub Actions |
| Docker | ✅ Done | Multi-stage Dockerfile |

### ❌ Belum Dibangun

| Module | Priority | Sprint Target |
|--------|----------|---------------|
| AI Engine (Gemini) | 🔴 P0 | Sprint 1 |
| AI Financial Insight | 🔴 P0 | Sprint 1 |
| AI Daily Briefing | 🔴 P0 | Sprint 2 |
| Invoice System | 🟡 P1 | Sprint 2 |
| Anomaly Detection | 🟡 P1 | Sprint 3 |
| Cashflow Prediction | 🟡 P1 | Sprint 3 |
| Integration Hub | 🟢 P2 | Sprint 4 |
| WhatsApp Notif | 🟢 P2 | Sprint 4 |

---

## 4. 🚀 SPRINT PLAN

---

### SPRINT 1: AI Engine + Financial Intelligence (2 minggu)
> **Goal:** Chat AI yang bisa menganalisis data keuangan bisnis user secara real-time

#### 📦 Deliverables

##### 1.1 — Gemini AI Integration (Backend)
**File:** `server/app/services/ai_engine.py`

| Task | Detail |
|------|--------|
| Setup Gemini client | google-generativeai SDK, API key dari env |
| System prompt builder | Prompt yang include konteks bisnis user |
| Data context injection | AI bisa "lihat" data transaksi, stok, dan KPI user |
| Function calling setup | AI bisa trigger query database untuk ambil data |
| Streaming response | Real-time token streaming ke frontend |
| Token usage tracking | Log penggunaan token untuk cost monitoring |

**Penjelasan Teknis:**
```python
# Konsep AI Engine — bukan cuma chatbot, tapi AI yang tahu data bisnis

class AIEngine:
    """
    AI Engine menghubungkan Gemini dengan data bisnis user.
    
    Flow:
    1. User tanya: "Gimana kondisi keuangan bulan ini?"
    2. AI Engine ambil data dari FinanceService (revenue, expense, profit)
    3. AI Engine inject data ke prompt sebagai konteks
    4. Gemini analisis data + generate insight
    5. Response dikirim ke user dengan analisis mendalam
    
    Ini yang membedakan dari ChatGPT biasa:
    - ChatGPT: tidak tahu data bisnis kamu
    - Kelola.AI: AI TAHU persis kondisi bisnis kamu
    """
```

**Acceptance Criteria:**
- [ ] User bisa chat dan AI menjawab dengan konteks data bisnis
- [ ] AI bisa jawab "berapa omset bulan ini?" dengan angka REAL
- [ ] AI bisa analisis tren (naik/turun) berdasarkan data historis
- [ ] Response time < 5 detik
- [ ] Token usage di-log ke database

---

##### 1.2 — AI Tools / Function Calling (Backend)
**File:** `server/app/services/ai_tools.py`

| Task | Detail |
|------|--------|
| get_financial_summary | AI bisa query KPI keuangan |
| get_transactions | AI bisa lihat detail transaksi |
| get_inventory_status | AI bisa cek kondisi stok |
| get_top_products | AI bisa lihat produk terlaris |
| get_expense_breakdown | AI bisa breakdown pengeluaran per kategori |

**Penjelasan Teknis:**
```python
# Function Calling = AI bisa "ambil data" dari database

# Contoh: User tanya "Produk apa yang paling laris?"
# 
# Tanpa function calling:
#   AI: "Maaf, saya tidak punya akses ke data produk Anda"
#
# Dengan function calling:
#   1. AI mendeteksi butuh data produk
#   2. AI panggil tool: get_top_products(business_id, limit=5)
#   3. Tool return: [{name: "Nasi Goreng", sold: 450}, ...]
#   4. AI analisis: "Produk terlaris kamu adalah Nasi Goreng dengan 
#      450 terjual bulan ini, naik 15% dari bulan lalu..."
```

**Acceptance Criteria:**
- [ ] AI bisa otomatis memilih tool yang tepat berdasarkan pertanyaan
- [ ] Minimal 5 tools tersedia (finance, inventory, products)
- [ ] Tool results di-inject ke AI response secara natural
- [ ] Error handling jika data belum tersedia

---

##### 1.3 — Smart Chat UI Upgrade (Frontend)
**File:** `client/src/app/(dashboard)/chat/page.tsx`

| Task | Detail |
|------|--------|
| Streaming response UI | Token muncul satu per satu (seperti ChatGPT) |
| Rich response format | Support tabel, chart, dan highlight angka |
| Suggested questions | AI suggest pertanyaan berikutnya |
| Loading states | Skeleton + "AI sedang berpikir..." |
| Error handling | Retry mechanism + friendly error messages |

**Acceptance Criteria:**
- [ ] Response streaming real-time (bukan loading lama lalu muncul semua)
- [ ] Angka keuangan ter-format dengan benar (Rp, separator ribuan)
- [ ] Ada 3-4 suggested questions setelah setiap respons AI
- [ ] Mobile responsive

---

##### 1.4 — AI Financial Insight Widget (Frontend)
**File:** `client/src/components/dashboard/AIInsightCard.tsx`

| Task | Detail |
|------|--------|
| AI Insight Card di Dashboard | Widget yang tampilkan insight AI otomatis |
| Auto-refresh | Update setiap user buka dashboard |
| Insight types | Profit trend, top expense, anomaly warning |
| Click to explore | Klik insight → masuk ke chat dengan konteks |

**Penjelasan:**
```
┌─────────────────────────────────────────┐
│ 🧠 AI Insight                          │
│                                         │
│ "Bulan ini profit kamu naik 12% dari    │
│  bulan lalu. Penyebab utama: penjualan  │
│  Produk A meningkat 25%. Tapi hati-hati,│
│  biaya operasional juga naik 8%."       │
│                                         │
│ [Tanya lebih lanjut →]                  │
└─────────────────────────────────────────┘
```

**Acceptance Criteria:**
- [ ] Widget muncul di dashboard dengan insight real-time
- [ ] Insight berdasarkan data AKTUAL user (bukan generic)
- [ ] Bisa klik untuk lanjut diskusi di chat
- [ ] Cache insight 1 jam (tidak perlu call AI setiap refresh)

---

### SPRINT 2: Proactive Intelligence + Invoice (2 minggu)
> **Goal:** AI yang proaktif kirim briefing + sistem invoice otomatis

#### 📦 Deliverables

##### 2.1 — AI Daily Briefing System (Backend + Frontend)

| Task | Detail |
|------|--------|
| Briefing generator service | Cron job / on-login trigger |
| Briefing template | Struktur: KPI summary, alerts, suggestions |
| Notification center UI | Halaman notifikasi dengan briefing history |
| Dashboard briefing banner | Banner di atas dashboard dengan briefing hari ini |

**Penjelasan:**
```
Setiap pagi (atau saat user login), AI otomatis generate briefing:

📊 Briefing Hari Ini — 18 Mei 2026
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📈 Kemarin: Revenue Rp 4.2 juta (+8% dari rata-rata)
⚠️ Alert: Stok "Kopi Arabika" tinggal 2 kg (estimasi habis 2 hari)
💡 Saran: Produk "Paket Hemat" laku 3x lebih banyak di weekend.
         Consider tambah promo weekend khusus.
```

**Acceptance Criteria:**
- [ ] Briefing otomatis muncul saat user login
- [ ] Minimal 3 insight per briefing (KPI, alert, suggestion)
- [ ] Briefing history bisa dilihat kembali
- [ ] Briefing hanya di-generate 1x per hari (cached)

---

##### 2.2 — Invoice System (Backend + Frontend)

| Task | Detail |
|------|--------|
| Invoice model & migration | Tabel invoices di database |
| Invoice CRUD API | Create, read, update, delete invoices |
| Invoice PDF generation | Generate PDF invoice yang profesional |
| Invoice tracking | Status: draft, sent, paid, overdue |
| Auto-reminder system | Email reminder untuk invoice overdue |
| Invoice dashboard | UI untuk manage semua invoice |

**Database Schema:**
```sql
CREATE TABLE invoices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id),
    invoice_number VARCHAR(50) NOT NULL,     -- INV-2026-001
    customer_name VARCHAR(200) NOT NULL,
    customer_email VARCHAR(200),
    items JSONB NOT NULL,                     -- [{name, qty, price}]
    subtotal DECIMAL(15,2) NOT NULL,
    tax_amount DECIMAL(15,2) DEFAULT 0,
    total_amount DECIMAL(15,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'draft',       -- draft/sent/paid/overdue
    due_date TIMESTAMP,
    paid_at TIMESTAMP,
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**Acceptance Criteria:**
- [ ] User bisa buat invoice dari dashboard
- [ ] Invoice bisa di-export ke PDF
- [ ] Status tracking (draft → sent → paid/overdue)
- [ ] AI bisa suggest "Ada 2 invoice overdue, total Rp 8 juta"

---

##### 2.3 — AI-Powered Auto-Categorization (Backend)

| Task | Detail |
|------|--------|
| Category suggestion | AI suggest kategori saat input transaksi |
| Auto-categorize | Transaksi recurring otomatis dikategorikan |
| Learn from history | AI belajar dari pattern user |

**Penjelasan:**
```
User input: "Bayar Indihome 500rb"
AI auto-categorize: 
  → Tipe: Expense
  → Kategori: Utilitas & Internet
  → Recurring: Ya (bulanan)
  → Saran: "Mau saya ingatkan setiap bulan?"
```

**Acceptance Criteria:**
- [ ] AI suggest kategori dengan akurasi > 80%
- [ ] User bisa terima/edit suggestion
- [ ] AI belajar dari koreksi user

---

### SPRINT 3: Predictive Analytics + Anomaly Detection (2 minggu)
> **Goal:** AI yang bisa prediksi masa depan dan detect masalah

#### 📦 Deliverables

##### 3.1 — Cashflow Prediction Engine

| Task | Detail |
|------|--------|
| Prediction model | Simple forecasting berdasarkan historical data |
| Prediction API | Endpoint yang return prediksi 30/60/90 hari |
| Prediction chart | Visualisasi di dashboard dengan confidence band |
| Alert system | Warning jika prediksi cashflow negatif |

**Acceptance Criteria:**
- [ ] Prediksi revenue & expense 30 hari ke depan
- [ ] Chart yang menunjukkan tren + prediksi
- [ ] Alert otomatis jika cashflow diprediksi negatif
- [ ] Akurasi reasonable (±20% dari aktual)

---

##### 3.2 — Expense Anomaly Detection

| Task | Detail |
|------|--------|
| Anomaly detection logic | Deteksi pengeluaran yang tidak normal |
| Alert notification | Push notification saat anomali terdeteksi |
| Investigation flow | Drill-down ke detail anomali |

**Penjelasan:**
```
AI detects:
⚠️ ANOMALI TERDETEKSI
Pengeluaran "Bahan Baku" bulan ini: Rp 15 juta
Rata-rata 3 bulan terakhir: Rp 10 juta
Selisih: +50% (Rp 5 juta lebih tinggi)

Kemungkinan penyebab:
1. Harga supplier naik
2. Volume pembelian meningkat
3. Ada pembelian tidak tercatat

[Investigasi →] [Abaikan]
```

**Acceptance Criteria:**
- [ ] Deteksi anomali berdasarkan historical average + standard deviation
- [ ] Alert muncul di dashboard dan notification center
- [ ] User bisa drill-down ke detail transaksi terkait

---

##### 3.3 — Smart Inventory Alerts

| Task | Detail |
|------|--------|
| Stock prediction | Prediksi kapan stok habis berdasarkan rate penjualan |
| Reorder suggestion | Suggest kapan dan berapa harus reorder |
| Overstock detection | Identifikasi barang yang terlalu lama tidak terjual |

**Acceptance Criteria:**
- [ ] Alert "Stok X akan habis dalam Y hari"
- [ ] Suggestion reorder dengan estimasi jumlah
- [ ] Identifikasi dead stock (tidak terjual > 60 hari)

---

### SPRINT 4: Integration & Scale (3 minggu)
> **Goal:** Data masuk otomatis + notifikasi multi-channel

#### 📦 Deliverables

##### 4.1 — Bank Statement Import

| Task | Detail |
|------|--------|
| CSV/Excel upload | Import bank statement dari file |
| Auto-parse | Otomatis parse format BCA, Mandiri, BRI |
| Auto-match | Match dengan transaksi yang sudah ada |
| Reconciliation UI | UI untuk review dan approve matching |

---

##### 4.2 — WhatsApp Business Notification

| Task | Detail |
|------|--------|
| WhatsApp API integration | Via Twilio/Fonnte |
| Daily briefing via WA | Kirim ringkasan harian ke WA owner |
| Invoice reminder via WA | Kirim reminder tagihan ke customer |
| Alert notification | Kirim alert penting ke WA |

---

##### 4.3 — Export & Reporting

| Task | Detail |
|------|--------|
| PDF Report generator | Laporan keuangan bulanan |
| Excel export | Export data transaksi ke Excel |
| AI Narrative report | Laporan dalam bahasa manusia (bukan tabel) |
| Scheduled reports | Auto-generate & kirim setiap akhir bulan |

---

## 5. 📐 TECHNICAL SPECIFICATIONS

### Backend New Files (Sprint 1-2)

```
server/app/
├── services/
│   ├── ai_engine.py          # [NEW] Core AI integration
│   ├── ai_tools.py           # [NEW] Function calling tools
│   ├── briefing_service.py   # [NEW] Daily briefing generator
│   ├── invoice_service.py    # [NEW] Invoice management
│   ├── prediction_service.py # [NEW] Cashflow forecasting
│   └── anomaly_service.py    # [NEW] Anomaly detection
├── models/
│   ├── invoice.py            # [NEW] Invoice model
│   ├── briefing.py           # [NEW] Briefing model
│   └── ai_usage.py           # [NEW] AI token usage tracking
├── schemas/
│   ├── ai.py                 # [NEW] AI request/response schemas
│   ├── invoice.py            # [NEW] Invoice schemas
│   └── briefing.py           # [NEW] Briefing schemas
├── api/
│   ├── ai.py                 # [NEW] AI chat endpoints
│   ├── invoice.py            # [NEW] Invoice endpoints
│   └── briefing.py           # [NEW] Briefing endpoints
└── core/
    └── ai_config.py          # [NEW] AI model configuration
```

### Frontend New Files (Sprint 1-2)

```
client/src/
├── app/(dashboard)/
│   ├── invoices/
│   │   └── page.tsx          # [NEW] Invoice management page
│   └── briefing/
│       └── page.tsx          # [NEW] Briefing history page
├── components/
│   ├── ai/
│   │   ├── AIInsightCard.tsx  # [NEW] Dashboard AI widget
│   │   ├── StreamingChat.tsx  # [NEW] Streaming chat component
│   │   └── SuggestedQuestions.tsx # [NEW]
│   ├── invoices/
│   │   ├── InvoiceForm.tsx    # [NEW]
│   │   ├── InvoiceList.tsx    # [NEW]
│   │   └── InvoicePreview.tsx # [NEW]
│   └── briefing/
│       ├── BriefingBanner.tsx # [NEW] Dashboard top banner
│       └── BriefingCard.tsx   # [NEW]
├── hooks/
│   ├── useAI.ts              # [NEW] AI chat hook
│   ├── useInvoices.ts        # [NEW] Invoice data hook
│   └── useBriefing.ts        # [NEW] Briefing data hook
└── stores/
    └── aiStore.ts            # [NEW] AI state management
```

### New Dependencies

```
# Backend (server/requirements.txt)
google-generativeai>=0.8.0    # Gemini SDK
weasyprint>=62.0              # PDF generation (invoice)
apscheduler>=3.10.0           # Scheduled jobs (briefing)

# Frontend (client/package.json)  
react-markdown                # Render AI markdown responses
recharts                      # Charts untuk prediction
```

---

## 6. 💰 PRICING STRATEGY

| Tier | Harga | Fitur | Target |
|------|-------|-------|--------|
| **Free** | Rp 0 | 50 transaksi/bulan, 10 chat AI/hari, Dashboard basic | Trial & hooks |
| **Starter** | Rp 99.000/bulan | Unlimited transaksi, 50 chat AI/hari, Invoice, Briefing | Owner pemula |
| **Pro** | Rp 299.000/bulan | Unlimited semua, Prediction, Anomaly, Export, WA notif | Owner serius |
| **Business** | Rp 599.000/bulan | Multi-bisnis, API access, Priority support, Custom report | Owner multi-bisnis |

---

## 7. 📈 SUCCESS METRICS

| Metric | Target Sprint 1-2 | Target Sprint 3-4 |
|--------|--------------------|--------------------|
| **MAU** (Monthly Active Users) | 50 | 200 |
| **Paid Conversion** | 5% | 10% |
| **AI Chat Usage** | 10 chats/user/day | 20 chats/user/day |
| **MRR** (Monthly Recurring Revenue) | Rp 2.5 juta | Rp 15 juta |
| **Churn Rate** | < 15% | < 10% |
| **NPS** | > 30 | > 50 |

---

## 8. 🗓️ TIMELINE SUMMARY

```
Mei 2026   ████████████████████ Sprint 0: Foundation ✅ DONE
           └── Auth, CRUD, Deploy, CI/CD

Jun W1-W2  ░░░░░░░░░░░░░░░░░░░░ Sprint 1: AI Engine
           └── Gemini + Tools + Smart Chat + AI Insight

Jun W3-W4  ░░░░░░░░░░░░░░░░░░░░ Sprint 2: Proactive + Invoice
           └── Daily Briefing + Invoice + Auto-categorize

Jul W1-W2  ░░░░░░░░░░░░░░░░░░░░ Sprint 3: Predictive
           └── Cashflow Prediction + Anomaly + Smart Inventory

Jul W3-Ags ░░░░░░░░░░░░░░░░░░░░ Sprint 4: Integration
           └── Bank Import + WhatsApp + Export

Target Launch: Agustus 2026 (Full MVP)
```

---

## 9. ⚠️ RISKS & MITIGATIONS

| Risk | Impact | Mitigation |
|------|--------|------------|
| Gemini API cost tinggi | 💰 Biaya operasional naik | Token caching, rate limiting, prompt optimization |
| Data privacy concern | 🔒 User takut data bocor | Encryption at rest, clear privacy policy, SOC2 prep |
| AI hallucination | 😱 AI kasih data salah | Always ground AI with real data, never let AI "guess" numbers |
| Low adoption | 📉 User nggak pakai AI | Onboarding tutorial, in-app guidance, free tier generous |
| Competitor copy | 🏃 BukuKas/Jurnal tambah AI | Speed to market, fokus di UX, data moat |

---

## 10. ✅ NEXT STEPS

- [ ] **Review & approve** GSD ini
- [ ] **Start Sprint 1** — AI Engine implementation
- [ ] **Setup Gemini API key** di environment variables
- [ ] **Design AI system prompt** yang optimal untuk konteks bisnis Indonesia
- [ ] **Build & test** ai_engine.py + ai_tools.py
