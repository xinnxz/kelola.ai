import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // ─── Production Optimization ────────────────────────────
  // standalone: Bundle server.js + minimal node_modules ke .next/standalone
  // Ini dibutuhkan oleh Dockerfile untuk membuat image yang ringan (~150MB)
  output: "standalone",

  // ─── Image Optimization ─────────────────────────────────
  // Matikan bawaan Next.js image optimization (bisa pakai CDN nanti)
  images: {
    unoptimized: true,
  },
};

export default nextConfig;
