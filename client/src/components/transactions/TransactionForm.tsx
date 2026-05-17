"use client";
// ============================================================
// PENJELASAN: TransactionForm — form modal untuk tambah transaksi.
//
// User mengisi: tipe (income/expense), jumlah, kategori,
// deskripsi, dan tanggal. Setelah submit, form memanggil
// `useCreateTransaction()` mutation hook yang POST ke backend
// dan otomatis refresh tabel transaksi.
//
// KATEGORI PRESET:
// - Income: Penjualan, Layanan, Investasi, Lainnya
// - Expense: Bahan baku, Gaji, Sewa, Operasional, Lainnya
// ============================================================

import { useState } from "react";
import { useCreateTransaction } from "@/hooks/useTransactions";
import { TransactionType } from "@/types";
import {
  X,
  Loader2,
  ArrowDownLeft,
  ArrowUpRight,
  CheckCircle,
} from "lucide-react";

const CATEGORIES: Record<TransactionType, string[]> = {
  income: ["Penjualan", "Layanan", "Investasi", "Lainnya"],
  expense: ["Bahan Baku", "Gaji Karyawan", "Sewa Tempat", "Operasional", "Marketing", "Lainnya"],
};

interface TransactionFormProps {
  isOpen: boolean;
  onClose: () => void;
}

