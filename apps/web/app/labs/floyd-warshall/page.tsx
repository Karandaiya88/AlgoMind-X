"use client";

import { useState } from "react";
import { executeFloydWarshall, type FloydWarshallExecuteResponse } from "@/lib/floydWarshallApi";
import FloydWarshallVisualizer from "@/components/FloydWarshallVisualizer";

// Includes a negative edge weight (1 -> 2) to demonstrate Floyd-Warshall's
// advantage over Dijkstra here — see docs/Rules.md Section 8.
const EXAMPLE_GRAPH: Record<string, [number, number][]> = {
  "0": [[1, 3], [2, 10]],
  "1": [[2, -2]],
  "2": [[3, 1]],
  "3": [],
};

export default function FloydWarshallLabPage() {
  const [data, setData] = useState<FloydWarshallExecuteResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRun() {
    setError(null);
    setLoading(true);
    try {
      const result = await executeFloydWarshall(EXAMPLE_GRAPH);
      setData(result);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  const nodeIds = Object.keys(EXAMPLE_GRAPH).map(Number).sort((a, b) => a - b);

  return (
    <main className="min-h-screen px-6 py-12 max-w-3xl mx-auto">
      <h1 className="font-heading text-2xl font-bold text-text-primary mb-2">
        Floyd-Warshall — Algorithm Lab
      </h1>
      <p className="text-text-secondary text-sm mb-6 font-body">
        Watch every pair of nodes get its shortest distance refined as each
        intermediate node <code className="font-mono">k</code> is
        considered. This example graph includes a negative edge weight —
        something Dijkstra can&apos;t safely handle.
      </p>

      <button
        onClick={handleRun}
        disabled={loading}
        className="rounded-md bg-accent-primary hover:bg-accent-primary-hover disabled:opacity-50 text-white px-5 py-2 text-sm font-body mb-6"
      >
        {loading ? "Running..." : "Run"}
      </button>

      {error && <p className="text-error text-sm mb-4 font-body">{error}</p>}

      {data && (
        <>
          <FloydWarshallVisualizer
            trace={data.trace}
            nodeIds={nodeIds}
            hasNegativeCycle={data.has_negative_cycle}
          />
          <p className="text-text-secondary text-xs mt-4 font-mono text-center">
            {data.trace.length} steps · {data.execution_time_ms}ms execution time
          </p>
        </>
      )}
    </main>
  );
}
