"use client";
// ============================================================
// PENJELASAN: AI Chat Page — fitur utama Kelola.AI
//
// Halaman ini memungkinkan user berbicara langsung dengan AI-COO.
// AI Engine punya akses real-time ke data bisnis user via function
// calling tools (transactions, products, inventory, finance summary).
//
// PHASE 2 SCOPE (sekarang):
// - Streaming response (token-by-token, first token <1 detik)
// - Tool call visibility — chip "Membaca data X..." saat AI panggil function
// - Single conversation thread per session (conversation_id state)
// - Markdown rendering setelah stream selesai
// - Suggested questions saat empty state
// - Optimistic UI untuk user message
//
// FUTURE (Phase 2.3 + Phase 3+):
// - Suggested follow-up questions setelah setiap response (02-03)
// - Conversation sidebar (02-03)
// ============================================================

import { useState, useRef, useEffect, useMemo } from "react";
import { useSearchParams } from "next/navigation";
import {
  useChatHistory,
  useStreamingMessage,
  useSuggestions,
} from "@/hooks/useChat";
import { ChatMessage } from "@/types";
import {
  Send,
  Bot,
  User,
  Sparkles,
  Loader2,
  MessageSquare,
  Wrench,
  PanelLeft,
} from "lucide-react";
import { formatDate } from "@/lib/utils";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { ConversationSidebar } from "@/components/chat/ConversationSidebar";
import { SuggestedQuestions } from "@/components/chat/SuggestedQuestions";

