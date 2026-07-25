"use client";

import { useEffect, useMemo, useState } from "react";
import { Play, Pause, SkipBack, SkipForward, RotateCcw } from "lucide-react";
import type { NQueensTraceStep } from "@/lib/nQueensApi";

interface NQueensVisualizerProps {
  trace: NQueensTraceStep[];
  n: number;
  solutionCount: number;
}

const CELL_LIGHT = "#1A1F2B"; // --bg-tertiary
const CELL_DARK = "#12161F"; // --bg-secondary
const CELL_PLACING = "#6366F1"; // --accent-primary — just placed this step
const CELL_BACKTRACK = "#EF4444"; // --error — just removed this step

export default function NQueensVisualizer({ trace, n, solutionCount }: NQueensVisualizerProps) {
  const [stepIndex, setStepIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speedMs, setSpeedMs] = useState(300);

  const totalSteps = trace.length;
  const isFinished = stepIndex >= totalSteps;
  const currentStep = stepIndex === 0 ? null : trace[stepIndex - 1];
  const board = currentStep ? currentStep.board : Array(n).fill(-1);

  useEffect(() => {
    if (!isPlaying) return;
    if (stepIndex >= totalSteps) {
      setIsPlaying(false);
      return;
    }
    const timer = setTimeout(() => setStepIndex((s) => s + 1), speedMs);
    return () => clearTimeout(timer);
  }, [isPlaying, stepIndex, totalSteps, speedMs]);

  const cellSize = useMemo(() => Math.min(360 / Math.max(n, 1), 48), [n]);

  function cellBg(row: number, col: number): string {
    return (row + col) % 2 === 0 ? CELL_LIGHT : CELL_DARK;
  }

  return (
    <div className="w-full rounded-lg border border-border bg-bg-primary p-6">
      <div
        className="mx-auto grid border border-border"
        style={{
          gridTemplateColumns: `repeat(${n}, ${cellSize}px)`,
          gridTemplateRows: `repeat(${n}, ${cellSize}px)`,
          width: cellSize * n,
        }}
      >
        {Array.from({ length: n }, (_, row) =>
          Array.from({ length: n }, (_, col) => {
            const hasQueen = board[row] === col;
            const isHighlight =
              currentStep?.row === row &&
              (currentStep.col === col || (currentStep.action === "backtrack" && board[row] !== col));
            let bg = cellBg(row, col);
            if (isHighlight && currentStep?.action === "place") bg = CELL_PLACING;
            if (isHighlight && currentStep?.action === "backtrack") bg = CELL_BACKTRACK;

            return (
              <div
                key={`${row}-${col}`}
                className="flex items-center justify-center text-lg"
                style={{ backgroundColor: bg, width: cellSize, height: cellSize }}
              >
                {hasQueen && <span style={{ color: "#F5F7FA" }}>♛</span>}
              </div>
            );
          })
        )}
      </div>

      <div className="text-center text-text-secondary text-sm font-body my-4 h-5">
        {isFinished
          ? solutionCount > 0
            ? `Done — ${solutionCount} solution${solutionCount > 1 ? "s" : ""} found`
            : `Done — no valid solution exists for N=${n}`
          : currentStep
          ? `Step ${stepIndex}/${totalSteps} — ${currentStep.action.replace("_", " ")} at row ${currentStep.row}${currentStep.col !== null ? `, col ${currentStep.col}` : ""}`
          : "Ready — press play to start"}
      </div>

      <div className="flex items-center justify-center gap-3">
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
        <div className="flex items-center gap-2 ml-4">
          <label className="text-xs text-text-secondary font-body">Speed</label>
          <input
            type="range" min={50} max={800} step={50}
            value={850 - speedMs}
            onChange={(e) => setSpeedMs(850 - Number(e.target.value))}
            className="accent-accent-primary"
          />
        </div>
      </div>
    </div>
  );
}
