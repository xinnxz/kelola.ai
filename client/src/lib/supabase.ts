// ============================================================
// PENJELASAN: Supabase browser client (lazy initialization).
//
// KENAPA LAZY? 
// Saat Vercel build (static pre-rendering / SSG), env vars
// seperti NEXT_PUBLIC_SUPABASE_URL belum tersedia. Kalau kita 
// langsung panggil `createBrowserClient()` di level module,
// build akan CRASH karena URL & key undefined.
//
// SOLUSI: Pakai fungsi `getSupabase()` yang hanya membuat 
// client saat benar-benar dipanggil (runtime), bukan saat 
// module di-evaluate (build time). Singleton pattern tetap
// dipertahankan via variabel `instance`.
// ============================================================

import { createBrowserClient } from "@supabase/ssr";

// Simpan instance agar tidak membuat client baru setiap panggilan
let instance: ReturnType<typeof createBrowserClient> | null = null;

/**
 * Mengembalikan Supabase browser client (singleton).
 * Aman dipanggil di komponen "use client" — hanya jalan di browser.
 */
export function getSupabase() {
  if (!instance) {
    const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
    const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

    if (!url || !key) {
      throw new Error(
        "Missing NEXT_PUBLIC_SUPABASE_URL or NEXT_PUBLIC_SUPABASE_ANON_KEY. " +
        "Set these in your Vercel project environment variables."
      );
    }

    instance = createBrowserClient(url, key);
  }
  return instance;
}

// Backward-compatible: tetap export `supabase` sebagai getter
// agar file lain yang sudah import { supabase } tidak perlu diubah semua.
// CATATAN: Ini hanya akan crash jika diakses saat build (SSG).
// Di "use client" components, ini aman karena hanya jalan di browser.
export const supabase = typeof window !== "undefined" 
  ? getSupabase() 
  : (null as unknown as ReturnType<typeof createBrowserClient>);
