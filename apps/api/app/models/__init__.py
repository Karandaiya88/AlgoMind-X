"""
Import every model here so Base.metadata is fully populated — required
for Alembic's autogenerate to detect all tables (see alembic/env.py).
"""

from app.core.database import Base  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.benchmark_run import BenchmarkRun  # noqa: F401
from app.models.algorithm_run import AlgorithmRun  # noqa: F401
