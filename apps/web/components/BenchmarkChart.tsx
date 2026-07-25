"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import type { BenchmarkAlgorithmResult } from "@/lib/benchmarkApi";

interface BenchmarkChartProps {
  results: BenchmarkAlgorithmResult[];
}

// Sorting category color from docs/Design.md Section 2.4 — all benchmarked
// algorithms here are sorting algorithms in v1.
const BAR_COLOR = "#6366F1";

export default function BenchmarkChart({ results }: BenchmarkChartProps) {
  const timeData = results.map((r) => ({
    name: r.algorithm_id,
    "Time (ms)": Number(r.time_ms.toFixed(3)),
  }));
  const memoryData = results.map((r) => ({
    name: r.algorithm_id,
    "Memory (KB)": Number(r.memory_kb.toFixed(2)),
  }));
  const comparisonData = results.map((r) => ({
    name: r.algorithm_id,
    Comparisons: r.comparisons,
  }));

  return (
    <div className="w-full rounded-lg border border-border bg-bg-primary p-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <ChartBlock title="Execution Time (ms)" data={timeData} dataKey="Time (ms)" />
        <ChartBlock title="Peak Memory (KB)" data={memoryData} dataKey="Memory (KB)" />
        <ChartBlock title="Comparisons" data={comparisonData} dataKey="Comparisons" />
      </div>

      {/* Results table */}
      <table className="w-full text-sm font-mono mt-8">
        <thead>
          <tr className="border-b border-border text-text-secondary text-xs">
            <th className="text-left py-2">Algorithm</th>
            <th className="text-right py-2">Time (ms)</th>
            <th className="text-right py-2">Memory (KB)</th>
            <th className="text-right py-2">Comparisons</th>
            <th className="text-right py-2">Correct</th>
          </tr>
        </thead>
        <tbody>
          {results.map((r) => (
            <tr key={r.algorithm_id} className="border-b border-border">
              <td className="py-2 text-text-primary">{r.algorithm_id}</td>
              <td className="py-2 text-right text-text-primary">{r.time_ms.toFixed(3)}</td>
              <td className="py-2 text-right text-text-primary">{r.memory_kb.toFixed(2)}</td>
              <td className="py-2 text-right text-text-primary">{r.comparisons}</td>
              <td className="py-2 text-right">
                {r.error ? (
                  <span className="text-error">error</span>
                ) : r.result_correct ? (
                  <span className="text-success">✓</span>
                ) : (
                  <span className="text-error">✗</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function ChartBlock({
  title,
  data,
  dataKey,
}: {
  title: string;
  data: Record<string, string | number>[];
  dataKey: string;
}) {
  return (
    <div>
      <p className="text-xs text-text-secondary font-body mb-2 uppercase tracking-wide">
        {title}
      </p>
      <ResponsiveContainer width="100%" height={180}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#232936" opacity={0.4} />
          <XAxis dataKey="name" tick={{ fill: "#9AA4B2", fontSize: 11 }} />
          <YAxis tick={{ fill: "#9AA4B2", fontSize: 11 }} />
          <Tooltip
            contentStyle={{ backgroundColor: "#1A1F2B", border: "1px solid #232936", borderRadius: 8 }}
            labelStyle={{ color: "#F5F7FA" }}
          />
          <Bar dataKey={dataKey} fill={BAR_COLOR} radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
