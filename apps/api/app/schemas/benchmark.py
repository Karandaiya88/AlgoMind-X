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
