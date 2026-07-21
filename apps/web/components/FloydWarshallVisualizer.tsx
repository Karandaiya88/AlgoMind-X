"use client";

import { useEffect, useMemo, useState } from "react";
import { Play, Pause, SkipBack, SkipForward, RotateCcw } from "lucide-react";
import type { FloydWarshallTraceStep } from "@/lib/floydWarshallApi";

interface FloydWarshallVisualizerProps {
  trace: FloydWarshallTraceStep[];
  nodeIds: number[];
  hasNegativeCycle: boolean;
}

const COLOR_UPDATED = "#F59E0B"; // --warning — cell improved this step
const COLOR_CURRENT_RING = "#6366F1";

export default function FloydWarshallVisualizer({
  trace,
  nodeIds,
  hasNegativeCycle,
}: FloydWarshallVisualizerProps) {
  const [stepIndex, setStepIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speedMs, setSpeedMs] = useState(40); // n^3 steps — fast default

  const totalSteps = trace.length;
  const isFinished = stepIndex >= totalSteps;
  const n = nodeIds.length;

  useEffect(() => {
    if (!isPlaying) return;
    if (stepIndex >= totalSteps) {
      setIsPlaying(false);
      return;
    }
    const timer = setTimeout(() => setStepIndex((s) => s + 1), speedMs);
    return () => clearTimeout(timer);
  }, [isPlaying, stepIndex, totalSteps, speedMs]);

  const currentStep = stepIndex === 0 ? null : trace[stepIndex - 1];

  // Reconstruct the matrix state at stepIndex by replaying updates.
  const matrix = useMemo(() => {
    const m: (number | null)[][] = Array.from({ length: n }, () => Array(n).fill(null));
    for (let idx = 0; idx < n; idx++) m[idx][idx] = 0;
    for (let s = 0; s < stepIndex; s++) {
      const t = trace[s];
      if (t.updated) m[t.i][t.j] = t.value;
    }
    return m;
  }, [trace, stepIndex, n]);

  // Track which cell was just updated this exact step (for highlight color).
  const justUpdated = currentStep?.updated
    ? { i: currentStep.i, j: currentStep.j }
    : null;

  return (
    <div className="w-full rounded-lg border border-border bg-bg-primary p-6 overflow-x-auto">
      {hasNegativeCycle && (
        <p className="text-warning text-xs font-body mb-3 text-center">
          ⚠ Negative cycle detected — shortest paths through affected nodes are undefined.
        </p>
      )}

      <table className="border-collapse mx-auto">
        <thead>
          <tr>
            <th className="text-xs text-text-secondary font-mono p-1">i \ j</th>
            {nodeIds.map((id) => (
              <th key={id} className="text-xs text-text-secondary font-mono p-1 w-10">{id}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {nodeIds.map((rowId, i) => (
            <tr key={rowId}>
              <td className="text-xs text-text-secondary font-mono p-1">{rowId}</td>
              {nodeIds.map((colId, j) => {
                const isCurrent = currentStep?.i === i && currentStep?.j === j;
                const isJustUpdated = justUpdated?.i === i && justUpdated?.j === j;
                return (
                  <td
                    key={colId}
                    className="w-10 h-10 text-center text-xs font-mono border border-border"
                    style={{
                      backgroundColor: isJustUpdated ? `${COLOR_UPDATED}44` : "transparent",
                      boxShadow: isCurrent ? `inset 0 0 0 2px ${COLOR_CURRENT_RING}` : "none",
                      color: "#F5F7FA",
                    }}
                  >
                    {matrix[i][j] === null ? "∞" : matrix[i][j]}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>

      <div className="text-center text-text-secondary text-sm font-body my-4 h-5">
        {isFinished
          ? "Done — all-pairs shortest distances computed"
          : currentStep
          ? `Step ${stepIndex}/${totalSteps} — via k=${currentStep.k}: checking [${currentStep.i}][${currentStep.j}] ${currentStep.updated ? "→ improved" : "→ no change"}`
          : "Ready — press play to start"}
      </div>

      <div className="flex items-center justify-center gap-3 flex-wrap">
        <button onClick={() => { setStepIndex(0); setIsPlaying(false); }} className="p-2 rounded-md hover:bg-bg-tertiary text-text-secondary" aria-label="Reset">
          <RotateCcw size={18} />
        </button>
        <button onClick={() => setStepIndex((s) => Math.max(0, s - 1))} className="p-2 rounded-md hover:bg-bg-tertiary text-text-secondary" aria-label="Step back">
          <SkipBack size={18} />
        </button>
        <button onClick={() => setIsPlaying((p) => !p)} className="p-3 rounded-md bg-accent-primary hover:bg-accent-primary-hover text-white" aria-label={isPlaying ? "Pause" : "Play"}>
          {isPlaying ? <Pause size={18} /> : <Play size={18} />}
        </button>
        <button onClick={() => setStepIndex((s) => Math.min(totalSteps, s + 1))} className="p-2 rounded-md hover:bg-bg-tertiary text-text-secondary" aria-label="Step forward">
          <SkipForward size={18} />
        </button>
        <button onClick={() => setStepIndex(totalSteps)} className="text-xs text-text-secondary hover:text-text-primary underline ml-2">
          Skip to end
        </button>
        <div className="flex items-center gap-2 ml-4">
          <label className="text-xs text-text-secondary font-body">Speed</label>
          <input
            type="range" min={10} max={200} step={10}
            value={210 - speedMs}
            onChange={(e) => setSpeedMs(210 - Number(e.target.value))}
            className="accent-accent-primary"
          />
        </div>
      </div>
    </div>
  );
}
