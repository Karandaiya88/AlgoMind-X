from pydantic import BaseModel


class FloydWarshallInput(BaseModel):
    adjacency: dict[str, list[list[int]]]  # { "0": [[1, 3], [2, 10]], ... }


class FloydWarshallExecuteRequest(BaseModel):
    input: FloydWarshallInput


class FloydWarshallTraceStepSchema(BaseModel):
    step: int
    k: int
    i: int
    j: int
    updated: bool
    value: float | None


class FloydWarshallExecuteResponse(BaseModel):
    algorithm_id: str
    trace: list[FloydWarshallTraceStepSchema]
    distance_matrix: list[list[float | None]]
    has_negative_cycle: bool
    execution_time_ms: float
    saved: bool = False