// Mapping nama tool backend → label user-friendly Bahasa Indonesia
const TOOL_LABELS: Record<string, string> = {
  get_transactions: "Membaca daftar transaksi",
  get_financial_summary: "Menganalisis ringkasan keuangan",
  get_products: "Mengecek katalog produk",
  get_inventory: "Mengecek stok inventori",
  get_top_products: "Menghitung produk terlaris",
};
const labelForTool = (name: string) =>
  TOOL_LABELS[name] ?? `Menjalankan ${name}`;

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
  // Optimistic UI: tampilkan pesan user langsung sebelum stream selesai
  const [pendingUserMessage, setPendingUserMessage] = useState<string | null>(
    null
  );
  // Mobile-only sidebar toggle (default closed on small screens, open di desktop)
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const { data: history, isLoading } = useChatHistory(conversationId);
  const streaming = useStreamingMessage();
  const { data: suggestions } = useSuggestions(
    !streaming.streaming ? conversationId : null
  );

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Pre-fill dari ?prefill=... (mis. saat user klik card di dashboard)
  const searchParams = useSearchParams();
  const prefilledRef = useRef(false);
  useEffect(() => {
    if (prefilledRef.current) return;
    const prefill = searchParams.get("prefill");
    if (prefill) {
      setInput(prefill);
      prefilledRef.current = true;
      // Auto-focus input supaya user bisa langsung enter
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [searchParams]);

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

  // Auto-scroll setiap ada update (history baru, token streaming, atau tool call)
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [displayMessages, streaming.streamedText, streaming.toolCalls]);

  const submitMessage = async (raw: string) => {
    const message = raw.trim();
    if (!message || streaming.streaming) return;
    setInput("");
    setPendingUserMessage(message);
    try {
      const result = await streaming.send({
        message,
        conversation_id: conversationId,
      });
      if (result && !conversationId) {
        setConversationId(result.conversation_id);
      }
    } catch (err) {
      console.error("AI chat error:", err);
    } finally {
      setPendingUserMessage(null);
      inputRef.current?.focus();
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await submitMessage(input);
  };

  const hasMessages = displayMessages.length > 0 || streaming.streaming;
  const isHistoryLoading = !!conversationId && isLoading;

  // Tampilkan suggested follow-up chips ketika:
  // - tidak sedang streaming
  // - history sudah punya minimal 1 AI message
  // - suggestions ter-load dari backend
  const lastMessage = history && history.length > 0 ? history[history.length - 1] : null;
  const showSuggestions =
    !streaming.streaming &&
    lastMessage?.role === "assistant" &&
    !!suggestions &&
    suggestions.length > 0;

  return (
    <div
      style={{
        display: "flex",
        gap: 12,
        height: "calc(100vh - 120px)",
        maxHeight: "calc(100vh - 120px)",
      }}
    >
      {/* ── Sidebar (multi-conversation list) ─────────────────── */}
      <ConversationSidebar
        activeConversationId={conversationId}
        onSelect={(id) => {
          setConversationId(id);
          setPendingUserMessage(null);
          streaming.reset();
        }}
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      {/* ── Main chat panel ───────────────────────────────────── */}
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
          <button
            type="button"
            onClick={() => setSidebarOpen((s) => !s)}
            aria-label="Toggle sidebar"
            style={{
              background: "transparent",
              border: "1px solid var(--color-border)",
              borderRadius: 8,
              padding: 6,
              cursor: "pointer",
              color: "var(--color-text-muted)",
              display: "flex",
              alignItems: "center",
            }}
            title={sidebarOpen ? "Sembunyikan sidebar" : "Tampilkan sidebar"}
          >
            <PanelLeft size={14} />
          </button>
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
          <div style={{ flex: 1, minWidth: 0 }}>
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

          {/* Suggested follow-up questions setelah last AI message */}
          {showSuggestions && (
            <SuggestedQuestions
              suggestions={suggestions ?? []}
              onPick={submitMessage}
              disabled={streaming.streaming}
            />
          )}

          {/* Tool call status chips — visible saat AI sedang panggil tools */}
          {streaming.streaming && streaming.toolCalls.length > 0 && (
            <div style={{ display: "flex", flexWrap: "wrap", gap: 6, paddingLeft: 42 }}>
              {streaming.toolCalls.map((tool) => (
                <span key={tool} className="tool-chip">
                  <Wrench size={11} />
                  {labelForTool(tool)}
                </span>
              ))}
            </div>
          )}

          {/* In-flight streaming bubble — text muncul token-by-token */}
          {streaming.streaming &&
            (streaming.streamedText.length > 0 ? (
              <StreamingBubble text={streaming.streamedText} />
            ) : (
              <TypingIndicator />
            ))}

          {streaming.error && (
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
              ⚠️ {streaming.error}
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
            disabled={streaming.streaming}
            autoComplete="off"
            style={{ flex: 1 }}
          />
          <button
            id="btn-send-chat"
            type="submit"
            className="btn-primary"
            disabled={!input.trim() || streaming.streaming}
            style={{ padding: "10px 16px", flexShrink: 0 }}
          >
            {streaming.streaming ? (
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

        @keyframes blink {
          50% { opacity: 0; }
        }
        .stream-cursor {
          display: inline-block;
          width: 2px;
          height: 1em;
          background: var(--color-text-primary);
          margin-left: 2px;
          vertical-align: text-bottom;
          animation: blink 1s steps(2, start) infinite;
        }

        .tool-chip {
          display: inline-flex;
          align-items: center;
          gap: 5px;
          padding: 4px 10px;
          border-radius: 999px;
          font-size: 11px;
          color: var(--color-primary);
          background: linear-gradient(135deg, rgba(99,102,241,0.08), rgba(59,130,246,0.08));
          border: 1px solid rgba(99,102,241,0.2);
          animation: chipPulse 1.5s ease-in-out infinite;
        }
        @keyframes chipPulse {
          0%, 100% { opacity: 0.85; }
          50% { opacity: 1; }
        }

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

// ═══ Streaming Bubble ════════════════════════════════════════════
// Render plain text dengan blinking cursor saat AI sedang mengetik.
// Markdown rendering dilakukan SETELAH stream selesai (di MessageBubble).

function StreamingBubble({ text }: { text: string }) {
  return (
    <div style={{ display: "flex", alignItems: "flex-start", gap: 10 }}>
      <div
        style={{
          width: 32,
          height: 32,
          borderRadius: "50%",
          background: "linear-gradient(135deg, #3b82f6, #6366f1)",
          color: "white",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          flexShrink: 0,
        }}
      >
        <Bot size={15} />
      </div>
      <div
        style={{
          maxWidth: "75%",
          padding: "12px 16px",
          borderRadius: "12px 12px 12px 4px",
          background: "var(--color-bg)",
          color: "var(--color-text-primary)",
          fontSize: 14,
          lineHeight: 1.6,
          whiteSpace: "pre-wrap",
          wordBreak: "break-word",
        }}
      >
        {text}
        <span className="stream-cursor" />
      </div>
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
