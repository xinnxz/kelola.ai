"use client";
// ============================================================
// PENJELASAN: AI Chat Page — fitur utama Kelola.AI
//
// Halaman ini memungkinkan user berbicara langsung dengan AI
// tentang bisnis mereka. AI memiliki konteks penuh:
// - Data transaksi & keuangan
// - Data produk & stok
// - Informasi bisnis
//
// KOMPONEN:
// 1. Header — judul + deskripsi
// 2. Message list — riwayat percakapan (scroll otomatis)
// 3. Input area — form kirim pesan
//
// FLOW:
// User ketik pesan → submit → tampilkan "typing..." → 
// terima balasan AI → scroll ke bawah
// ============================================================

import { useState, useRef, useEffect } from "react";
import { useChatHistory, useSendMessage } from "@/hooks/useChat";
import { ChatMessage } from "@/types";
import {
  Send,
  Bot,
  User,
  Sparkles,
  Loader2,
  MessageSquare,
} from "lucide-react";
import { formatDate } from "@/lib/utils";

export default function ChatPage() {
  const { data: history, isLoading } = useChatHistory();
  const sendMutation = useSendMessage();

  const [input, setInput] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Auto-scroll ke bawah saat ada pesan baru
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [history, sendMutation.isPending]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || sendMutation.isPending) return;

    const message = input.trim();
    setInput("");

    await sendMutation.mutateAsync(message);
    inputRef.current?.focus();
  };

  // Contoh pertanyaan untuk quick-start
  const SUGGESTIONS = [
    "Berapa total profit bulan ini?",
    "Produk mana yang stoknya rendah?",
    "Beri saran untuk meningkatkan penjualan",
    "Analisis pengeluaran terbesar saya",
  ];

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        height: "calc(100vh - 120px)", // Full height minus topbar + padding
        maxHeight: "calc(100vh - 120px)",
      }}
    >
      {/* ── Chat Container ───────────────────────────────────── */}
      <div
        className="card"
        style={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          overflow: "hidden",
        }}
      >
        {/* Header */}
        <div
          style={{
            padding: "16px 20px",
            borderBottom: "1px solid var(--color-border)",
            display: "flex",
            alignItems: "center",
            gap: "10px",
          }}
        >
          <div
            style={{
              width: 36,
              height: 36,
              borderRadius: "10px",
              background: "linear-gradient(135deg, #3b82f6, #6366f1)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "white",
            }}
          >
            <Sparkles size={18} />
          </div>
          <div>
            <h2 style={{ fontSize: "15px", fontWeight: 600, color: "var(--color-text-primary)" }}>
              AI Assistant
            </h2>
            <p style={{ fontSize: "12px", color: "var(--color-text-muted)" }}>
              Tanya apapun tentang bisnis Anda
            </p>
          </div>
        </div>

        {/* Messages area */}
        <div
          style={{
            flex: 1,
            overflowY: "auto",
            padding: "20px",
            display: "flex",
            flexDirection: "column",
            gap: "16px",
          }}
        >
          {/* Loading state */}
          {isLoading && (
            <div style={{ display: "flex", justifyContent: "center", padding: "40px 0" }}>
              <Loader2 size={24} color="var(--color-text-muted)" style={{ animation: "spin 1s linear infinite" }} />
            </div>
          )}

          {/* Empty state — saat belum ada pesan */}
          {!isLoading && (!history || history.length === 0) && (
            <div
              style={{
                flex: 1,
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
                gap: "16px",
                padding: "20px",
              }}
            >
              <div
                style={{
                  width: 64,
                  height: 64,
                  borderRadius: "16px",
                  background: "linear-gradient(135deg, #eff6ff, #eef2ff)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                <MessageSquare size={28} color="var(--color-primary)" />
              </div>
              <div style={{ textAlign: "center" }}>
                <p style={{ fontSize: "16px", fontWeight: 600, color: "var(--color-text-primary)", marginBottom: "4px" }}>
                  Halo! Saya AI Assistant Anda 👋
                </p>
                <p style={{ fontSize: "13px", color: "var(--color-text-muted)", maxWidth: "360px", lineHeight: 1.6 }}>
                  Saya bisa membantu analisis keuangan, stok produk, dan memberikan saran bisnis berdasarkan data Anda.
                </p>
              </div>

              {/* Quick suggestion buttons */}
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  gap: "8px",
                  justifyContent: "center",
                  marginTop: "8px",
                  maxWidth: "500px",
                }}
              >
                {SUGGESTIONS.map((suggestion) => (
                  <button
                    key={suggestion}
                    onClick={() => {
                      setInput(suggestion);
                      inputRef.current?.focus();
                    }}
                    style={{
                      padding: "8px 14px",
                      border: "1px solid var(--color-border)",
                      borderRadius: "999px",
                      background: "var(--color-surface)",
                      color: "var(--color-text-secondary)",
                      fontSize: "12px",
                      cursor: "pointer",
                      fontFamily: "inherit",
                      transition: "all var(--transition)",
                    }}
                    onMouseEnter={(e) => {
                      (e.target as HTMLButtonElement).style.borderColor = "var(--color-primary)";
                      (e.target as HTMLButtonElement).style.color = "var(--color-primary)";
                    }}
                    onMouseLeave={(e) => {
                      (e.target as HTMLButtonElement).style.borderColor = "var(--color-border)";
                      (e.target as HTMLButtonElement).style.color = "var(--color-text-secondary)";
                    }}
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Message bubbles */}
          {!isLoading &&
            history?.map((msg: ChatMessage) => (
              <MessageBubble key={msg.id} message={msg} />
            ))}

          {/* Typing indicator saat AI sedang proses */}
          {sendMutation.isPending && (
            <div style={{ display: "flex", alignItems: "flex-start", gap: "10px" }}>
              <div
                style={{
                  width: 32,
                  height: 32,
                  borderRadius: "50%",
                  background: "linear-gradient(135deg, #3b82f6, #6366f1)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  color: "white",
                  flexShrink: 0,
                }}
              >
                <Bot size={16} />
              </div>
              <div
                style={{
                  padding: "12px 16px",
                  background: "var(--color-bg)",
                  borderRadius: "12px 12px 12px 4px",
                  display: "flex",
                  gap: "4px",
                  alignItems: "center",
                }}
              >
                <span className="typing-dot" style={{ animationDelay: "0ms" }} />
                <span className="typing-dot" style={{ animationDelay: "150ms" }} />
                <span className="typing-dot" style={{ animationDelay: "300ms" }} />
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* ── Input area ─────────────────────────────────────── */}
        <form
          onSubmit={handleSubmit}
          style={{
            padding: "16px 20px",
            borderTop: "1px solid var(--color-border)",
            display: "flex",
            gap: "10px",
          }}
        >
          <input
            ref={inputRef}
            id="chat-input"
            className="input"
            type="text"
            placeholder="Ketik pertanyaan tentang bisnis Anda..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={sendMutation.isPending}
            autoComplete="off"
            style={{ flex: 1 }}
          />
          <button
            id="btn-send-chat"
            type="submit"
            className="btn-primary"
            disabled={!input.trim() || sendMutation.isPending}
            style={{ padding: "10px 16px", flexShrink: 0 }}
          >
            {sendMutation.isPending ? (
              <Loader2 size={16} style={{ animation: "spin 1s linear infinite" }} />
            ) : (
              <Send size={16} />
            )}
          </button>
        </form>
      </div>

      {/* CSS for typing animation */}
      <style>{`
        .typing-dot {
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: var(--color-text-muted);
          animation: typingBounce 1s ease-in-out infinite;
        }
        @keyframes typingBounce {
          0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
          30% { transform: translateY(-6px); opacity: 1; }
        }
        @keyframes spin { to { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
}

// ═══ Message Bubble Component ════════════════════════════════

function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";

  return (
    <div
      style={{
        display: "flex",
        alignItems: "flex-start",
        gap: "10px",
        flexDirection: isUser ? "row-reverse" : "row",
      }}
    >
      {/* Avatar */}
      <div
        style={{
          width: 32,
          height: 32,
          borderRadius: "50%",
          background: isUser
            ? "var(--color-primary-light)"
            : "linear-gradient(135deg, #3b82f6, #6366f1)",
          color: isUser ? "var(--color-primary)" : "white",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          flexShrink: 0,
        }}
      >
        {isUser ? <User size={15} /> : <Bot size={15} />}
      </div>

      {/* Bubble */}
      <div
        style={{
          maxWidth: "70%",
          padding: "12px 16px",
          borderRadius: isUser ? "12px 12px 4px 12px" : "12px 12px 12px 4px",
          background: isUser ? "var(--color-primary)" : "var(--color-bg)",
          color: isUser ? "white" : "var(--color-text-primary)",
          fontSize: "14px",
          lineHeight: 1.6,
          whiteSpace: "pre-wrap",
          wordBreak: "break-word",
        }}
      >
        {message.content}
        <div
          style={{
            fontSize: "11px",
            marginTop: "6px",
            opacity: 0.6,
            textAlign: isUser ? "right" : "left",
          }}
        >
          {formatDate(message.created_at)}
        </div>
      </div>
    </div>
  );
}
