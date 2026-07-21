export interface KnapsackTraceStep {
  step: number;
  action: string;
  item_index: number;
  capacity: number;
  value: number;
  decision: string;
}

export interface KnapsackExecuteResponse {
  algorithm_id: string;
  trace: KnapsackTraceStep[];
  max_value: number;
  selected_items: number[];
  dp_table: number[][];
  execution_time_ms: number;
}

export async function executeKnapsack(
  weights: number[],
  values: number[],
  capacity: number
): Promise<KnapsackExecuteResponse> {
  const res = await fetch(`/api/backend/knapsack/execute`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ input: { weights, values, capacity } }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.error?.message || `Request failed: ${res.status}`);
  }

  return res.json();
}
