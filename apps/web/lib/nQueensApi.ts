import { getStoredToken } from "@/lib/auth-context";

export interface NQueensTraceStep {
  step: number;
  action: string;
  row: number;
  col: number | null;
  board: number[];
}

export interface NQueensExecuteResponse {
  algorithm_id: string;
  trace: NQueensTraceStep[];
  solutions: number[][];
  solution_count: number;
  execution_time_ms: number;
  saved?: boolean;
}

export async function executeNQueens(
  n: number,
  findAll = false
): Promise<NQueensExecuteResponse> {
  const authHeaders: Record<string, string> = { "Content-Type": "application/json" };
  const token = getStoredToken();
  if (token) authHeaders["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`/api/backend/n-queens/execute`, {
    method: "POST",
    headers: authHeaders,
    body: JSON.stringify({ input: { n, find_all: findAll } }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.error?.message || `Request failed: ${res.status}`);
  }

  return res.json();
}
