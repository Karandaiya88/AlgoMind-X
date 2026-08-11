from pydantic import BaseModel


class MSTInput(BaseModel):
    adjacency: dict[str, list[list[int]]]
    start: int | None = None  # required for Prim, ignored for Kruskal


class MSTExecuteRequest(BaseModel):
    input: MSTInput


class MSTTraceStepSchema(BaseModel):
    step: int
    action: str
    edge: list[int] | None
    weight: int | None
    mst_edges: list[list[int]]
    visited: list[int]


class MSTExecuteResponse(BaseModel):
    algorithm_id: str
    trace: list[MSTTraceStepSchema]
    mst_edges: list[list[int]]
    total_weight: int
    execution_time_ms: float
    saved: bool = False
