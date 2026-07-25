from pydantic import BaseModel


class BenchmarkResultForReport(BaseModel):
    algorithm_id: str
    time_ms: float
    memory_kb: float
    comparisons: int
    result_correct: bool
    error: str | None = None


class ReportGenerateRequest(BaseModel):
    input_size: int
    results: list[BenchmarkResultForReport]
