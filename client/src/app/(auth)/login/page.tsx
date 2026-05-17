"use client";
// ============================================================
// PENJELASAN: Halaman Login
//
// ALUR:
// 1. User isi email + password → klik "Masuk"
// 2. `supabase.auth.signInWithPassword()` dipanggil
// 3. Jika berhasil → cek apakah sudah punya bisnis
//    - Ada bisnis → redirect ke /dashboard
//    - Belum ada  → redirect ke /onboarding
// 4. Jika gagal → tampilkan pesan error
//
// Opsi alternatif: "Masuk dengan Google" (OAuth)
// ============================================================

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { supabase } from "@/lib/supabase";
import { Eye, EyeOff, Loader2, LogIn } from "lucide-react";

export default function LoginPage() {
  const router = useRouter();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      const { data, error: authError } =
        await supabase.auth.signInWithPassword({ email, password });

      if (authError) {
        // Terjemahkan error Supabase ke bahasa Indonesia
        if (authError.message.includes("Invalid login credentials")) {
          setError("Email atau password salah. Silakan coba lagi.");
        } else if (authError.message.includes("Email not confirmed")) {
          setError("Email belum dikonfirmasi. Cek inbox email kamu.");
        } else {
          setError(authError.message);
        }
        return;
      }

      // Cek apakah user sudah setup bisnis
      const businessId = data.user?.user_metadata?.business_id;
      if (businessId) {
        router.push("/dashboard");
      } else {
        router.push("/onboarding");
      }
    } catch {
      setError("Terjadi kesalahan. Silakan coba lagi.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleGoogleLogin = async () => {
    await supabase.auth.signInWithOAuth({
      provider: "google",
      options: {
        redirectTo: `${window.location.origin}/auth/callback`,
      },
    });
  };

  return (
    <div className="card" style={{ padding: "32px" }}>
      <h1
        style={{
          fontSize: "20px",
          fontWeight: 600,
          color: "var(--color-text-primary)",
          marginBottom: "4px",
        }}
      >
        Selamat datang kembali
      </h1>
      <p
        style={{
          fontSize: "14px",
          color: "var(--color-text-muted)",
          marginBottom: "28px",
        }}
      >
        Masuk ke akun Kelola.AI kamu
      </p>

      {/* Error Banner */}
      {error && (
        <div
          style={{
            padding: "12px 14px",
            background: "#fee2e2",
            border: "1px solid #fecaca",
            borderRadius: "var(--radius-md)",
            color: "#991b1b",
            fontSize: "13px",
            marginBottom: "20px",
          }}
        >
          {error}
        </div>
      )}

      <form onSubmit={handleLogin} style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
        {/* Email */}
        <div>
          <label className="label" htmlFor="login-email">Email</label>
          <input
            id="login-email"
            className="input"
            type="email"
            placeholder="nama@bisnis.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            autoComplete="email"
          />
        </div>

        {/* Password */}
        <div>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              marginBottom: "6px",
            }}
          >
            <label className="label" htmlFor="login-password" style={{ marginBottom: 0 }}>
              Password
            </label>
            <a
              href="#"
              style={{
                fontSize: "13px",
                color: "var(--color-primary)",
                textDecoration: "none",
              }}
            >
              Lupa password?
            </a>
          </div>
          <div style={{ position: "relative" }}>
            <input
              id="login-password"
              className="input"
              type={showPassword ? "text" : "password"}
              placeholder="Masukkan password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              autoComplete="current-password"
              style={{ paddingRight: "44px" }}
            />
            <button
              type="button"
              onClick={() => setShowPassword(!showPassword)}
              style={{
                position: "absolute",
                right: "12px",
                top: "50%",
                transform: "translateY(-50%)",
                background: "none",
                border: "none",
                cursor: "pointer",
                color: "var(--color-text-muted)",
                display: "flex",
                alignItems: "center",
              }}
            >
              {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
            </button>
          </div>
        </div>

        {/* Submit */}
        <button
          id="btn-login"
          type="submit"
          className="btn-primary"
          disabled={isLoading}
          style={{ width: "100%", marginTop: "8px" }}
        >
          {isLoading ? (
            <><Loader2 size={16} style={{ animation: "spin 1s linear infinite" }} /> Memproses...</>
          ) : (
            <><LogIn size={16} /> Masuk</>
          )}
        </button>
      </form>

      {/* Divider */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: "12px",
          margin: "24px 0",
        }}
      >
        <div style={{ flex: 1, height: "1px", background: "var(--color-border)" }} />
        <span style={{ fontSize: "12px", color: "var(--color-text-muted)" }}>atau</span>
        <div style={{ flex: 1, height: "1px", background: "var(--color-border)" }} />
      </div>

      {/* Google Login */}
      <button
        id="btn-google-login"
        onClick={handleGoogleLogin}
        className="btn-outline"
        style={{ width: "100%" }}
      >
        {/* Google Icon SVG */}
        <svg width="16" height="16" viewBox="0 0 24 24">
          <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
          <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
          <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
          <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
        </svg>
        Masuk dengan Google
      </button>

      {/* Link ke Register */}
      <p
        style={{
          textAlign: "center",
          fontSize: "14px",
          color: "var(--color-text-muted)",
          marginTop: "24px",
        }}
      >
        Belum punya akun?{" "}
        <Link
          href="/register"
          style={{ color: "var(--color-primary)", textDecoration: "none", fontWeight: 500 }}
        >
          Daftar gratis
        </Link>
      </p>
    </div>
  );
}
