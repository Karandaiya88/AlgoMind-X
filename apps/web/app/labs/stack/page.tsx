"use client";

import { useState } from "react";
import { executeAlgorithm, type ExecuteResponse } from "@/lib/api";
import AlgorithmVisualizer from "@/components/AlgorithmVisualizer";

// Encoding matches services/algorithm/stack.py: positive = push(value),
// -1 = pop(), 0 = peek(). Documented inline for the user since it's not
// self-evident from the input box alone.
const DEFAULT_INPUT = "5, 3, 8, -1, 9, 0, 2";

export default function StackLabPage() {
  const [inputText, setInputText] = useState(DEFAULT_INPUT);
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
      setError("Enter at least one operation, comma-separated.");
      return;
    }

    setLoading(true);
    try {
      const result = await executeAlgorithm("stack", parsed);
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
        Stack — Algorithm Lab
      </h1>
      <p className="text-text-secondary text-sm mb-6 font-body">
        Enter a comma-separated operation sequence: a positive number
        pushes that value, <code className="font-mono">-1</code> pops, and{" "}
        <code className="font-mono">0</code> peeks. Bars show the stack
        growing and shrinking as operations run.
      </p>

      <div className="flex gap-3 mb-6">
        <input
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          className="flex-1 rounded-md bg-bg-secondary border border-border px-3 py-2 text-text-primary font-mono text-sm focus:outline-none focus:ring-1 focus:ring-accent-primary"
          placeholder="5, 3, 8, -1, 9, 0, 2"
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
          <AlgorithmVisualizer trace={data.trace} initialValues={[]} />
          <p className="text-text-secondary text-xs mt-4 font-mono text-center">
            {data.trace.length} steps · {data.execution_time_ms}ms execution time
          </p>
        </>
      )}
    </main>
  );
}
