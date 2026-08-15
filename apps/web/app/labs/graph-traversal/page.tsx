"use client";

import { useState } from "react";
import { executeGraphAlgorithm, type GraphExecuteResponse } from "@/lib/graphApi";
import GraphVisualizer from "@/components/GraphVisualizer";
import TopBar from "@/components/ui/TopBar";
import ComplexityBadge from "@/components/ui/ComplexityBadge";

// A small fixed example graph for v1 — a full graph-builder UI is a
// separate future task (see docs/Phases.md Phase 7 remaining scope).
const EXAMPLE_GRAPH: Record<string, number[]> = {
  "0": [1, 2],
  "1": [0, 3],
  "2": [0, 4],
  "3": [1],
  "4": [2, 5],
  "5": [4],
};

export default function GraphTraversalLabPage() {
  const [algorithm, setAlgorithm] = useState<"bfs" | "dfs">("bfs");
  const [startNode, setStartNode] = useState(0);
  const [data, setData] = useState<GraphExecuteResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRun() {
    setError(null);
    setLoading(true);
    try {
      const result = await executeGraphAlgorithm(algorithm, EXAMPLE_GRAPH, startNode);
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
        <h1 className="font-display text-2xl text-chalk">BFS / DFS</h1>
        <ComplexityBadge notation="O(V + E)" />
      </div>
      <p className="text-fog text-sm mb-6 font-body">
        Compare Breadth-First and Depth-First traversal on the same example
        graph. Notice how BFS explores level by level while DFS goes deep
        first.
      </p>

      <div className="flex flex-wrap gap-3 mb-6 items-center">
        <select
          value={algorithm}
          onChange={(e) => setAlgorithm(e.target.value as "bfs" | "dfs")}
          className="rounded-md bg-paper border border-rule px-3 py-2 text-chalk text-sm"
        >
          <option value="bfs">BFS (Breadth-First Search)</option>
          <option value="dfs">DFS (Depth-First Search)</option>
        </select>

        <label className="text-sm text-fog">Start node:</label>
        <select
          value={startNode}
          onChange={(e) => setStartNode(Number(e.target.value))}
          className="rounded-md bg-paper border border-rule px-3 py-2 text-chalk text-sm"
        >
          {Object.keys(EXAMPLE_GRAPH).map((id) => (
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
          <GraphVisualizer trace={data.trace} adjacency={EXAMPLE_GRAPH} />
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
