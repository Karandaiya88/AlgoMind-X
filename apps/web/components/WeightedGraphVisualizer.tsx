"use client";

import { useEffect, useMemo, useState } from "react";
import { Play, Pause, SkipBack, SkipForward, RotateCcw } from "lucide-react";
import type { WeightedGraphTraceStep } from "@/lib/weightedGraphApi";

interface WeightedGraphVisualizerProps {
  trace: WeightedGraphTraceStep[];
  adjacency: Record<string, [number, number][]>;
}

const COLOR_DEFAULT = "#232936";
const COLOR_VISITED = "#22C55E"; // settled — shortest distance finalized
const COLOR_CURRENT = "#6366F1"; // being processed this step
const EDGE_DEFAULT = "#232936";
const EDGE_RELAXED = "#3B82F6"; // --info — used for a relax event
const EDGE_VISITED = "#22C55E";

export default function WeightedGraphVisualizer({
  trace,
  adjacency,
}: WeightedGraphVisualizerProps) {
  const [stepIndex, setStepIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speedMs, setSpeedMs] = useState(700);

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
    const seen = new Set<string>();
    const list: { a: number; b: number; weight: number }[] = [];
    for (const [from, neighbors] of Object.entries(adjacency)) {
      for (const [to, weight] of neighbors) {
        const key = `${Math.min(Number(from), to)}-${Math.max(Number(from), to)}`;
        if (!seen.has(key)) {
          seen.add(key);
          list.push({ a: Number(from), b: to, weight });
        }
      }
    }
    return list;
  }, [adjacency]);

  const visitedUpToNow = useMemo(
    () => new Set(currentStep?.visited ?? []),
    [currentStep]
  );

  const relaxedEdges = useMemo(() => {
    const set = new Set<string>();
    for (let i = 0; i < stepIndex; i++) {
      const e = trace[i].edge;
      if (e && trace[i].action === "relax") {
        set.add(`${Math.min(e[0], e[1])}-${Math.max(e[0], e[1])}`);
      }
    }
    return set;
  }, [trace, stepIndex]);

  const currentDistances = currentStep?.distances ?? {};

  function nodeColor(id: number): string {
    if (currentStep?.node === id && currentStep.action === "visit") return COLOR_CURRENT;
    if (visitedUpToNow.has(id)) return COLOR_VISITED;
    return COLOR_DEFAULT;
  }

  function edgeColor(a: number, b: number): string {
    const key = `${Math.min(a, b)}-${Math.max(a, b)}`;
    if (visitedUpToNow.has(a) && visitedUpToNow.has(b)) return EDGE_VISITED;
    if (relaxedEdges.has(key)) return EDGE_RELAXED;
    return EDGE_DEFAULT;
  }

  return (
    <div className="w-full rounded-lg border border-border bg-bg-primary p-6">
      <div className="flex flex-col md:flex-row gap-6">
        <svg viewBox="0 0 360 360" className="w-full max-w-sm mx-auto">
          {edges.map(({ a, b, weight }) => {
            const pa = positions.get(a);
            const pb = positions.get(b);
            if (!pa || !pb) return null;
            const midX = (pa.x + pb.x) / 2;
            const midY = (pa.y + pb.y) / 2;
            return (
              <g key={`${a}-${b}`}>
                <line
                  x1={pa.x} y1={pa.y} x2={pb.x} y2={pb.y}
                  stroke={edgeColor(a, b)}
                  strokeWidth={2}
                />
                <rect x={midX - 10} y={midY - 8} width={20} height={16} fill="#0B0E14" rx={3} />
                <text x={midX} y={midY + 4} textAnchor="middle" fontSize="11" fill="#9AA4B2">
                  {weight}
                </text>
              </g>
            );
          })}
          {nodeIds.map((id) => {
            const p = positions.get(id);
            if (!p) return null;
            return (
              <g key={id}>
                <circle cx={p.x} cy={p.y} r={18} fill={nodeColor(id)} stroke="#0B0E14" strokeWidth={2} />
                <text x={p.x} y={p.y + 5} textAnchor="middle" fontSize="13" fill="#F5F7FA">
                  {id}
                </text>
              </g>
            );
          })}
        </svg>

        {/* Live distances table */}
        <div className="flex-1">
          <p className="text-xs text-text-secondary font-body mb-2 uppercase tracking-wide">
            Running Distances
          </p>
          <table className="w-full text-sm font-mono">
            <tbody>
              {nodeIds.map((id) => (
                <tr key={id} className="border-b border-border">
                  <td className="py-1.5 text-text-secondary">Node {id}</td>
                  <td className="py-1.5 text-right text-text-primary">
                    {currentDistances[String(id)] === null || currentDistances[String(id)] === undefined
                      ? "∞"
                      : currentDistances[String(id)]}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="text-center text-text-secondary text-sm font-body my-4 h-5">
        {isFinished
          ? "Done — all reachable nodes settled with shortest distances"
          : currentStep
          ? `Step ${stepIndex}/${totalSteps} — ${currentStep.action} at node ${currentStep.node}`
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
