from pydantic import BaseModel


class NQueensInput(BaseModel):
    n: int
    find_all: bool = False


class NQueensExecuteRequest(BaseModel):
    input: NQueensInput


class NQueensTraceStepSchema(BaseModel):
    step: int
    action: str
    row: int
    col: int | None
    board: list[int]


class NQueensExecuteResponse(BaseModel):
    algorithm_id: str
    trace: list[NQueensTraceStepSchema]
    solutions: list[list[int]]
    solution_count: int
    execution_time_ms: float
    saved: bool = False
