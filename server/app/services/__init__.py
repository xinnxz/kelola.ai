"""
Kelola.AI — Services Package
==============================
Business logic layer yang berada di antara API endpoints dan database.

📚 PENJELASAN ARSITEKTUR 3-LAYER:
┌─────────────────────────────────────┐
│  API Layer (app/api/)               │  ← Terima request, validasi input
│  → Endpoints, routing, auth         │
├─────────────────────────────────────┤
│  Service Layer (app/services/)      │  ← Business logic, kalkulasi
│  → finance_service, ocr, llm       │
├─────────────────────────────────────┤
│  Data Layer (app/models/, app/db/)  │  ← Simpan & baca dari database
│  → SQLAlchemy models, sessions     │
└─────────────────────────────────────┘

Kenapa dipisah?
1. Separation of Concerns → setiap layer punya tanggung jawab yang jelas
2. Testability → service bisa di-test tanpa HTTP request
3. Reusability → service bisa dipanggil dari API, agent AI, atau background job
"""
