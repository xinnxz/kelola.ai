// ============================================================
// PENJELASAN: RecentTransactions — tabel 5 transaksi terbaru
// di halaman dashboard overview.
//
// Data diambil dari TanStack Query hook `useRecentTransactions`.
// Menampilkan: tanggal, kategori, deskripsi, jumlah, tipe.
//
// Warna hijau = pemasukan (income)
// Warna merah = pengeluaran (expense)
// ============================================================

import { Transaction } from "@/types";
import { formatIDR, formatDate } from "@/lib/utils";
import { ArrowDownLeft, ArrowUpRight, ArrowRight } from "lucide-react";
import Link from "next/link";

interface RecentTransactionsProps {
  transactions: Transaction[];
  isLoading: boolean;
}

export function RecentTransactions({
  transactions,
  isLoading,
}: RecentTransactionsProps) {
  return (
    <div
      className="card"
      style={{ padding: "20px", height: "100%" }}
    >
      {/* Header */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: "16px",
        }}
      >
        <h2
          style={{
            fontSize: "15px",
            fontWeight: 600,
            color: "var(--color-text-primary)",
          }}
        >
          Transaksi Terbaru
        </h2>
        <Link
          href="/transactions"
          id="link-see-all-transactions"
          style={{
            fontSize: "13px",
            color: "var(--color-primary)",
            textDecoration: "none",
            display: "flex",
            alignItems: "center",
            gap: "4px",
            fontWeight: 500,
          }}
        >
          Lihat semua
          <ArrowRight size={13} />
        </Link>
      </div>

      {/* Loading skeleton */}
      {isLoading && (
        <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
          {[1, 2, 3, 4, 5].map((i) => (
            <div
              key={i}
              style={{ display: "flex", gap: "12px", alignItems: "center" }}
            >
              <div className="skeleton" style={{ width: 36, height: 36, borderRadius: "50%", flexShrink: 0 }} />
              <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: "6px" }}>
                <div className="skeleton" style={{ height: "13px", width: "60%" }} />
                <div className="skeleton" style={{ height: "11px", width: "40%" }} />
              </div>
              <div className="skeleton" style={{ height: "16px", width: "80px" }} />
            </div>
          ))}
        </div>
      )}

      {/* Empty state */}
      {!isLoading && transactions.length === 0 && (
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            padding: "40px 0",
            gap: "8px",
          }}
        >
          <div
            style={{
              width: 48,
              height: 48,
              borderRadius: "50%",
              background: "var(--color-bg)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <ArrowDownLeft size={22} color="var(--color-text-muted)" />
          </div>
          <p style={{ fontSize: "14px", color: "var(--color-text-muted)" }}>
            Belum ada transaksi
          </p>
          <Link
            href="/transactions"
            style={{
              fontSize: "13px",
              color: "var(--color-primary)",
              textDecoration: "none",
              fontWeight: 500,
            }}
          >
            + Tambah transaksi pertama
          </Link>
        </div>
      )}

      {/* Transaction list */}
      {!isLoading && transactions.length > 0 && (
        <div style={{ display: "flex", flexDirection: "column" }}>
          {transactions.map((tx, idx) => (
            <div
              key={tx.id}
              style={{
                display: "flex",
                alignItems: "center",
                gap: "12px",
                padding: "10px 0",
                borderBottom:
                  idx < transactions.length - 1
                    ? "1px solid var(--color-border)"
                    : "none",
              }}
            >
              {/* Icon */}
              <div
                style={{
                  width: 36,
                  height: 36,
                  borderRadius: "50%",
                  background:
                    tx.type === "income" ? "#d1fae5" : "#fee2e2",
                  color:
                    tx.type === "income" ? "#059669" : "#dc2626",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  flexShrink: 0,
                }}
              >
                {tx.type === "income" ? (
                  <ArrowDownLeft size={16} />
                ) : (
                  <ArrowUpRight size={16} />
                )}
              </div>

              {/* Info */}
              <div style={{ flex: 1, minWidth: 0 }}>
                <div
                  style={{
                    fontSize: "13px",
                    fontWeight: 500,
                    color: "var(--color-text-primary)",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    whiteSpace: "nowrap",
                  }}
                >
                  {tx.description ?? tx.category}
                </div>
                <div
                  style={{
                    fontSize: "12px",
                    color: "var(--color-text-muted)",
                    display: "flex",
                    gap: "6px",
                    alignItems: "center",
                    marginTop: "2px",
                  }}
                >
                  <span>{formatDate(tx.date)}</span>
                  <span>·</span>
                  <span
                    className="badge"
                    style={{
                      fontSize: "11px",
                      padding: "1px 7px",
                      background: "var(--color-bg)",
                      color: "var(--color-text-muted)",
                      borderRadius: "999px",
                    }}
                  >
                    {tx.category}
                  </span>
                </div>
              </div>

              {/* Jumlah */}
              <div
                style={{
                  fontSize: "14px",
                  fontWeight: 600,
                  color:
                    tx.type === "income"
                      ? "var(--color-success)"
                      : "var(--color-danger)",
                  flexShrink: 0,
                }}
              >
                {tx.type === "income" ? "+" : "-"}
                {formatIDR(tx.amount)}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
