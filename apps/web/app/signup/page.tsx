"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import TopBar from "@/components/ui/TopBar";
import Button from "@/components/ui/Button";

export default function SignupPage() {
  const router = useRouter();
  const { signup } = useAuth();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    if (password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }

    setLoading(true);
    try {
      await signup(email, password, name);
      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Signup failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <TopBar />
      <main className="min-h-screen px-6 py-20">
        <div className="max-w-sm mx-auto">
          <p className="font-mono text-signal text-xs uppercase tracking-widest mb-3">
            Create Account
          </p>
          <h1 className="font-display text-3xl text-chalk mb-8">Join AlgoMind X</h1>

          <form onSubmit={handleSubmit} className="flex flex-col gap-4">
            <div>
              <label className="block font-mono text-xs text-fog uppercase mb-1">
                Name
              </label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full rounded-sm bg-paper border border-rule px-3 py-2 text-chalk font-body text-sm focus:outline-none focus:border-signal"
                placeholder="Your name"
              />
            </div>
            <div>
              <label className="block font-mono text-xs text-fog uppercase mb-1">
                Email
              </label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-sm bg-paper border border-rule px-3 py-2 text-chalk font-body text-sm focus:outline-none focus:border-signal"
                placeholder="you@example.com"
              />
            </div>
            <div>
              <label className="block font-mono text-xs text-fog uppercase mb-1">
                Password
              </label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full rounded-sm bg-paper border border-rule px-3 py-2 text-chalk font-body text-sm focus:outline-none focus:border-signal"
                placeholder="At least 8 characters"
              />
            </div>

            {error && <p className="text-brick text-sm font-body">{error}</p>}

            <Button type="submit" disabled={loading} className="mt-2">
              {loading ? "Creating account…" : "Create Account"}
            </Button>
          </form>

          <p className="text-fog text-sm font-body mt-6">
            Already have an account?{" "}
            <a href="/login" className="text-signal hover:text-signal-bright">
              Sign in
            </a>
          </p>
        </div>
      </main>
    </>
  );
}
