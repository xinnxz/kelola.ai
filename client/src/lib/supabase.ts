// ============================================================
// PENJELASAN: Supabase browser client.
// File ini membuat satu instance Supabase yang dipakai di 
// seluruh aplikasi. Karena `createBrowserClient` otomatis
// mengelola session dari cookies, kita tidak perlu refresh
// token secara manual.
// ============================================================

import { createBrowserClient } from "@supabase/ssr";

// Singleton pattern — satu instance untuk seluruh app
export const supabase = createBrowserClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
);
