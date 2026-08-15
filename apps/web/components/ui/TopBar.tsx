"use client";

import { useAuth } from "@/lib/auth-context";

/**
 * TopBar — persistent wordmark + navigation, shared across every page so
 * the app feels like one cohesive product rather than disconnected demos.
 * Shows auth state: Login/Signup links when signed out, name + History +
 * Sign Out when signed in.
 */
export default function TopBar() {
  const { user, loading, logout } = useAuth();

  return (
    <header className="border-b border-rule">
      <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
        <a href="/" className="flex items-baseline gap-2 group">
          <span className="font-display italic text-lg text-chalk group-hover:text-signal transition-colors">
            AlgoMind
          </span>
          <span className="font-mono text-signal text-lg">X</span>
        </a>

        <div className="flex items-center gap-5">
          <a
            href="/"
            className="font-mono text-xs text-fog hover:text-chalk transition-colors uppercase tracking-wide"
          >
            ← Index
          </a>

          {!loading && (
            user ? (
              <div className="flex items-center gap-4">
                <a
                  href="/dashboard"
                  className="font-mono text-xs text-fog hover:text-chalk transition-colors uppercase tracking-wide"
                >
                  Dashboard
                </a>
                <a
                  href="/history"
                  className="font-mono text-xs text-fog hover:text-chalk transition-colors uppercase tracking-wide"
                >
                  History
                </a>
                <span className="font-mono text-xs text-fog uppercase tracking-wide">
                  {user.name}
                </span>
                <button
                  onClick={logout}
                  className="font-mono text-xs text-fog hover:text-brick transition-colors uppercase tracking-wide"
                >
                  Sign Out
                </button>
              </div>
            ) : (
              <div className="flex items-center gap-3">
                <a
                  href="/login"
                  className="font-mono text-xs text-fog hover:text-chalk transition-colors uppercase tracking-wide"
                >
                  Sign In
                </a>
                <a
                  href="/signup"
                  className="font-mono text-xs text-signal hover:text-signal-bright transition-colors uppercase tracking-wide"
                >
                  Sign Up
                </a>
              </div>
            )
          )}
        </div>
      </div>
    </header>
  );
}
