"""
Kelola.AI — Pydantic Schemas Package
======================================
Package ini berisi semua Pydantic schemas (data validation & serialization).

📚 PENJELASAN:
Schemas berbeda dari Models:
- Models (app/models/) = representasi TABEL di database (SQLAlchemy)
- Schemas (app/schemas/) = representasi DATA di API request/response (Pydantic)

Kenapa dipisah?
1. Model punya field internal (created_at, metadata) yang tidak perlu di-expose ke API
2. Schema bisa punya validasi khusus API (min length, email format, dll)
3. Satu model bisa punya banyak schema (Create, Update, Response, Filter)
"""
