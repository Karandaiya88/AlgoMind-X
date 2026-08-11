from pydantic import BaseModel, Field


class ArrayInput(BaseModel):
    type: str = Field(default="array", pattern="^array$")
    values: list[int]


class ExecuteOptions(BaseModel):
    trace: bool = True


class ExecuteRequest(BaseModel):
    input: ArrayInput
    options: ExecuteOptions = ExecuteOptions()


class TraceStepSchema(BaseModel):
    step: int
    action: str
    indices: list[int]
    state: list[int]


class ExecuteResponse(BaseModel):
    algorithm_id: str
    trace: list[TraceStepSchema]
    result: list[int]
    execution_time_ms: float
    saved: bool = False
