import { getStoredToken } from "@/lib/auth-context";

export interface AlgorithmRunHistoryEntry {
  id: string;
  algorithm_id: string;
  category: string;
  input_size: number;
  step_count: number;
  execution_time_ms: number;
  created_at: string;
}

export async function fetchAlgorithmRunHistory(): Promise<AlgorithmRunHistoryEntry[]> {
  const token = getStoredToken();
  if (!token) throw new Error("Sign in to view your run history.");

  const res = await fetch(`/api/backend/runs/history`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.error?.message || `Request failed: ${res.status}`);
  }

  const data = await res.json();
  return data.runs;
}
