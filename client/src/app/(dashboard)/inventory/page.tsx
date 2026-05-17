"use client";
// ============================================================
// PENJELASAN: Halaman Inventori — daftar produk + manajemen stok.
//
// Fitur:
// 1. Tabel semua produk (paginated)
// 2. Pencarian produk by nama
// 3. Tombol "+ Tambah Produk" (placeholder — akan dikembangkan)
// 4. Ringkasan stok di bagian atas
//
// Data diambil dari `useProducts()` dan `useInventorySummary()`.
// ============================================================

import { useState } from "react";
import { ProductList } from "@/components/inventory/ProductList";
import { useProducts, useInventorySummary, useCreateProduct } from "@/hooks/useInventory";
import { KpiCard } from "@/components/dashboard/KpiCard";
import { formatIDR } from "@/lib/utils";
import {
  Plus,
  Search,
  Package,
  AlertTriangle,
  PackageX,
  DollarSign,
  X,
  Loader2,
  CheckCircle,
} from "lucide-react";

export default function InventoryPage() {
  const [page] = useState(1);
  const [search, setSearch] = useState("");
  const [isFormOpen, setIsFormOpen] = useState(false);

  const { data: products, isLoading } = useProducts(page, 20, search || undefined);
  const { data: summary, isLoading: summaryLoading } = useInventorySummary();

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
      {/* ── KPI Stok Cards ───────────────────────────────────── */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
          gap: "14px",
        }}
      >
        <KpiCard
          title="Total Produk"
          value={summary ? String(summary.total_products) : "0"}
          subtitle="Produk terdaftar"
          icon={<Package size={18} />}
          color="primary"
          isLoading={summaryLoading}
        />
        <KpiCard
          title="Nilai Stok"
          value={summary ? formatIDR(summary.total_stock_value) : "Rp 0"}
          subtitle="Total nilai inventori"
          icon={<DollarSign size={18} />}
          color="success"
          isLoading={summaryLoading}
        />
        <KpiCard
          title="Stok Rendah"
          value={summary ? String(summary.low_stock_count) : "0"}
          subtitle="Perlu restock segera"
          icon={<AlertTriangle size={18} />}
          color={summary && summary.low_stock_count > 0 ? "warning" : "primary"}
          isLoading={summaryLoading}
        />
        <KpiCard
          title="Stok Habis"
          value={summary ? String(summary.out_of_stock_count) : "0"}
          subtitle="Tidak tersedia"
          icon={<PackageX size={18} />}
          color={summary && summary.out_of_stock_count > 0 ? "danger" : "primary"}
          isLoading={summaryLoading}
        />
      </div>

      {/* ── Header: Search + Add button ─────────────────────── */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "12px",
        }}
      >
        {/* Search bar */}
        <div style={{ position: "relative", width: "100%", maxWidth: "320px" }}>
          <Search
            size={16}
            style={{
              position: "absolute",
              left: "12px",
              top: "50%",
              transform: "translateY(-50%)",
              color: "var(--color-text-muted)",
            }}
          />
          <input
            id="search-products"
            className="input"
            type="text"
            placeholder="Cari produk..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            style={{ paddingLeft: "36px" }}
          />
        </div>

        <button
          id="btn-add-product"
          className="btn-primary"
          onClick={() => setIsFormOpen(true)}
        >
          <Plus size={16} />
          Tambah Produk
        </button>
      </div>

      {/* ── Tabel Produk ─────────────────────────────────────── */}
      <ProductList
        products={products?.items ?? []}
        isLoading={isLoading}
      />

      {/* ── Add Product Modal ────────────────────────────────── */}
      <AddProductModal
        isOpen={isFormOpen}
        onClose={() => setIsFormOpen(false)}
      />
    </div>
  );
}

// ═══ Add Product Modal ═══════════════════════════════════════

