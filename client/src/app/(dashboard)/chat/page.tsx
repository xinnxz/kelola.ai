"use client";
// ============================================================
// PENJELASAN: AI Chat Page — fitur utama Kelola.AI
//
// Halaman ini memungkinkan user berbicara langsung dengan AI-COO.
// AI Engine punya akses real-time ke data bisnis user via function
// calling tools (transactions, products, inventory, finance summary).
//
// PHASE 1 SCOPE (sekarang):
// - Single conversation thread per session (conversation_id state)
// - Round-trip request → AI response (belum streaming)
// - Markdown rendering untuk balasan AI (list, bold, tabel sederhana)
// - Suggested questions saat empty state
//
// FUTURE (Phase 2+):
// - Streaming response (token-by-token)
// - Conversation sidebar (multi-thread)
// - Suggested follow-up questions setelah setiap balasan AI
// ============================================================

import { useState, useRef, useEffect, useMemo } from "react";
import {
  useChatHistory,
  useSendMessage,
} from "@/hooks/useChat";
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
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

const SUGGESTIONS = [
  "Berapa total profit bulan ini?",
  "Produk mana yang stoknya rendah?",
  "Beri saran untuk meningkatkan penjualan",
  "Analisis pengeluaran terbesar saya",
];

export default function ChatPage() {
  // Track conversation thread aktif. Null = thread baru (akan di-set oleh response AI).
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [input, setInput] = useState("");
  // Optimistic UI: tampilkan pesan user langsung sebelum response AI datang
  const [pendingUserMessage, setPendingUserMessage] = useState<string | null>(
    null
  );

  const { data: history, isLoading } = useChatHistory(conversationId);
  const sendMutation = useSendMessage();

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Gabungkan history + optimistic pending message
  const displayMessages = useMemo<DisplayMessage[]>(() => {
    const base: DisplayMessage[] = (history ?? []).map((m) => ({
      kind: "real",
      data: m,
    }));
    if (pendingUserMessage) {
      base.push({
        kind: "optimistic",
        content: pendingUserMessage,
      });
    }
    return base;
  }, [history, pendingUserMessage]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [displayMessages, sendMutation.isPending]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || sendMutation.isPending) return;

    const message = input.trim();
    setInput("");
    setPendingUserMessage(message);

    try {
      const result = await sendMutation.mutateAsync({
        message,
        conversation_id: conversationId,
      });
      if (!conversationId) {
        setConversationId(result.conversation_id);
      }
    } catch (err) {
      console.error("AI chat error:", err);
    } finally {
      setPendingUserMessage(null);
      inputRef.current?.focus();
    }
  };

  const hasMessages = displayMessages.length > 0;
  const isHistoryLoading = !!conversationId && isLoading;

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        height: "calc(100vh - 120px)",
        maxHeight: "calc(100vh - 120px)",
      }}
    >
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
          <div style={{ flex: 1 }}>
            <h2
              style={{
                fontSize: "15px",
                fontWeight: 600,
                color: "var(--color-text-primary)",
              }}
            >
              AI Assistant
            </h2>
            <p
              style={{
                fontSize: "12px",
                color: "var(--color-text-muted)",
              }}
            >
              Tanya apapun tentang bisnis Anda — AI baca data real-time
            </p>
          </div>
          {conversationId && (
            <button
              onClick={() => {
                setConversationId(null);
                setPendingUserMessage(null);
              }}
              style={{
                fontSize: "12px",
                padding: "6px 10px",
                border: "1px solid var(--color-border)",
                borderRadius: "8px",
                background: "var(--color-surface)",
                color: "var(--color-text-secondary)",
                cursor: "pointer",
              }}
              title="Mulai percakapan baru"
            >
              + Chat Baru
            </button>
          )}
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
          {isHistoryLoading && (
            <div
              style={{
                display: "flex",
                justifyContent: "center",
                padding: "40px 0",
              }}
            >
              <Loader2
                size={24}
                color="var(--color-text-muted)"
                style={{ animation: "spin 1s linear infinite" }}
              />
            </div>
          )}

          {!isHistoryLoading && !hasMessages && (
            <EmptyState
              onPick={(s) => {
                setInput(s);
                inputRef.current?.focus();
              }}
            />
          )}

          {!isHistoryLoading &&
            displayMessages.map((m, idx) => {
              if (m.kind === "optimistic") {
                return (
                  <MessageBubble
                    key={`opt-${idx}`}
                    role="user"
                    content={m.content}
                  />
                );
              }
              return (
                <MessageBubble
                  key={m.data.id}
                  role={m.data.role}
                  content={m.data.content}
                  timestamp={m.data.created_at}
                />
              );
            })}

          {sendMutation.isPending && <TypingIndicator />}

          {sendMutation.isError && (
            <div
              style={{
                padding: "12px 16px",
                borderRadius: "8px",
                background: "#fef2f2",
                color: "#991b1b",
                fontSize: "13px",
                border: "1px solid #fecaca",
              }}
            >
              ⚠️ Gagal mengirim pesan ke AI. Coba lagi atau cek konfigurasi
              GEMINI_API_KEY.
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input area */}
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
            placeholder="Tanya AI tentang bisnis Anda..."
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
              <Loader2
                size={16}
                style={{ animation: "spin 1s linear infinite" }}
              />
            ) : (
              <Send size={16} />
            )}
          </button>
        </form>
      </div>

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

        .ai-markdown p { margin: 0 0 8px 0; }
        .ai-markdown p:last-child { margin-bottom: 0; }
        .ai-markdown ul, .ai-markdown ol { margin: 4px 0 8px 0; padding-left: 20px; }
        .ai-markdown li { margin-bottom: 2px; }
        .ai-markdown code {
          background: rgba(99,102,241,0.08);
          padding: 1px 5px; border-radius: 4px; font-size: 0.9em;
        }
        .ai-markdown table {
          border-collapse: collapse; margin: 8px 0; font-size: 13px;
        }
        .ai-markdown th, .ai-markdown td {
          border: 1px solid var(--color-border);
          padding: 4px 8px; text-align: left;
        }
        .ai-markdown th { background: rgba(0,0,0,0.04); font-weight: 600; }
        .ai-markdown strong { font-weight: 600; }
      `}</style>
    </div>
  );
}

// ═══ Helper types ════════════════════════════════════════════════

type DisplayMessage =
  | { kind: "real"; data: ChatMessage }
  | { kind: "optimistic"; content: string };

// ═══ Empty State ═════════════════════════════════════════════════

function EmptyState({ onPick }: { onPick: (s: string) => void }) {
  return (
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
        <p
          style={{
            fontSize: "16px",
            fontWeight: 600,
            color: "var(--color-text-primary)",
            marginBottom: "4px",
          }}
        >
          Halo! Saya Kelola AI 👋
        </p>
        <p
          style={{
            fontSize: "13px",
            color: "var(--color-text-muted)",
            maxWidth: "360px",
            lineHeight: 1.6,
          }}
        >
          Saya bisa baca data bisnis Anda real-time: transaksi, profit, stok,
          dan produk terlaris. Tanya apa saja!
        </p>
      </div>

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
            onClick={() => onPick(suggestion)}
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
              (e.target as HTMLButtonElement).style.borderColor =
                "var(--color-primary)";
              (e.target as HTMLButtonElement).style.color = "var(--color-primary)";
            }}
            onMouseLeave={(e) => {
              (e.target as HTMLButtonElement).style.borderColor =
                "var(--color-border)";
              (e.target as HTMLButtonElement).style.color =
                "var(--color-text-secondary)";
            }}
          >
            {suggestion}
          </button>
        ))}
      </div>
    </div>
  );
}

// ═══ Typing Indicator ════════════════════════════════════════════

function TypingIndicator() {
  return (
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
  );
}

// ═══ Message Bubble Component ════════════════════════════════════

function MessageBubble({
  role,
  content,
  timestamp,
}: {
  role: "user" | "assistant";
  content: string;
  timestamp?: string;
}) {
  const isUser = role === "user";

  return (
    <div
      style={{
        display: "flex",
        alignItems: "flex-start",
        gap: "10px",
        flexDirection: isUser ? "row-reverse" : "row",
      }}
    >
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

      <div
        style={{
          maxWidth: "75%",
          padding: "12px 16px",
          borderRadius: isUser ? "12px 12px 4px 12px" : "12px 12px 12px 4px",
          background: isUser ? "var(--color-primary)" : "var(--color-bg)",
          color: isUser ? "white" : "var(--color-text-primary)",
          fontSize: "14px",
          lineHeight: 1.6,
          wordBreak: "break-word",
        }}
      >
        {isUser ? (
          <div style={{ whiteSpace: "pre-wrap" }}>{content}</div>
        ) : (
          <div className="ai-markdown">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
          </div>
        )}
        {timestamp && (
          <div
            style={{
              fontSize: "11px",
              marginTop: "6px",
              opacity: 0.6,
              textAlign: isUser ? "right" : "left",
            }}
          >
            {formatDate(timestamp)}
          </div>
        )}
      </div>
    </div>
  );
}
