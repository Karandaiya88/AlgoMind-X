"use client";

import { useEffect, useMemo, useState } from "react";
import { Play, Pause, SkipBack, SkipForward, RotateCcw } from "lucide-react";
import type { KnapsackTraceStep } from "@/lib/knapsackApi";

interface KnapsackVisualizerProps {
  trace: KnapsackTraceStep[];
  weights: number[];
  values: number[];
  capacity: number;
  maxValue: number;
  selectedItems: number[];
}

const COLOR_INCLUDE = "#22C55E"; // --success
const COLOR_EXCLUDE = "#3B82F6"; // --info
const COLOR_SKIP = "#5A6472"; // --text-disabled
const COLOR_CURRENT_RING = "#6366F1"; // --accent-primary

export default function KnapsackVisualizer({
  trace,
  weights,
  values,
  capacity,
  maxValue,
  selectedItems,
}: KnapsackVisualizerProps) {
  const [stepIndex, setStepIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speedMs, setSpeedMs] = useState(60); // DP tables have many cells — fast default

  const totalSteps = trace.length;
  const isFinished = stepIndex >= totalSteps;

  useEffect(() => {
    if (!isPlaying) return;
    if (stepIndex >= totalSteps) {
      setIsPlaying(false);
      return;
    }
    const timer = setTimeout(() => setStepIndex((s) => s + 1), speedMs);
    return () => clearTimeout(timer);
  }, [isPlaying, stepIndex, totalSteps, speedMs]);

  // Build a table of filled-so-far values, keyed by [item_index][capacity]
  const filledTable = useMemo(() => {
    const table: Record<number, Record<number, { value: number; decision: string }>> = {};
    for (let i = 0; i < stepIndex; i++) {
      const t = trace[i];
      if (!table[t.item_index]) table[t.item_index] = {};
      table[t.item_index][t.capacity] = { value: t.value, decision: t.decision };
    }
    return table;
  }, [trace, stepIndex]);

  const currentStep = stepIndex === 0 ? null : trace[stepIndex - 1];

  function cellColor(decision: string | undefined): string {
    if (decision === "include") return COLOR_INCLUDE;
    if (decision === "exclude") return COLOR_EXCLUDE;
    if (decision === "skip_too_heavy") return COLOR_SKIP;
    return "transparent";
  }

  return (
    <div className="w-full rounded-lg border border-border bg-bg-primary p-6 overflow-x-auto">
      <table className="border-collapse mx-auto">
        <thead>
          <tr>
            <th className="text-xs text-text-secondary font-mono p-1">item \ cap</th>
            {Array.from({ length: capacity + 1 }, (_, c) => (
              <th key={c} className="text-xs text-text-secondary font-mono p-1 w-8">
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {weights.map((w, itemIdx) => (
            <tr key={itemIdx}>
              <td className="text-xs text-text-secondary font-mono p-1 whitespace-nowrap">
                item {itemIdx} (w={w}, v={values[itemIdx]})
              </td>
              {Array.from({ length: capacity + 1 }, (_, c) => {
                const cell = filledTable[itemIdx]?.[c];
                const isCurrent =
                  currentStep?.item_index === itemIdx && currentStep?.capacity === c;
                return (
                  <td
                    key={c}
                    className="w-8 h-8 text-center text-xs font-mono border border-border"
                    style={{
                      backgroundColor: cell ? `${cellColor(cell.decision)}33` : "transparent",
                      boxShadow: isCurrent ? `inset 0 0 0 2px ${COLOR_CURRENT_RING}` : "none",
                      color: "#F5F7FA",
                    }}
                  >
                    {cell ? cell.value : ""}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>

      <div className="text-center text-text-secondary text-sm font-body my-4 h-5">
        {isFinished
          ? `Done — Max value: ${maxValue} · Selected items: [${selectedItems.join(", ")}]`
          : currentStep
          ? `Step ${stepIndex}/${totalSteps} — item ${currentStep.item_index}, capacity ${currentStep.capacity}: ${currentStep.decision.replace(/_/g, " ")}`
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
        <button
          onClick={() => setStepIndex(totalSteps)}
          className="text-xs text-text-secondary hover:text-text-primary underline ml-2"
        >
          Skip to end
        </button>
        <div className="flex items-center gap-2 ml-4">
          <label className="text-xs text-text-secondary font-body">Speed</label>
          <input
            type="range" min={20} max={300} step={20}
            value={320 - speedMs}
            onChange={(e) => setSpeedMs(320 - Number(e.target.value))}
            className="accent-accent-primary"
          />
        </div>
      </div>

      <div className="flex justify-center gap-4 mt-4 text-xs text-text-secondary font-body">
        <span className="flex items-center gap-1"><span className="w-3 h-3 rounded-sm" style={{ backgroundColor: `${COLOR_INCLUDE}33` }} /> include</span>
        <span className="flex items-center gap-1"><span className="w-3 h-3 rounded-sm" style={{ backgroundColor: `${COLOR_EXCLUDE}33` }} /> exclude</span>
        <span className="flex items-center gap-1"><span className="w-3 h-3 rounded-sm" style={{ backgroundColor: `${COLOR_SKIP}33` }} /> too heavy</span>
      </div>
    </div>
  );
}