export function TransactionForm({ isOpen, onClose }: TransactionFormProps) {
  const createMutation = useCreateTransaction();

  const [type, setType] = useState<TransactionType>("income");
  const [amount, setAmount] = useState("");
  const [category, setCategory] = useState("");
  const [description, setDescription] = useState("");
  const [date, setDate] = useState(new Date().toISOString().split("T")[0]);
  const [showSuccess, setShowSuccess] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    await createMutation.mutateAsync({
      type,
      amount: Number(amount),
      category: category || CATEGORIES[type][0],
      description: description || undefined,
      date,
    });

    // Tampilkan sukses sebentar lalu tutup
    setShowSuccess(true);
    setTimeout(() => {
      setShowSuccess(false);
      resetForm();
      onClose();
    }, 1200);
  };

  const resetForm = () => {
    setType("income");
    setAmount("");
    setCategory("");
    setDescription("");
    setDate(new Date().toISOString().split("T")[0]);
  };

  if (!isOpen) return null;

  return (
    <>
      {/* Backdrop overlay */}
      <div
        onClick={onClose}
        style={{
          position: "fixed",
          inset: 0,
          background: "rgba(0,0,0,0.3)",
          backdropFilter: "blur(2px)",
          zIndex: 100,
          animation: "fadeIn 150ms ease",
        }}
      />

      {/* Modal */}
      <div
        style={{
          position: "fixed",
          top: "50%",
          left: "50%",
          transform: "translate(-50%, -50%)",
          width: "100%",
          maxWidth: "460px",
          zIndex: 101,
          animation: "slideUp 200ms ease",
        }}
      >
        <div className="card" style={{ padding: "28px", boxShadow: "var(--shadow-lg)" }}>
          {/* Success state */}
          {showSuccess ? (
            <div style={{ textAlign: "center", padding: "20px 0" }}>
              <div
                style={{
                  width: 56,
                  height: 56,
                  borderRadius: "50%",
                  background: "#d1fae5",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  margin: "0 auto 16px",
                }}
              >
                <CheckCircle size={28} color="#059669" />
              </div>
              <p style={{ fontSize: "16px", fontWeight: 600 }}>Transaksi berhasil ditambahkan!</p>
            </div>
          ) : (
            <>
              {/* Header */}
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: "24px",
                }}
              >
                <h2 style={{ fontSize: "17px", fontWeight: 600 }}>Tambah Transaksi</h2>
                <button
                  onClick={onClose}
                  style={{
                    background: "none",
                    border: "none",
                    cursor: "pointer",
                    color: "var(--color-text-muted)",
                    padding: "4px",
                    borderRadius: "var(--radius-sm)",
                  }}
                >
                  <X size={18} />
                </button>
              </div>

              <form
                onSubmit={handleSubmit}
                style={{ display: "flex", flexDirection: "column", gap: "16px" }}
              >
                {/* Tipe toggle */}
                <div>
                  <label className="label">Tipe Transaksi</label>
                  <div style={{ display: "flex", gap: "8px" }}>
                    {(["income", "expense"] as TransactionType[]).map((t) => (
                      <button
                        key={t}
                        type="button"
                        onClick={() => { setType(t); setCategory(""); }}
                        style={{
                          flex: 1,
                          padding: "10px",
                          border: `2px solid ${type === t
                            ? t === "income" ? "#10b981" : "#ef4444"
                            : "var(--color-border)"}`,
                          borderRadius: "var(--radius-md)",
                          background: type === t
                            ? t === "income" ? "#d1fae5" : "#fee2e2"
                            : "var(--color-surface)",
                          cursor: "pointer",
                          display: "flex",
                          alignItems: "center",
                          justifyContent: "center",
                          gap: "6px",
                          fontSize: "14px",
                          fontWeight: 500,
                          fontFamily: "inherit",
                          color: type === t
                            ? t === "income" ? "#065f46" : "#991b1b"
                            : "var(--color-text-secondary)",
                          transition: "all var(--transition)",
                        }}
                      >
                        {t === "income" ? <ArrowDownLeft size={15} /> : <ArrowUpRight size={15} />}
                        {t === "income" ? "Pemasukan" : "Pengeluaran"}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Jumlah */}
                <div>
                  <label className="label" htmlFor="tx-amount">Jumlah (Rp) *</label>
                  <input
                    id="tx-amount"
                    className="input"
                    type="number"
                    placeholder="0"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    required
                    min="1"
                    style={{ fontSize: "18px", fontWeight: 600 }}
                  />
                </div>

                {/* Kategori */}
                <div>
                  <label className="label" htmlFor="tx-category">Kategori</label>
                  <select
                    id="tx-category"
                    className="input"
                    value={category}
                    onChange={(e) => setCategory(e.target.value)}
                    style={{ cursor: "pointer" }}
                  >
                    <option value="">Pilih kategori...</option>
                    {CATEGORIES[type].map((cat) => (
                      <option key={cat} value={cat}>{cat}</option>
                    ))}
                  </select>
                </div>

                {/* Deskripsi */}
                <div>
                  <label className="label" htmlFor="tx-desc">
                    Deskripsi{" "}
                    <span style={{ fontWeight: 400, color: "var(--color-text-muted)" }}>
                      (opsional)
                    </span>
                  </label>
                  <input
                    id="tx-desc"
                    className="input"
                    type="text"
                    placeholder="contoh: Penjualan 50 porsi nasi goreng"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                  />
                </div>

                {/* Tanggal */}
                <div>
                  <label className="label" htmlFor="tx-date">Tanggal</label>
                  <input
                    id="tx-date"
                    className="input"
                    type="date"
                    value={date}
                    onChange={(e) => setDate(e.target.value)}
                  />
                </div>

                {/* Submit */}
                <button
                  id="btn-submit-transaction"
                  type="submit"
                  className="btn-primary"
                  disabled={createMutation.isPending || !amount}
                  style={{ width: "100%", marginTop: "4px" }}
                >
                  {createMutation.isPending ? (
                    <><Loader2 size={16} style={{ animation: "spin 1s linear infinite" }} /> Menyimpan...</>
                  ) : (
                    "Simpan Transaksi"
                  )}
                </button>

                {createMutation.isError && (
                  <p className="error-text" style={{ textAlign: "center" }}>
                    Gagal menyimpan. Silakan coba lagi.
                  </p>
                )}
              </form>
            </>
          )}
        </div>
      </div>

      <style>{`
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        @keyframes slideUp { from { opacity: 0; transform: translate(-50%, -46%); } to { opacity: 1; transform: translate(-50%, -50%); } }
      `}</style>
    </>
  );
}
