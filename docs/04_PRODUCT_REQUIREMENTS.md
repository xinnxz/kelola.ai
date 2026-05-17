# 📋 Product Requirements Document (PRD)

> Dokumen ini mendefinisikan fitur, user stories, scope MVP, dan success metrics untuk Kelola.AI.

---

## 1. Product Overview

| Aspek | Detail |
|---|---|
| **Nama Produk** | Kelola.AI |
| **Tipe** | B2B SaaS — Agentic AI Platform |
| **Target User** | UMKM & Bisnis Menengah Indonesia |
| **Platform** | Web App (PWA) — Mobile-First |
| **Bahasa** | Bahasa Indonesia (primary), English (secondary) |
| **Beachhead** | UMKM F&B (Resto, Cafe, Catering) di Bandung & Jakarta |

---

## 2. User Stories

### 2.1 Agent Keuangan

| ID | Sebagai... | Saya ingin... | Supaya... | Priority |
|---|---|---|---|---|
| FIN-01 | Pemilik bisnis | Foto struk/nota lalu otomatis tercatat | Tidak perlu input manual transaksi | 🔴 Must |
| FIN-02 | Pemilik bisnis | Lihat ringkasan keuangan harian di dashboard | Tahu posisi keuangan real-time | 🔴 Must |
| FIN-03 | Pemilik bisnis | Dapat prediksi cash flow 30 hari ke depan | Bisa antisipasi kekurangan modal | 🟠 Should |
| FIN-04 | Pemilik bisnis | Auto-generate laporan laba rugi bulanan | Tidak perlu bayar akuntan untuk laporan dasar | 🔴 Must |
| FIN-05 | Pemilik bisnis | Tahu produk/menu mana yang paling & kurang profitable | Bisa ambil keputusan harga/menu yang tepat | 🟠 Should |
| FIN-06 | Pemilik bisnis | Otomatis hitung & generate laporan pajak | Comply pajak tanpa stress | 🟡 Could |
| FIN-07 | Pemilik bisnis | Categorize otomatis pengeluaran bisnis vs pribadi | Pemisahan keuangan yang rapi | 🟠 Should |

### 2.2 Agent Inventori

| ID | Sebagai... | Saya ingin... | Supaya... | Priority |
|---|---|---|---|---|
| INV-01 | Pemilik resto | Track stok bahan baku real-time | Tahu kapan harus beli lagi | 🔴 Must |
| INV-02 | Pemilik resto | Dapat alert saat stok menipis | Tidak kehabisan bahan saat ramai | 🔴 Must |
| INV-03 | Pemilik resto | AI prediksi kebutuhan stok minggu depan | Bisa pesan sebelum habis & hindari overstock | 🟠 Should |
| INV-04 | Pemilik toko | Sync stok otomatis dengan marketplace | Tidak oversell karena stok tidak sinkron | 🟠 Should |
| INV-05 | Pemilik resto | Deteksi pola food waste | Bisa kurangi pemborosan bahan | 🟡 Could |
| INV-06 | Manager | Lihat trend stok per cabang | Bisa optimasi distribusi antar outlet | 🟡 Could |

### 2.3 Agent Analitik

| ID | Sebagai... | Saya ingin... | Supaya... | Priority |
|---|---|---|---|---|
| ANA-01 | Pemilik bisnis | Dashboard overview performa bisnis | Lihat kesehatan bisnis dalam 1 layar | 🔴 Must |
| ANA-02 | Pemilik bisnis | Dapat insight mingguan via notifikasi | Tahu apa yang perlu diperhatikan tanpa buka app | 🟠 Should |
| ANA-03 | Pemilik bisnis | Benchmark dengan bisnis sejenis | Tahu posisi bisnis vs industri | 🟡 Could |
| ANA-04 | Pemilik bisnis | Rekomendasi aksi spesifik dari AI | Dapat arahan konkret untuk improve bisnis | 🟠 Should |
| ANA-05 | Pemilik bisnis | Tanya AI tentang data bisnis pakai bahasa biasa | Tidak perlu belajar query/filter kompleks | 🔴 Must |