function AddProductModal({
  isOpen,
  onClose,
}: {
  isOpen: boolean;
  onClose: () => void;
}) {
  const createMutation = useCreateProduct();

  const [name, setName] = useState("");
  const [sku, setSku] = useState("");
  const [price, setPrice] = useState("");
  const [costPrice, setCostPrice] = useState("");
  const [category, setCategory] = useState("");
  const [description, setDescription] = useState("");
  const [showSuccess, setShowSuccess] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    await createMutation.mutateAsync({
      name,
      sku: sku || undefined,
      price: Number(price),
      cost_price: costPrice ? Number(costPrice) : undefined,
      category: category || undefined,
      description: description || undefined,
    });

    setShowSuccess(true);
    setTimeout(() => {
      setShowSuccess(false);
      resetForm();
      onClose();
    }, 1200);
  };

  const resetForm = () => {
    setName("");
    setSku("");
    setPrice("");
    setCostPrice("");
    setCategory("");
    setDescription("");
  };

  if (!isOpen) return null;

  return (
    <>
      {/* Backdrop */}
      <div
        onClick={onClose}
        style={{
          position: "fixed",
          inset: 0,
          background: "rgba(0,0,0,0.3)",
          backdropFilter: "blur(2px)",
          zIndex: 100,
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
        }}
      >
        <div className="card" style={{ padding: "28px", boxShadow: "var(--shadow-lg)" }}>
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
              <p style={{ fontSize: "16px", fontWeight: 600 }}>Produk berhasil ditambahkan!</p>
            </div>
          ) : (
            <>
              {/* Header */}
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "24px" }}>
                <h2 style={{ fontSize: "17px", fontWeight: 600 }}>Tambah Produk Baru</h2>
                <button
                  onClick={onClose}
                  style={{ background: "none", border: "none", cursor: "pointer", color: "var(--color-text-muted)", padding: "4px", borderRadius: "var(--radius-sm)" }}
                >
                  <X size={18} />
                </button>
              </div>

              <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: "14px" }}>
                <div>
                  <label className="label" htmlFor="prod-name">Nama Produk *</label>
                  <input id="prod-name" className="input" type="text" placeholder="contoh: Nasi Goreng Spesial" value={name} onChange={(e) => setName(e.target.value)} required />
                </div>

                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
                  <div>
                    <label className="label" htmlFor="prod-price">Harga Jual (Rp) *</label>
                    <input id="prod-price" className="input" type="number" placeholder="25000" value={price} onChange={(e) => setPrice(e.target.value)} required min="0" />
                  </div>
                  <div>
                    <label className="label" htmlFor="prod-cost">Harga Modal (Rp)</label>
                    <input id="prod-cost" className="input" type="number" placeholder="15000" value={costPrice} onChange={(e) => setCostPrice(e.target.value)} min="0" />
                  </div>
                </div>

                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
                  <div>
                    <label className="label" htmlFor="prod-sku">SKU</label>
                    <input id="prod-sku" className="input" type="text" placeholder="NGS-001" value={sku} onChange={(e) => setSku(e.target.value)} />
                  </div>
                  <div>
                    <label className="label" htmlFor="prod-category">Kategori</label>
                    <input id="prod-category" className="input" type="text" placeholder="Makanan" value={category} onChange={(e) => setCategory(e.target.value)} />
                  </div>
                </div>

                <div>
                  <label className="label" htmlFor="prod-desc">Deskripsi <span style={{ fontWeight: 400, color: "var(--color-text-muted)" }}>(opsional)</span></label>
                  <input id="prod-desc" className="input" type="text" placeholder="Deskripsi singkat produk" value={description} onChange={(e) => setDescription(e.target.value)} />
                </div>

                <button id="btn-submit-product" type="submit" className="btn-primary" disabled={createMutation.isPending || !name || !price} style={{ width: "100%", marginTop: "4px" }}>
                  {createMutation.isPending ? (
                    <><Loader2 size={16} style={{ animation: "spin 1s linear infinite" }} /> Menyimpan...</>
                  ) : (
                    "Simpan Produk"
                  )}
                </button>

                {createMutation.isError && (
                  <p className="error-text" style={{ textAlign: "center" }}>Gagal menyimpan. Silakan coba lagi.</p>
                )}
              </form>
            </>
          )}
        </div>
      </div>
    </>
  );
}
