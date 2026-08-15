"use client";

import { useState } from "react";
import { executeWeightedGraphAlgorithm, type WeightedGraphExecuteResponse } from "@/lib/weightedGraphApi";
import WeightedGraphVisualizer from "@/components/WeightedGraphVisualizer";
import TopBar from "@/components/ui/TopBar";
import ComplexityBadge from "@/components/ui/ComplexityBadge";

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
    <>
      <TopBar />
      <main className="min-h-screen px-6 py-12 max-w-3xl mx-auto">
      <div className="flex items-center gap-3 mb-2">
        <h1 className="font-display text-2xl text-chalk">Dijkstra&apos;s Algorithm</h1>
        <ComplexityBadge notation="O((V+E) log V)" />
      </div>
      <p className="text-fog text-sm mb-6 font-body">
        Watch shortest-path distances get computed and refined (&quot;relaxed&quot;)
        as Dijkstra explores the graph, always picking the closest unsettled
        node next.
      </p>

      <div className="flex flex-wrap gap-3 mb-6 items-center">
        <label className="text-sm text-fog">Start node:</label>
        <select
          value={startNode}
          onChange={(e) => setStartNode(Number(e.target.value))}
          className="rounded-md bg-paper border border-rule px-3 py-2 text-chalk text-sm"
        >
          {Object.keys(EXAMPLE_WEIGHTED_GRAPH).map((id) => (
            <option key={id} value={id}>{id}</option>
          ))}
        </select>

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
          <WeightedGraphVisualizer trace={data.trace} adjacency={EXAMPLE_WEIGHTED_GRAPH} />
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