### 2.4 Platform & Umum

| ID | Sebagai... | Saya ingin... | Supaya... | Priority |
|---|---|---|---|---|
| PLT-01 | User baru | Onboarding dalam 5 menit | Bisa langsung mulai pakai tanpa training | 🔴 Must |
| PLT-02 | Pemilik bisnis | Login & akses dari HP | Bisa pantau bisnis dari mana saja | 🔴 Must |
| PLT-03 | Pemilik bisnis | Data bisnis saya aman & terenkripsi | Tenang bisnis saya tidak bocor | 🔴 Must |
| PLT-04 | Pemilik bisnis | Invite karyawan dengan akses terbatas | Tim bisa pakai tanpa akses data sensitif | 🟠 Should |
| PLT-05 | Pemilik bisnis | Export data ke Excel/PDF | Bisa cetak laporan untuk keperluan lain | 🟠 Should |
| PLT-06 | Pemilik bisnis | Integrasi dengan WhatsApp | Dapat notifikasi & bisa tanya AI via WA | 🟡 Could |

---

## 3. MVP Scope (Phase 1: Week 1-6)

### 3.1 MVP Feature Set

Berdasarkan prioritisasi **MoSCoW**, berikut scope MVP:

```
┌──────────────────────────────────────────────────────────────┐
│                     MVP SCOPE                                 │
│                                                               │
│  🔴 MUST HAVE (V1 — Week 1-6)                               │
│  ──────────────────────────────                               │
│  ✅ FIN-01: Input transaksi via foto struk (OCR + AI)        │
│  ✅ FIN-02: Dashboard keuangan harian                        │
│  ✅ FIN-04: Laporan laba rugi otomatis                       │
│  ✅ INV-01: Tracking stok real-time                          │
│  ✅ INV-02: Alert stok menipis                               │
│  ✅ ANA-01: Dashboard overview bisnis                        │
│  ✅ ANA-05: Chat AI — tanya bisnis pakai bahasa biasa        │
│  ✅ PLT-01: Onboarding wizard (5 menit)                      │
│  ✅ PLT-02: Mobile-first responsive web                      │
│  ✅ PLT-03: Data encryption & auth                           │
│                                                               │
│  🟠 SHOULD HAVE (V1.1 — Week 7-10)                          │
│  ─────────────────────────────────                            │
│  ⬜ FIN-03: Prediksi cash flow                               │
│  ⬜ FIN-05: Profitability analysis per produk                │
│  ⬜ FIN-07: Auto-categorize expenses                         │
│  ⬜ INV-03: AI prediksi kebutuhan stok                       │
│  ⬜ INV-04: Marketplace sync                                 │
│  ⬜ ANA-02: Weekly insight notifications                     │
│  ⬜ ANA-04: AI recommendations                               │
│  ⬜ PLT-04: Multi-user & role management                     │
│  ⬜ PLT-05: Export ke Excel/PDF                              │
│                                                               │
│  🟡 COULD HAVE (V2 — Month 3-4)                             │
│  ────────────────────────────────                             │
│  ⬜ FIN-06: Auto tax reporting                               │
│  ⬜ INV-05: Waste detection                                  │
│  ⬜ INV-06: Multi-branch inventory                           │
│  ⬜ ANA-03: Industry benchmark                               │
│  ⬜ PLT-06: WhatsApp integration                             │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

### 3.2 MVP User Flow

```
┌──────────────────────────────────────────────────────────────────────┐
│                         MVP USER FLOW                                │
│                                                                       │
│  1. ONBOARDING (5 menit)                                             │
│  ┌─────────┐    ┌──────────┐    ┌───────────┐    ┌──────────────┐   │
│  │ Sign Up │───▶│ Profil   │───▶│ Jenis     │───▶│ Connect Data │   │
│  │ (Email/ │    │ Bisnis   │    │ Bisnis    │    │ (optional)   │   │
│  │ Google) │    │ (nama,   │    │ (F&B,     │    │ • Bank feed  │   │
│  └─────────┘    │ lokasi)  │    │ Retail,   │    │ • Marketplace│   │
│                  └──────────┘    │ Jasa)     │    └──────┬───────┘   │
│                                  └───────────┘           │           │
│                                                          ▼           │
│  2. DAILY USAGE                                                      │
│  ┌──────────────┐    ┌───────────────┐    ┌──────────────────┐      │
│  │ 📸 Foto Struk │───▶│ 🤖 AI Process │───▶│ ✅ Auto-Recorded │      │
│  │ / Input       │    │ • OCR extract │    │ • Categorized    │      │
│  │ Transaksi     │    │ • Categorize  │    │ • Dashboard      │      │
│  │               │    │ • Validate    │    │   updated        │      │
│  └──────────────┘    └───────────────┘    └──────────────────┘      │
│                                                                       │
│  3. MONITORING                                                        │
│  ┌────────────────────────────────────────────────────────────┐      │
│  │                    DASHBOARD                                │      │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │      │
│  │  │💰 Revenue│ │📊 P&L    │ │📦 Stok   │ │🤖 AI Chat    │  │      │
│  │  │ Today    │ │ Monthly  │ │ Status   │ │ "Tanya apa   │  │      │
│  │  │ Rp 4.2jt │ │ Margin:  │ │ 🟢 Aman  │ │  saja..."    │  │      │
│  │  │ ↑12%     │ │ 34%      │ │ 🟡 3 Low │ │              │  │      │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────────┘  │      │
│  └────────────────────────────────────────────────────────────┘      │
│                                                                       │
│  4. AI INTERACTION                                                    │
│  ┌──────────────────────────────────────────────────────────┐        │
│  │  User: "Berapa penjualan minggu ini vs minggu lalu?"     │        │
│  │                                                           │        │
│  │  🤖 Kelola.AI:                                           │        │
│  │  "Penjualan minggu ini Rp 28.5jt, naik 15% dari         │        │
│  │   minggu lalu (Rp 24.8jt). Menu paling laris: Nasi      │        │
│  │   Goreng Spesial (142 porsi). Saran: stok ayam perlu    │        │
│  │   ditambah 20% untuk minggu depan berdasarkan tren."     │        │
│  └──────────────────────────────────────────────────────────┘        │
│                                                                       │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 4. Feature Specification Detail

