"use client";
// ============================================================
// PENJELASAN: Onboarding Wizard — 3 Langkah Setup Bisnis
//
// Ini adalah halaman PERTAMA yang dilihat user setelah daftar.
// Wizard ini mengumpulkan info bisnis yang diperlukan backend
// untuk membuat record `Business` di database.
//
// STEP 1: Nama & deskripsi bisnis
// STEP 2: Tipe bisnis (F&B, Retail, Jasa, Lainnya)
// STEP 3: Konfirmasi → POST /api/businesses/register
//
// Setelah berhasil → redirect ke /dashboard
// ============================================================

import { useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { supabase } from "@/lib/supabase";
import { BusinessType } from "@/types";
import {
  ChevronRight,
  ChevronLeft,
  Loader2,
  Store,
  UtensilsCrossed,
  ShoppingBag,
  Wrench,
  MoreHorizontal,
  CheckCircle2,
  Sparkles,
} from "lucide-react";

// ── Tipe bisnis yang bisa dipilih ────────────────────────────
const BUSINESS_TYPES: {
  value: BusinessType;
  label: string;
  desc: string;
  icon: React.ReactNode;
}[] = [
  {
    value: "fnb",
    label: "Makanan & Minuman",
    desc: "Restoran, warung, kafe, katering",
    icon: <UtensilsCrossed size={22} />,
  },
  {
    value: "retail",
    label: "Toko / Retail",
    desc: "Toko kelontong, minimarket, fashion",
    icon: <ShoppingBag size={22} />,
  },
  {
    value: "jasa",
    label: "Jasa / Layanan",
    desc: "Salon, bengkel, laundry, les privat",
    icon: <Wrench size={22} />,
  },
  {
    value: "lainnya",
    label: "Lainnya",
    desc: "Bisnis online, distributor, dll",
    icon: <MoreHorizontal size={22} />,
  },
];

// ── STEP INDICATOR ───────────────────────────────────────────
function StepIndicator({ current, total }: { current: number; total: number }) {
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: "8px",
        marginBottom: "32px",
      }}
    >
      {Array.from({ length: total }).map((_, i) => (
        <div
          key={i}
          style={{
            height: "4px",
            flex: 1,
            borderRadius: "999px",
            background: i < current ? "var(--color-primary)" : "var(--color-border)",
            transition: "background 300ms ease",
          }}
        />
      ))}
    </div>
  );
}

