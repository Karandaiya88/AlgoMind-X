import { getStoredToken } from "@/lib/auth-context";

export interface CategoryBreakdown {
  category: string;
  count: number;
}

export interface RecentActivityEntry {
  type: "algorithm_run" | "benchmark_run";
  label: string;
  created_at: string;
}

export interface DashboardSummary {
  total_algorithm_runs: number;
  total_benchmark_runs: number;
  most_used_algorithm: string | null;
  avg_execution_time_ms: number | null;
  category_breakdown: CategoryBreakdown[];
  recent_activity: RecentActivityEntry[];
}

export async function fetchDashboardSummary(): Promise<DashboardSummary> {
  const token = getStoredToken();
  if (!token) throw new Error("Sign in to view your dashboard.");

  const res = await fetch(`/api/backend/dashboard/summary`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.error?.message || `Request failed: ${res.status}`);
  }

  return res.json();
}
