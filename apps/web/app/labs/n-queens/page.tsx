"use client";

import { useState } from "react";
import { executeNQueens, type NQueensExecuteResponse } from "@/lib/nQueensApi";
import NQueensVisualizer from "@/components/NQueensVisualizer";
import TopBar from "@/components/ui/TopBar";
import ComplexityBadge from "@/components/ui/ComplexityBadge";

export default function NQueensLabPage() {
  const [n, setN] = useState(8);
  const [data, setData] = useState<NQueensExecuteResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRun() {
    setError(null);
    setLoading(true);
    try {
      const result = await executeNQueens(n, false);
      setData(result);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <TopBar />
      <main className="min-h-screen px-6 py-12 max-w-3xl mx-auto">
      <div className="flex items-center gap-3 mb-2">
        <h1 className="font-display text-2xl text-chalk">N-Queens</h1>
        <ComplexityBadge notation="O(N!)" />
      </div>
      <p className="text-fog text-sm mb-6 font-body">
        Watch the backtracking process place queens row by row, undoing
        (backtracking) whenever a placement leads to a dead end. Try N=2 or
        N=3 to see a case with no valid solution.
      </p>

      <div className="flex flex-wrap gap-3 mb-6 items-center">
        <label className="text-sm text-fog">N:</label>
        <input
          type="number"
          min={1}
          max={12}
          value={n}
          onChange={(e) => setN(Number(e.target.value))}
          className="w-20 rounded-md bg-paper border border-rule px-3 py-2 text-chalk font-mono text-sm"
        />
        <button
          onClick={handleRun}
          disabled={loading}
          className="rounded-md bg-signal hover:bg-signal-bright disabled:opacity-50 text-ink font-semibold px-5 py-2 text-sm font-body"
        >
          {loading ? "Running..." : "Run"}
        </button>
      </div>

      {error && <p className="text-brick text-sm mb-4 font-body">{error}</p>}

      {data && (
        <>
          <NQueensVisualizer trace={data.trace} n={n} solutionCount={data.solution_count} />
          <p className="text-fog text-xs mt-4 font-mono text-center">
            {data.trace.length} steps · {data.execution_time_ms}ms execution time
          </p>
          {data.saved ? (
            <p className="text-moss text-xs mt-1 font-mono text-center">Saved to history</p>
          ) : (
            <p className="text-fog text-xs mt-1 font-mono text-center">
              <a href="/login" className="text-signal hover:text-signal-bright">Sign in</a> to save this run
            </p>
          )}
        </>
      )}
    </main>
    </>
  );
}
