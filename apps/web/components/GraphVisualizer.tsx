"use client";

import { useEffect, useMemo, useState } from "react";
import { Play, Pause, SkipBack, SkipForward, RotateCcw } from "lucide-react";
import type { GraphTraceStep } from "@/lib/graphApi";

interface GraphVisualizerProps {
  trace: GraphTraceStep[];
  adjacency: Record<string, number[]>;
}

const COLOR_DEFAULT = "#232936"; // --border
const COLOR_VISITED = "#22C55E"; // --success
const COLOR_CURRENT = "#6366F1"; // --accent-primary
const COLOR_FRONTIER = "#F59E0B"; // --warning
const EDGE_DEFAULT = "#232936";
const EDGE_EXPLORED = "#6366F1";

export default function GraphVisualizer({
  trace,
  adjacency,
}: GraphVisualizerProps) {
  const [stepIndex, setStepIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speedMs, setSpeedMs] = useState(600);

  const totalSteps = trace.length;
  const currentStep = stepIndex === 0 ? null : trace[stepIndex - 1];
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

  // Circular layout — computed once from node ids.
  const nodeIds = useMemo(() => Object.keys(adjacency).map(Number), [adjacency]);
  const positions = useMemo(() => {
    const radius = 140;
    const center = 180;
    const map = new Map<number, { x: number; y: number }>();
    nodeIds.forEach((id, i) => {
      const angle = (2 * Math.PI * i) / nodeIds.length - Math.PI / 2;
      map.set(id, {
        x: center + radius * Math.cos(angle),
        y: center + radius * Math.sin(angle),
      });
    });
    return map;
  }, [nodeIds]);

  const edges = useMemo(() => {
    const list: [number, number][] = [];
    for (const [from, neighbors] of Object.entries(adjacency)) {
      for (const to of neighbors) {
        if (Number(from) < to) list.push([Number(from), to]); // dedupe undirected pairs
      }
    }
    return list;
  }, [adjacency]);

  // Accumulate visited/explored-edges up to the current step index.
  const visitedUpToNow = useMemo(() => {
    if (!currentStep) return new Set<number>();
    return new Set(currentStep.visited);
  }, [currentStep]);

  const exploredEdges = useMemo(() => {
    const set = new Set<string>();
    for (let i = 0; i < stepIndex; i++) {
      const e = trace[i].edge;
      if (e) set.add(`${Math.min(e[0], e[1])}-${Math.max(e[0], e[1])}`);
    }
    return set;
  }, [trace, stepIndex]);

  function nodeColor(id: number): string {
    if (currentStep?.node === id && currentStep.action === "visit") return COLOR_CURRENT;
    if (visitedUpToNow.has(id)) return COLOR_VISITED;
    if (currentStep?.frontier.includes(id)) return COLOR_FRONTIER;
    return COLOR_DEFAULT;
  }

  return (
    <div className="w-full rounded-lg border border-border bg-bg-primary p-6">
      <svg viewBox="0 0 360 360" className="w-full max-w-md mx-auto">
        {edges.map(([a, b]) => {
          const pa = positions.get(a);
          const pb = positions.get(b);
          if (!pa || !pb) return null;
          const key = `${a}-${b}`;
          return (
            <line
              key={key}
              x1={pa.x} y1={pa.y} x2={pb.x} y2={pb.y}
              stroke={exploredEdges.has(key) ? EDGE_EXPLORED : EDGE_DEFAULT}
              strokeWidth={exploredEdges.has(key) ? 2.5 : 1.5}
            />
          );
        })}
        {nodeIds.map((id) => {
          const p = positions.get(id);
          if (!p) return null;
          return (
            <g key={id}>
              <circle
                cx={p.x} cy={p.y} r={18}
                fill={nodeColor(id)}
                stroke="#0B0E14"
                strokeWidth={2}
              />
              <text
                x={p.x} y={p.y + 5}
                textAnchor="middle"
                fontSize="13"
                fontFamily="var(--font-inter)"
                fill="#F5F7FA"
              >
                {id}
              </text>
            </g>
          );
        })}
      </svg>

      <div className="text-center text-text-secondary text-sm font-body my-4 h-5">
        {isFinished
          ? `Done — visit order: ${trace.filter((t) => t.action === "visit").map((t) => t.node).join(" → ")}`
          : currentStep
          ? `Step ${stepIndex}/${totalSteps} — ${currentStep.action} node ${currentStep.node}`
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
            type="range" min={200} max={1500} step={100}
            value={1700 - speedMs}
            onChange={(e) => setSpeedMs(1700 - Number(e.target.value))}
            className="accent-accent-primary"
          />
        </div>
      </div>
    </div>
  );
}
