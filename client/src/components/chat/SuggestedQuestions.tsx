"use client";
// ============================================================
// PENJELASAN: SuggestedQuestions — 3 chip pertanyaan lanjutan AI.
//
// Muncul SETELAH last AI message. Klik chip → auto-fill input + submit.
// Kalau suggestions kosong (mis. baru thread, atau AI gagal generate),
// component return null (tidak render apa-apa).
// ============================================================

import { Sparkles } from "lucide-react";

interface Props {
  suggestions: string[];
  onPick: (q: string) => void;
  disabled?: boolean;
}

export function SuggestedQuestions({ suggestions, onPick, disabled }: Props) {
  if (!suggestions || suggestions.length === 0) return null;

  return (
    <div
      style={{
        display: "flex",
        flexWrap: "wrap",
        gap: 6,
        marginTop: 6,
        paddingLeft: 42, // align dengan bubble content (avatar 32 + gap 10)
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 4,
          fontSize: 11,
          color: "var(--color-text-muted)",
          marginRight: 4,
        }}
      >
        <Sparkles size={11} color="var(--color-primary)" />
        Saran:
      </div>
      {suggestions.map((s) => (
        <button
          key={s}
          type="button"
          disabled={disabled}
          onClick={() => onPick(s)}
          className="suggestion-chip-followup"
          style={{
            padding: "5px 10px",
            border: "1px solid var(--color-border)",
            borderRadius: 999,
            background: "var(--color-surface)",
            color: "var(--color-text-secondary)",
            fontSize: 11,
            cursor: disabled ? "not-allowed" : "pointer",
            opacity: disabled ? 0.5 : 1,
            fontFamily: "inherit",
            transition: "all 0.15s",
            whiteSpace: "nowrap",
          }}
          onMouseEnter={(e) => {
            if (disabled) return;
            const el = e.currentTarget as HTMLButtonElement;
            el.style.borderColor = "var(--color-primary)";
            el.style.color = "var(--color-primary)";
          }}
          onMouseLeave={(e) => {
            const el = e.currentTarget as HTMLButtonElement;
            el.style.borderColor = "var(--color-border)";
            el.style.color = "var(--color-text-secondary)";
          }}
        >
          {s}
        </button>
      ))}
    </div>
  );
}
