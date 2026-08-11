import { getStoredToken } from "@/lib/auth-context";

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
  saved?: boolean;
}

export async function executeMSTAlgorithm(
  algorithmId: "prim" | "kruskal",
  adjacency: Record<string, [number, number][]>,
  start?: number
): Promise<MSTExecuteResponse> {
  const authHeaders: Record<string, string> = { "Content-Type": "application/json" };
  const token = getStoredToken();
  if (token) authHeaders["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`/api/backend/mst/${algorithmId}/execute`, {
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
