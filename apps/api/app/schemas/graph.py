from pydantic import BaseModel


class GraphInput(BaseModel):
    # adjacency list, keys are node ids as strings (JSON requirement),
    # converted to int on the backend before use
    adjacency: dict[str, list[int]]
    start: int


class GraphExecuteRequest(BaseModel):
    input: GraphInput


class GraphTraceStepSchema(BaseModel):
    step: int
    action: str
    node: int | None
    edge: list[int] | None
    visited: list[int]
    frontier: list[int]


class GraphExecuteResponse(BaseModel):
    algorithm_id: str
    trace: list[GraphTraceStepSchema]
    result: list[int]
    execution_time_ms: float
    saved: bool = False
