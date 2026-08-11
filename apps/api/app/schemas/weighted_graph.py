from pydantic import BaseModel


class WeightedGraphInput(BaseModel):
    # adjacency: { node_id_str: [[neighbor, weight], ...] }
    adjacency: dict[str, list[list[int]]]
    start: int


class WeightedGraphExecuteRequest(BaseModel):
    input: WeightedGraphInput


class WeightedGraphTraceStepSchema(BaseModel):
    step: int
    action: str
    node: int | None
    edge: list[int] | None
    distances: dict[str, float | None]
    visited: list[int]


class WeightedGraphExecuteResponse(BaseModel):
    algorithm_id: str
    trace: list[WeightedGraphTraceStepSchema]
    distances: dict[str, float | None]
    execution_time_ms: float
    saved: bool = False
