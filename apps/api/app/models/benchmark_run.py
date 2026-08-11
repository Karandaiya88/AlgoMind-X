"""
BenchmarkRun model — the `benchmark_runs` table.

Persistence is opt-in via auth: an anonymous (not logged in) benchmark
run still works exactly as before (Phase 8 behavior unchanged), it's
just not saved. A logged-in user's runs get a `user_id` and are saved
for the history view. See app/routers/benchmark.py.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class BenchmarkRun(Base):
    __tablename__ = "benchmark_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    input_size: Mapped[int] = mapped_column(Integer, nullable=False)
    algorithm_ids: Mapped[list] = mapped_column(JSON, nullable=False)  # e.g. ["quick-sort", "merge-sort"]
    results: Mapped[list] = mapped_column(JSON, nullable=False)  # BenchmarkRunResult.to_dict()["results"]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
