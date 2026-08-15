"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { fetchDashboardSummary, type DashboardSummary } from "@/lib/dashboardApi";
import TopBar from "@/components/ui/TopBar";

function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="border border-rule rounded-md p-4 bg-paper">
      <p className="font-mono text-xs text-fog uppercase tracking-wide mb-2">{label}</p>
      <p className="font-display text-3xl text-chalk">{value}</p>
    </div>
  );
}

export default function DashboardPage() {
  const { user, loading: authLoading } = useAuth();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (authLoading) return;
    if (!user) {
      setLoading(false);
      return;
    }
    fetchDashboardSummary()
      .then(setSummary)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load dashboard."))
      .finally(() => setLoading(false));
  }, [user, authLoading]);

  const maxCategoryCount = summary
    ? Math.max(...summary.category_breakdown.map((c) => c.count), 1)
    : 1;

  return (
    <>
      <TopBar />
      <main className="min-h-screen px-6 py-12 max-w-3xl mx-auto">
        <h1 className="font-display text-2xl text-chalk mb-2">Dashboard</h1>
        <p className="text-fog text-sm mb-8 font-body">
          A summary of your activity across every algorithm lab and benchmark run.
        </p>

        {!authLoading && !user && (
          <p className="text-fog text-sm font-body">
            <a href="/login" className="text-signal hover:text-signal-bright">
              Sign in
            </a>{" "}
            to view your dashboard.
          </p>
        )}

        {loading && user && <p className="text-fog text-sm font-mono">Loading…</p>}
        {error && <p className="text-brick text-sm font-body">{error}</p>}

        {summary && (
          <>
            {/* Stat cards */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-10">
              <StatCard label="Algorithm Runs" value={summary.total_algorithm_runs} />
              <StatCard label="Benchmarks" value={summary.total_benchmark_runs} />
              <StatCard label="Most Used" value={summary.most_used_algorithm ?? "—"} />
              <StatCard
                label="Avg Time"
                value={
                  summary.avg_execution_time_ms !== null
                    ? `${summary.avg_execution_time_ms.toFixed(3)}ms`
                    : "—"
                }
              />
            </div>

            {/* Category breakdown */}
            {summary.category_breakdown.length > 0 && (
              <div className="mb-10">
                <p className="font-mono text-xs text-dust uppercase tracking-widest mb-3 pb-2 border-b border-rule">
                  By Category
                </p>
                <div className="flex flex-col gap-2">
                  {summary.category_breakdown.map((c) => (
                    <div key={c.category} className="flex items-center gap-3">
                      <span className="font-mono text-xs text-fog w-40 shrink-0">{c.category}</span>
                      <div className="flex-1 bg-paper2 rounded-sm h-4 overflow-hidden">
                        <div
                          className="bg-signal h-full"
                          style={{ width: `${(c.count / maxCategoryCount) * 100}%` }}
                        />
                      </div>
                      <span className="font-mono text-xs text-chalk w-6 text-right">{c.count}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Recent activity */}
            <div>
              <p className="font-mono text-xs text-dust uppercase tracking-widest mb-3 pb-2 border-b border-rule">
                Recent Activity
              </p>
              {summary.recent_activity.length === 0 ? (
                <p className="text-fog text-sm font-body">
                  No activity yet.{" "}
                  <a href="/" className="text-signal hover:text-signal-bright">
                    Try an algorithm lab
                  </a>
                  .
                </p>
              ) : (
                <div className="flex flex-col">
                  {summary.recent_activity.map((a, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between py-2 border-b border-rule/60"
                    >
                      <span className="font-mono text-sm text-chalk">
                        {a.type === "benchmark_run" ? "⚖ " : "▸ "}
                        {a.label}
                      </span>
                      <span className="font-mono text-xs text-dust">
                        {new Date(a.created_at).toLocaleString()}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </>
        )}
      </main>
    </>
  );
}
