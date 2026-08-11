"""
AlgorithmRun model — the `algorithm_runs` table.

Unlike BenchmarkRun (which stores full per-algorithm results since a
benchmark comparison table is small), this stores only SUMMARY metrics
per run — not the full trace. Traces can be large (Floyd-Warshall is
O(n^3) steps) and aren't meaningful to browse in a history list; the
summary (which algorithm, how big the input, how long it took) is what
a history/dashboard view actually needs. Re-running from history means
re-submitting the input, not replaying a stored trace.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AlgorithmRun(Base):
    __tablename__ = "algorithm_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    algorithm_id: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g. "quick-sort", "dijkstra"
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g. "sorting", "graph-traversal"
    input_size: Mapped[int] = mapped_column(Integer, nullable=False)  # array length / node count / n, etc.
    step_count: Mapped[int] = mapped_column(Integer, nullable=False)  # trace length
    execution_time_ms: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
