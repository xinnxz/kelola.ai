"use client";
// ============================================================
// PENJELASAN: Halaman Register (Daftar Akun Baru)
//
// ALUR:
// 1. User isi nama, email, password → klik "Daftar"
// 2. `supabase.auth.signUp()` dipanggil
// 3. Supabase kirim email konfirmasi ke user
// 4. Tampilkan pesan sukses: "Cek email kamu"
// 5. Setelah konfirmasi email → redirect otomatis ke /onboarding
// ============================================================

import { useState } from "react";
import Link from "next/link";
import { supabase } from "@/lib/supabase";
import { Eye, EyeOff, Loader2, UserPlus, CheckCircle } from "lucide-react";

export default function RegisterPage() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isSuccess, setIsSuccess] = useState(false);

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    // Validasi password minimal 8 karakter
    if (password.length < 8) {
      setError("Password minimal 8 karakter.");
      return;
    }

    setIsLoading(true);

    try {
      const { error: authError } = await supabase.auth.signUp({
        email,
        password,
        options: {
          data: { full_name: name },
          emailRedirectTo: `${window.location.origin}/onboarding`,
        },
      });

      if (authError) {
        if (authError.message.includes("already registered")) {
          setError("Email ini sudah terdaftar. Silakan login.");
        } else {
          setError(authError.message);
        }
        return;
      }

      setIsSuccess(true);
    } catch {
      setError("Terjadi kesalahan. Silakan coba lagi.");
    } finally {
      setIsLoading(false);
    }
  };

  // State sukses — tampilkan instruksi cek email
  if (isSuccess) {
    return (
      <div className="card" style={{ padding: "32px", textAlign: "center" }}>
        <div
          style={{
            width: 56,
            height: 56,
            borderRadius: "50%",
            background: "#d1fae5",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            margin: "0 auto 20px",
          }}
        >
          <CheckCircle size={28} color="#059669" />
        </div>
        <h2 style={{ fontSize: "18px", fontWeight: 600, marginBottom: "8px" }}>
          Cek email kamu!
        </h2>
        <p style={{ fontSize: "14px", color: "var(--color-text-muted)", lineHeight: 1.7 }}>
          Kami sudah kirim link konfirmasi ke{" "}
          <strong style={{ color: "var(--color-text-primary)" }}>{email}</strong>.
          <br />
          Klik link tersebut untuk mengaktifkan akun kamu.
        </p>
        <p style={{ fontSize: "13px", color: "var(--color-text-muted)", marginTop: "16px" }}>
          Sudah konfirmasi?{" "}
          <Link href="/login" style={{ color: "var(--color-primary)", textDecoration: "none" }}>
            Masuk sekarang
          </Link>
        </p>
      </div>
    );
  }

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
        Buat akun baru
      </h1>
      <p
        style={{
          fontSize: "14px",
          color: "var(--color-text-muted)",
          marginBottom: "28px",
        }}
      >
        Gratis selamanya untuk UMKM skala kecil
      </p>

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

      <form onSubmit={handleRegister} style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
        {/* Nama */}
        <div>
          <label className="label" htmlFor="reg-name">Nama lengkap</label>
          <input
            id="reg-name"
            className="input"
            type="text"
            placeholder="Ahmad Supriadi"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />
        </div>

        {/* Email */}
        <div>
          <label className="label" htmlFor="reg-email">Email</label>
          <input
            id="reg-email"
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
          <label className="label" htmlFor="reg-password">Password</label>
          <div style={{ position: "relative" }}>
            <input
              id="reg-password"
              className="input"
              type={showPassword ? "text" : "password"}
              placeholder="Minimal 8 karakter"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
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
          {/* Password strength hint */}
          {password.length > 0 && password.length < 8 && (
            <p className="error-text">Password minimal 8 karakter</p>
          )}
        </div>

        <button
          id="btn-register"
          type="submit"
          className="btn-primary"
          disabled={isLoading}
          style={{ width: "100%", marginTop: "8px" }}
        >
          {isLoading ? (
            <><Loader2 size={16} style={{ animation: "spin 1s linear infinite" }} /> Memproses...</>
          ) : (
            <><UserPlus size={16} /> Daftar Sekarang</>
          )}
        </button>
      </form>

      {/* Syarat */}
      <p
        style={{
          fontSize: "12px",
          color: "var(--color-text-muted)",
          textAlign: "center",
          marginTop: "16px",
          lineHeight: 1.6,
        }}
      >
        Dengan mendaftar, kamu menyetujui{" "}
        <a href="#" style={{ color: "var(--color-primary)", textDecoration: "none" }}>
          Syarat & Ketentuan
        </a>{" "}
        dan{" "}
        <a href="#" style={{ color: "var(--color-primary)", textDecoration: "none" }}>
          Kebijakan Privasi
        </a>{" "}
        Kelola.AI.
      </p>

      <p
        style={{
          textAlign: "center",
          fontSize: "14px",
          color: "var(--color-text-muted)",
          marginTop: "20px",
        }}
      >
        Sudah punya akun?{" "}
        <Link
          href="/login"
          style={{ color: "var(--color-primary)", textDecoration: "none", fontWeight: 500 }}
        >
          Masuk
        </Link>
      </p>
    </div>
  );
}
