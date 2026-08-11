import { getStoredToken } from "@/lib/auth-context";

export interface TraceStep {
  step: number;
  action: string;
  indices: number[];
  state: number[];
}

export interface ExecuteResponse {
  algorithm_id: string;
  trace: TraceStep[];
  result: number[];
  execution_time_ms: number;
  saved?: boolean;
}

export async function executeAlgorithm(
  algorithmId: string,
  values: number[]
): Promise<ExecuteResponse> {
  const authHeaders: Record<string, string> = { "Content-Type": "application/json" };
  const token = getStoredToken();
  if (token) authHeaders["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`/api/backend/algorithms/${algorithmId}/execute`, {
    method: "POST",
    headers: authHeaders,
    body: JSON.stringify({
      input: { type: "array", values },
      options: { trace: true },
    }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.error?.message || `Request failed: ${res.status}`);
  }

  return res.json();
}
