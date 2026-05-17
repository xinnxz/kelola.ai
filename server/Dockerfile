# ============================================================
# Kelola.AI — Server Dockerfile (Multi-stage Build)
# ============================================================
# 
# 📚 PENJELASAN MULTI-STAGE BUILD:
# Stage 1 (builder): Install semua dependency
# Stage 2 (production): Copy hanya yang dibutuhkan
# 
# Keuntungan:
# - Image lebih kecil (tidak ada compiler tools di production)
# - Build lebih cepat (layer caching)
# - Lebih aman (less attack surface)
#
# CARA BUILD:
#   docker build -t kelola-api .
#
# CARA RUN:
#   docker run -p 8000:8000 --env-file ../.env kelola-api
# ============================================================

# ─── Stage 1: Builder ────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

# Copy requirements first (Docker layer caching optimization)
# Kalau requirements.txt tidak berubah, Docker skip install ulang
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ─── Stage 2: Production ─────────────────────────────────
FROM python:3.11-slim AS production

# Metadata
LABEL maintainer="Kelola.AI Team"
LABEL description="Kelola.AI Backend API Server"

# Security: jalankan sebagai non-root user
# (jangan pernah run container sebagai root di production!)
RUN groupadd -r kelola && useradd -r -g kelola kelola

WORKDIR /app

# Copy installed packages dari builder stage
COPY --from=builder /install /usr/local

# Copy application code
COPY . .

# Set ownership ke non-root user
RUN chown -R kelola:kelola /app

# Switch ke non-root user
USER kelola

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app

# Expose port
EXPOSE 8000

# Health check — Docker otomatis restart kalau endpoint ini gagal
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Run the application
# - host 0.0.0.0 = accessible dari luar container
# - workers 1 = cukup untuk MVP, naikkan untuk production traffic
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
