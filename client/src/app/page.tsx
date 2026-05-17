// ============================================================
// PENJELASAN: Root Page — redirect otomatis.
//
// Halaman ini tidak menampilkan konten apapun.
// Ia hanya redirect user berdasarkan status login:
// - Sudah login → /dashboard
// - Belum login → /login
//
// Ini adalah "entry point" saat user buka http://localhost:3000
// ============================================================

import { redirect } from "next/navigation";

export default function HomePage() {
  // Redirect ke login secara default — auth guard di dashboard
  // layout akan redirect ke onboarding jika belum setup bisnis
  redirect("/login");
}
