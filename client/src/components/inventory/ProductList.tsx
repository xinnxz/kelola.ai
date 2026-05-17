"use client";
// ============================================================
// PENJELASAN: ProductList — tabel daftar produk + status stok.
//
// Menampilkan tabel produk dengan kolom:
// Nama | SKU | Harga Jual | Harga Beli | Kategori | Status Stok
//
// Status stok ditampilkan sebagai badge:
// 🟢 Aman — stok cukup
// 🟡 Rendah — mendekati batas
// 🔴 Habis — stok 0
//
// Badge ini ditentukan dari data `InventoryItem` yang di-join
// dengan Product oleh backend.
// ============================================================

import { Product } from "@/types";
import { formatIDR, capitalize } from "@/lib/utils";
import { Package, Inbox } from "lucide-react";

interface ProductListProps {
  products: Product[];
  isLoading: boolean;
}

export function ProductList({ products, isLoading }: ProductListProps) {
  // Loading skeleton
  if (isLoading) {
    return (
      <div className="card" style={{ overflow: "hidden" }}>
        <div style={{ padding: "16px 20px", borderBottom: "1px solid var(--color-border)" }}>
          <div className="skeleton" style={{ height: "14px", width: "100px" }} />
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
            <div className="skeleton" style={{ width: 36, height: 36, borderRadius: "8px", flexShrink: 0 }} />
            <div className="skeleton" style={{ height: "14px", flex: 1 }} />
            <div className="skeleton" style={{ height: "14px", width: "80px" }} />
            <div className="skeleton" style={{ height: "14px", width: "80px" }} />
            <div className="skeleton" style={{ height: "14px", width: "60px" }} />
          </div>
        ))}
      </div>
    );
  }

  // Empty state
  if (products.length === 0) {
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
          Belum ada produk
        </p>
        <p style={{ fontSize: "13px", color: "var(--color-text-muted)" }}>
          Klik tombol &quot;+ Tambah Produk&quot; untuk memulai.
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
              {["Produk", "SKU", "Harga Jual", "Harga Modal", "Kategori", "Status"].map(
                (col) => (
                  <th
                    key={col}
                    style={{
                      padding: "12px 16px",
                      textAlign: col === "Harga Jual" || col === "Harga Modal" ? "right" : "left",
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
            {products.map((product, idx) => (
              <tr
                key={product.id}
                style={{
                  borderBottom:
                    idx < products.length - 1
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
                {/* Nama produk + icon */}
                <td style={{ padding: "12px 16px" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
                    <div
                      style={{
                        width: 34,
                        height: 34,
                        borderRadius: "8px",
                        background: "var(--color-primary-light)",
                        color: "var(--color-primary)",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        flexShrink: 0,
                      }}
                    >
                      <Package size={16} />
                    </div>
                    <div>
                      <div style={{ fontWeight: 500, color: "var(--color-text-primary)" }}>
                        {product.name}
                      </div>
                      {product.description && (
                        <div
                          style={{
                            fontSize: "12px",
                            color: "var(--color-text-muted)",
                            marginTop: "1px",
                            maxWidth: "200px",
                            overflow: "hidden",
                            textOverflow: "ellipsis",
                            whiteSpace: "nowrap",
                          }}
                        >
                          {product.description}
                        </div>
                      )}
                    </div>
                  </div>
                </td>

                {/* SKU */}
                <td style={{ padding: "12px 16px", color: "var(--color-text-muted)", fontFamily: "monospace", fontSize: "12px" }}>
                  {product.sku || "-"}
                </td>

                {/* Harga Jual */}
                <td style={{ padding: "12px 16px", textAlign: "right", fontWeight: 500, color: "var(--color-text-primary)" }}>
                  {formatIDR(product.price)}
                </td>

                {/* Harga Modal */}
                <td style={{ padding: "12px 16px", textAlign: "right", color: "var(--color-text-secondary)" }}>
                  {product.cost_price ? formatIDR(product.cost_price) : "-"}
                </td>

                {/* Kategori */}
                <td style={{ padding: "12px 16px" }}>
                  {product.category ? (
                    <span
                      className="badge badge-blue"
                      style={{ fontSize: "12px" }}
                    >
                      {capitalize(product.category)}
                    </span>
                  ) : (
                    <span style={{ color: "var(--color-text-muted)" }}>-</span>
                  )}
                </td>

                {/* Status */}
                <td style={{ padding: "12px 16px" }}>
                  <span
                    className={`badge ${product.is_active ? "badge-success" : "badge-danger"}`}
                    style={{ fontSize: "12px" }}
                  >
                    {product.is_active ? "Aktif" : "Nonaktif"}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
