# 💼 Business Model Canvas & Pricing Strategy

> Dokumen ini menjabarkan model bisnis lengkap Kelola.AI menggunakan framework Business Model Canvas, dilengkapi dengan unit economics dan go-to-market strategy.

---

## 1. Business Model Canvas

```
┌──────────────────┬──────────────────┬──────────────────┬──────────────────┬──────────────────┐
│                  │                  │                  │                  │                  │
│  KEY PARTNERS    │ KEY ACTIVITIES   │ VALUE            │ CUSTOMER         │ CUSTOMER         │
│                  │                  │ PROPOSITIONS     │ RELATIONSHIPS    │ SEGMENTS         │
│  • OpenAI/Google │ • AI Agent Dev   │                  │                  │                  │
│    (LLM Provider)│ • Data Pipeline  │ "Karyawan        │ • Self-service   │ PRIMARY:         │
│  • Cloud (GCP)   │ • UX Optimization│  Digital AI yang │   onboarding     │ • UMKM F&B       │
│  • Midtrans/     │ • Customer       │  bekerja 24/7    │ • In-app AI      │ • UMKM Retail    │
│    Xendit        │   Success        │  untuk bisnis    │   support        │ • UMKM Jasa      │
│  • Bank Partners │ • Compliance &   │  Anda"           │ • Community      │                  │
│    (BCA, Mandiri)│   Security       │                  │   (WhatsApp      │ SECONDARY:       │
│  • Marketplace   │ • Growth &       │ • Hemat 40-60%   │   Group)         │ • Bisnis         │
│    (Tokopedia,   │   Marketing      │   biaya ops      │ • Webinar &      │   Menengah       │
│    Shopee)       │                  │ • Zero manual    │   tutorial       │ • Startup        │
│  • Tax/Govt API  │                  │   input          │                  │   Early Stage    │
│                  │                  │ • Insight real-  │                  │                  │
│                  │                  │   time           │                  │                  │
│                  │                  │ • 10-50x lebih   │                  │                  │
│                  │                  │   murah dari     │                  │                  │
│                  │                  │   hire karyawan  │                  │                  │
│                  │                  │                  │                  │                  │
├──────────────────┴──────────────────┤                  ├──────────────────┴──────────────────┤
│                                     │                  │                                     │
│  KEY RESOURCES                      │                  │  CHANNELS                           │
│                                     │                  │                                     │
│  • AI/ML Models & Pipelines         │                  │  ACQUISITION:                       │
│  • Proprietary Business Dataset     │                  │  • SEO & Content Marketing           │
│  • Engineering Team (AI Agents)     │                  │  • WhatsApp Viral Loop               │
│  • Cloud Infrastructure             │                  │  • Partnership Marketplace           │
│  • Brand & Trust                    │                  │  • Community & Referral              │
│                                     │                  │                                     │
│                                     │                  │  DELIVERY:                           │
│                                     │                  │  • Web App (Progressive)             │
│                                     │                  │  • Mobile App (Phase 2)              │
│                                     │                  │  • WhatsApp Integration              │
│                                     │                  │  • API (untuk integrasi)             │
│                                     │                  │                                     │
├─────────────────────────────────────┴──────────────────┴─────────────────────────────────────┤
│                                                                                              │
│  COST STRUCTURE                                    │  REVENUE STREAMS                        │
│                                                    │                                         │
│  FIXED:                                            │  PRIMARY:                               │
│  • Cloud & AI API (~30% revenue)                   │  • SaaS Subscription (MRR)              │
│  • Domain, security, compliance                    │  │  └── Starter: Rp 99K/bln             │
│                                                    │  │  └── Growth: Rp 299K/bln             │
│  VARIABLE:                                         │  │  └── Business: Rp 499K/bln           │
│  • AI inference cost per user                      │  │  └── Enterprise: Custom               │
│  • Payment gateway fees (1-3%)                     │  │                                       │
│  • Marketing & acquisition                         │  SECONDARY:                              │
│                                                    │  • Transaction Fee (0.5% marketplace)   │
│  TARGET: Gross Margin >70%                         │  • Premium Add-ons & Integrations       │
│                                                    │  • Data Insights (anonymized industry)  │
│                                                    │                                         │
└────────────────────────────────────────────────────┴─────────────────────────────────────────┘
```

---

## 2. Revenue Model Detail

