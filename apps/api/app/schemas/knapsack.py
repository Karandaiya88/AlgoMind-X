from pydantic import BaseModel


class KnapsackInput(BaseModel):
    weights: list[int]
    values: list[int]
    capacity: int


class KnapsackExecuteRequest(BaseModel):
    input: KnapsackInput


class KnapsackTraceStepSchema(BaseModel):
    step: int
    action: str
    item_index: int
    capacity: int
    value: int
    decision: str


class KnapsackExecuteResponse(BaseModel):
    algorithm_id: str
    trace: list[KnapsackTraceStepSchema]
    max_value: int
    selected_items: list[int]
    dp_table: list[list[int]]
    execution_time_ms: float
    saved: bool = False