### 4.1 F1: Smart Transaction Recording (FIN-01)

```
┌──────────────────────────────────────────────┐
│  FEATURE: Smart Transaction Recording         │
├──────────────────────────────────────────────┤
│                                               │
│  INPUT METHODS:                               │
│  ┌─────────────┐ ┌────────────┐ ┌─────────┐ │
│  │ 📸 Foto     │ │ ⌨️ Manual  │ │ 🔗 Auto │ │
│  │ Struk/Nota  │ │ Quick Input│ │ Bank    │ │
│  │ (Camera/    │ │ (amount +  │ │ Feed    │ │
│  │  Gallery)   │ │  category) │ │ (Phase2)│ │
│  └──────┬──────┘ └─────┬──────┘ └────┬────┘ │
│         │              │              │       │
│         ▼              ▼              ▼       │
│  ┌─────────────────────────────────────────┐ │
│  │         AI PROCESSING PIPELINE          │ │
│  │                                          │ │
│  │  1. OCR → Extract text dari gambar      │ │
│  │  2. NLP → Parse items, jumlah, total    │ │
│  │  3. Categorize → Auto-assign kategori   │ │
│  │  4. Validate → Cross-check kalkulasi    │ │
│  │  5. Suggest → "Ini pengeluaran bahan    │ │
│  │     baku, betul?"                        │ │
│  │  6. Record → Simpan ke database         │ │
│  └─────────────────────────────────────────┘ │
│                                               │
│  ACCEPTANCE CRITERIA:                         │
│  ✅ Akurasi OCR > 90% untuk struk Indonesia  │
│  ✅ Processing time < 5 detik                │
│  ✅ User bisa koreksi jika AI salah          │
│  ✅ Support format: JPG, PNG, PDF            │
│  ✅ Offline queue (process saat online)       │
│                                               │
└──────────────────────────────────────────────┘
```

