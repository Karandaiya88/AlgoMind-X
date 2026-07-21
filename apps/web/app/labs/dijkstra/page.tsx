"use client";

import { useState } from "react";
import { executeWeightedGraphAlgorithm, type WeightedGraphExecuteResponse } from "@/lib/weightedGraphApi";
import WeightedGraphVisualizer from "@/components/WeightedGraphVisualizer";

// Fixed example weighted graph for v1 (graph-builder UI is a future task —
// see docs/Phases.md Phase 7 remaining scope).
const EXAMPLE_WEIGHTED_GRAPH: Record<string, [number, number][]> = {
  "0": [[1, 1], [2, 4]],
  "1": [[0, 1], [2, 2], [3, 4]],
  "2": [[0, 4], [1, 2]],
  "3": [[1, 4]],
};

export default function DijkstraLabPage() {
  const [startNode, setStartNode] = useState(0);
  const [data, setData] = useState<WeightedGraphExecuteResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRun() {
    setError(null);
    setLoading(true);
    try {
      const result = await executeWeightedGraphAlgorithm("dijkstra", EXAMPLE_WEIGHTED_GRAPH, startNode);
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
        Dijkstra&apos;s Algorithm — Algorithm Lab
      </h1>
      <p className="text-text-secondary text-sm mb-6 font-body">
        Watch shortest-path distances get computed and refined (&quot;relaxed&quot;)
        as Dijkstra explores the graph, always picking the closest unsettled
        node next.
      </p>

      <div className="flex gap-3 mb-6 items-center">
        <label className="text-sm text-text-secondary">Start node:</label>
        <select
          value={startNode}
          onChange={(e) => setStartNode(Number(e.target.value))}
          className="rounded-md bg-bg-secondary border border-border px-3 py-2 text-text-primary text-sm"
        >
          {Object.keys(EXAMPLE_WEIGHTED_GRAPH).map((id) => (
            <option key={id} value={id}>{id}</option>
          ))}
        </select>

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
          <WeightedGraphVisualizer trace={data.trace} adjacency={EXAMPLE_WEIGHTED_GRAPH} />
          <p className="text-text-secondary text-xs mt-4 font-mono text-center">
            {data.trace.length} steps · {data.execution_time_ms}ms execution time
          </p>
        </>
      )}
    </main>
  );
}
