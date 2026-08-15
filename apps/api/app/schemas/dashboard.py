from pydantic import BaseModel


class CategoryBreakdown(BaseModel):
    category: str
    count: int


class RecentActivityEntry(BaseModel):
    type: str  # "algorithm_run" | "benchmark_run"
    label: str  # e.g. "quick-sort" or "quick-sort vs merge-sort"
    created_at: str


class DashboardSummary(BaseModel):
    total_algorithm_runs: int
    total_benchmark_runs: int
    most_used_algorithm: str | None
    avg_execution_time_ms: float | None
    category_breakdown: list[CategoryBreakdown]
    recent_activity: list[RecentActivityEntry]
