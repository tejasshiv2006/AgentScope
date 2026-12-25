from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


# -----------------------------
# Agent Version Schemas
# -----------------------------

class AgentVersionCreate(BaseModel):

    version_tag: str

    model_name: str

    system_prompt: Optional[str] = None

    changelog: Optional[str] = None

    is_active: bool = True


class AgentVersionResponse(BaseModel):

    id: UUID

    agent_id: UUID

    version_tag: str

    model_name: str

    system_prompt: Optional[str]

    changelog: Optional[str]

    is_active: Optional[bool]

    created_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


# -----------------------------
# Agent Schemas
# -----------------------------

class AgentCreate(BaseModel):

    name: str

    description: Optional[str] = None

    framework: str

    model_name: str

    assigned_role: str

    latency_threshold_ms: int = Field(default=3000, gt=0)

    cost_threshold_usd: Decimal = Field(
        default=Decimal("0.05"),
        ge=0
    )

    is_demo: bool = False

    initial_version: AgentVersionCreate


class AgentResponse(BaseModel):

    id: UUID

    name: str

    description: Optional[str]

    framework: str

    model_name: str

    status: str

    assigned_role: str

    latency_threshold_ms: Optional[int]

    cost_threshold_usd: Optional[Decimal]

    is_demo: bool

    created_at: Optional[datetime]

    updated_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class AgentDetailResponse(AgentResponse):

    versions: list[AgentVersionResponse] = []


class AgentListResponse(BaseModel):

    items: list[AgentResponse]

    total: int

    skip: int

    limit: int