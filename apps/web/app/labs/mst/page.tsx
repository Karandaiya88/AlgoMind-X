"use client";

import { useState } from "react";
import { executeMSTAlgorithm, type MSTExecuteResponse } from "@/lib/mstApi";
import MSTVisualizer from "@/components/MSTVisualizer";
import TopBar from "@/components/ui/TopBar";
import ComplexityBadge from "@/components/ui/ComplexityBadge";

const EXAMPLE_WEIGHTED_GRAPH: Record<string, [number, number][]> = {
  "0": [[1, 1], [2, 4]],
  "1": [[0, 1], [2, 2], [3, 4]],
  "2": [[0, 4], [1, 2]],
  "3": [[1, 4]],
};

export default function MSTLabPage() {
  const [algorithm, setAlgorithm] = useState<"prim" | "kruskal">("prim");
  const [startNode, setStartNode] = useState(0);
  const [data, setData] = useState<MSTExecuteResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRun() {
    setError(null);
    setLoading(true);
    try {
      const result = await executeMSTAlgorithm(
        algorithm,
        EXAMPLE_WEIGHTED_GRAPH,
        algorithm === "prim" ? startNode : undefined
      );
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
        <h1 className="font-display text-2xl text-chalk">Prim / Kruskal</h1>
        <ComplexityBadge notation="O(E log V)" />
      </div>
      <p className="text-fog text-sm mb-6 font-body">
        Compare how Prim grows the MST outward from a start node vs. how
        Kruskal greedily picks the globally cheapest edges. Both should
        reach the same total weight.
      </p>

      <div className="flex gap-3 mb-6 items-center flex-wrap">
        <select
          value={algorithm}
          onChange={(e) => setAlgorithm(e.target.value as "prim" | "kruskal")}
          className="rounded-md bg-paper border border-rule px-3 py-2 text-chalk text-sm"
        >
          <option value="prim">Prim&apos;s Algorithm</option>
          <option value="kruskal">Kruskal&apos;s Algorithm</option>
        </select>

        {algorithm === "prim" && (
          <>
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
          </>
        )}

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
          <MSTVisualizer trace={data.trace} adjacency={EXAMPLE_WEIGHTED_GRAPH} totalWeight={data.total_weight} />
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
