import { getStoredToken } from "@/lib/auth-context";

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
  saved?: boolean;
}

export async function executeWeightedGraphAlgorithm(
  algorithmId: string,
  adjacency: Record<string, [number, number][]>,
  start: number
): Promise<WeightedGraphExecuteResponse> {
  const authHeaders: Record<string, string> = { "Content-Type": "application/json" };
  const token = getStoredToken();
  if (token) authHeaders["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`/api/backend/weighted-graph/${algorithmId}/execute`, {
    method: "POST",
    headers: authHeaders,
    body: JSON.stringify({ input: { adjacency, start } }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.error?.message || `Request failed: ${res.status}`);
  }

  return res.json();
}
