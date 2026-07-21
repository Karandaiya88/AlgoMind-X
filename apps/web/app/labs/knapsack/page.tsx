"use client";

import { useState } from "react";
import { executeKnapsack, type KnapsackExecuteResponse } from "@/lib/knapsackApi";
import KnapsackVisualizer from "@/components/KnapsackVisualizer";

const DEFAULT_WEIGHTS = "1, 3, 4, 5";
const DEFAULT_VALUES = "1, 4, 5, 7";
const DEFAULT_CAPACITY = "7";

export default function KnapsackLabPage() {
  const [weightsText, setWeightsText] = useState(DEFAULT_WEIGHTS);
  const [valuesText, setValuesText] = useState(DEFAULT_VALUES);
  const [capacityText, setCapacityText] = useState(DEFAULT_CAPACITY);
  const [data, setData] = useState<KnapsackExecuteResponse | null>(null);
  const [inputSnapshot, setInputSnapshot] = useState<{ weights: number[]; values: number[]; capacity: number } | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRun() {
    setError(null);
    const weights = weightsText.split(",").map((v) => parseInt(v.trim(), 10));
    const values = valuesText.split(",").map((v) => parseInt(v.trim(), 10));
    const capacity = parseInt(capacityText.trim(), 10);

    if (weights.length !== values.length || weights.some(Number.isNaN) || values.some(Number.isNaN)) {
      setError("Weights and values must be the same length and valid numbers.");
      return;
    }
    if (Number.isNaN(capacity) || capacity < 0) {
      setError("Capacity must be a non-negative number.");
      return;
    }

    setLoading(true);
    try {
      const result = await executeKnapsack(weights, values, capacity);
      setData(result);
      setInputSnapshot({ weights, values, capacity });
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen px-6 py-12 max-w-4xl mx-auto">
      <h1 className="font-heading text-2xl font-bold text-text-primary mb-2">
        0/1 Knapsack — Algorithm Lab
      </h1>
      <p className="text-text-secondary text-sm mb-6 font-body">
        Watch the DP table fill in, cell by cell — each cell shows the best
        value achievable with the items considered so far and the capacity
        at that column.
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-6">
        <div>
          <label className="text-xs text-text-secondary block mb-1">Weights</label>
          <input
            value={weightsText}
            onChange={(e) => setWeightsText(e.target.value)}
            className="w-full rounded-md bg-bg-secondary border border-border px-3 py-2 text-text-primary font-mono text-sm"
          />
        </div>
        <div>
          <label className="text-xs text-text-secondary block mb-1">Values</label>
          <input
            value={valuesText}
            onChange={(e) => setValuesText(e.target.value)}
            className="w-full rounded-md bg-bg-secondary border border-border px-3 py-2 text-text-primary font-mono text-sm"
          />
        </div>
        <div>
          <label className="text-xs text-text-secondary block mb-1">Capacity</label>
          <input
            value={capacityText}
            onChange={(e) => setCapacityText(e.target.value)}
            className="w-full rounded-md bg-bg-secondary border border-border px-3 py-2 text-text-primary font-mono text-sm"
          />
        </div>
      </div>

      <button
        onClick={handleRun}
        disabled={loading}
        className="rounded-md bg-accent-primary hover:bg-accent-primary-hover disabled:opacity-50 text-white px-5 py-2 text-sm font-body mb-6"
      >
        {loading ? "Running..." : "Run"}
      </button>

      {error && <p className="text-error text-sm mb-4 font-body">{error}</p>}

      {data && inputSnapshot && (
        <>
          <KnapsackVisualizer
            trace={data.trace}
            weights={inputSnapshot.weights}
            values={inputSnapshot.values}
            capacity={inputSnapshot.capacity}
            maxValue={data.max_value}
            selectedItems={data.selected_items}
          />
          <p className="text-text-secondary text-xs mt-4 font-mono text-center">
            {data.trace.length} cells filled · {data.execution_time_ms}ms execution time
          </p>
        </>
      )}
    </main>
  );
}