export default function OnboardingPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Form state
  const [businessName, setBusinessName] = useState("");
  const [businessDesc, setBusinessDesc] = useState("");
  const [businessType, setBusinessType] = useState<BusinessType | null>(null);

  // ── STEP 1: Nama Bisnis ─────────────────────────────────────
  const Step1 = () => (
    <div>
      <div style={{ marginBottom: "24px" }}>
        <div
          style={{
            width: 48,
            height: 48,
            borderRadius: "12px",
            background: "var(--color-primary-light)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            marginBottom: "16px",
            color: "var(--color-primary)",
          }}
        >
          <Store size={22} />
        </div>
        <h2 style={{ fontSize: "20px", fontWeight: 600, marginBottom: "6px" }}>
          Nama bisnismu apa?
        </h2>
        <p style={{ fontSize: "14px", color: "var(--color-text-muted)" }}>
          Ini yang akan muncul di laporan dan dashboard kamu.
        </p>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
        <div>
          <label className="label" htmlFor="biz-name">Nama bisnis *</label>
          <input
            id="biz-name"
            className="input"
            type="text"
            placeholder="contoh: Warung Makan Bu Sari"
            value={businessName}
            onChange={(e) => setBusinessName(e.target.value)}
            autoFocus
          />
        </div>
        <div>
          <label className="label" htmlFor="biz-desc">
            Deskripsi singkat{" "}
            <span style={{ fontWeight: 400, color: "var(--color-text-muted)" }}>
              (opsional)
            </span>
          </label>
          <textarea
            id="biz-desc"
            className="input"
            placeholder="Ceritakan sedikit tentang bisnismu..."
            value={businessDesc}
            onChange={(e) => setBusinessDesc(e.target.value)}
            rows={3}
            style={{ resize: "none" }}
          />
        </div>
      </div>
    </div>
  );

  // ── STEP 2: Tipe Bisnis ─────────────────────────────────────
  const Step2 = () => (
    <div>
      <div style={{ marginBottom: "24px" }}>
        <h2 style={{ fontSize: "20px", fontWeight: 600, marginBottom: "6px" }}>
          Jenis bisnisnya?
        </h2>
        <p style={{ fontSize: "14px", color: "var(--color-text-muted)" }}>
          AI kami akan menyesuaikan rekomendasi berdasarkan jenis bisnismu.
        </p>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
        {BUSINESS_TYPES.map((type) => {
          const isSelected = businessType === type.value;
          return (
            <button
              key={type.value}
              id={`type-${type.value}`}
              type="button"
              onClick={() => setBusinessType(type.value)}
              style={{
                display: "flex",
                alignItems: "center",
                gap: "14px",
                padding: "14px 16px",
                border: `2px solid ${isSelected ? "var(--color-primary)" : "var(--color-border)"}`,
                borderRadius: "var(--radius-md)",
                background: isSelected ? "var(--color-primary-light)" : "var(--color-surface)",
                cursor: "pointer",
                textAlign: "left",
                transition: "all 150ms ease",
                width: "100%",
              }}
            >
              <div
                style={{
                  color: isSelected ? "var(--color-primary)" : "var(--color-text-muted)",
                  flexShrink: 0,
                }}
              >
                {type.icon}
              </div>
              <div>
                <div
                  style={{
                    fontSize: "14px",
                    fontWeight: 500,
                    color: isSelected
                      ? "var(--color-primary-hover)"
                      : "var(--color-text-primary)",
                  }}
                >
                  {type.label}
                </div>
                <div
                  style={{ fontSize: "12px", color: "var(--color-text-muted)" }}
                >
                  {type.desc}
                </div>
              </div>
              {isSelected && (
                <CheckCircle2
                  size={18}
                  color="var(--color-primary)"
                  style={{ marginLeft: "auto", flexShrink: 0 }}
                />
              )}
            </button>
          );
        })}
      </div>
    </div>
  );

  // ── STEP 3: Konfirmasi ──────────────────────────────────────
  const Step3 = () => (
    <div>
      <div style={{ marginBottom: "24px" }}>
        <div
          style={{
            width: 48,
            height: 48,
            borderRadius: "12px",
            background: "#d1fae5",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            marginBottom: "16px",
            color: "#059669",
          }}
        >
          <Sparkles size={22} />
        </div>
        <h2 style={{ fontSize: "20px", fontWeight: 600, marginBottom: "6px" }}>
          Semua siap!
        </h2>
        <p style={{ fontSize: "14px", color: "var(--color-text-muted)" }}>
          Konfirmasi detail bisnismu sebelum mulai.
        </p>
      </div>

      {/* Summary Card */}
      <div
        style={{
          padding: "20px",
          background: "var(--color-bg)",
          border: "1px solid var(--color-border)",
          borderRadius: "var(--radius-md)",
          display: "flex",
          flexDirection: "column",
          gap: "12px",
          marginBottom: "24px",
        }}
      >
        <SummaryRow label="Nama Bisnis" value={businessName} />
        <SummaryRow
          label="Jenis Bisnis"
          value={
            BUSINESS_TYPES.find((t) => t.value === businessType)?.label ?? "-"
          }
        />
        {businessDesc && (
          <SummaryRow label="Deskripsi" value={businessDesc} />
        )}
      </div>

      {error && (
        <div
          style={{
            padding: "12px 14px",
            background: "#fee2e2",
            border: "1px solid #fecaca",
            borderRadius: "var(--radius-md)",
            color: "#991b1b",
            fontSize: "13px",
            marginBottom: "16px",
          }}
        >
          {error}
        </div>
      )}
    </div>
  );

  const SummaryRow = ({
    label,
    value,
  }: {
    label: string;
    value: string;
  }) => (
    <div style={{ display: "flex", justifyContent: "space-between", gap: "16px" }}>
      <span style={{ fontSize: "13px", color: "var(--color-text-muted)" }}>{label}</span>
      <span style={{ fontSize: "13px", fontWeight: 500, color: "var(--color-text-primary)", textAlign: "right" }}>
        {value}
      </span>
    </div>
  );

  // ── NAVIGASI ─────────────────────────────────────────────────
  const canNext = () => {
    if (step === 1) return businessName.trim().length >= 2;
    if (step === 2) return businessType !== null;
    return true;
  };

  const handleNext = () => {
    if (step < 3) setStep(step + 1);
  };

  const handleBack = () => {
    if (step > 1) setStep(step - 1);
  };

  // ── SUBMIT ───────────────────────────────────────────────────
  const handleSubmit = async () => {
    setError(null);
    setIsLoading(true);

    try {
      const response = await api.post("/businesses/register", {
        name: businessName,
        description: businessDesc || null,
        type: businessType,
      });

      const business = response.data;

      // Simpan business_id ke Supabase user metadata
      await supabase.auth.updateUser({
        data: {
          business_id: business.id,
          business_name: business.name,
          business_type: business.type,
        },
      });

      router.push("/dashboard");
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } } };
      setError(
        axiosErr.response?.data?.detail ??
          "Gagal menyimpan data bisnis. Silakan coba lagi."
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: "var(--color-bg)",
        padding: "24px",
      }}
    >
      <div style={{ width: "100%", maxWidth: "480px" }}>
        {/* Logo */}
        <div style={{ textAlign: "center", marginBottom: "32px" }}>
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "10px",
            }}
          >
            <div
              style={{
                width: 36,
                height: 36,
                borderRadius: "8px",
                background: "var(--color-primary)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: "white",
                fontSize: "16px",
                fontWeight: 700,
              }}
            >
              K
            </div>
            <span
              style={{
                fontSize: "18px",
                fontWeight: 700,
                color: "var(--color-text-primary)",
              }}
            >
              Kelola.AI
            </span>
          </div>
          <p style={{ fontSize: "13px", color: "var(--color-text-muted)", marginTop: "6px" }}>
            Setup bisnis kamu — {step} dari 3 langkah
          </p>
        </div>

        <div className="card" style={{ padding: "32px" }}>
          <StepIndicator current={step} total={3} />

          {/* Render step yang aktif */}
          {step === 1 && <Step1 />}
          {step === 2 && <Step2 />}
          {step === 3 && <Step3 />}

          {/* Navigation Buttons */}
          <div
            style={{
              display: "flex",
              gap: "12px",
              marginTop: "28px",
            }}
          >
            {step > 1 && (
              <button
                id="btn-back"
                type="button"
                className="btn-outline"
                onClick={handleBack}
                style={{ flex: 1 }}
              >
                <ChevronLeft size={16} />
                Kembali
              </button>
            )}

            {step < 3 ? (
              <button
                id="btn-next"
                type="button"
                className="btn-primary"
                onClick={handleNext}
                disabled={!canNext()}
                style={{ flex: 1 }}
              >
                Lanjut
                <ChevronRight size={16} />
              </button>
            ) : (
              <button
                id="btn-submit-onboarding"
                type="button"
                className="btn-primary"
                onClick={handleSubmit}
                disabled={isLoading}
                style={{ flex: 1 }}
              >
                {isLoading ? (
                  <>
                    <Loader2
                      size={16}
                      style={{ animation: "spin 1s linear infinite" }}
                    />
                    Menyimpan...
                  </>
                ) : (
                  <>
                    <Sparkles size={16} />
                    Mulai Kelola Bisnis
                  </>
                )}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
