"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { fetchBenchmarkHistory, type BenchmarkHistoryEntry } from "@/lib/benchmarkApi";
import { fetchAlgorithmRunHistory, type AlgorithmRunHistoryEntry } from "@/lib/runsApi";
import TopBar from "@/components/ui/TopBar";

type Tab = "runs" | "benchmarks";

export default function HistoryPage() {
  const { user, loading: authLoading } = useAuth();
  const [tab, setTab] = useState<Tab>("runs");

  const [runs, setRuns] = useState<AlgorithmRunHistoryEntry[] | null>(null);
  const [benchmarks, setBenchmarks] = useState<BenchmarkHistoryEntry[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (authLoading) return;
    if (!user) {
      setLoading(false);
      return;
    }
    setLoading(true);
    Promise.all([fetchAlgorithmRunHistory(), fetchBenchmarkHistory()])
      .then(([r, b]) => {
        setRuns(r);
        setBenchmarks(b);
      })
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load history."))
      .finally(() => setLoading(false));
  }, [user, authLoading]);

  return (
    <>
      <TopBar />
      <main className="min-h-screen px-6 py-12 max-w-3xl mx-auto">
        <h1 className="font-display text-2xl text-chalk mb-2">History</h1>
        <p className="text-fog text-sm mb-6 font-body">
          Every run while signed in is saved here.
        </p>

        {!authLoading && !user && (
          <p className="text-fog text-sm font-body">
            <a href="/login" className="text-signal hover:text-signal-bright">
              Sign in
            </a>{" "}
            to see your history.
          </p>
        )}

        {user && (
          <div className="flex gap-1 mb-6 border-b border-rule">
            <button
              onClick={() => setTab("runs")}
              className={`font-mono text-xs uppercase tracking-wide px-3 py-2 border-b-2 -mb-px transition-colors ${
                tab === "runs" ? "border-signal text-signal" : "border-transparent text-fog hover:text-chalk"
              }`}
            >
              Algorithm Runs {runs ? `(${runs.length})` : ""}
            </button>
            <button
              onClick={() => setTab("benchmarks")}
              className={`font-mono text-xs uppercase tracking-wide px-3 py-2 border-b-2 -mb-px transition-colors ${
                tab === "benchmarks" ? "border-signal text-signal" : "border-transparent text-fog hover:text-chalk"
              }`}
            >
              Benchmarks {benchmarks ? `(${benchmarks.length})` : ""}
            </button>
          </div>
        )}

        {loading && user && <p className="text-fog text-sm font-mono">Loading…</p>}
        {error && <p className="text-brick text-sm font-body">{error}</p>}

        {/* Algorithm Runs tab */}
        {tab === "runs" && runs && runs.length === 0 && (
          <p className="text-fog text-sm font-body">
            No runs yet.{" "}
            <a href="/" className="text-signal hover:text-signal-bright">
              Try an algorithm lab
            </a>
            .
          </p>
        )}
        {tab === "runs" && runs && runs.length > 0 && (
          <table className="w-full text-sm font-mono">
            <thead>
              <tr className="text-fog text-xs uppercase">
                <th className="text-left font-normal pb-2">Algorithm</th>
                <th className="text-left font-normal pb-2">Category</th>
                <th className="text-right font-normal pb-2">Input Size</th>
                <th className="text-right font-normal pb-2">Steps</th>
                <th className="text-right font-normal pb-2">Time (ms)</th>
                <th className="text-right font-normal pb-2">When</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((r) => (
                <tr key={r.id} className="border-t border-rule/60">
                  <td className="py-2 text-chalk">{r.algorithm_id}</td>
                  <td className="py-2 text-fog">{r.category}</td>
                  <td className="py-2 text-right text-fog">{r.input_size}</td>
                  <td className="py-2 text-right text-fog">{r.step_count}</td>
                  <td className="py-2 text-right text-fog">{r.execution_time_ms.toFixed(3)}</td>
                  <td className="py-2 text-right text-dust text-xs">
                    {new Date(r.created_at).toLocaleDateString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        {/* Benchmarks tab */}
        {tab === "benchmarks" && benchmarks && benchmarks.length === 0 && (
          <p className="text-fog text-sm font-body">
            No benchmark runs yet.{" "}
            <a href="/labs/benchmark" className="text-signal hover:text-signal-bright">
              Run your first benchmark
            </a>
            .
          </p>
        )}
        {tab === "benchmarks" && benchmarks && benchmarks.length > 0 && (
          <div className="flex flex-col gap-3">
            {benchmarks.map((run) => (
              <div key={run.id} className="border border-rule rounded-md p-4 bg-paper">
                <div className="flex items-center justify-between mb-3">
                  <span className="font-mono text-xs text-fog">
                    {new Date(run.created_at).toLocaleString()}
                  </span>
                  <span className="font-mono text-xs text-signal">
                    input size: {run.input_size}
                  </span>
                </div>
                <table className="w-full text-sm font-mono">
                  <thead>
                    <tr className="text-fog text-xs uppercase">
                      <th className="text-left font-normal pb-1">Algorithm</th>
                      <th className="text-right font-normal pb-1">Time (ms)</th>
                      <th className="text-right font-normal pb-1">Memory (KB)</th>
                      <th className="text-right font-normal pb-1">Comparisons</th>
                    </tr>
                  </thead>
                  <tbody>
                    {run.results.map((r) => (
                      <tr key={r.algorithm_id} className="border-t border-rule/60">
                        <td className="py-1.5 text-chalk">{r.algorithm_id}</td>
                        <td className="py-1.5 text-right text-fog">{r.time_ms.toFixed(3)}</td>
                        <td className="py-1.5 text-right text-fog">{r.memory_kb.toFixed(2)}</td>
                        <td className="py-1.5 text-right text-fog">{r.comparisons}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ))}
          </div>
        )}
      </main>
    </>
  );
}
