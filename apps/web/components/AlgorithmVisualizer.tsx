"use client";

import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import { Play, Pause, SkipBack, SkipForward, RotateCcw } from "lucide-react";
import type { TraceStep } from "@/lib/api";

interface AlgorithmVisualizerProps {
  trace: TraceStep[];
  initialValues: number[];
}

// Colors sourced from docs/Design.md Section 6.4 (Algorithm Visualizer Canvas)
const COLOR_DEFAULT = "bg-accent-secondary/40";
const COLOR_ACTIVE = "bg-accent-primary"; // compare/active elements
const COLOR_CHANGED = "bg-warning"; // swap/merge — transient state
const COLOR_DONE = "bg-success"; // final sorted state

export default function AlgorithmVisualizer({
  trace,
  initialValues,
}: AlgorithmVisualizerProps) {
  const [stepIndex, setStepIndex] = useState(0); // 0 = initial state, before any trace step
  const [isPlaying, setIsPlaying] = useState(false);
  const [speedMs, setSpeedMs] = useState(500);

  const totalSteps = trace.length;
  const currentStep: TraceStep | null =
    stepIndex === 0 ? null : trace[stepIndex - 1];
  const currentState: number[] = currentStep ? currentStep.state : initialValues;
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

  const maxValue = useMemo(
    () => Math.max(...initialValues, 1),
    [initialValues]
  );

  function barColor(index: number): string {
    if (isFinished) return COLOR_DONE;
    if (!currentStep) return COLOR_DEFAULT;
    if (currentStep.indices.includes(index)) {
      return currentStep.action === "compare" ? COLOR_ACTIVE : COLOR_CHANGED;
    }
    return COLOR_DEFAULT;
  }

  return (
    <div className="w-full rounded-lg border border-border bg-bg-primary p-6">
      {/* Canvas */}
      <div className="flex items-end justify-center gap-1.5 h-64 mb-6">
        {currentState.map((value, index) => (
          <motion.div
            key={index}
            layout
            transition={{ duration: 0.25, ease: "easeOut" }}
            className={`w-8 rounded-t-sm ${barColor(index)} flex items-end justify-center`}
            style={{ height: `${(value / maxValue) * 100}%` }}
          >
            <span className="text-xs text-text-primary font-mono mb-1">
              {value}
            </span>
          </motion.div>
        ))}
      </div>

      {/* Status line */}
      <div className="text-center text-text-secondary text-sm font-body mb-4 h-5">
        {isFinished
          ? "Done — final sorted state"
          : currentStep
          ? `Step ${stepIndex}/${totalSteps} — ${currentStep.action} at [${currentStep.indices.join(", ")}]`
          : "Ready — press play to start"}
      </div>

      {/* Controls */}
      <div className="flex items-center justify-center gap-3">
        <button
          onClick={() => {
            setStepIndex(0);
            setIsPlaying(false);
          }}
          className="p-2 rounded-md hover:bg-bg-tertiary text-text-secondary"
          aria-label="Reset"
        >
          <RotateCcw size={18} />
        </button>
        <button
          onClick={() => setStepIndex((s) => Math.max(0, s - 1))}
          className="p-2 rounded-md hover:bg-bg-tertiary text-text-secondary"
          aria-label="Step back"
        >
          <SkipBack size={18} />
        </button>
        <button
          onClick={() => setIsPlaying((p) => !p)}
          className="p-3 rounded-md bg-accent-primary hover:bg-accent-primary-hover text-white"
          aria-label={isPlaying ? "Pause" : "Play"}
        >
          {isPlaying ? <Pause size={18} /> : <Play size={18} />}
        </button>
        <button
          onClick={() => setStepIndex((s) => Math.min(totalSteps, s + 1))}
          className="p-2 rounded-md hover:bg-bg-tertiary text-text-secondary"
          aria-label="Step forward"
        >
          <SkipForward size={18} />
        </button>

        <div className="flex items-center gap-2 ml-4">
          <label className="text-xs text-text-secondary font-body">Speed</label>
          <input
            type="range"
            min={100}
            max={1200}
            step={100}
            value={1300 - speedMs}
            onChange={(e) => setSpeedMs(1300 - Number(e.target.value))}
            className="accent-accent-primary"
          />
        </div>
      </div>
    </div>
  );
}
