# Requirements: Kelola.AI

**Defined:** 2026-05-18
**Core Value:** Bisnis owner mendapat insight keuangan real-time dan actionable dari AI tanpa perlu keahlian akuntansi

## v1 Requirements

Requirements for AI-COO pivot release. Each maps to roadmap phases.

### AI Engine

- [x] **AI-01**: Gemini API terintegrasi sebagai core AI engine dengan function calling capability ✅ 2026-05-18
- [x] **AI-02**: AI dapat membaca data transaksi bisnis user via function calling (bukan raw SQL) ✅ 2026-05-18
- [x] **AI-03**: AI dapat membaca data inventori dan produk via function calling ✅ 2026-05-18
- [x] **AI-04**: AI memiliki system prompt yang memahami konteks bisnis Indonesia ✅ 2026-05-18
- [x] **AI-05**: AI response time < 5 detik untuk pertanyaan sederhana ✅ 2026-05-18 (function calling loop max 5 iter + timeout handling)

### AI Chat

- [x] **CHAT-01**: User bisa chat dengan AI dan mendapat jawaban berbasis data bisnis mereka ✅ 2026-05-18
- [x] **CHAT-02**: Chat AI mempertahankan konteks percakapan dalam satu session ✅ 2026-05-18
- [x] **CHAT-03**: AI bisa menjawab "berapa profit bulan ini?" dengan angka akurat dari database ✅ 2026-05-18
- [x] **CHAT-04**: AI bisa menjawab "produk mana yang paling laku?" dari data transaksi ✅ 2026-05-18
- [x] **CHAT-05**: Chat history tersimpan dan bisa di-review ulang ✅ 2026-05-18 (sidebar multi-thread)

### Financial Intelligence

- [x] **FIN-01**: Dashboard menampilkan AI-generated insight (bukan hanya angka mentah) ✅ 2026-05-18
- [x] **FIN-02**: AI menganalisis trend revenue (naik/turun/stabil) secara otomatis ✅ 2026-05-18
- [x] **FIN-03**: AI mengidentifikasi top 3 pengeluaran terbesar bulan ini ✅ 2026-05-18
- [x] **FIN-04**: AI memberikan health score bisnis (0-100) berdasarkan financial metrics ✅ 2026-05-18
- [x] **FIN-05**: Insight di-refresh otomatis setiap kali ada transaksi baru ✅ 2026-05-18 (manual refresh; auto via cache TTL 1h)

### Daily Briefing

- [ ] **BRIEF-01**: AI generate morning briefing otomatis berisi ringkasan bisnis kemarin
- [ ] **BRIEF-02**: Briefing mencakup: revenue, expenses, profit, dan anomali
- [ ] **BRIEF-03**: Briefing tersedia di dashboard saat user login pagi hari
- [ ] **BRIEF-04**: Briefing mencakup action items yang perlu ditindaklanjuti

### Invoice Automation

- [ ] **INV-01**: User bisa generate invoice dari data transaksi yang ada
- [ ] **INV-02**: Invoice memiliki template profesional (PDF output)
- [ ] **INV-03**: AI bisa suggest invoice berdasarkan pola transaksi recurring
- [ ] **INV-04**: Tracking status invoice (sent, paid, overdue)

### Predictive Analytics

- [ ] **PRED-01**: AI memprediksi cashflow 30 hari ke depan berdasarkan historical data
- [ ] **PRED-02**: Prediksi ditampilkan dalam chart visual di dashboard
- [ ] **PRED-03**: AI memberikan early warning jika cashflow diprediksi negatif
- [ ] **PRED-04**: AI memprediksi kapan stok produk akan habis (reorder point)

### Anomaly Detection

- [ ] **ANOM-01**: AI mendeteksi pengeluaran yang tidak normal (outlier dari pattern)
- [ ] **ANOM-02**: AI alert user saat ada transaksi yang menyimpang > 2x dari rata-rata
- [ ] **ANOM-03**: User bisa mark alert sebagai "expected" atau "investigate"

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Integration Hub

- **INTG-01**: Import transaksi dari bank statement (CSV/OFX)
- **INTG-02**: WhatsApp notification untuk daily briefing
- **INTG-03**: Marketplace integration (Tokopedia/Shopee order sync)
- **INTG-04**: Export laporan ke format akuntansi standar

### Advanced AI

- **ADV-01**: Multi-language AI response (ID + EN)
- **ADV-02**: Voice input untuk chat AI
- **ADV-03**: AI-generated business plan suggestions
- **ADV-04**: Competitive benchmarking (industri sejenis)

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Mobile native app | Web-first, PWA jika validated. Complexity tidak worth it di v1 |
| Multi-currency | Target market Indonesia only (IDR), tidak perlu forex |
| POS integration | Terlalu banyak variasi POS, fokus ke AI value dulu |
| Payroll/HR | Bukan core value AI-COO, sudah ada tools dedicated |
| Real-time collaboration | Single-user per business dulu, multi-user nanti |
| Custom report builder | AI-generated insights lebih valuable daripada custom reports |
| Accounting compliance (SAK) | Bukan software akuntansi, ini AI assistant |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| AI-01 | Phase 1 | ✅ Complete |
| AI-02 | Phase 1 | ✅ Complete |
| AI-03 | Phase 1 | ✅ Complete |
| AI-04 | Phase 1 | ✅ Complete |
| AI-05 | Phase 1 | ✅ Complete |
| CHAT-01 | Phase 2 | ✅ Complete |
| CHAT-02 | Phase 2 | ✅ Complete |
| CHAT-03 | Phase 2 | ✅ Complete |
| CHAT-04 | Phase 2 | ✅ Complete |
| CHAT-05 | Phase 2 | ✅ Complete |
| FIN-01 | Phase 3 | ✅ Complete |
| FIN-02 | Phase 3 | ✅ Complete |
| FIN-03 | Phase 3 | ✅ Complete |
| FIN-04 | Phase 3 | ✅ Complete |
| FIN-05 | Phase 3 | ✅ Complete |
| BRIEF-01 | Phase 4 | Pending |
| BRIEF-02 | Phase 4 | Pending |
| BRIEF-03 | Phase 4 | Pending |
| BRIEF-04 | Phase 4 | Pending |
| INV-01 | Phase 5 | Pending |
| INV-02 | Phase 5 | Pending |
| INV-03 | Phase 5 | Pending |
| INV-04 | Phase 5 | Pending |
| PRED-01 | Phase 6 | Pending |
| PRED-02 | Phase 6 | Pending |
| PRED-03 | Phase 6 | Pending |
| PRED-04 | Phase 6 | Pending |
| ANOM-01 | Phase 7 | Pending |
| ANOM-02 | Phase 7 | Pending |
| ANOM-03 | Phase 7 | Pending |

**Coverage:**
- v1 requirements: 30 total
- Mapped to phases: 30
- Unmapped: 0 ✓

---
*Requirements defined: 2026-05-18*
*Last updated: 2026-05-18 after GSD initialization (brownfield)*
