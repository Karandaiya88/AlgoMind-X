"""
User model — the `users` table (docs/Architecture.md Section 6).

Password storage note (docs/Security.md Section 3): only the bcrypt hash
is ever stored, never plaintext. See app/core/security.py for hashing.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    # Roles per docs/PRD.md Section 8.6: student, faculty, researcher, admin.
    # Plain string column for v1 (not a separate roles table yet) — matches
    # docs/Rules.md Section 8's "don't over-engineer before it's needed."
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="student")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
