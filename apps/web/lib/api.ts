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
}

export async function executeAlgorithm(
  algorithmId: string,
  values: number[]
): Promise<ExecuteResponse> {
  const res = await fetch(`/api/backend/algorithms/${algorithmId}/execute`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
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
