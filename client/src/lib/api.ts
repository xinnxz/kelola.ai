// ============================================================
// PENJELASAN: Axios instance terpusat untuk semua HTTP request.
//
// Kenapa pakai Axios dan bukan fetch biasa?
// 1. Interceptor: otomatis tambah JWT token di setiap request
// 2. Error handling: satu tempat untuk handle 401/403/500
// 3. Timeout: request otomatis batal jika lebih dari 15 detik
//
// ALUR REQUEST:
// Component → useTransactions hook → api.get('/finance/transactions')
//                          ↓
//             Interceptor: tambahkan Authorization header
//                          ↓
//             FastAPI backend (localhost:8000)
//                          ↓
//             Interceptor response: handle error jika ada
// ============================================================

import axios from "axios";
import { supabase } from "./supabase";

// Instance utama — baseURL ke backend FastAPI
export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api",
  timeout: 15000, // 15 detik maksimal
  headers: {
    "Content-Type": "application/json",
  },
});

// ─── REQUEST INTERCEPTOR ──────────────────────────────────────
// Setiap request keluar, otomatis sertakan JWT token Supabase.
// Token ini yang diverifikasi oleh `require_business` di backend.
api.interceptors.request.use(async (config) => {
  const { data } = await supabase.auth.getSession();
  const token = data.session?.access_token;

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ─── RESPONSE INTERCEPTOR ────────────────────────────────────
// Handle error secara terpusat.
// 401 → user belum login atau token expired → redirect ke login
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      // Token expired → logout paksa
      await supabase.auth.signOut();
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

export default api;
