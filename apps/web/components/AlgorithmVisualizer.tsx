"use client";

import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import { Play, Pause, SkipBack, SkipForward, RotateCcw } from "lucide-react";
import type { TraceStep } from "@/lib/api";
import PromptLine from "@/components/ui/PromptLine";
import Button from "@/components/ui/Button";

interface AlgorithmVisualizerProps {
  trace: TraceStep[];
  initialValues: number[];
}

// Colors sourced from docs/Design.md ("Lab Notebook + REPL Trace" system)
const COLOR_DEFAULT = "bg-paper2";
const COLOR_ACTIVE = "bg-signal"; // compare/active elements
const COLOR_CHANGED = "bg-wire"; // swap/merge — transient state
const COLOR_DONE = "bg-moss"; // final sorted state

export default function AlgorithmVisualizer({
  trace,
  initialValues,
}: AlgorithmVisualizerProps) {
  const [stepIndex, setStepIndex] = useState(0);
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
    <div className="w-full rounded-md border border-rule bg-ink p-6">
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
            <span className="text-xs text-ink font-mono font-semibold mb-1">
              {value}
            </span>
          </motion.div>
        ))}
      </div>

      {/* Status line — REPL style */}
      <PromptLine>
        {isFinished
          ? "done — final sorted state"
          : currentStep
          ? `step ${stepIndex}/${totalSteps} — ${currentStep.action} at [${currentStep.indices.join(", ")}]`
          : "ready — press play to start"}
      </PromptLine>

      {/* Controls */}
      <div className="flex items-center justify-center gap-3">
        <button
          onClick={() => {
            setStepIndex(0);
            setIsPlaying(false);
          }}
          className="p-2 rounded-sm hover:bg-paper text-fog hover:text-chalk transition-colors"
          aria-label="Reset"
        >
          <RotateCcw size={18} />
        </button>
        <button
          onClick={() => setStepIndex((s) => Math.max(0, s - 1))}
          className="p-2 rounded-sm hover:bg-paper text-fog hover:text-chalk transition-colors"
          aria-label="Step back"
        >
          <SkipBack size={18} />
        </button>
        <Button
          variant="primary"
          onClick={() => setIsPlaying((p) => !p)}
          aria-label={isPlaying ? "Pause" : "Play"}
          className="p-3 !px-3"
        >
          {isPlaying ? <Pause size={18} /> : <Play size={18} />}
        </Button>
        <button
          onClick={() => setStepIndex((s) => Math.min(totalSteps, s + 1))}
          className="p-2 rounded-sm hover:bg-paper text-fog hover:text-chalk transition-colors"
          aria-label="Step forward"
        >
          <SkipForward size={18} />
        </button>

        <div className="flex items-center gap-2 ml-4">
          <label className="text-xs text-fog font-mono uppercase">Speed</label>
          <input
            type="range"
            min={100}
            max={1200}
            step={100}
            value={1300 - speedMs}
            onChange={(e) => setSpeedMs(1300 - Number(e.target.value))}
            className="accent-signal"
          />
        </div>
      </div>
    </div>
  );
}
