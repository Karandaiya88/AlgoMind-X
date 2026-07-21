export interface WeightedGraphTraceStep {
  step: number;
  action: string;
  node: number | null;
  edge: [number, number] | null;
  distances: Record<string, number | null>;
  visited: number[];
}

export interface WeightedGraphExecuteResponse {
  algorithm_id: string;
  trace: WeightedGraphTraceStep[];
  distances: Record<string, number | null>;
  execution_time_ms: number;
}

export async function executeWeightedGraphAlgorithm(
  algorithmId: string,
  adjacency: Record<string, [number, number][]>,
  start: number
): Promise<WeightedGraphExecuteResponse> {
  const res = await fetch(`/api/backend/weighted-graph/${algorithmId}/execute`, {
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
