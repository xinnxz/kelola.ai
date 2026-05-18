"use client";
// ============================================================
// PENJELASAN: ConversationSidebar — daftar thread chat user.
//
// Layout: panel kiri 240px width di desktop, full overlay di mobile.
// Setiap item: first message preview + last_activity ("5 menit yang lalu")
// + message count + delete icon (hover).
//
// Tombol "+ Chat Baru" → onSelect(null), reset conversation state di parent.
// Klik conversation item → onSelect(id), load history di main panel.
// Klik trash → confirm → useDeleteConversation; kalau yang dihapus adalah
// active conversation, kembali ke "new chat" state.
// ============================================================

import { useState } from "react";
import {
  useConversations,
  useDeleteConversation,
  ConversationSummary,
} from "@/hooks/useChat";
import {
  Plus,
  Trash2,
  MessageSquare,
  Loader2,
  X as CloseIcon,
} from "lucide-react";
import { formatDistanceToNow } from "date-fns";
import { id as localeId } from "date-fns/locale";

interface Props {
  activeConversationId: string | null;
  onSelect: (id: string | null) => void;
  /** Mobile only: kontrol visibility. */
  open?: boolean;
  onClose?: () => void;
}

export function ConversationSidebar({
  activeConversationId,
  onSelect,
  open = true,
  onClose,
}: Props) {
  const { data: conversations, isLoading } = useConversations();
  const deleteMut = useDeleteConversation();
  const [pendingDelete, setPendingDelete] = useState<string | null>(null);

  const handleDelete = async (id: string) => {
    if (!window.confirm("Hapus percakapan ini? Tidak bisa di-undo.")) return;
    setPendingDelete(id);
    try {
      await deleteMut.mutateAsync(id);
      if (activeConversationId === id) {
        onSelect(null);
      }
    } finally {
      setPendingDelete(null);
    }
  };

  return (
    <aside
      data-open={open}
      className="conversation-sidebar"
      style={{
        width: 240,
        display: open ? "flex" : "none",
        flexDirection: "column",
        background: "var(--color-surface)",
        border: "1px solid var(--color-border)",
        borderRadius: 12,
        padding: 12,
        gap: 10,
        height: "100%",
        overflow: "hidden",
      }}
    >
      {/* Header */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 8,
        }}
      >
        <h3
          style={{
            fontSize: 13,
            fontWeight: 600,
            color: "var(--color-text-secondary)",
          }}
        >
          Percakapan
        </h3>
        {onClose && (
          <button
            onClick={onClose}
            aria-label="Tutup sidebar"
            style={{
              background: "transparent",
              border: "none",
              color: "var(--color-text-muted)",
              cursor: "pointer",
              padding: 4,
              display: "none",
            }}
            className="sidebar-close-btn"
          >
            <CloseIcon size={16} />
          </button>
        )}
      </div>

      {/* New chat button */}
      <button
        type="button"
        onClick={() => onSelect(null)}
        style={{
          display: "flex",
          alignItems: "center",
          gap: 6,
          padding: "8px 12px",
          background: !activeConversationId
            ? "var(--color-primary)"
            : "var(--color-bg)",
          color: !activeConversationId ? "white" : "var(--color-text-primary)",
          border: "1px solid var(--color-border)",
          borderRadius: 8,
          fontSize: 12,
          fontWeight: 500,
          cursor: "pointer",
          fontFamily: "inherit",
          transition: "all 0.15s",
        }}
      >
        <Plus size={14} />
        Chat Baru
      </button>

      {/* Conversation list (scrollable) */}
      <div
        style={{
          flex: 1,
          overflowY: "auto",
          display: "flex",
          flexDirection: "column",
          gap: 4,
          margin: "0 -4px",
          padding: "0 4px",
        }}
      >
        {isLoading && (
          <div style={{ display: "flex", justifyContent: "center", padding: 16 }}>
            <Loader2
              size={18}
              color="var(--color-text-muted)"
              style={{ animation: "spin 1s linear infinite" }}
            />
          </div>
        )}

        {!isLoading && (!conversations || conversations.length === 0) && (
          <div
            style={{
              textAlign: "center",
              padding: "20px 8px",
              color: "var(--color-text-muted)",
              fontSize: 12,
            }}
          >
            Belum ada percakapan.
            <br />
            Mulai chat baru di atas.
          </div>
        )}

        {!isLoading &&
          conversations?.map((c) => (
            <ConversationItem
              key={c.conversation_id}
              data={c}
              isActive={activeConversationId === c.conversation_id}
              isDeleting={pendingDelete === c.conversation_id}
              onSelect={() => onSelect(c.conversation_id)}
              onDelete={() => handleDelete(c.conversation_id)}
            />
          ))}
      </div>
    </aside>
  );
}

function ConversationItem({
  data,
  isActive,
  isDeleting,
  onSelect,
  onDelete,
}: {
  data: ConversationSummary;
  isActive: boolean;
  isDeleting: boolean;
  onSelect: () => void;
  onDelete: () => void;
}) {
  const [hovered, setHovered] = useState(false);

  let relTime = "";
  try {
    relTime = formatDistanceToNow(new Date(data.last_activity), {
      addSuffix: true,
      locale: localeId,
    });
  } catch {
    relTime = "—";
  }

  return (
    <button
      type="button"
      onClick={onSelect}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "flex-start",
        gap: 2,
        padding: "8px 10px",
        background: isActive
          ? "var(--color-primary-light)"
          : hovered
          ? "var(--color-bg)"
          : "transparent",
        border: "1px solid",
        borderColor: isActive ? "var(--color-primary)" : "transparent",
        borderRadius: 8,
        textAlign: "left",
        cursor: "pointer",
        fontFamily: "inherit",
        opacity: isDeleting ? 0.5 : 1,
        position: "relative",
        width: "100%",
      }}
    >
      <div
        style={{
          display: "flex",
          gap: 6,
          width: "100%",
          alignItems: "flex-start",
        }}
      >
        <MessageSquare
          size={12}
          color={isActive ? "var(--color-primary)" : "var(--color-text-muted)"}
          style={{ flexShrink: 0, marginTop: 2 }}
        />
        <span
          style={{
            fontSize: 12,
            fontWeight: isActive ? 600 : 500,
            color: isActive
              ? "var(--color-primary)"
              : "var(--color-text-primary)",
            overflow: "hidden",
            textOverflow: "ellipsis",
            whiteSpace: "nowrap",
            flex: 1,
            minWidth: 0,
          }}
          title={data.first_message}
        >
          {data.first_message}
        </span>
      </div>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          width: "100%",
          paddingLeft: 18,
          gap: 6,
        }}
      >
        <span style={{ fontSize: 10, color: "var(--color-text-muted)" }}>
          {relTime} · {data.message_count} pesan
        </span>
        {(hovered || isDeleting) && (
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              onDelete();
            }}
            disabled={isDeleting}
            aria-label="Hapus percakapan"
            style={{
              background: "transparent",
              border: "none",
              color: "var(--color-danger)",
              cursor: "pointer",
              padding: 2,
              display: "flex",
              alignItems: "center",
            }}
          >
            {isDeleting ? (
              <Loader2
                size={12}
                style={{ animation: "spin 1s linear infinite" }}
              />
            ) : (
              <Trash2 size={12} />
            )}
          </button>
        )}
      </div>
    </button>
  );
}
