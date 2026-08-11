"use client";

import { useState } from "react";
import { runBenchmark, type BenchmarkRunResponse } from "@/lib/benchmarkApi";
import { downloadBenchmarkReport } from "@/lib/reportApi";
import BenchmarkChart from "@/components/BenchmarkChart";
import TopBar from "@/components/ui/TopBar";

const ALGORITHM_OPTIONS = [
  { id: "quick-sort", label: "Quick Sort" },
  { id: "merge-sort", label: "Merge Sort" },
];

function generateArray(size: number, distribution: "random" | "sorted" | "reverse"): number[] {
  const arr = Array.from({ length: size }, (_, i) => i + 1);
  if (distribution === "random") {
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
  } else if (distribution === "reverse") {
    arr.reverse();
  }
  return arr;
}

export default function BenchmarkLabPage() {
  const [selected, setSelected] = useState<string[]>(["quick-sort", "merge-sort"]);
  const [size, setSize] = useState(1000);
  const [distribution, setDistribution] = useState<"random" | "sorted" | "reverse">("random");
  const [data, setData] = useState<BenchmarkRunResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [downloadingReport, setDownloadingReport] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function toggleAlgorithm(id: string) {
    setSelected((prev) =>
      prev.includes(id) ? prev.filter((a) => a !== id) : [...prev, id]
    );
  }

  async function handleRun() {
    setError(null);
    if (selected.length < 2) {
      setError("Select at least 2 algorithms to compare.");
      return;
    }

    setLoading(true);
    try {
      const values = generateArray(size, distribution);
      const result = await runBenchmark(selected, values);
      setData(result);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  async function handleDownloadReport() {
    if (!data) return;
    setDownloadingReport(true);
    setError(null);
    try {
      await downloadBenchmarkReport(data.input_size, data.results);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Report download failed.");
    } finally {
      setDownloadingReport(false);
    }
  }

  return (
    <>
      <TopBar />
      <main className="min-h-screen px-6 py-12 max-w-4xl mx-auto">
      <h1 className="font-display text-2xl text-chalk mb-2">
        Benchmark Engine
      </h1>
      <p className="text-fog text-sm mb-6 font-body">
        The PRD&apos;s canonical scenario: sort a generated dataset with
        multiple algorithms and compare real execution time, peak memory,
        and comparison count. Try a &quot;sorted&quot; distribution to see
        Quick Sort&apos;s worst-case behavior show up in the numbers.
      </p>

      <div className="flex flex-wrap gap-4 mb-6 items-end">
        <div>
          <label className="text-xs text-fog block mb-1">Algorithms</label>
          <div className="flex gap-2">
            {ALGORITHM_OPTIONS.map((opt) => (
              <button
                key={opt.id}
                onClick={() => toggleAlgorithm(opt.id)}
                className={`px-3 py-2 rounded-md text-sm border ${
                  selected.includes(opt.id)
                    ? "bg-signal border-signal text-ink font-semibold"
                    : "bg-paper border-rule text-fog"
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="text-xs text-fog block mb-1">Input size</label>
          <select
            value={size}
            onChange={(e) => setSize(Number(e.target.value))}
            className="rounded-md bg-paper border border-rule px-3 py-2 text-chalk text-sm"
          >
            <option value={100}>100</option>
            <option value={1000}>1,000</option>
            <option value={10000}>10,000</option>
            <option value={50000}>50,000</option>
          </select>
        </div>

        <div>
          <label className="text-xs text-fog block mb-1">Distribution</label>
          <select
            value={distribution}
            onChange={(e) => setDistribution(e.target.value as "random" | "sorted" | "reverse")}
            className="rounded-md bg-paper border border-rule px-3 py-2 text-chalk text-sm"
          >
            <option value="random">Random</option>
            <option value="sorted">Already sorted (worst case for Quick Sort)</option>
            <option value="reverse">Reverse sorted</option>
          </select>
        </div>

        <button
          onClick={handleRun}
          disabled={loading}
          className="rounded-md bg-signal hover:bg-signal-bright disabled:opacity-50 text-ink font-semibold px-5 py-2 text-sm font-body"
        >
          {loading ? "Running..." : "Run Benchmark"}
        </button>
      </div>

      {error && <p className="text-brick text-sm mb-4 font-body">{error}</p>}

      {data && (
        <>
          <BenchmarkChart results={data.results} />
          <div className="flex items-center justify-between mt-4">
            <p className="text-fog text-xs font-mono">
              Input size: {data.input_size} · Status: {data.status}
              {data.saved ? (
                <span className="text-moss"> · Saved to history</span>
              ) : (
                <span>
                  {" "}
                  ·{" "}
                  <a href="/login" className="text-signal hover:text-signal-bright">
                    Sign in
                  </a>{" "}
                  to save this run
                </span>
              )}
            </p>
            <button
              onClick={handleDownloadReport}
              disabled={downloadingReport}
              className="rounded-md border border-rule hover:bg-paper2 disabled:opacity-50 text-chalk px-4 py-1.5 text-xs font-body"
            >
              {downloadingReport ? "Generating..." : "Download Report (PDF)"}
            </button>
          </div>
        </>
      )}
    </main>
    </>
  );
}
