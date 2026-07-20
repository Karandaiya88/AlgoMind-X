"""
Stack data structure operations with step-tracing.

Unlike sorting algorithms, a Stack "run" is a sequence of operations
(push/pop/peek) applied in order — not a single input array to transform.
See docs/API-spec.md; this uses the same execute() -> AlgorithmResult
contract, but input.values here represents an operation sequence encoded
as [1, 2, -1, 3, 0] where positive = push(value), -1 = pop, 0 = peek.

This keeps the API contract consistent with sorting (a single `values`
array in the request) while still representing distinct operation types --
avoids introducing a bespoke schema for one algorithm.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class TraceStep:
    step: int
    action: str  # "push" | "pop" | "peek" | "pop_empty"
    indices: list[int]
    state: list[int]


@dataclass
class AlgorithmResult:
    algorithm_id: str
    trace: list[TraceStep] = field(default_factory=list)
    result: list[int] = field(default_factory=list)
    execution_time_ms: float = 0.0

    def to_dict(self) -> dict:
        return {
            "algorithm_id": self.algorithm_id,
            "trace": [
                {"step": t.step, "action": t.action, "indices": t.indices, "state": t.state}
                for t in self.trace
            ],
            "result": self.result,
            "execution_time_ms": round(self.execution_time_ms, 4),
        }


POP_OP = -1
PEEK_OP = 0


def stack_ops(operations: list[int]) -> AlgorithmResult:
    """
    Executes a sequence of stack operations, fully traced.

    Encoding: value > 0 -> push(value), value == -1 -> pop(), value == 0 -> peek()
    """
    stack: list[int] = []
    trace: list[TraceStep] = []

    start = time.perf_counter()
    for i, op in enumerate(operations):
        if op == POP_OP:
            if stack:
                stack.pop()
                trace.append(TraceStep(step=i + 1, action="pop", indices=[len(stack)], state=list(stack)))
            else:
                trace.append(TraceStep(step=i + 1, action="pop_empty", indices=[], state=list(stack)))
        elif op == PEEK_OP:
            top_index = [len(stack) - 1] if stack else []
            trace.append(TraceStep(step=i + 1, action="peek", indices=top_index, state=list(stack)))
        else:
            stack.append(op)
            trace.append(TraceStep(step=i + 1, action="push", indices=[len(stack) - 1], state=list(stack)))
    elapsed_ms = (time.perf_counter() - start) * 1000

    return AlgorithmResult(
        algorithm_id="stack",
        trace=trace,
        result=stack,
        execution_time_ms=elapsed_ms,
    )
