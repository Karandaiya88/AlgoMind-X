export interface GraphTraceStep {
  step: number;
  action: string;
  node: number | null;
  edge: [number, number] | null;
  visited: number[];
  frontier: number[];
}

export interface GraphExecuteResponse {
  algorithm_id: string;
  trace: GraphTraceStep[];
  result: number[];
  execution_time_ms: number;
}

export async function executeGraphAlgorithm(
  algorithmId: string,
  adjacency: Record<string, number[]>,
  start: number
): Promise<GraphExecuteResponse> {
  const res = await fetch(`/api/backend/graph/${algorithmId}/execute`, {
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
