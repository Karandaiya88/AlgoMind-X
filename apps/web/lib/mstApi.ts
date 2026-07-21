export interface MSTTraceStep {
  step: number;
  action: string;
  edge: [number, number] | null;
  weight: number | null;
  mst_edges: [number, number][];
  visited: number[];
}

export interface MSTExecuteResponse {
  algorithm_id: string;
  trace: MSTTraceStep[];
  mst_edges: [number, number][];
  total_weight: number;
  execution_time_ms: number;
}

export async function executeMSTAlgorithm(
  algorithmId: "prim" | "kruskal",
  adjacency: Record<string, [number, number][]>,
  start?: number
): Promise<MSTExecuteResponse> {
  const res = await fetch(`/api/backend/mst/${algorithmId}/execute`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ input: { adjacency, start } }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.error?.message || `Request failed: ${res.status}`);
  }

  return res.json();
}
