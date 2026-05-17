# 🧰 Panduan Tools di Folder `references/`

Folder `references/` berisi **4 repository open-source** yang sudah di-clone ke dalam proyek Kelola.AI. Mari kita bedah satu per satu.

---

## TL;DR — Ringkasan Cepat

| Tool | Fungsi Utama | Relevan untuk Kelola.AI? | Rekomendasi |
|------|-------------|-------------------------|-------------|
| **GSD (Get Shit Done)** | Metodologi development: spec → plan → execute → verify | ✅ **SANGAT relevan** | ⭐ **PAKAI** — Jadi SOP development |
| **Claude Skills** | 268 skill AI siap pakai (engineering, finance, marketing) | ✅ **Relevan sebagian** | 📋 **REFERENSI** — Ambil skill yang dibutuhkan |
| **Superpowers** | Metodologi coding agent: brainstorm → plan → TDD → review | ⚠️ Mirip GSD, overlap | 📖 **BACA** saja, tidak perlu adopt dua-duanya |
| **Awesome Claude Skills** | Katalog 1000+ skill komunitas + integrasi 78 SaaS app | ⚠️ Terlalu besar, katalog saja | 📖 **BACA** saat butuh referensi spesifik |

---

## 1. 🚀 GSD (Get Shit Done)

**Path:** `references/get-shit-done/`

### Apa Ini?
GSD adalah **metodologi pengembangan software yang terstruktur**. Bayangkan ini seperti **SOP (Standard Operating Procedure)** untuk membangun fitur software dari awal sampai akhir.

### Analogi Sederhana
> Kalau kamu mau bangun rumah, GSD itu adalah **blueprint arsitektural + checklist kontraktor** yang memastikan setiap tahap (fondasi → dinding → atap → finishing) dilakukan dengan benar dan tidak ada yang terlewat.

### Isi Utama

#### 📁 `templates/` — 34 Template Dokumen
Template-template ini dipakai untuk **mendokumentasikan setiap fase development**:

| Template | Fungsi |
|----------|--------|
| `spec.md` | ⭐ **Spesifikasi fitur** — WHAT & WHY (apa yang dibangun dan kenapa) |
| `context.md` | Detail konteks proyek untuk AI agent |
| `milestone.md` | Tracking milestone/pencapaian |
| `roadmap.md` | Peta jalan pengembangan |
| `requirements.md` | Daftar requirement teknis |
| `discovery.md` | Hasil riset awal sebelum coding |
| `AI-SPEC.md` | Spesifikasi khusus fitur AI |
| `UI-SPEC.md` | Spesifikasi UI/UX |
| `DEBUG.md` | Template debugging terstruktur |
| `UAT.md` | User Acceptance Testing |
| `VALIDATION.md` | Checklist validasi |
| `state.md` | State management proyek |

**Yang paling penting:** `spec.md` — template ini mengharuskan setiap requirement punya 3 hal:
1. **Current** — kondisi sekarang (apa yang ada/tidak ada)
2. **Target** — kondisi yang diinginkan
3. **Acceptance** — bagaimana cara membuktikan requirement terpenuhi

Ini **sangat bagus** karena menghilangkan ambiguitas!

#### 📁 `workflows/` — 88 Workflow File
Workflow ini adalah **langkah-langkah spesifik** untuk berbagai aktivitas development:

| Workflow | Fungsi |
|----------|--------|
| `new-project.md` | Setup proyek baru dari nol |
| `execute-phase.md` | Eksekusi fase development |
| `plan-phase.md` | Perencanaan detail per fase |
| `discuss-phase.md` | Diskusi & refinement fitur |
| `verify-phase.md` | Verifikasi hasil kerja |
| `debug.md` | Proses debugging terstruktur |
| `code-review.md` | Review kode |
| `ship.md` | Proses deployment |
| `autonomous.md` | Mode auto-pilot AI |

### Cara Pakai untuk Kelola.AI
```
Contoh: Mau build fitur "AI Chat untuk Keuangan"

1. Pakai templates/spec.md → Tulis spesifikasi fitur dengan jelas
2. Pakai workflows/plan-phase.md → Buat rencana implementasi
3. Pakai workflows/execute-phase.md → Eksekusi step by step
4. Pakai workflows/verify-phase.md → Verifikasi hasilnya
5. Pakai workflows/ship.md → Deploy ke production
```

### Verdict: ⭐ SANGAT DIREKOMENDASIKAN
GSD memberikan **struktur dan disiplin** yang kita butuhkan. Template `spec.md` nya bisa langsung kita adaptasi untuk setiap Sprint di Kelola.AI.

---

## 2. 🧠 Claude Skills

**Path:** `references/claude-skills/`

### Apa Ini?
Claude Skills adalah **perpustakaan 268 "keahlian" siap pakai** untuk AI coding agent. Setiap skill berisi instruksi, script Python, dan referensi dokumen yang mengajarkan AI cara melakukan tugas tertentu.

