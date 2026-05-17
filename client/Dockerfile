# ============================================================
# Kelola.AI — Client Dockerfile (Next.js Multi-stage Build)
# ============================================================
#
# 📚 PENJELASAN:
# Multi-stage build untuk Next.js production:
# Stage 1 (deps):    Install dependencies
# Stage 2 (builder): Build Next.js (output: .next/)
# Stage 3 (runner):  Jalankan app dengan minimal image
#
# Keuntungan:
# - Image final ~150MB (vs ~1GB kalau copy semua node_modules)
# - Standalone output = tidak butuh node_modules di production
# - Non-root user = lebih aman
#
# CARA BUILD:
#   docker build -t kelola-client .
#
# CARA RUN:
#   docker run -p 3000:3000 kelola-client
# ============================================================

# ─── Stage 1: Install Dependencies ──────────────────────────
FROM node:20-alpine AS deps
WORKDIR /app

# Copy package files dulu (Docker cache optimization)
# Kalau package.json tidak berubah, skip npm install
COPY package.json package-lock.json* ./
RUN npm ci --only=production=false

# ─── Stage 2: Build Next.js ─────────────────────────────────
FROM node:20-alpine AS builder
WORKDIR /app

# Copy deps dari stage sebelumnya
COPY --from=deps /app/node_modules ./node_modules
COPY . .

# Build arguments untuk environment variables saat build
# (NEXT_PUBLIC_* harus ada saat build karena di-embed ke client bundle)
ARG NEXT_PUBLIC_API_URL
ARG NEXT_PUBLIC_SUPABASE_URL
ARG NEXT_PUBLIC_SUPABASE_ANON_KEY

ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL
ENV NEXT_PUBLIC_SUPABASE_URL=$NEXT_PUBLIC_SUPABASE_URL
ENV NEXT_PUBLIC_SUPABASE_ANON_KEY=$NEXT_PUBLIC_SUPABASE_ANON_KEY

# Enable standalone output mode (smaller production image)
# Next.js standalone = hanya copy file yang dibutuhkan
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm run build

# ─── Stage 3: Production Runner ─────────────────────────────
FROM node:20-alpine AS runner
WORKDIR /app

# Metadata
LABEL maintainer="Kelola.AI Team"
LABEL description="Kelola.AI Frontend (Next.js)"

# Security: non-root user
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

# Copy built assets dari builder
COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

# Switch ke non-root user
USER nextjs

# Environment
ENV NODE_ENV=production
ENV PORT=3000
ENV HOSTNAME="0.0.0.0"
ENV NEXT_TELEMETRY_DISABLED=1

EXPOSE 3000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:3000/ || exit 1

# Start the app
CMD ["node", "server.js"]
