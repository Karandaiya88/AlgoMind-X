from pydantic import BaseModel


class BenchmarkDataset(BaseModel):
    values: list[int]


class BenchmarkRunRequest(BaseModel):
    algorithm_ids: list[str]
    dataset: BenchmarkDataset


class BenchmarkAlgorithmResultSchema(BaseModel):
    algorithm_id: str
    time_ms: float
    memory_kb: float
    comparisons: int
    result_correct: bool
    error: str | None


class BenchmarkRunResponse(BaseModel):
    status: str
    input_size: int
    results: list[BenchmarkAlgorithmResultSchema]
    saved: bool = False  # true if this run was persisted (user was logged in)


class BenchmarkHistoryEntry(BaseModel):
    id: str
    input_size: int
    algorithm_ids: list[str]
    results: list[BenchmarkAlgorithmResultSchema]
    created_at: str


class BenchmarkHistoryResponse(BaseModel):
    runs: list[BenchmarkHistoryEntry]
