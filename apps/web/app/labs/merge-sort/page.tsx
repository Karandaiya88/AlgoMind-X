"use client";

import { useState } from "react";
import { executeAlgorithm, type ExecuteResponse } from "@/lib/api";
import AlgorithmVisualizer from "@/components/AlgorithmVisualizer";
import TopBar from "@/components/ui/TopBar";
import ComplexityBadge from "@/components/ui/ComplexityBadge";

const DEFAULT_INPUT = "5, 3, 8, 1, 9, 2, 7";

export default function MergeSortLabPage() {
  const [inputText, setInputText] = useState(DEFAULT_INPUT);
  const [values, setValues] = useState<number[]>(
    DEFAULT_INPUT.split(",").map((v) => parseInt(v.trim(), 10))
  );
  const [data, setData] = useState<ExecuteResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRun() {
    setError(null);
    const parsed = inputText
      .split(",")
      .map((v) => parseInt(v.trim(), 10))
      .filter((v) => !Number.isNaN(v));

    if (parsed.length === 0) {
      setError("Enter at least one number, comma-separated.");
      return;
    }

    setLoading(true);
    try {
      const result = await executeAlgorithm("merge-sort", parsed);
      setValues(parsed);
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
          <h1 className="font-display text-2xl text-chalk">Merge Sort</h1>
          <ComplexityBadge notation="O(n log n)" />
        </div>
        <p className="text-fog text-sm mb-6 font-body">
        Enter comma-separated numbers and watch Merge Sort execute step by
        step. Unlike Quick Sort, notice how its runtime stays consistent
        regardless of the input order — no worst-case surprises.
      </p>

      <div className="flex flex-wrap gap-3 mb-6">
        <input
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          className="flex-1 rounded-md bg-paper border border-rule px-3 py-2 text-chalk font-mono text-sm focus:outline-none focus:ring-1 focus:ring-signal"
          placeholder="5, 3, 8, 1, 9"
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
          <AlgorithmVisualizer trace={data.trace} initialValues={values} />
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