### 4.2 F2: Financial Dashboard (FIN-02)

```
┌──────────────────────────────────────────────────────────────┐
│  FEATURE: Financial Dashboard                                 │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  COMPONENTS:                                                  │
│                                                               │
│  ┌─────────────── HEADER ──────────────────┐                 │
│  │  Kelola.AI    [Cafe Sari - Bandung] [👤] │                 │
│  └──────────────────────────────────────────┘                 │
│                                                               │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐        │
│  │ 💰       │ │ 📈       │ │ 📉       │ │ 💵       │        │
│  │ Revenue  │ │ Profit   │ │ Expenses │ │ Cash     │        │
│  │ Hari Ini │ │ Margin   │ │ Hari Ini │ │ Balance  │        │
│  │ Rp 4.2jt │ │ 34%      │ │ Rp 2.8jt │ │ Rp 15jt  │        │
│  │ ↑12%     │ │ ↑2%      │ │ ↓5%      │ │ ↑8%      │        │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘        │
│                                                               │
│  ┌─────────────── CHART ──────────────────┐                  │
│  │  Revenue Trend (7 hari terakhir)       │                  │
│  │  ▁▂▃▅▇█▅                               │                  │
│  │  S S R K J S M                          │                  │
│  └─────────────────────────────────────────┘                  │
│                                                               │
│  ┌──────────── RECENT TRX ────────────────┐                  │
│  │  📝 Nasi Goreng x3    +Rp 75K   10:30  │                  │
│  │  📝 Es Kopi x5        +Rp 125K  10:15  │                  │
│  │  📦 Beli Ayam 5kg     -Rp 200K  09:00  │                  │
│  │  [Lihat Semua →]                        │                  │
│  └─────────────────────────────────────────┘                  │
│                                                               │
│  ┌──────────── AI INSIGHT ────────────────┐                  │
│  │  💡 "Revenue Jumat ini 23% lebih      │                  │
│  │   tinggi dari Jumat biasanya. Menu     │                  │
│  │   Nasi Goreng Spesial naik 40%.        │                  │
│  │   Pertimbangkan buat promo bundling."  │                  │
│  └─────────────────────────────────────────┘                  │
│                                                               │
│  ACCEPTANCE CRITERIA:                                         │
│  ✅ Load time < 2 detik                                      │
│  ✅ Data refresh real-time (websocket)                       │
│  ✅ Responsive di semua ukuran layar                         │
│  ✅ Periode bisa diubah (hari/minggu/bulan)                  │
│  ✅ Trend comparison (vs periode sebelumnya)                 │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

### 4.3 F3: AI Business Chat (ANA-05)

```
┌──────────────────────────────────────────────┐
│  FEATURE: AI Business Chat                    │
├──────────────────────────────────────────────┤
│                                               │
│  KAPABILITAS AI CHAT:                         │
│                                               │
│  📊 DATA QUERY (bahasa natural)              │
│  "Berapa penjualan bulan ini?"               │
│  "Menu apa yang paling laris minggu lalu?"   │
│  "Siapa supplier termurah untuk ayam?"       │
│                                               │
│  💡 INSIGHT & ADVICE                         │
│  "Kenapa profit bulan ini turun?"            │
│  "Apa yang harus saya lakukan untuk          │
│   meningkatkan margin?"                      │
│                                               │
│  📋 ACTION EXECUTION                         │
│  "Buatkan laporan laba rugi bulan April"     │
│  "Set reminder stok kopi bawah 5kg"          │
│  "Catat pengeluaran Rp 500K untuk sewa"      │
│                                               │
│  TEKNOLOGI:                                   │
│  • LLM: GPT-4o / Gemini 2.5 Flash           │
│  • RAG: Business data as context             │
│  • Function Calling: Execute actions          │
│  • Memory: Ingat konteks percakapan          │
│                                               │
│  ACCEPTANCE CRITERIA:                         │
│  ✅ Response time < 3 detik                  │
│  ✅ Accuracy > 95% untuk data queries        │
│  ✅ Bahasa Indonesia natural                 │
│  ✅ Bisa execute actions (bukan cuma jawab)  │
│  ✅ Context window: min 10 pesan terakhir    │
│                                               │
└──────────────────────────────────────────────┘
```

---

## 5. Non-Functional Requirements

### 5.1 Performance

| Metrik | Target | Catatan |
|---|---|---|
| Page load time | < 2 detik | First contentful paint |
| API response time | < 500ms | 95th percentile |
| AI chat response | < 3 detik | Including LLM inference |
| OCR processing | < 5 detik | End-to-end |
| Uptime | 99.5% | Monthly SLA |
| Concurrent users | 1,000+ | Tanpa degradasi performa |

### 5.2 Security

| Requirement | Implementation |
|---|---|
| Data encryption at rest | AES-256 |
| Data encryption in transit | TLS 1.3 |
| Authentication | OAuth 2.0 + JWT |
| Authorization | Role-Based Access Control (RBAC) |
| Data isolation | Per-tenant data segregation |
| Compliance | UU PDP Indonesia |
| Backup | Daily automated backup, 30-day retention |
| Audit log | All data access & modifications logged |

### 5.3 Scalability

```
CAPACITY PLANNING