### 2.1 Pricing Tiers

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         PRICING TIERS                                    │
│                                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐ │
│  │   STARTER    │  │    GROWTH    │  │   BUSINESS   │  │ ENTERPRISE  │ │
│  │              │  │              │  │              │  │             │ │
│  │  Rp 99K/bln  │  │  Rp 299K/bln │  │  Rp 499K/bln │  │   Custom    │ │
│  │              │  │              │  │              │  │             │ │
│  │ • 1 Agent    │  │ • 3 Agents   │  │ • All Agents │  │ • Dedicated │ │
│  │   Keuangan   │  │ • Keuangan   │  │ • Unlimited  │  │ • Custom AI │ │
│  │ • 100 trx/bln│  │ • Inventori  │  │   transaksi  │  │ • SLA 99.9% │ │
│  │ • Dashboard  │  │ • Analitik   │  │ • Multi-     │  │ • On-premise│ │
│  │   basic      │  │ • 500 trx/bln│  │   cabang     │  │   option    │ │
│  │ • 1 user     │  │ • 3 users    │  │ • 10 users   │  │ • API full  │ │
│  │              │  │ • Marketplace│  │ • Semua      │  │   access    │ │
│  │              │  │   sync (1)   │  │   integrasi  │  │             │ │
│  │              │  │              │  │ • Priority   │  │             │ │
│  │              │  │              │  │   support    │  │             │ │
│  │              │  │              │  │              │  │             │ │
│  │  UMKM Mikro  │  │  UMKM Kecil  │  │ UMKM Menengah│  │ Perusahaan  │ │
│  │  & Pemula    │  │              │  │ & Multi-     │  │ Menengah+   │ │
│  │              │  │              │  │ outlet       │  │             │ │
│  └──────────────┘  └──────────────┘  └──────────────┘  └─────────────┘ │
│                                                                          │
│  🎁 FREE TRIAL: 14 hari full access (Growth tier) tanpa kartu kredit   │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2 Revenue Stream Breakdown

| Stream | Kontribusi (Y1) | Kontribusi (Y3) | Deskripsi |
|---|---|---|---|
| **SaaS Subscription** | 85% | 65% | MRR dari tier langganan |
| **Transaction Fees** | 5% | 15% | Fee dari transaksi marketplace yang diproses |
| **Premium Add-ons** | 8% | 12% | Custom integrations, advanced reports |
| **Data Insights** | 2% | 8% | Aggregated & anonymized industry benchmarks |

---

## 3. Unit Economics

### 3.1 Key Metrics Target

```
┌───────────────────────────────────────────────────────────┐
│                   UNIT ECONOMICS                           │
│                                                            │
│  📊 ARPU (Avg Revenue Per User)                            │
│     Month 1-6:  Rp 180K/bln (banyak di Starter)          │
│     Month 7-12: Rp 250K/bln (upsell ke Growth)           │
│     Year 2:     Rp 320K/bln (mix bergeser ke Business)   │
│                                                            │
│  💰 LTV (Lifetime Value)                                  │
│     Average lifespan: 24 bulan                             │
│     LTV = Rp 250K × 24 = Rp 6.000.000                    │
│                                                            │
│  📢 CAC (Customer Acquisition Cost)                       │
│     Target: Rp 300K - 500K per customer                   │
│     Channels: Content SEO + Referral + Community          │
│                                                            │
│  📐 LTV:CAC Ratio                                         │
│     Target: 12:1 - 20:1 (sangat sehat)                    │
│     Benchmark industri SaaS: >3:1 sudah bagus             │
│                                                            │
│  🔄 Gross Margin                                          │
│     Revenue per user:   Rp 250K/bln                       │
│     AI API cost:        Rp 30K/bln (~12%)                 │
│     Infrastructure:     Rp 15K/bln (~6%)                  │
│     Payment processing: Rp 7K/bln (~3%)                   │
│     ────────────────────────────────                       │
│     Gross Profit:       Rp 198K/bln                       │
│     Gross Margin:       ~79%  ✅                          │
│                                                            │
│  📉 Target Churn Rate                                      │
│     Monthly: <5%                                           │
│     Annual: <40% (Year 1) → <25% (Year 2)                │
│                                                            │
│  ⏱️ Payback Period                                         │
│     CAC Rp 400K ÷ Gross Profit Rp 198K = ~2 bulan        │
│     → Sangat cepat, modal balik dalam 2 bulan!            │
│                                                            │
└───────────────────────────────────────────────────────────┘
```

