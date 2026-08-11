import { getStoredToken } from "@/lib/auth-context";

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
  saved: boolean;
}

export interface BenchmarkHistoryEntry {
  id: string;
  input_size: number;
  algorithm_ids: string[];
  results: BenchmarkAlgorithmResult[];
  created_at: string;
}

export async function runBenchmark(
  algorithmIds: string[],
  values: number[]
): Promise<BenchmarkRunResponse> {
  const token = getStoredToken();
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`/api/backend/benchmark/run`, {
    method: "POST",
    headers,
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

export async function fetchBenchmarkHistory(): Promise<BenchmarkHistoryEntry[]> {
  const token = getStoredToken();
  if (!token) throw new Error("Sign in to view your benchmark history.");

  const res = await fetch(`/api/backend/benchmark/history`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.error?.message || `Request failed: ${res.status}`);
  }

  const data = await res.json();
  return data.runs;
}
