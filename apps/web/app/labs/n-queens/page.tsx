"use client";

import { useState } from "react";
import { executeNQueens, type NQueensExecuteResponse } from "@/lib/nQueensApi";
import NQueensVisualizer from "@/components/NQueensVisualizer";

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
    <main className="min-h-screen px-6 py-12 max-w-3xl mx-auto">
      <h1 className="font-heading text-2xl font-bold text-text-primary mb-2">
        N-Queens — Algorithm Lab
      </h1>
      <p className="text-text-secondary text-sm mb-6 font-body">
        Watch the backtracking process place queens row by row, undoing
        (backtracking) whenever a placement leads to a dead end. Try N=2 or
        N=3 to see a case with no valid solution.
      </p>

      <div className="flex gap-3 mb-6 items-center">
        <label className="text-sm text-text-secondary">N:</label>
        <input
          type="number"
          min={1}
          max={12}
          value={n}
          onChange={(e) => setN(Number(e.target.value))}
          className="w-20 rounded-md bg-bg-secondary border border-border px-3 py-2 text-text-primary font-mono text-sm"
        />
        <button
          onClick={handleRun}
          disabled={loading}
          className="rounded-md bg-accent-primary hover:bg-accent-primary-hover disabled:opacity-50 text-white px-5 py-2 text-sm font-body"
        >
          {loading ? "Running..." : "Run"}
        </button>
      </div>

      {error && <p className="text-error text-sm mb-4 font-body">{error}</p>}

      {data && (
        <>
          <NQueensVisualizer trace={data.trace} n={n} solutionCount={data.solution_count} />
          <p className="text-text-secondary text-xs mt-4 font-mono text-center">
            {data.trace.length} steps · {data.execution_time_ms}ms execution time
          </p>
        </>
      )}
    </main>
  );
}