### 3.2 Revenue Projection (3 Years)

| Metrik | Year 1 | Year 2 | Year 3 |
|---|---|---|---|
| **Total Users** | 500 | 5,000 | 50,000 |
| **Paying Users** | 200 (40%) | 2,500 (50%) | 30,000 (60%) |
| **ARPU** | Rp 200K | Rp 280K | Rp 350K |
| **MRR (akhir tahun)** | Rp 40jt | Rp 700jt | Rp 10.5M |
| **ARR** | Rp 480jt | Rp 8.4M | Rp 126M |
| **Gross Margin** | 75% | 79% | 82% |
| **Operating Cost** | Rp 300jt | Rp 2M | Rp 25M |
| **Net Profit** | -Rp 60jt | Rp 4.5M | Rp 78M |
| **Break Even** | Month 10 | ✅ Profitable | ✅ Scaling |

---

## 4. Cost Structure Detail

### 4.1 Biaya Operasional Bulanan (Year 1)

```
┌────────────────────────────────────────────────────────┐
│            MONTHLY OPERATING COSTS (Year 1)             │
│                                                         │
│  🖥️ TEKNOLOGI                          Rp 8-15jt/bln   │
│  ├── Cloud hosting (GCP/AWS)           Rp 3-5jt        │
│  ├── AI API costs (OpenAI/Gemini)      Rp 3-7jt        │
│  ├── Database & caching               Rp 1-2jt        │
│  └── Domain, SSL, monitoring           Rp 500K-1jt     │
│                                                         │
│  📢 MARKETING & ACQUISITION            Rp 5-10jt/bln   │
│  ├── Content creation (AI-assisted)    Rp 1-2jt        │
│  ├── Community management              Rp 1-2jt        │
│  ├── Referral program rewards          Rp 2-4jt        │
│  └── Paid ads (targeted)              Rp 1-2jt        │
│                                                         │
│  🔧 TOOLS & SUBSCRIPTIONS              Rp 2-3jt/bln    │
│  ├── Development tools                 Rp 500K-1jt     │
│  ├── Analytics & monitoring            Rp 500K         │
│  ├── Customer support tools            Rp 500K-1jt     │
│  └── Legal & compliance               Rp 500K         │
│                                                         │
│  ────────────────────────────────────────────           │
│  💰 TOTAL MONTHLY BURN                 Rp 15-28jt/bln  │
│  📅 RUNWAY NEEDED (10 bulan ke BE)     Rp 150-280jt    │
│                                                         │
│  💡 CATATAN: Sebagai solo founder + AI workforce,       │
│     tidak ada biaya gaji karyawan manusia!              │
│                                                         │
└────────────────────────────────────────────────────────┘
```

---

## 5. Go-to-Market Strategy

### 5.1 Launch Strategy (Phase 1: Month 1-3)

```
                    LAUNCH FUNNEL
                    
    ┌─────────────────────────────────┐
    │                                  │
    │    🎯 AWARENESS                  │
    │    Content SEO + Social Media    │
    │    Target: 50K impressions/bln   │
    │                                  │
    ├──────────────────────────────────┤
    │                                  │
    │    🔍 CONSIDERATION              │
    │    Free Trial 14 hari            │
    │    Landing page + demo video     │
    │    Target: 1,000 signups         │
    │                                  │
    ├──────────────────────────────────┤
    │                                  │
    │    💳 CONVERSION                 │
    │    Onboarding wizard + quick ROI │
    │    Target: 200 paying (20%)      │
    │                                  │
    ├──────────────────────────────────┤
    │                                  │
    │    🔄 RETENTION                  │
    │    Weekly AI insights + support  │
    │    Target: <5% monthly churn     │
    │                                  │
    ├──────────────────────────────────┤
    │                                  │
    │    📣 REFERRAL                   │
    │    "Ajak teman, gratis 1 bulan"  │
    │    Target: 30% users refer       │
    │                                  │
    └──────────────────────────────────┘
```

### 5.2 Channel Strategy

