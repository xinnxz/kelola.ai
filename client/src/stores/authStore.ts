// ============================================================
// PENJELASAN: Zustand store untuk state autentikasi global.
//
// Kenapa Zustand dan bukan Context API?
// - Lebih ringan dan tidak perlu Provider wrapper
// - Re-render hanya component yang subscribe ke state tertentu
// - Mudah diakses dari mana saja tanpa prop drilling
//
// ALUR:
// 1. App startup → `initialize()` dipanggil
// 2. Supabase cek session yang tersimpan di cookie
// 3. Jika ada session → set user dan business ke store
// 4. Jika tidak ada → user = null → redirect ke /login
//
// PENGGUNAAN di component:
//   const { user, business, isLoading } = useAuthStore();
// ============================================================

import { create } from "zustand";
import { supabase } from "@/lib/supabase";
import { Business, UserContext } from "@/types";

interface AuthState {
  // DATA
  user: UserContext | null;
  business: Business | null;
  isLoading: boolean;
  isInitialized: boolean;

  // ACTIONS
  setUser: (user: UserContext | null) => void;
  setBusiness: (business: Business | null) => void;
  initialize: () => Promise<void>;
  logout: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  business: null,
  isLoading: true,
  isInitialized: false,

  setUser: (user) => set({ user }),
  setBusiness: (business) => set({ business }),

  // Inisialisasi session dari Supabase saat app pertama load
  initialize: async () => {
    if (get().isInitialized) return;
    set({ isLoading: true });

    try {
      const { data: { session } } = await supabase.auth.getSession();

      if (session?.user) {
        // User sudah login — buat UserContext dari session
        const userCtx: UserContext = {
          user_id: session.user.id,
          email: session.user.email ?? "",
          business_id: session.user.user_metadata?.business_id ?? null,
          business_name: session.user.user_metadata?.business_name ?? null,
          business_type: session.user.user_metadata?.business_type ?? null,
        };
        set({ user: userCtx });
      }
    } catch (error) {
      console.error("Auth initialization error:", error);
    } finally {
      set({ isLoading: false, isInitialized: true });
    }
  },

  logout: async () => {
    await supabase.auth.signOut();
    set({ user: null, business: null });
    window.location.href = "/login";
  },
}));
