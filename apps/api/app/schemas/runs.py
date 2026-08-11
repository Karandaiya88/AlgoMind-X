from pydantic import BaseModel


class AlgorithmRunHistoryEntry(BaseModel):
    id: str
    algorithm_id: str
    category: str
    input_size: int
    step_count: int
    execution_time_ms: float
    created_at: str


class AlgorithmRunHistoryResponse(BaseModel):
    runs: list[AlgorithmRunHistoryEntry]