| Channel | Taktik | Target | Budget |
|---|---|---|---|
| **Content SEO** | Blog: "Tips UMKM", "Cara hemat biaya bisnis" | 30K organic/bln | Rp 2jt/bln |
| **YouTube/TikTok** | Tutorial & demo produk, AI tips bisnis | 10K views/video | Rp 1jt/bln |
| **WhatsApp** | Viral loop: share dashboard → invite team | K-factor 1.3 | Rp 0 (organic) |
| **Community** | WhatsApp group owner bisnis per kota | 20 groups, 5K members | Rp 1jt/bln |
| **Referral** | Gratis 1 bulan per referral yang convert | 30% user participation | Rp 3jt/bln |
| **Partnership** | Integrasi dengan GoBiz, GrabMerchant | API partnership | Rp 0 |

### 5.3 Beachhead Market

> **Strategi: Menang di satu vertikal dulu, lalu ekspansi.**

```
PHASE 1 (M1-6):     PHASE 2 (M7-12):     PHASE 3 (Y2+):
┌──────────┐        ┌──────────────┐      ┌────────────────┐
│ F&B      │───────▶│ F&B + Retail │─────▶│ All Verticals  │
│ (Resto & │        │ + Online Shop│      │ + Enterprise   │
│  Cafe)   │        │              │      │ + Multi-city   │
│          │        │              │      │                │
│ Bandung  │        │ Bandung +    │      │ Indonesia-wide │
│ & Jakarta│        │ Surabaya +   │      │                │
│          │        │ Medan        │      │                │
└──────────┘        └──────────────┘      └────────────────┘
```

**Mengapa F&B duluan?**
1. Pain point paling akut (food waste, margin tipis, high volume transactions)
2. Data-rich environment (banyak transaksi harian → AI belajar cepat)
3. Komunitas kuat (asosiasi resto, grup owner cafe)
4. Willingness to pay tinggi (sudah biasa bayar software POS)
5. Viral potential besar (owner resto saling sharing tools)

---

## 6. Strategi Pertumbuhan Jangka Panjang

### 6.1 Flywheel Effect

```
           ┌───────────────────────────┐
           │  Lebih banyak USER        │
           │  bergabung                │
           └────────────┬──────────────┘
                        │
                        ▼
           ┌───────────────────────────┐
           │  DATA semakin banyak      │◄─────────────┐
           │  & beragam                │              │
           └────────────┬──────────────┘              │
                        │                              │
                        ▼                              │
           ┌───────────────────────────┐              │
           │  AI semakin PINTAR        │              │
           │  (benchmark, prediksi)    │              │
           └────────────┬──────────────┘              │
                        │                              │
                        ▼                              │
           ┌───────────────────────────┐              │
           │  VALUE untuk user         │              │
           │  semakin TINGGI           │──────────────┘
           └────────────┬──────────────┘
                        │
                        ▼
           ┌───────────────────────────┐
           │  WORD OF MOUTH            │
           │  & retention naik         │
           └───────────────────────────┘
```

### 6.2 Expansion Revenue Opportunities

| Tahap | Peluang | Estimasi Revenue Impact |
|---|---|---|
| **Year 1** | Upsell Starter → Growth | +40% ARPU |
| **Year 2** | Add-on marketplace integration | +25% ARPU |
| **Year 2** | Industry benchmark reports (B2B2B) | New revenue stream |
| **Year 3** | Financial services (lending referral) | High-margin referral fees |
| **Year 3** | White-label untuk bank/telco | Enterprise contracts |
| **Year 3+** | Ekspansi SEA (Vietnam, Philippines) | 3x TAM |

---

## 7. Kesimpulan Model Bisnis

```
┌──────────────────────────────────────────────────────────────┐
│                  BUSINESS MODEL VERDICT                       │
│                                                               │
│  ✅ Revenue Model: SaaS subscription — proven & predictable │
│  ✅ Unit Economics: LTV:CAC = 12-20x — sangat sehat         │
│  ✅ Gross Margin: 79% — above SaaS industry average         │
│  ✅ Break Even: Month 10 — realistis dengan bootstrap       │
│  ✅ Moat: Data flywheel + lokalisasi + network effect       │
│  ✅ GTM: Focused beachhead (F&B) → systematic expansion     │
│                                                               │
│  🟢 MODEL BISNIS VALID — siap untuk detail PRD              │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

---

> **Dokumen berikutnya:** [04 — Product Requirements Document →](04_PRODUCT_REQUIREMENTS.md)
