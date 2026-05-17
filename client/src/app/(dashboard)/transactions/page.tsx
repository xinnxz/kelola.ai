"use client";
// ============================================================
// PENJELASAN: Halaman Transaksi — daftar lengkap transaksi.
//
// Fitur:
// 1. Tabel semua transaksi (paginated)
// 2. Filter by tipe (Semua / Pemasukan / Pengeluaran)
// 3. Tombol "+ Tambah Transaksi" → buka modal form
// 4. Pagination (Previous / Next)
//
// Data diambil dari `useTransactions()` hook (TanStack Query).
// Saat user tambah transaksi via form, cache di-invalidasi
// dan tabel otomatis refresh tanpa reload halaman.
// ============================================================

import { useState } from "react";
import { TransactionTable } from "@/components/transactions/TransactionTable";
import { TransactionForm } from "@/components/transactions/TransactionForm";
import { useTransactions } from "@/hooks/useTransactions";
import { Plus, ChevronLeft, ChevronRight } from "lucide-react";

export default function TransactionsPage() {
  const [page, setPage] = useState(1);
  const [typeFilter, setTypeFilter] = useState<string>("");
  const [isFormOpen, setIsFormOpen] = useState(false);

  const { data, isLoading } = useTransactions(page, 20, typeFilter || undefined);

  const FILTERS = [
    { value: "", label: "Semua" },
    { value: "income", label: "Pemasukan" },
    { value: "expense", label: "Pengeluaran" },
  ];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
      {/* ── Header: Judul + Actions ──────────────────────────── */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "12px",
        }}
      >
        <div>
          <h2
            style={{
              fontSize: "18px",
              fontWeight: 600,
              color: "var(--color-text-primary)",
              marginBottom: "4px",
            }}
          >
            Semua Transaksi
          </h2>
          <p style={{ fontSize: "13px", color: "var(--color-text-muted)" }}>
            {data ? `${data.total} transaksi tercatat` : "Memuat..."}
          </p>
        </div>

        <button
          id="btn-add-transaction"
          className="btn-primary"
          onClick={() => setIsFormOpen(true)}
        >
          <Plus size={16} />
          Tambah Transaksi
        </button>
      </div>

      {/* ── Filter Tabs ──────────────────────────────────────── */}
      <div style={{ display: "flex", gap: "6px" }}>
        {FILTERS.map((f) => {
          const isActive = typeFilter === f.value;
          return (
            <button
              key={f.value}
              onClick={() => {
                setTypeFilter(f.value);
                setPage(1); // Reset ke halaman 1 saat filter berubah
              }}
              style={{
                padding: "7px 16px",
                border: "1px solid",
                borderColor: isActive ? "var(--color-primary)" : "var(--color-border)",
                borderRadius: "999px",
                background: isActive ? "var(--color-primary-light)" : "transparent",
                color: isActive ? "var(--color-primary-hover)" : "var(--color-text-secondary)",
                fontSize: "13px",
                fontWeight: 500,
                cursor: "pointer",
                fontFamily: "inherit",
                transition: "all var(--transition)",
              }}
            >
              {f.label}
            </button>
          );
        })}
      </div>

      {/* ── Tabel Transaksi ──────────────────────────────────── */}
      <TransactionTable
        transactions={data?.items ?? []}
        isLoading={isLoading}
      />

      {/* ── Pagination ───────────────────────────────────────── */}
      {data && data.total > 20 && (
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <p style={{ fontSize: "13px", color: "var(--color-text-muted)" }}>
            Halaman {data.page} dari {Math.ceil(data.total / 20)}
          </p>
          <div style={{ display: "flex", gap: "8px" }}>
            <button
              className="btn-outline"
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page <= 1}
              style={{ padding: "8px 14px", fontSize: "13px" }}
            >
              <ChevronLeft size={14} />
              Sebelumnya
            </button>
            <button
              className="btn-outline"
              onClick={() => setPage((p) => p + 1)}
              disabled={!data.has_next}
              style={{ padding: "8px 14px", fontSize: "13px" }}
            >
              Selanjutnya
              <ChevronRight size={14} />
            </button>
          </div>
        </div>
      )}

      {/* ── Modal Form ───────────────────────────────────────── */}
      <TransactionForm
        isOpen={isFormOpen}
        onClose={() => setIsFormOpen(false)}
      />
    </div>
  );
}
