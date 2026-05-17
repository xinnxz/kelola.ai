"use client";
// ============================================================
// PENJELASAN: TransactionTable — tabel semua transaksi.
//
// Menampilkan data transaksi dalam format tabel dengan kolom:
// Tanggal | Kategori | Deskripsi | Tipe | Jumlah
//
// Fitur:
// - Row striping untuk readability
// - Badge warna untuk tipe (income hijau, expense merah)
// - Empty state jika belum ada data
// - Loading skeleton saat fetch
// ============================================================

import { Transaction } from "@/types";
import { formatIDR, formatDate, capitalize } from "@/lib/utils";
import { ArrowDownLeft, ArrowUpRight, Inbox } from "lucide-react";

interface TransactionTableProps {
  transactions: Transaction[];
  isLoading: boolean;
}

export function TransactionTable({ transactions, isLoading }: TransactionTableProps) {
  // Loading skeleton
  if (isLoading) {
    return (
      <div className="card" style={{ overflow: "hidden" }}>
        <div style={{ padding: "16px 20px", borderBottom: "1px solid var(--color-border)" }}>
          <div className="skeleton" style={{ height: "14px", width: "120px" }} />
        </div>
        {[1, 2, 3, 4, 5].map((i) => (
          <div
            key={i}
            style={{
              display: "flex",
              gap: "16px",
              padding: "14px 20px",
              borderBottom: "1px solid var(--color-border)",
            }}
          >
            <div className="skeleton" style={{ height: "14px", width: "80px" }} />
            <div className="skeleton" style={{ height: "14px", width: "100px" }} />
            <div className="skeleton" style={{ height: "14px", flex: 1 }} />
            <div className="skeleton" style={{ height: "14px", width: "60px" }} />
            <div className="skeleton" style={{ height: "14px", width: "100px" }} />
          </div>
        ))}
      </div>
    );
  }

  // Empty state
  if (transactions.length === 0) {
    return (
      <div
        className="card"
        style={{
          padding: "48px 20px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: "12px",
        }}
      >
        <div
          style={{
            width: 56,
            height: 56,
            borderRadius: "50%",
            background: "var(--color-bg)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <Inbox size={24} color="var(--color-text-muted)" />
        </div>
        <p style={{ fontSize: "15px", fontWeight: 500, color: "var(--color-text-primary)" }}>
          Belum ada transaksi
        </p>
        <p style={{ fontSize: "13px", color: "var(--color-text-muted)" }}>
          Klik tombol &quot;+ Tambah Transaksi&quot; untuk memulai.
        </p>
      </div>
    );
  }

  return (
    <div className="card" style={{ overflow: "hidden" }}>
      <div style={{ overflowX: "auto" }}>
        <table
          style={{
            width: "100%",
            borderCollapse: "collapse",
            fontSize: "13px",
          }}
        >
          <thead>
            <tr
              style={{
                borderBottom: "1px solid var(--color-border)",
                background: "var(--color-bg)",
              }}
            >
              {["Tanggal", "Kategori", "Deskripsi", "Tipe", "Jumlah"].map(
                (col) => (
                  <th
                    key={col}
                    style={{
                      padding: "12px 16px",
                      textAlign: col === "Jumlah" ? "right" : "left",
                      fontWeight: 500,
                      color: "var(--color-text-muted)",
                      fontSize: "12px",
                      textTransform: "uppercase",
                      letterSpacing: "0.04em",
                      whiteSpace: "nowrap",
                    }}
                  >
                    {col}
                  </th>
                )
              )}
            </tr>
          </thead>
          <tbody>
            {transactions.map((tx, idx) => (
              <tr
                key={tx.id}
                style={{
                  borderBottom:
                    idx < transactions.length - 1
                      ? "1px solid var(--color-border)"
                      : "none",
                  transition: "background var(--transition)",
                  cursor: "default",
                }}
                onMouseEnter={(e) => {
                  (e.currentTarget as HTMLTableRowElement).style.background = "var(--color-bg)";
                }}
                onMouseLeave={(e) => {
                  (e.currentTarget as HTMLTableRowElement).style.background = "transparent";
                }}
              >
                <td style={{ padding: "12px 16px", whiteSpace: "nowrap", color: "var(--color-text-secondary)" }}>
                  {formatDate(tx.date)}
                </td>
                <td style={{ padding: "12px 16px" }}>
                  <span
                    className="badge"
                    style={{
                      background: "var(--color-bg)",
                      color: "var(--color-text-secondary)",
                      fontSize: "12px",
                    }}
                  >
                    {capitalize(tx.category)}
                  </span>
                </td>
                <td
                  style={{
                    padding: "12px 16px",
                    color: "var(--color-text-primary)",
                    fontWeight: 400,
                    maxWidth: "300px",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    whiteSpace: "nowrap",
                  }}
                >
                  {tx.description || "-"}
                </td>
                <td style={{ padding: "12px 16px" }}>
                  <span
                    className={`badge ${tx.type === "income" ? "badge-success" : "badge-danger"}`}
                    style={{
                      display: "inline-flex",
                      alignItems: "center",
                      gap: "4px",
                    }}
                  >
                    {tx.type === "income" ? (
                      <ArrowDownLeft size={12} />
                    ) : (
                      <ArrowUpRight size={12} />
                    )}
                    {tx.type === "income" ? "Masuk" : "Keluar"}
                  </span>
                </td>
                <td
                  style={{
                    padding: "12px 16px",
                    textAlign: "right",
                    fontWeight: 600,
                    color:
                      tx.type === "income"
                        ? "var(--color-success)"
                        : "var(--color-danger)",
                    whiteSpace: "nowrap",
                  }}
                >
                  {tx.type === "income" ? "+" : "-"}
                  {formatIDR(tx.amount)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