Phase 1 (MVP):
  Users: 500
  Transactions/day: 5,000
  Storage: ~50GB
  Infra: Single region, basic setup

Phase 2 (Growth):
  Users: 5,000
  Transactions/day: 50,000
  Storage: ~500GB
  Infra: Multi-AZ, auto-scaling

Phase 3 (Scale):
  Users: 50,000
  Transactions/day: 500,000
  Storage: ~5TB
  Infra: Multi-region Indonesia
```

---

## 6. Success Metrics (KPIs)

### 6.1 Product Metrics

| KPI | Target (M3) | Target (M6) | Target (M12) |
|---|---|---|---|
| **Registered Users** | 200 | 500 | 2,000 |
| **DAU/MAU Ratio** | 30% | 40% | 50% |
| **Avg Transactions/User/Day** | 5 | 10 | 15 |
| **AI Chat Usage/User/Week** | 3 | 7 | 15 |
| **Feature Adoption Rate** | 40% | 60% | 75% |
| **NPS Score** | >30 | >40 | >50 |

### 6.2 Business Metrics

| KPI | Target (M3) | Target (M6) | Target (M12) |
|---|---|---|---|
| **MRR** | Rp 8jt | Rp 25jt | Rp 100jt |
| **Paying Customers** | 40 | 120 | 500 |
| **ARPU** | Rp 200K | Rp 210K | Rp 250K |
| **Monthly Churn** | <8% | <6% | <4% |
| **CAC** | Rp 500K | Rp 400K | Rp 300K |
| **LTV:CAC** | 8:1 | 12:1 | 18:1 |

### 6.3 Impact Metrics (yang membuat user tetap bayar)

| Metrik Dampak | Target |
|---|---|
| Waktu administrasi yang dihemat per hari | >2 jam |
| Pengurangan error pencatatan | >80% |
| Pengurangan food/product waste | >20% |
| Peningkatan visibility keuangan | Dari 0 → real-time |
| ROI untuk user (penghematan vs subscription) | >5x |

---

## 7. Constraints & Assumptions

### Constraints (Batasan)
1. **Solo founder** — development capacity terbatas, leverage AI tools maksimal
2. **Bootstrap** — budget terbatas, prioritas fitur yang langsung revenue-generating
3. **Indonesia-first** — compliance UU PDP, bahasa Indonesia, local payment gateway
4. **Mobile-first** — mayoritas user akses via smartphone

### Assumptions (Asumsi)
1. UMKM F&B bersedia bayar Rp 99-499K/bulan jika terbukti menghemat waktu & uang
2. OCR technology sudah cukup akurat untuk struk Indonesia
3. LLM API cost akan terus turun seiring waktu
4. User akan lebih prefer chat AI daripada navigasi menu kompleks
5. Network effect akan mulai terasa setelah 500+ users dalam satu vertikal

---

> **Dokumen berikutnya:** [05 — Technical Architecture →](05_TECHNICAL_ARCHITECTURE.md)