### Analogi Sederhana
> Bayangkan kamu punya **karyawan baru** yang pintar tapi belum tahu cara kerja perusahaanmu. Claude Skills itu seperti **buku manual training** yang mengajarkan karyawan tersebut skill spesifik — dari cara audit keamanan sampai cara menulis marketing copy.

### Isi Utama (Yang Relevan untuk Kelola.AI)

#### 🔧 Engineering Skills (32 skill)
```
engineering-team/
├── senior-architect        → Review arsitektur sistem
├── senior-backend          → Best practice backend (FastAPI)
├── senior-frontend         → Best practice frontend (Next.js)
├── devops-engineer         → CI/CD, Docker, deployment
├── security-auditor        → Audit keamanan kode
├── ai-ml-engineer          → Integrasi AI/ML
└── data-engineer           → Desain data pipeline
```

#### ⚡ POWERFUL Tier (40 skill advanced)
```
engineering/
├── database-designer       → ⭐ Desain schema database
├── database-schema-designer→ ⭐ Requirements → migrations
├── rag-architect           → ⭐ Build RAG pipeline (untuk RAGFlow)
├── agent-designer          → ⭐ Multi-agent orchestration (LangGraph)
├── ci-cd-pipeline-builder  → GitHub Actions / CI pipeline
├── env-secrets-manager     → ⭐ Manajemen .env & secrets (Infisical)
└── mcp-server-builder      → Build MCP servers
```

#### 💰 Finance Skills (3 skill)
```
finance/
├── financial-analyst       → DCF, budgeting, forecasting
├── saas-metrics-coach      → ⭐ MRR, churn, LTV (SaaS metrics)
└── business-investment-advisor
```

#### 🎯 Product Skills (13 skill)
```
product-team/
├── saas-scaffolder         → ⭐ SaaS project scaffolding
├── product-manager-toolkit → Product management
├── landing-page-generator  → Generate landing page
└── analytics-designer      → Analytics & tracking
```

### Yang Langsung Bisa Dipakai untuk Kelola.AI

| Skill | Kegunaan di Kelola.AI |
|-------|----------------------|
| `database-designer` | Desain schema PostgreSQL multi-tenant |
| `database-schema-designer` | Generate migrations & seed data |
| `rag-architect` | Arsitektur RAGFlow integration |
| `agent-designer` | Desain LangGraph AI agent |
| `env-secrets-manager` | Setup Infisical dengan benar |
| `saas-metrics-coach` | Tracking MRR, churn rate |
| `saas-scaffolder` | Panduan arsitektur SaaS |

### Python CLI Tools (305 script)
Semua script **zero-dependency** (hanya pakai Python stdlib):
```bash
# Contoh: Cek kesehatan SaaS metrics
python3 finance/saas-metrics-coach/scripts/metrics_calculator.py \
  --mrr 80000 --customers 200 --churned 3 --json

# Contoh: Analisis tech debt
python3 c-level-advisor/cto-advisor/scripts/tech_debt_analyzer.py \
  /path/to/codebase
```

### Verdict: 📋 PAKAI SEBAGAI REFERENSI
Jangan install semua 268 skill — terlalu besar. Ambil **hanya yang relevan** (6-7 skill di atas) dan copy ke project kita.

---

## 3. ⚡ Superpowers

**Path:** `references/superpowers/`

### Apa Ini?
Superpowers adalah **metodologi development untuk AI coding agent** yang mirip dengan GSD, tapi dengan fokus pada **Test-Driven Development (TDD)** dan **subagent-driven development**.

### Analogi Sederhana
> Kalau GSD itu **SOP kontraktor rumah**, Superpowers itu **SOP mandor lapangan** — lebih fokus ke cara kerja sehari-hari (tulis test dulu baru kode, review per tahap, commit sering).

### Alur Kerja Superpowers
```
1. BRAINSTORMING → Refine ide, eksplorasi alternatif
        ↓
2. WRITING PLANS → Pecah jadi task kecil (2-5 menit per task)
        ↓
3. SUBAGENT-DRIVEN DEV → Setiap task dikerjakan agent terpisah
        ↓
4. TEST-DRIVEN DEV → RED → GREEN → REFACTOR
        ↓
5. CODE REVIEW → Review otomatis tiap task selesai
        ↓
6. FINISH BRANCH → Merge, PR, atau discard
```

### Skill yang Tersedia (14 skill)

