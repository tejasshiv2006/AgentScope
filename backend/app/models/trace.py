import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Boolean, Computed, DateTime, ForeignKey, Integer, Numeric, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional, Union
from app.database.base import Base

class Trace(Base):
    __tablename__ = "traces"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    session_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    agent_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    agent_version_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("agent_versions.id", ondelete="SET NULL"))
    external_trace_id: Mapped[Optional[str]] = mapped_column(Text)
    user_input: Mapped[str] = mapped_column(Text, nullable=False)
    agent_response: Mapped[str] = mapped_column(Text, nullable=False)
    expected_outcome: Mapped[Optional[str]] = mapped_column(Text)
    execution_status: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'success'"))
    total_latency_ms: Mapped[Optional[int]] = mapped_column(Integer, server_default=text("0"))
    input_tokens: Mapped[Optional[int]] = mapped_column(Integer, server_default=text("0"))
    output_tokens: Mapped[Optional[int]] = mapped_column(Integer, server_default=text("0"))
    total_tokens: Mapped[Optional[int]] = mapped_column(Integer, Computed("input_tokens + output_tokens", persisted=True))
    estimated_cost_usd: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 6), server_default=text("0"))
    retry_count: Mapped[Optional[int]] = mapped_column(Integer, server_default=text("0"))
    is_demo: Mapped[Optional[bool]] = mapped_column(Boolean, server_default=text("false"))
    created_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), server_default=text("now()"))
