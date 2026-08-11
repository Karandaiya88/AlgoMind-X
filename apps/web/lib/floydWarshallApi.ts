import { getStoredToken } from "@/lib/auth-context";

export interface FloydWarshallTraceStep {
  step: number;
  k: number;
  i: number;
  j: number;
  updated: boolean;
  value: number | null;
}

export interface FloydWarshallExecuteResponse {
  algorithm_id: string;
  trace: FloydWarshallTraceStep[];
  distance_matrix: (number | null)[][];
  has_negative_cycle: boolean;
  execution_time_ms: number;
  saved?: boolean;
}

export async function executeFloydWarshall(
  adjacency: Record<string, [number, number][]>
): Promise<FloydWarshallExecuteResponse> {
  const authHeaders: Record<string, string> = { "Content-Type": "application/json" };
  const token = getStoredToken();
  if (token) authHeaders["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`/api/backend/floyd-warshall/execute`, {
    method: "POST",
    headers: authHeaders,
    body: JSON.stringify({ input: { adjacency } }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.error?.message || `Request failed: ${res.status}`);
  }

  return res.json();
}
