export interface BenchmarkAlgorithmResult {
  algorithm_id: string;
  time_ms: number;
  memory_kb: number;
  comparisons: number;
  result_correct: boolean;
  error: string | null;
}

export interface BenchmarkRunResponse {
  status: string;
  input_size: number;
  results: BenchmarkAlgorithmResult[];
}

export async function runBenchmark(
  algorithmIds: string[],
  values: number[]
): Promise<BenchmarkRunResponse> {
  const res = await fetch(`/api/backend/benchmark/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      algorithm_ids: algorithmIds,
      dataset: { values },
    }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.error?.message || `Request failed: ${res.status}`);
  }

  return res.json();
}
