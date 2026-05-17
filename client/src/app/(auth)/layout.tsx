// Auth layout — halaman login/register tampil di tengah layar
// Tidak ada sidebar/topbar karena user belum masuk

export default function AuthLayout({
  children,
}: {
  children: React.ReactNode;
}) {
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
      {/* Logo di atas form */}
      <div style={{ width: "100%", maxWidth: "420px" }}>
        <div
          style={{
            textAlign: "center",
            marginBottom: "32px",
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "10px",
            }}
          >
            {/* Logo icon */}
            <div
              style={{
                width: 40,
                height: 40,
                borderRadius: "10px",
                background: "var(--color-primary)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: "white",
                fontSize: "18px",
                fontWeight: 700,
              }}
            >
              K
            </div>
            <span
              style={{
                fontSize: "22px",
                fontWeight: 700,
                color: "var(--color-text-primary)",
                letterSpacing: "-0.3px",
              }}
            >
              Kelola<span style={{ color: "var(--color-primary)" }}>.AI</span>
            </span>
          </div>
          <p
            style={{
              marginTop: "8px",
              fontSize: "14px",
              color: "var(--color-text-muted)",
            }}
          >
            Manajemen bisnis UMKM dengan kecerdasan AI
          </p>
        </div>

        {children}
      </div>
    </div>
  );
}