| Skill | Fungsi |
|-------|--------|
| `brainstorming` | Socratic design refinement |
| `writing-plans` | Buat implementation plan detail |
| `executing-plans` | Eksekusi plan step by step |
| `test-driven-development` | Enforce RED-GREEN-REFACTOR |
| `systematic-debugging` | 4-fase debugging root cause |
| `subagent-driven-development` | Delegasi task ke sub-agent |
| `dispatching-parallel-agents` | Jalankan multiple agent paralel |
| `requesting-code-review` | Minta review kode |
| `receiving-code-review` | Terima & implementasi feedback |
| `using-git-worktrees` | Kerja paralel di multiple branch |
| `finishing-a-development-branch` | Selesaikan & merge branch |
| `verification-before-completion` | Verifikasi sebelum declare "selesai" |

### Perbedaan dengan GSD

| Aspek | GSD | Superpowers |
|-------|-----|-------------|
| **Fokus** | Metodologi lengkap (spec → ship) | Coding workflow (plan → test → merge) |
| **Skala** | Project-level | Task-level |
| **Template** | 34 dokumen template | 14 skill workflow |
| **TDD** | Opsional | Wajib (RED-GREEN-REFACTOR) |
| **Subagent** | Tidak ada | Core feature |

### Verdict: 📖 BACA SAJA
Superpowers **overlap signifikan** dengan GSD. Kita **tidak perlu adopt dua metodologi** sekaligus — itu malah membingungkan. Ambil prinsip TDD dan systematic-debugging dari sini, tapi pakai GSD sebagai framework utama.

---

## 4. 📚 Awesome Claude Skills

**Path:** `references/awesome-claude-skills/`

### Apa Ini?
Ini adalah **katalog kurasi 1000+ skill dari komunitas** — termasuk 78 integrasi SaaS app via Composio. Ini bukan tool yang kita pakai langsung, tapi **direktori referensi** untuk menemukan skill yang kita butuhkan.

### Analogi Sederhana
> Ini seperti **Yellow Pages / directory bisnis** — kamu tidak membaca semuanya, tapi kamu buka halaman yang relevan saat butuh sesuatu.

### Kategori yang Tersedia

| Kategori | Jumlah | Contoh |
|----------|--------|--------|
| Document Processing | 6+ | PDF, DOCX, XLSX, PPTX |
| Development & Code | 25+ | Playwright, TDD, Architecture |
| Data & Analysis | 5+ | CSV analysis, deep research |
| Business & Marketing | 6+ | Brand guidelines, lead research |
| Security & Systems | 4+ | Forensics, threat hunting |
| **SaaS Automation** | **78 app** | Stripe, Notion, GitHub, Slack |

### Yang Menarik untuk Kelola.AI

| Skill | Kegunaan |
|-------|----------|
| `supabase-automation` | Automasi Supabase (kalau kita pakai) |
| `stripe-automation` | Integrasi pembayaran |
| `notion-automation` | Automasi Notion untuk docs |
| `github-automation` | CI/CD dan issue tracking |
| `google-sheets-automation` | Import data keuangan dari Sheets |
| `postgres` | Query PostgreSQL yang aman |

### Verdict: 📖 REFERENSI SAJA
Jangan dipelajari semua. **Buka hanya saat butuh** integrasi spesifik — misalnya saat Sprint 3 kita butuh integrasi Stripe untuk billing.

---

## 🎯 Rekomendasi Final

### Yang Harus Kita Lakukan Sekarang

```
1. ✅ ADOPT GSD sebagai metodologi utama
   → Copy templates/spec.md ke proyek kita
   → Pakai untuk setiap Sprint

2. ✅ EXTRACT skill relevan dari Claude Skills
   → database-designer
   → rag-architect  
   → agent-designer
   → env-secrets-manager

3. ⏸️ SIMPAN Superpowers & Awesome Skills sebagai referensi
   → Baca saat butuh pattern tertentu
   → Tidak perlu integrate ke workflow harian
```

### Apakah Folder `references/` Perlu Tetap Ada?

| Opsi | Pro | Kontra |
|------|-----|--------|
| **Tetap simpan** | Referensi lengkap, bisa diakses kapan saja | Besar (~100MB+), bikin git repo berat |
| **Hapus & .gitignore** | Repo bersih, ringan | Harus clone ulang saat butuh |
| **Pindah ke luar repo** ⭐ | Repo bersih, referensi tetap ada | Perlu ingat lokasinya |

> [!IMPORTANT]
> **Rekomendasi:** Pindahkan folder `references/` ke luar repo (misalnya `E:\DATA\references\`) dan tambahkan ke `.gitignore`. Ini menjaga repo Kelola.AI tetap ringan tapi referensi masih bisa diakses.

---

## ❓ Pertanyaan untuk Anda

1. **Mau adopt GSD sekarang?** Kita bisa langsung buat `spec.md` untuk Sprint 1 (Database Schema)
2. **Mau extract skill tertentu dari Claude Skills?** Saya bisa copy skill yang relevan ke folder proyek
3. **Mau pindahkan `references/` ke luar repo?** Atau tetap simpan di dalam?
