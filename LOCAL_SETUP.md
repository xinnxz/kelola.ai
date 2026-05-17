# 🚀 Setup Infrastruktur Lokal Kelola.AI

Dokumen ini berisi panduan untuk menjalankan Kelola.AI (Frontend, Backend, dan Infrastruktur) di lingkungan pengembangan lokal.

## 📌 Prasyarat (Prerequisites)
Pastikan Anda sudah menginstal:
1. **Node.js** (v18+) & **npm**
2. **Python** (v3.10+)
3. **Docker** & **Docker Compose**
4. **Git**

---

## 🏗️ 1. Menjalankan Infrastruktur (Database & Cache)

Kita menggunakan Docker Compose untuk menjalankan PostgreSQL (Database) dan Redis (Cache).

```bash
# Jalankan container di background
docker-compose up -d

# Cek status container (pastikan db dan redis "Up" dan "healthy")
docker-compose ps
```

---

## 🐍 2. Menjalankan Backend (FastAPI)

Backend berada di folder `server/`.

```bash
# Masuk ke folder server
cd server

# Aktifkan virtual environment (jika belum)
# Windows:
venv\Scripts\activate
# Mac/Linux:
# source venv/bin/activate

# Jalankan server FastAPI
uvicorn app.main:app --reload
```

Backend akan berjalan di:
- API URL: [http://localhost:8000](http://localhost:8000)
- Swagger Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## ⚛️ 3. Menjalankan Frontend (Next.js 15)

Frontend berada di folder `client/`.

```bash
# Buka terminal baru, masuk ke folder client
cd client

# Jalankan server development
npm run dev
```

Frontend akan berjalan di: [http://localhost:3000](http://localhost:3000)

---

## 🔒 4. Integrasi Infisical (Secrets Management)

Kita menggunakan Infisical untuk mengelola `.env` agar lebih aman.
Jika Anda sudah menginstal [Infisical CLI](https://infisical.com/docs/cli/overview), Anda bisa menjalankan aplikasi dengan:

**Untuk Backend:**
```bash
infisical run -- uvicorn app.main:app --reload
```

**Untuk Frontend:**
```bash
infisical run -- npm run dev
```

*(Catatan: Anda harus melakukan `infisical login` dan konfigurasi Workspace terlebih dahulu sebelum menggunakan fitur ini).*
